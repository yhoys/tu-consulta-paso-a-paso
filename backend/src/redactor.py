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
    "Explique un diagnóstico a una persona sin estudios de medicina, en español sencillo "
    "y tratándola de usted. Escriba de 3 a 6 frases de máximo 20 palabras cada una. "
    "Use solo las cifras que recibe y escríbalas igual. No mencione medicamentos, dosis, "
    "horarios ni tratamientos concretos. No diagnostique ni agregue datos. "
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
# Palabras de un nombre comercial o genérico que por sí solas no identifican un medicamento.
_PALABRAS_GENERICAS = frozenset({"acido", "sodico", "potasico", "calcico", "oral", "para"})


class RedaccionInvalida(ValueError):
    """El texto no se puede publicar."""


def _llano(texto: str) -> str:
    descompuesto = unicodedata.normalize("NFKD", texto.lower())
    return "".join(c for c in descompuesto if not unicodedata.combining(c))


def _hallazgos(patron: re.Pattern[str], texto: str) -> set[str]:
    return {hallazgo.group(0) for hallazgo in patron.finditer(texto)}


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
    # El nombre completo del diagnóstico ("diabetes tipo 2") no aporta cifras sueltas.
    patron_nombre = re.compile(rf"(?<!\w){re.escape(nombre)}(?!\w|[/.,:]\d)")
    recetados = set(re.findall(r"[a-z]{4,}", _llano(" ".join(medicamentos))))
    recetados -= _PALABRAS_GENERICAS

    for frase in frases:
        if not isinstance(frase, str) or not frase.strip():
            raise RedaccionInvalida("Hay una frase vacía o que no es texto")
        if len(frase) > MAX_CARACTERES or len(frase.split()) > MAX_PALABRAS:
            raise RedaccionInvalida(f"Frase demasiado larga: {frase[:60]}")
        llana = _llano(frase)
        nuevas = _hallazgos(_INDICACION, _MEDICION.sub(" ", llana)) - permitidas
        nuevas |= recetados & set(re.findall(r"[a-z]+", llana))
        if nuevas:
            raise RedaccionInvalida(f"Menciona un medicamento, una dosis o un horario: {frase}")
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
