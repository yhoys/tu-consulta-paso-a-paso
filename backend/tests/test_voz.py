import io
from typing import Any

from voz import sintetizar


class PollyFalso:
    def __init__(self) -> None:
        self.llamada: dict[str, Any] | None = None
        self.flujo = io.BytesIO(b"mp3")

    def synthesize_speech(self, **llamada: Any) -> dict[str, Any]:
        self.llamada = llamada
        return {"AudioStream": self.flujo}


def test_sintetiza_con_lupe_neural_en_mp3():
    polly = PollyFalso()
    assert sintetizar("Hola.", polly) == b"mp3"
    assert polly.llamada == {
        "Text": "Hola.",
        "VoiceId": "Lupe",
        "Engine": "neural",
        "OutputFormat": "mp3",
    }
    assert polly.flujo.closed
