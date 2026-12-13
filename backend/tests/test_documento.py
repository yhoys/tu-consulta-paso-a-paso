import pytest

from abreviaturas import expandir
from documento import DocumentoInvalido, leer_documento

IDS = ["presion-arterial", "diabetes-tipo-2", "infeccion-respiratoria"]


def test_expandir():
    assert expandir("1 tab c/8h VO") == "1 tableta cada 8 horas por vía oral"
    assert expandir("HTA") == "presión alta"
    assert expandir("Tablero") == "Tablero"


@pytest.mark.parametrize(
    ("corto", "largo"),
    [
        ("c/6h", "cada 6 horas"),
        ("c/12h", "cada 12 horas"),
        ("DM2", "diabetes tipo 2"),
        ("IRA", "infección respiratoria"),
        ("La ira pasa", "La ira pasa"),
    ],
)
def test_tabla_de_abreviaturas(corto, largo):
    assert expandir(corto) == largo


def test_copia_medicamentos_y_alarmas(cargar):
    doc = leer_documento(cargar("presion-arterial"))
    assert doc["medicamentos"][0] == {
        "nombre": "Losartán 50 mg",
        "paraQue": "Baja la presión.",
        "cuanto": "1 tableta",
        "hora": "8:00 de la mañana",
        "frecuencia": "Todos los días",
    }
    assert len(doc["alarmas"]) == 4
    assert doc["alarmas"][0] == {
        "titulo": "Dolor en el pecho",
        "detalle": "Presión o ardor que no se quita.",
    }


def test_presion_usa_los_textos_del_diseno(cargar):
    doc = leer_documento(cargar("presion-arterial"))
    assert doc["titulo"] == "Control de presión arterial"
    assert doc["paciente"] == {"nombre": "Rosa", "edad": 68}
    assert doc["cita"] == {
        "fecha": "Martes 12 de enero de 2027",
        "hora": "9:30 de la mañana",
        "motivo": "Control de presión",
    }
    assert doc["preguntas"][0] == "¿Puedo tomar las pastillas con comida?"
    assert "Comer con menos sal." in doc["cuidados"]
    assert doc["diagnostico"]["nombre"] == "presión alta"
    observaciones = " ".join(doc["diagnostico"]["observaciones"])
    assert "150/95" in observaciones and "130/80" in observaciones


def test_abreviaturas_en_medicamentos(cargar):
    metformina = leer_documento(cargar("diabetes-tipo-2"))["medicamentos"][0]
    assert metformina["cuanto"] == "1 tableta"
    assert metformina["frecuencia"] == "Cada 12 horas por vía oral, con comida"


@pytest.mark.parametrize("id_consulta", IDS)
def test_los_tres_son_validos(cargar, id_consulta):
    doc = leer_documento(cargar(id_consulta))
    assert doc["id"] == id_consulta
    assert doc["medicamentos"] and doc["alarmas"]


def test_contenido_de_los_otros_ejemplos(cargar):
    diabetes = leer_documento(cargar("diabetes-tipo-2"))
    assert [m["nombre"] for m in diabetes["medicamentos"]] == [
        "Metformina 850 mg",
        "Empagliflozina 10 mg",
    ]
    assert len(diabetes["examenes"]) == 2
    assert len(diabetes["alarmas"]) == 3
    respiratoria = leer_documento(cargar("infeccion-respiratoria"))
    assert [m["nombre"] for m in respiratoria["medicamentos"]] == [
        "Amoxicilina 500 mg",
        "Acetaminofén 500 mg",
    ]
    assert len(respiratoria["alarmas"]) == 4


def test_documento_sin_paciente():
    with pytest.raises(DocumentoInvalido):
        leer_documento({"resourceType": "Bundle", "entry": []})


@pytest.mark.parametrize(
    "malo",
    [None, [], {}, {"resourceType": "Patient"}, {"resourceType": "Bundle", "entry": "x"}],
)
def test_documento_con_forma_incorrecta(malo):
    with pytest.raises(DocumentoInvalido):
        leer_documento(malo)


def _recurso(bundle, tipo):
    return next(e["resource"] for e in bundle["entry"] if e["resource"]["resourceType"] == tipo)


@pytest.mark.parametrize(
    ("tipo", "campo", "valor"),
    [
        ("Patient", "edad", "68"),
        ("Patient", "name", []),
        ("Condition", "code", {}),
        ("MedicationRequest", "dosageInstruction", []),
        ("CarePlan", "alarmas", []),
        ("CarePlan", "preguntas", [1]),
        ("Appointment", "start", "mañana"),
    ],
)
def test_documento_con_campo_invalido(cargar, tipo, campo, valor):
    bundle = cargar("presion-arterial")
    _recurso(bundle, tipo)[campo] = valor
    with pytest.raises(DocumentoInvalido):
        leer_documento(bundle)


def test_sin_cita(cargar):
    bundle = cargar("presion-arterial")
    bundle["entry"] = [e for e in bundle["entry"] if e["resource"]["resourceType"] != "Appointment"]
    assert leer_documento(bundle)["cita"] is None
