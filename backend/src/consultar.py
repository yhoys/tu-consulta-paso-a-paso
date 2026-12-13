"""Lambda pública (GET /api/consultas/{id}): entrega solo lo aprobado."""

import json
import logging
from typing import Any

import aws
from identificadores import es_id_valido
from repositorio import APROBADO, Repositorio

logger = logging.getLogger(__name__)


def _respuesta(estado: int, cuerpo: str, cache: str = "no-store") -> dict[str, Any]:
    return {
        "statusCode": estado,
        "headers": {
            "content-type": "application/json; charset=utf-8",
            "cache-control": cache,
            "x-content-type-options": "nosniff",
        },
        "body": cuerpo,
    }


def _error(estado: int, codigo: str) -> dict[str, Any]:
    return _respuesta(estado, json.dumps({"error": codigo}))


def handler(evento: dict[str, Any], contexto: object) -> dict[str, Any]:
    try:
        id_consulta = (evento.get("pathParameters") or {}).get("id")
        if not es_id_valido(id_consulta):
            return _error(404, "no_encontrada")
        registro = Repositorio(aws.tabla()).obtener(id_consulta)
        if not registro or registro.get("estado") != APROBADO:
            return _error(404, "no_encontrada")
        # max-age=0: el navegador puede guardarla, pero vuelve a preguntar antes de usarla.
        # s-maxage=30: CloudFront la entrega sin preguntar durante 30 segundos.
        return _respuesta(200, registro["consulta"], cache="public, max-age=0, s-maxage=30")
    except Exception:
        # Al público nunca se le muestran detalles; quedan en los registros.
        logger.exception("No se pudo consultar")
        return _error(500, "interno")
