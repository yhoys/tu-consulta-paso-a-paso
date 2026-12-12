import json
from typing import Any

import pytest

from documento import leer_documento
from redactor import RedaccionInvalida, redactar, validar

DIAGNOSTICO = {
    "nombre": "presión alta",
    "observaciones": ["Presión de hoy: 150/95", "Meta de presión: por debajo de 130/80"],
}
BUENAS = [
    "Su presión está alta.",
    "Hoy marcó 150/95.",
    "La meta es bajarla.",
]


class BedrockFalso:
    def __init__(self, texto: str) -> None:
        self.texto = texto
        self.ultima_llamada: dict[str, Any] | None = None

    def converse(self, **llamada: Any) -> dict[str, Any]:
        self.ultima_llamada = llamada
        return {"output": {"message": {"role": "assistant", "content": [{"text": self.texto}]}}}


@pytest.fixture
def bedrock_falso():
    return BedrockFalso(json.dumps(BUENAS, ensure_ascii=False))


def test_acepta_frases_con_cifras_del_diagnostico():
    assert validar(BUENAS, DIAGNOSTICO) == BUENAS


@pytest.mark.parametrize(
    "frase",
    [
        "Su presión marcó 180.",
        "Hoy marcó 150.",
        "Hoy marcó 95/150.",
        "La meta es 130/85.",
        "Camine treinta minutos.",
    ],
)
def test_rechaza_cifra_inventada(frase):
    with pytest.raises(RedaccionInvalida, match="cifra"):
        validar([*BUENAS, frase], DIAGNOSTICO)


@pytest.mark.parametrize(
    "frase",
    [
        "Tome 50 mg cada día.",
        "Tome una tableta.",
        "Las pastillas le ayudan.",
        "El losartán le ayuda.",
        "La Metformina baja el azúcar.",
        "Le sirve el enalapril.",
        "El ibuprofeno le ayuda.",
        "Necesita un antibiótico.",
        "Aplíquese la insulina.",
    ],
)
def test_rechaza_medicamento_o_dosis(frase):
    with pytest.raises(RedaccionInvalida, match="medicamento"):
        validar([*BUENAS, frase], DIAGNOSTICO)


def test_no_confunde_abril_con_un_medicamento():
    assert validar([*BUENAS, "Vuelva en abril."], DIAGNOSTICO)


@pytest.mark.parametrize(
    "frases",
    [
        BUENAS[:2],
        BUENAS * 2 + ["Una más."],
        [*BUENAS, ""],
        [*BUENAS, 5],
        [*BUENAS, "palabra " * 21],
        [*BUENAS, "a" * 400],
        "Su presión está alta.",
        None,
    ],
)
def test_rechaza_forma_incorrecta(frases):
    with pytest.raises(RedaccionInvalida):
        validar(frases, DIAGNOSTICO)


def test_acepta_veinte_palabras_y_seis_frases():
    assert validar([" ".join(["sí"] * 20)] * 6, DIAGNOSTICO)


def test_prompt_sin_medicamentos(cargar, bedrock_falso):
    doc = leer_documento(cargar("presion-arterial"))
    redactar(doc["diagnostico"], bedrock_falso, "modelo")
    enviado = json.dumps(bedrock_falso.ultima_llamada, ensure_ascii=False)
    for secreto in ["Losartán", "8:00", "tableta\"", "Dolor en el pecho", "Rosa"]:
        assert secreto not in enviado


def test_solo_envia_nombre_y_observaciones(bedrock_falso):
    redactar({**DIAGNOSTICO, "medicamentos": ["Losartán"]}, bedrock_falso, "mi-modelo")
    llamada = bedrock_falso.ultima_llamada
    assert llamada["modelId"] == "mi-modelo"
    assert json.loads(llamada["messages"][0]["content"][0]["text"]) == DIAGNOSTICO


@pytest.mark.parametrize("envoltura", ["{}", "```json\n{}\n```", "  {}  "])
def test_lee_la_lista_del_modelo(envoltura):
    texto = envoltura.replace("{}", json.dumps(BUENAS, ensure_ascii=False))
    assert redactar(DIAGNOSTICO, BedrockFalso(texto), "modelo") == BUENAS


@pytest.mark.parametrize("texto", ["Claro, su presión está alta.", '{"frases": []}', ""])
def test_respuesta_que_no_es_lista_json(texto):
    with pytest.raises(RedaccionInvalida):
        redactar(DIAGNOSTICO, BedrockFalso(texto), "modelo")


def test_respuesta_sin_contenido():
    class Vacio:
        def converse(self, **_: Any) -> dict[str, Any]:
            return {"output": {"message": {"content": []}}}

    with pytest.raises(RedaccionInvalida):
        redactar(DIAGNOSTICO, Vacio(), "modelo")


def test_redactar_valida_la_respuesta():
    texto = json.dumps([*BUENAS, "Su presión marcó 180."])
    with pytest.raises(RedaccionInvalida):
        redactar(DIAGNOSTICO, BedrockFalso(texto), "modelo")


@pytest.mark.parametrize(
    "id_consulta", ["presion-arterial", "diabetes-tipo-2", "infeccion-respiratoria"]
)
def test_explicaciones_manuales_cumplen(cargar, id_consulta):
    from conftest import SRC

    ruta = SRC / "datos" / "explicaciones-manuales.json"
    frases = json.loads(ruta.read_text(encoding="utf-8"))[id_consulta]
    doc = leer_documento(cargar(id_consulta))
    assert validar(frases, doc["diagnostico"]) == frases
