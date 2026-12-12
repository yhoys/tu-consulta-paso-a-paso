"""Convierte texto en audio con Amazon Polly."""

from contextlib import closing
from typing import Any


def sintetizar(texto: str, cliente_polly: Any) -> bytes:
    respuesta = cliente_polly.synthesize_speech(
        Text=texto,
        VoiceId="Lupe",
        Engine="neural",
        OutputFormat="mp3",
    )
    with closing(respuesta["AudioStream"]) as flujo:
        return flujo.read()
