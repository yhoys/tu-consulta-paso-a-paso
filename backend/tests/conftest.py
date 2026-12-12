import json
import os
import sys
from pathlib import Path
from typing import Any

import pytest

SRC = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SRC))

# Valores de prueba: ninguna prueba llama a AWS real.
os.environ.setdefault("AWS_DEFAULT_REGION", "us-east-1")


@pytest.fixture
def cargar():
    def _cargar(id_consulta: str) -> dict[str, Any]:
        ruta = SRC / "datos" / f"{id_consulta}.json"
        return json.loads(ruta.read_text(encoding="utf-8"))

    return _cargar
