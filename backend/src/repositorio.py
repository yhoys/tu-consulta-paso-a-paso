"""Guarda cada consulta en DynamoDB con su versión y su estado."""

import json
from typing import Any

from botocore.exceptions import ClientError

PENDIENTE = "pendiente"
APROBADO = "aprobado"


class VersionNoCoincide(Exception):
    """La versión que se quiere aprobar no es la que está guardada."""


class Repositorio:
    def __init__(self, tabla: Any) -> None:
        self._tabla = tabla

    def guardar_pendiente(self, id_consulta: str, version: str, consulta: dict[str, Any]) -> None:
        # La consulta va como texto: así DynamoDB no convierte los números en Decimal.
        self._tabla.put_item(
            Item={
                "id": id_consulta,
                "version": version,
                "estado": PENDIENTE,
                "consulta": json.dumps(consulta, ensure_ascii=False),
            }
        )

    def obtener(self, id_consulta: str) -> dict[str, Any] | None:
        return self._tabla.get_item(Key={"id": id_consulta}).get("Item")

    def aprobar(self, id_consulta: str, version: str) -> None:
        # La condición la evalúa DynamoDB: no se puede colar una versión nueva en el medio.
        try:
            self._tabla.update_item(
                Key={"id": id_consulta},
                UpdateExpression="SET #estado = :estado",
                ConditionExpression="#version = :version",
                ExpressionAttributeNames={"#estado": "estado", "#version": "version"},
                ExpressionAttributeValues={":estado": APROBADO, ":version": version},
            )
        except ClientError as error:
            if error.response["Error"]["Code"] == "ConditionalCheckFailedException":
                raise VersionNoCoincide(f"La versión de {id_consulta} no coincide") from error
            raise
