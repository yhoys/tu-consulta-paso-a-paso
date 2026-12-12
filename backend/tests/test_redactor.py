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
        "Pasaron treinta minutos.",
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
    assert validar([*BUENAS, "Empezó en abril."], DIAGNOSTICO)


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
    assert validar(["Sí" + " sí" * 19 + "."] * 6, DIAGNOSTICO)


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
    medicamentos = [m["nombre"] for m in doc["medicamentos"]]
    assert validar(frases, doc["diagnostico"], medicamentos) == frases


class BedrockPorTurnos:
    """Devuelve una respuesta distinta en cada llamada; cada una es una lista de bloques."""

    def __init__(self, *respuestas: list[dict[str, Any]]) -> None:
        self.respuestas = list(respuestas)
        self.llamadas = 0

    def converse(self, **_: Any) -> dict[str, Any]:
        bloques = self.respuestas[min(self.llamadas, len(self.respuestas) - 1)]
        self.llamadas += 1
        return {"output": {"message": {"content": bloques}}}


LISTA = json.dumps(BUENAS, ensure_ascii=False)


@pytest.mark.parametrize(
    "texto",
    [
        f"```JSON\n{LISTA}\n```",
        f"Claro, aquí tiene:\n{LISTA}",
        f"{LISTA}\nEspero que le sirva.",
        f"Respuesta:\n```json\n{LISTA}\n```\nFin [1].",
    ],
)
def test_extrae_la_lista_aunque_venga_acompanada(texto):
    assert redactar(DIAGNOSTICO, BedrockFalso(texto), "modelo") == BUENAS


def test_une_todos_los_bloques_con_texto():
    cliente = BedrockPorTurnos(
        [{"reasoningContent": {}}, {"text": LISTA[:12]}, {"text": LISTA[12:]}]
    )
    assert redactar(DIAGNOSTICO, cliente, "modelo") == BUENAS


def test_reintenta_hasta_que_la_respuesta_sirve():
    mala, buena = [{"text": "no sé"}], [{"text": LISTA}]
    cliente = BedrockPorTurnos(mala, mala, mala, buena)
    assert redactar(DIAGNOSTICO, cliente, "modelo") == BUENAS
    assert cliente.llamadas == 4


def test_se_rinde_despues_de_tres_reintentos():
    cliente = BedrockPorTurnos([{"text": "no sé"}])
    with pytest.raises(RedaccionInvalida):
        redactar(DIAGNOSTICO, cliente, "modelo")
    assert cliente.llamadas == 4


@pytest.mark.parametrize(
    "frase",
    [
        "Su cuerpo no usa bien la insulina.",
        "Debe tomar la presión cada mañana.",
        "Una infección afecta sus pulmones.",
        "Una vez controlada, se siente mejor.",
    ],
)
def test_acepta_frases_explicativas(frase):
    assert validar([*BUENAS, frase], DIAGNOSTICO)


@pytest.mark.parametrize(
    "frase",
    [
        "Tómelo con agua.",
        "Tómela al levantarse.",
        "Debe tomarlo siempre.",
        "Jardiance le ayuda.",
        "La furosemida le ayuda.",
        "Use salbutamol.",
        "La glibenclamida baja el azúcar.",
        "El naproxeno calma el dolor.",
        "La hidroclorotiazida le sirve.",
        "Camine cada noche.",
        "Hágalo una vez al día.",
        "Repose dos veces al día.",
        "Hágalo todos los días.",
        "Use media tableta.",
        "Repose media hora.",
        "Vuelva en una semana.",
        "Camine medio día.",
        "Aplíquese la insulina.",
        "Usted necesita insulina.",
    ],
)
def test_rechaza_indicaciones(frase):
    with pytest.raises(RedaccionInvalida):
        validar([*BUENAS, frase], DIAGNOSTICO)


@pytest.mark.parametrize("frase", ["El Zyloric le ayuda.", "El zylóric le ayuda."])
def test_rechaza_los_medicamentos_del_documento(frase):
    with pytest.raises(RedaccionInvalida, match="medicamento"):
        validar([*BUENAS, frase], DIAGNOSTICO, ["Zyloric 100 mg"])


