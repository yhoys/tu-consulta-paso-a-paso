"""Lee un Bundle FHIR simplificado y copia sus datos, sin IA."""

from datetime import datetime
from typing import Any

from abreviaturas import expandir

_DIAS = ("Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo")
_MESES = (
    "enero", "febrero", "marzo", "abril", "mayo", "junio", "julio",
    "agosto", "septiembre", "octubre", "noviembre", "diciembre",
)  # fmt: skip


class DocumentoInvalido(ValueError):
    """El documento no tiene la forma esperada."""


def _texto(valor: Any) -> str:
    if not isinstance(valor, str) or not valor.strip():
        raise DocumentoInvalido("Falta un texto obligatorio")
    return expandir(valor.strip())


def _frase(valor: Any) -> str:
    texto = _texto(valor)
    return texto[0].upper() + texto[1:]


def _lista(valor: Any) -> list[Any]:
    if not isinstance(valor, list) or not valor:
        raise DocumentoInvalido("Falta una lista obligatoria")
    return valor


def _cita(recurso: dict[str, Any]) -> dict[str, str]:
    # La fecha se escribe con tablas propias: Lambda no tiene el idioma español.
    inicio = datetime.fromisoformat(recurso["start"])
    hora12 = inicio.hour % 12 or 12
    momento = "mañana" if inicio.hour < 12 else "tarde" if inicio.hour < 19 else "noche"
    return {
        "fecha": (
            f"{_DIAS[inicio.weekday()]} {inicio.day} de {_MESES[inicio.month - 1]} de {inicio.year}"
        ),
        "hora": f"{hora12}:{inicio.minute:02d} de la {momento}",
        "motivo": _frase(recurso["description"]),
    }


def _medicamento(recurso: dict[str, Any]) -> dict[str, str]:
    indicacion = _lista(recurso["dosageInstruction"])[0]
    return {
        "nombre": _texto(recurso["medicationCodeableConcept"]["text"]),
        "paraQue": _frase(recurso["reasonCode"][0]["text"]),
        "cuanto": _texto(indicacion["doseText"]),
        "hora": _frase(indicacion["timingText"]),
        "frecuencia": _frase(indicacion["frequencyText"]),
    }


def _leer(bundle: dict[str, Any]) -> dict[str, Any]:
    if bundle["resourceType"] != "Bundle":
        raise DocumentoInvalido("Se esperaba un Bundle")
    recursos: dict[str, list[dict[str, Any]]] = {}
    for entrada in _lista(bundle["entry"]):
        recurso = entrada["resource"]
        recursos.setdefault(recurso["resourceType"], []).append(recurso)

    paciente = recursos["Patient"][0]
    edad = paciente["edad"]
    if type(edad) is not int or not 0 <= edad <= 130:
        raise DocumentoInvalido("Edad no válida")
    plan = recursos["CarePlan"][0]
    actividades = [a["detail"] for a in plan.get("activity", [])]
    citas = recursos.get("Appointment", [])

    return {
        "id": _texto(bundle["id"]),
        "titulo": _texto(plan["title"]),
        "paciente": {"nombre": _texto(paciente["name"][0]["text"]), "edad": edad},
        "diagnostico": {
            "nombre": _texto(recursos["Condition"][0]["code"]["text"]),
            "observaciones": [
                f"{_texto(o['code']['text'])}: {_texto(o['valueString'])}"
                for o in recursos.get("Observation", [])
            ],
        },
        "medicamentos": [_medicamento(m) for m in recursos["MedicationRequest"]],
        "cuidados": [_texto(a["description"]) for a in actividades if a["kind"] == "cuidado"],
        "examenes": [_texto(a["description"]) for a in actividades if a["kind"] == "examen"],
        "alarmas": [
            {"titulo": _texto(a["titulo"]), "detalle": _texto(a["detalle"])}
            for a in _lista(plan["alarmas"])
        ],
        "cita": _cita(citas[0]) if citas else None,
        "preguntas": [_texto(p) for p in _lista(plan["preguntas"])],
    }


def leer_documento(bundle: dict[str, Any]) -> dict[str, Any]:
    """Devuelve las claves de la consulta, más el diagnóstico que se va a explicar."""
    try:
        return _leer(bundle)
    except DocumentoInvalido:
        raise
    except (AttributeError, IndexError, KeyError, TypeError, ValueError) as error:
        raise DocumentoInvalido("El documento no tiene la forma esperada") from error
