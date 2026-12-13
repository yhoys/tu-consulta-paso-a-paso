"""Abreviaturas clínicas traducidas con una tabla fija, sin IA."""

import re

_TABLA: dict[str, str] = {
    "tab": "tableta",
    "c/6h": "cada 6 horas",
    "c/8h": "cada 8 horas",
    "c/12h": "cada 12 horas",
    "VO": "por vía oral",
    "HTA": "presión alta",
    "DM2": "diabetes tipo 2",
    "IRA": "infección respiratoria",
}

# Distingue mayúsculas ("IRA" no es "ira") y solo cambia palabras completas.
_PATRON = re.compile(
    r"(?<!\w)(" + "|".join(map(re.escape, sorted(_TABLA, key=len, reverse=True))) + r")(?!\w)"
)


def expandir(texto: str) -> str:
    return _PATRON.sub(lambda hallazgo: _TABLA[hallazgo.group(1)], texto)
