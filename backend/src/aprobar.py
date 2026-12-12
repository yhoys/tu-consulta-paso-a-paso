"""Lambda privada: publica la versión que el dueño leyó y escuchó."""

from typing import Any

import aws
from identificadores import es_id_valido
from repositorio import APROBADO, Repositorio


def handler(evento: dict[str, Any], contexto: object) -> dict[str, str]:
    evento = evento if isinstance(evento, dict) else {}
    id_consulta, version = evento.get("id"), evento.get("version")
    if not es_id_valido(id_consulta):
        raise ValueError("Id de consulta no válido")
    if not isinstance(version, str) or not version:
        raise ValueError("Falta la versión que se leyó")

    Repositorio(aws.tabla()).aprobar(id_consulta, version)
    return {"estado": APROBADO}
