"""Qué se lee en cada pantalla, y dónde queda cada audio."""

import logging
from typing import Any

from botocore.exceptions import BotoCoreError, ClientError

from voz import sintetizar

logger = logging.getLogger(__name__)

_ORDINALES = (
    "Primera", "Segunda", "Tercera", "Cuarta", "Quinta",
    "Sexta", "Séptima", "Octava", "Novena", "Décima",
)  # fmt: skip


def _unir(partes: list[str]) -> str:
    """Une textos dejando una pausa (punto) entre ellos."""
    return " ".join(p if p.endswith((".", "?", "!")) else f"{p}." for p in partes)


def _minuscula_inicial(texto: str) -> str:
    return texto[:1].lower() + texto[1:]


def _senal(numero: int, alarma: dict[str, str]) -> str:
    """Una señal de alarma en una sola frase, anunciada por su orden."""
    anuncio = (
        f"{_ORDINALES[numero - 1]} señal" if numero <= len(_ORDINALES) else f"Señal {numero}"
    )
    titulo, detalle = (
        _minuscula_inicial(alarma[clave].rstrip(" .")) for clave in ("titulo", "detalle")
    )
    return f"{anuncio}: {titulo}, {detalle}."


def guiones(consulta: dict[str, Any]) -> dict[str, str]:
    """Texto de cada audio, con el nombre del archivo como clave."""
    actuar = [
        _unir(
            [
                m["nombre"],
                m["paraQue"],
                f"Cuánto: {m['cuanto']}",
                f"A qué hora: {m['hora']}",
                f"Cada cuánto: {m['frecuencia']}",
            ]
        )
        for m in consulta["medicamentos"]
    ]
    # Los cuidados y exámenes se muestran después del último medicamento.
    extras = [
        _unir([titulo, *consulta[clave]])
        for titulo, clave in (("Sus cuidados", "cuidados"), ("Sus exámenes", "examenes"))
        if consulta[clave]
    ]
    actuar[-1] = " ".join([actuar[-1], *extras])

    cita = consulta["cita"]
    recordar = (
        ["Próxima cita", f"{cita['fecha']}, {cita['hora']}", cita["motivo"]] if cita else []
    )
    senales = [_senal(numero, a) for numero, a in enumerate(consulta["alarmas"], start=1)]

    return {
        "entender": _unir(consulta["explicacion"]),
        **{f"actuar-{numero}": texto for numero, texto in enumerate(actuar, start=1)},
        # El número va en palabras porque Polly lee "123" como "ciento veintitrés".
        "alarmas": _unir(
            ["Llame al uno, dos, tres si le pasa cualquiera de estas cosas", *senales]
        ),
        "recordar": _unir([*recordar, "Preguntas para el médico", *consulta["preguntas"]]),
    }


def grabar(textos: dict[str, str], cliente_polly: Any) -> dict[str, bytes | None]:
    """Genera los audios. Si Polly falla o devuelve vacío, queda en None y se sigue."""
    sonidos: dict[str, bytes | None] = {}
    for nombre, texto in textos.items():
        try:
            sonidos[nombre] = sintetizar(texto, cliente_polly) or None
        except (BotoCoreError, ClientError):
            logger.warning("Polly no generó el audio %s", nombre, exc_info=True)
            sonidos[nombre] = None
    return sonidos


def subir(
    sonidos: dict[str, bytes | None], cliente_s3: Any, bucket: str, carpeta: str
) -> dict[str, Any]:
    """Sube los audios y devuelve las direcciones con la forma del contrato."""
    urls: dict[str, str | None] = {}
    for nombre, sonido in sonidos.items():
        urls[nombre] = None
        if sonido is None:
            continue
        clave = f"audios/{carpeta}/{nombre}.mp3"
        cliente_s3.put_object(
            Bucket=bucket,
            Key=clave,
            Body=sonido,
            ContentType="audio/mpeg",
            # La dirección incluye la versión, así que su contenido nunca cambia.
            CacheControl="public, max-age=31536000, immutable",
        )
        urls[nombre] = f"/{clave}"
    return {
        "entender": urls["entender"],
        "actuar": [url for nombre, url in urls.items() if nombre.startswith("actuar-")],
        "alarmas": urls["alarmas"],
        "recordar": urls["recordar"],
    }
