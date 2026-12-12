"""Pide a Bedrock la explicación del diagnóstico y comprueba que no invente nada.

Al modelo solo se le envían el nombre del diagnóstico y las observaciones.
"""

import json
import logging
import re
import unicodedata
from collections.abc import Sequence
from typing import Any

logger = logging.getLogger(__name__)

MIN_FRASES, MAX_FRASES = 3, 6
MAX_PALABRAS = 20
MAX_CARACTERES = 200
REINTENTOS = 3

_INSTRUCCIONES = (
    "Usted explica a un paciente, en español sencillo y tratándolo de usted, únicamente el "
    "diagnóstico y las observaciones que recibe. No agregue nada que no esté en esos datos. "
    "Explique todas las observaciones, sin omitir ninguna, incluidas las metas. "
    "Están prohibidos los consejos, las recomendaciones, las órdenes, las advertencias y los "
    "saludos. No hable en primera persona. No mencione medicamentos, dosis, horarios, "
    "tratamientos, cuidados, controles ni médicos. Use solo las cifras que recibe y escríbalas "
    "igual. Escriba de 3 a 6 frases de máximo 20 palabras cada una. Cada elemento de la lista "
    "es una frase completa, que empieza con mayúscula y termina en punto. Si hay pocos datos, "
    "escriba solo 3 frases. "
    'Ejemplo. Datos: {"nombre": "anemia", "observaciones": ["Hierro en la sangre: bajo", '
    '"Señales de urgencia hoy: ninguna"]}. Respuesta: ["Usted tiene anemia.", '
    '"El hierro en su sangre está bajo.", "Hoy no hubo señales de urgencia."]. '
    "Responda únicamente con una lista JSON de textos."
)

# Una cifra compuesta ("150/95") es un solo dato: invertirla o partirla cambia el sentido.
_CIFRA = re.compile(r"\d+(?:[/.,:]\d+)*")

# Se compara sin tildes y en minúsculas.
_CIFRA_EN_PALABRAS = re.compile(
    r"\b(dos|tres|cuatro|cinco|seis|siete|ocho|nueve|diez|once|doce|trece|catorce|quince"
    r"|dieci\w+|veinte|veinti\w+|treinta|cuarenta|cincuenta|sesenta|setenta|ochenta|noventa"
    r"|cien|ciento|\w+cientos|quinientos|mil)\b"
)
# Medir o tomar la presión es un cuidado, no un medicamento: se aparta antes de revisar.
_MEDICION = re.compile(
    r"\b(tomar|tomarse|tome|tomese|medir|medirse|mida|midase) (la|su) (presion|temperatura)"
    r"( arterial)?( cada (manana|tarde|noche|dia))?\b"
)
_INDICACION = re.compile(
    # Unidades, formas y verbos de dosis.
    r"\b(mg|mcg|ml|gramos?|miligramos?|microgramos?|mililitros?"
    r"|tabletas?|pastillas?|capsulas?|pildoras?|gotas|jarabes?|ampollas?|inyeccion(es)?"
    r"|dosis|medicamentos?|medicinas?|remedios?|farmacos?|antibioticos?"
    r"|tom(e|ar|ese|elos?|elas?|arlos?|arlas?|arse)"
    # La insulina se puede explicar, pero no recetar.
    r"|(apli\w+|inyect\w+|pongase|ponerse|use) (la |su )?insulina|necesita insulina"
    # Fármacos comunes y terminaciones usuales de sus nombres.
    r"|aspirina|acetaminofen|paracetamol|jardiance|furosemida|salbutamol|glibenclamida"
    r"|naproxeno|hidroclorotiazida"
    r"|\w+(sartan|april|opril|ipril|dipino|formina|gliflozina|cilina|statina|prazol"
    r"|micina|profeno|olol)"
    # Horarios.
    r"|cada (\w+ )?(horas?|dias?|manana|tarde|noche|semana|mes)"
    r"|(vez|veces) (al|por|a la) (dia|semana|mes)"
    r"|a diario|diariamente|tod[oa]s (los|las) (dias|noches|mananas|tardes)"
    r"|antes de dormir|al acostarse|al levantarse|en ayunas"
    # Cantidades dichas con palabras.
    r"|(un|una|medio|media) (minuto|hora|dia|noche|semana|mes|ano|tableta|pastilla|capsula"
    r"|gota|dosis|cucharada|cucharadita|ampolla)s?)\b"
)
# Consejos, órdenes y temas que no son el diagnóstico: la IA solo explica.
_CONSEJO = re.compile(
    r"\b(recomend\w*|recomiend\w*|aconsej\w*|suger\w*|sugier\w*|conviene|hay que|tiene que"
    r"|es (muy )?(importante|necesario|recomendable|conveniente|aconsejable|fundamental"
    r"|bueno|mejor)"
    r"|usted necesita|necesita (un |una )?(control|chequeo|revision|examen|atencion|hacer\w*)"
    # "Debe quedar por debajo de..." describe la meta; "debe cuidar..." es una orden.
    r"|(debe|deberia) (?!(quedar|estar|ser|bajar)\b)\w+"
    r"|manten(ga|gase|er|erse)|evit\w+|repit\w+|repetir|consult\w+|acud\w+|visite|siga"
    r"|seguir (con|las|los)|haga|procure|intente|trate de|vigil\w+|monitor\w+|controle"
    r"|revise|cuide|cuidese|descans\w+|reposo|camine|coma|beba|reduzca|aumente|llame|busque"
    r"|realice|practique|adopte|deje|continue|observe|asista|solicite|recuerde|no olvide"
    r"|controles|chequeos?|evaluacion(es)?|profesional(es)?|medic[oa]s?|doctora?"
    r"|especialistas?|habitos?|estilo de vida|regular(es|mente)?|seguimiento|preven\w+"
    r"|contagi\w+|persist\w+|empeor\w+)\b"
)
# Saludos y primera persona: la explicación habla solo del paciente.
_SALUDO = re.compile(
    r"^\W*(hola|buen(os|as)? (dias?|tardes|noches)|estimad[oa]|saludos|bienvenid[oa])\b"
    r"|\b(tenemos|vemos|hemos|encontramos|observamos|nuestr[oa]s?|le explico|aqui tiene)\b"
)
# Palabras de un nombre comercial o genérico que por sí solas no identifican un medicamento.
_PALABRAS_GENERICAS = frozenset({"acido", "sodico", "potasico", "calcico", "oral", "para"})


