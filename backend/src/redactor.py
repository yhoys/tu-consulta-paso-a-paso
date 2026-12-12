"""Pide a Bedrock la explicación del diagnóstico y comprueba que no invente nada.

Al modelo solo se le envían el nombre del diagnóstico y las observaciones.
"""

import json
import re
import unicodedata
from typing import Any

MIN_FRASES, MAX_FRASES = 3, 6
MAX_PALABRAS = 20
MAX_CARACTERES = 200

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
_MEDICAMENTO = re.compile(
    r"\b(mg|mcg|ml|gramos?|miligramos?|microgramos?|mililitros?"
    r"|tabletas?|pastillas?|capsulas?|pildoras?|gotas|jarabes?|ampollas?|inyeccion(es)?"
    r"|dosis|medicamentos?|medicinas?|remedios?|farmacos?|antibioticos?"
    r"|tome|tomar|tomese|tomelo"
    r"|insulina|aspirina|acetaminofen|paracetamol"
    # Terminaciones usuales de nombres de medicamentos.
    r"|\w+(sartan|april|opril|ipril|dipino|formina|gliflozina|cilina|statina|prazol"
    r"|micina|profeno|olol))\b"
)


class RedaccionInvalida(ValueError):
    """El texto no se puede publicar."""


def _llano(texto: str) -> str:
    descompuesto = unicodedata.normalize("NFKD", texto.lower())
    return "".join(c for c in descompuesto if not unicodedata.combining(c))


def _palabras_prohibidas(patron: re.Pattern[str], texto: str) -> set[str]:
    return {hallazgo.group(0) for hallazgo in patron.finditer(texto)}


def validar(frases: list[str], diagnostico: dict[str, Any]) -> list[str]:
    """Devuelve las frases si cumplen todas las reglas; si no, lanza RedaccionInvalida."""
    if not isinstance(frases, list) or not MIN_FRASES <= len(frases) <= MAX_FRASES:
        raise RedaccionInvalida(f"Se esperaban de {MIN_FRASES} a {MAX_FRASES} frases")

    fuente = _llano(" ".join([diagnostico["nombre"], *diagnostico["observaciones"]]))
    cifras = set(_CIFRA.findall(fuente))

    for frase in frases:
        if not isinstance(frase, str) or not frase.strip():
            raise RedaccionInvalida("Hay una frase vacía o que no es texto")
        if len(frase) > MAX_CARACTERES or len(frase.split()) > MAX_PALABRAS:
            raise RedaccionInvalida(f"Frase demasiado larga: {frase[:60]}")
        llana = _llano(frase)
        nuevas = _palabras_prohibidas(_MEDICAMENTO, llana)
        if nuevas - _palabras_prohibidas(_MEDICAMENTO, fuente):
            raise RedaccionInvalida(f"Menciona un medicamento o una dosis: {frase}")
        inventadas = set(_CIFRA.findall(llana)) - cifras
        inventadas |= _palabras_prohibidas(_CIFRA_EN_PALABRAS, llana) - set(fuente.split())
        if inventadas:
            raise RedaccionInvalida(f"Hay una cifra que no está en el diagnóstico: {frase}")
    return frases


def _extraer_lista(respuesta: dict[str, Any]) -> list[str]:
    try:
        texto = respuesta["output"]["message"]["content"][0]["text"].strip()
        # Algunos modelos envuelven el JSON en un bloque de código.
        texto = re.sub(r"^```(?:json)?\s*|\s*```$", "", texto)
        return json.loads(texto)
    except (AttributeError, IndexError, KeyError, TypeError, json.JSONDecodeError) as error:
        raise RedaccionInvalida("La respuesta del modelo no es una lista JSON") from error


def redactar(diagnostico: dict[str, Any], cliente: Any, modelo_id: str) -> list[str]:
    """Redacta con la API Converse de Bedrock y devuelve las frases ya validadas."""
    datos = {
        "nombre": diagnostico["nombre"],
        "observaciones": diagnostico["observaciones"],
    }
    respuesta = cliente.converse(
        modelId=modelo_id,
        system=[{"text": _INSTRUCCIONES}],
        messages=[{"role": "user", "content": [{"text": json.dumps(datos, ensure_ascii=False)}]}],
        inferenceConfig={"maxTokens": 600, "temperature": 0.2},
    )
    return validar(_extraer_lista(respuesta), diagnostico)
