"""Lambda privada: prepara una consulta y la deja pendiente de revisión."""

import hashlib
import json
import os
from pathlib import Path
from typing import Any

import aws
from audios import grabar, guiones, subir
from documento import leer_documento
from identificadores import es_id_valido
from redactor import redactar, validar
from repositorio import Repositorio

_DATOS = Path(__file__).parent / "datos"
_ORIGENES = ("bedrock", "manual")


def _leer_json(nombre: str) -> Any:
    return json.loads((_DATOS / nombre).read_text(encoding="utf-8"))


def _explicar(
    origen: str, id_consulta: str, diagnostico: dict[str, Any], medicamentos: list[str]
) -> list[str]:
    if origen == "bedrock":
        modelo = os.environ["MODELO_BEDROCK"]
        return redactar(diagnostico, aws.bedrock(), modelo, medicamentos)
    # El texto escrito a mano pasa por las mismas reglas que el de la IA.
    frases = _leer_json("explicaciones-manuales.json")[id_consulta]
    return validar(frases, diagnostico, medicamentos)


def _version(consulta: dict[str, Any], sonidos: dict[str, bytes | None]) -> str:
    """Huella de todo lo que se revisa antes de aprobar: textos y audios."""
    contenido = {
        "consulta": consulta,
        "audios": {n: s and hashlib.sha256(s).hexdigest() for n, s in sonidos.items()},
    }
    canonico = json.dumps(contenido, sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(canonico.encode("utf-8")).hexdigest()[:32]


def handler(evento: dict[str, Any], contexto: object) -> dict[str, Any]:
    evento = evento if isinstance(evento, dict) else {}
    id_consulta, origen = evento.get("id"), evento.get("origen")
    if not es_id_valido(id_consulta):
        raise ValueError("Id de consulta no válido")
    if origen not in _ORIGENES:
        raise ValueError("El origen debe ser 'bedrock' o 'manual'")

    documento = leer_documento(_leer_json(f"{id_consulta}.json"))
    diagnostico = documento.pop("diagnostico")
    medicamentos = [m["nombre"] for m in documento["medicamentos"]]
    consulta = {
        **documento,
        "explicacion": _explicar(origen, id_consulta, diagnostico, medicamentos),
        "origen": origen,
    }

    sonidos = grabar(guiones(consulta), aws.polly())
    version = _version(consulta, sonidos)
    consulta["audios"] = subir(
        sonidos, aws.s3(), os.environ["BUCKET_AUDIOS"], f"{id_consulta}/{version}"
    )
    Repositorio(aws.tabla()).guardar_pendiente(id_consulta, version, consulta)
    return {"version": version, "consulta": consulta}