class RedaccionInvalida(ValueError):
    """El texto no se puede publicar."""


def _llano(texto: str) -> str:
    descompuesto = unicodedata.normalize("NFKD", texto.lower())
    return "".join(c for c in descompuesto if not unicodedata.combining(c))


def _hallazgos(patron: re.Pattern[str], texto: str) -> set[str]:
    return {hallazgo.group(0) for hallazgo in patron.finditer(texto)}


def _es_frase_completa(frase: str) -> bool:
    """Empieza como una frase y cierra: así se detectan las frases partidas."""
    texto = frase.strip()
    empieza = texto[0].isupper() or texto[0].isdigit() or texto[0] in "¿¡"
    return empieza and texto.endswith((".", "?", "!"))


def validar(
    frases: list[str], diagnostico: dict[str, Any], medicamentos: Sequence[str] = ()
) -> list[str]:
    """Devuelve las frases si cumplen todas las reglas; si no, lanza RedaccionInvalida."""
    if not isinstance(frases, list) or not MIN_FRASES <= len(frases) <= MAX_FRASES:
        raise RedaccionInvalida(f"Se esperaban de {MIN_FRASES} a {MAX_FRASES} frases")

    nombre = _llano(diagnostico["nombre"])
    observado = _llano(" ".join(diagnostico["observaciones"]))
    cifras = set(_CIFRA.findall(observado))
    permitidas = _hallazgos(_INDICACION, f"{nombre} {observado}")
    temas = _hallazgos(_CONSEJO, f"{nombre} {observado}")
    # El nombre completo del diagnóstico ("diabetes tipo 2") no aporta cifras sueltas.
    patron_nombre = re.compile(rf"(?<!\w){re.escape(nombre)}(?!\w|[/.,:]\d)")
    recetados = set(re.findall(r"[a-z]{4,}", _llano(" ".join(medicamentos))))
    recetados -= _PALABRAS_GENERICAS

    for frase in frases:
        if not isinstance(frase, str) or not frase.strip():
            raise RedaccionInvalida("Hay una frase vacía o que no es texto")
        if len(frase) > MAX_CARACTERES or len(frase.split()) > MAX_PALABRAS:
            raise RedaccionInvalida(f"Frase demasiado larga: {frase[:60]}")
        if not _es_frase_completa(frase):
            raise RedaccionInvalida(f"Frase incompleta o partida: {frase}")
        llana = _llano(frase)
        sin_medicion = _MEDICION.sub(" ", llana)
        nuevas = _hallazgos(_INDICACION, sin_medicion) - permitidas
        nuevas |= recetados & set(re.findall(r"[a-z]+", llana))
        if nuevas:
            raise RedaccionInvalida(f"Menciona un medicamento, una dosis o un horario: {frase}")
        if _SALUDO.search(llana):
            raise RedaccionInvalida(f"Saluda o habla en primera persona: {frase}")
        if _hallazgos(_CONSEJO, sin_medicion) - temas:
            raise RedaccionInvalida(f"Da un consejo o habla de algo ajeno: {frase}")
        resto = patron_nombre.sub(" ", llana)
        inventadas = set(_CIFRA.findall(resto)) - cifras
        inventadas |= _hallazgos(_CIFRA_EN_PALABRAS, resto) - set(re.findall(r"\w+", observado))
        if inventadas:
            raise RedaccionInvalida(f"Hay una cifra que no está en las observaciones: {frase}")
    return frases


def _extraer_lista(respuesta: dict[str, Any]) -> list[str]:
    """Busca la lista JSON aunque el modelo la rodee de texto o de marcas de código."""
    try:
        bloques = respuesta["output"]["message"]["content"]
        texto = "".join(bloque["text"] for bloque in bloques if "text" in bloque)
        lista, _ = json.JSONDecoder().raw_decode(texto, texto.index("["))
    except (AttributeError, IndexError, KeyError, TypeError, ValueError) as error:
        raise RedaccionInvalida("La respuesta del modelo no es una lista JSON") from error
    return lista


def redactar(
    diagnostico: dict[str, Any],
    cliente: Any,
    modelo_id: str,
    medicamentos: Sequence[str] = (),
) -> list[str]:
    """Redacta con la API Converse de Bedrock y devuelve las frases ya validadas.

    Los medicamentos solo sirven para revisar la respuesta: nunca se envían al modelo.
    """
    datos = {
        "nombre": diagnostico["nombre"],
        "observaciones": diagnostico["observaciones"],
    }

    def intentar() -> list[str]:
        respuesta = cliente.converse(
            modelId=modelo_id,
            system=[{"text": _INSTRUCCIONES}],
            messages=[
                {"role": "user", "content": [{"text": json.dumps(datos, ensure_ascii=False)}]}
            ],
            inferenceConfig={"maxTokens": 600, "temperature": 0.2},
        )
        return validar(_extraer_lista(respuesta), diagnostico, medicamentos)

    for _ in range(REINTENTOS):
        try:
            return intentar()
        except RedaccionInvalida as error:
            logger.warning("Se reintenta la redacción: %s", error)
    return intentar()