def test_redactar_revisa_los_medicamentos_sin_enviarlos(bedrock_falso):
    redactar(DIAGNOSTICO, bedrock_falso, "modelo", ["Zyloric 100 mg"])
    assert "Zyloric" not in str(bedrock_falso.ultima_llamada)
    texto = json.dumps([*BUENAS, "Zyloric le ayuda."])
    with pytest.raises(RedaccionInvalida):
        redactar(DIAGNOSTICO, BedrockFalso(texto), "modelo", ["Zyloric 100 mg"])


DIABETES = {
    "nombre": "diabetes tipo 2",
    "observaciones": ["Azúcar en la sangre: más alta de lo normal"],
}
BASE_DIABETES = [
    "Usted tiene diabetes tipo 2.",
    "Su azúcar está alta.",
    "Se puede controlar.",
]


def test_acepta_el_nombre_del_diagnostico():
    assert validar(BASE_DIABETES, DIABETES)


@pytest.mark.parametrize(
    "frase", ["Espere 2 horas.", "Su diabetes tipo 2 tiene 2 causas.", "Son dos causas."]
)
def test_las_cifras_salen_solo_de_las_observaciones(frase):
    with pytest.raises(RedaccionInvalida, match="cifra"):
        validar([*BASE_DIABETES, frase], DIABETES)


def test_rechaza_horario_con_la_cifra_del_nombre():
    with pytest.raises(RedaccionInvalida):
        validar([*BASE_DIABETES, "Camine 2 horas cada 2 días."], DIABETES)


@pytest.mark.parametrize(
    "frase",
    [
        # Salidas reales de Nova Lite.
        "Le recomendamos seguir con controles regulares.",
        "Mantenga sus hábitos de vida saludables.",
        "Recomendamos una evaluación más detallada con un profesional.",
        "Le recomiendo mantenerse en reposo.",
        "Evite lugares muy concurridos para prevenir contagios.",
        "Repita la evaluación si los síntomas persisten.",
        "Es importante monitorear sus niveles regularmente.",
        # La misma clase de consejo con otras palabras.
        "Consulte a su médico.",
        "Acuda a urgencias si empeora.",
        "Le aconsejamos caminar.",
        "Se sugiere vigilar la fiebre.",
        "Conviene comer sano.",
        "Siga las indicaciones.",
        "Procure dormir bien.",
        "Debe cuidar su alimentación.",
        "Usted necesita un chequeo.",
        "Hay que beber agua.",
    ],
)
def test_rechaza_consejos(frase):
    with pytest.raises(RedaccionInvalida):
        validar([*BUENAS, frase], DIAGNOSTICO)


@pytest.mark.parametrize(
    "frase",
    [
        "Buenos días, según las cifras que tenemos,",
        "Hola, le explico lo que tiene.",
        "Estimado paciente, su presión está alta.",
        "Vemos que su presión está alta.",
        "Su presión está alta,",
        "Su presión está alta;",
        "Su presión está alta:",
        "Su presión está alta",
        "que se puede controlar.",
    ],
)
def test_rechaza_saludos_y_frases_partidas(frase):
    with pytest.raises(RedaccionInvalida):
        validar([frase, *BUENAS], DIAGNOSTICO)


@pytest.mark.parametrize(
    "frase",
    [
        "Debe quedar por debajo de 130/80.",
        "Con el tratamiento se puede controlar.",
        "Su presión está fuera de control.",
        "¿Qué significa? Su presión está alta.",
    ],
)
def test_acepta_explicaciones_del_diseno(frase):
    assert validar([*BUENAS, frase], DIAGNOSTICO)


def test_el_prompt_prohibe_consejos_y_saludos(bedrock_falso):
    redactar(DIAGNOSTICO, bedrock_falso, "modelo")
    instrucciones = bedrock_falso.ultima_llamada["system"][0]["text"].lower()
    for exigencia in ["consejos", "recomendaciones", "saludos", "completa", "usted"]:
        assert exigencia in instrucciones


def test_el_prompt_pide_no_omitir_observaciones(bedrock_falso):
    redactar(DIAGNOSTICO, bedrock_falso, "modelo")
    instrucciones = bedrock_falso.ultima_llamada["system"][0]["text"].lower()
    assert "todas las observaciones" in instrucciones
