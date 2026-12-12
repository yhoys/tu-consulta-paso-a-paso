"""Las únicas consultas que existen."""

from typing import TypeGuard

IDS = frozenset({"presion-arterial", "diabetes-tipo-2", "infeccion-respiratoria"})


def es_id_valido(valor: object) -> TypeGuard[str]:
    return isinstance(valor, str) and valor in IDS
