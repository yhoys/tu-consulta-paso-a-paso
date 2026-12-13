"""Publica web/dist en el bucket del sitio e invalida CloudFront.

El orden evita la pantalla en blanco: primero los assets (nombres con hash),
al final index.html. No borra nada, así un index.html anterior sigue
encontrando sus assets. No construye la web ni despliega el stack.

Uso: python infra/publicar.py BUCKET DISTRIBUCION
"""

import argparse
import re
import shutil
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path

Ejecutor = Callable[[list[str]], int]

DIST = Path(__file__).resolve().parents[1] / "web" / "dist"
INMUTABLE = "public,max-age=31536000,immutable"
SIN_CACHE = "no-cache"
# Explícitos: si no, la CLI adivina con el registro de Windows
TIPOS = {
    ".avif": "image/avif",
    ".css": "text/css",
    ".gif": "image/gif",
    ".html": "text/html; charset=utf-8",
    ".ico": "image/x-icon",
    ".jpeg": "image/jpeg",
    ".jpg": "image/jpeg",
    ".js": "text/javascript",
    ".json": "application/json",
    ".map": "application/json",
    ".mjs": "text/javascript",
    ".mp3": "audio/mpeg",
    ".otf": "font/otf",
    ".png": "image/png",
    ".svg": "image/svg+xml",
    ".ttf": "font/ttf",
    ".txt": "text/plain; charset=utf-8",
    ".wasm": "application/wasm",
    ".webmanifest": "application/manifest+json",
    ".webp": "image/webp",
    ".woff": "font/woff",
    ".woff2": "font/woff2",
}
REFERENCIA_ASSET = r"""(?:src|href)\s*=\s*["']/assets/([^"'?#]+)"""
FORMATOS = {
    "bucket": r"(?!.*\.\.)[a-z0-9][a-z0-9.-]{1,61}[a-z0-9]",
    "distribucion": r"E[A-Z0-9]{9,20}",
    "perfil": r"\w[\w.-]*",
    "region": r"[a-z]{2}(-[a-z]+)+-\d",
}


class ErrorPublicacion(Exception):
    """Motivo, legible para una persona, por el que no se publicó."""


def ejecutar_aws(argumentos: list[str]) -> int:
    """Corre la CLI de AWS sin shell y devuelve su código de salida."""
    aws = shutil.which("aws")
    if aws is None:
        raise ErrorPublicacion("No se encontró la CLI de AWS (comando 'aws').")
    return subprocess.run([aws, *argumentos]).returncode


def _leer_argumentos(argv: list[str] | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Publica la web en S3 y CloudFront.")
    parser.add_argument("bucket", help="salida BucketSitio del stack")
    parser.add_argument("distribucion", help="salida Distribucion del stack")
    parser.add_argument("--dist", type=Path, default=DIST, help="web ya construida")
    parser.add_argument("--perfil", default="admin-personal")
    parser.add_argument("--region", default="us-east-1")
    return parser.parse_args(argv)


def _validar(args: argparse.Namespace) -> None:
    for nombre, patron in FORMATOS.items():
        valor = getattr(args, nombre)
        if not re.fullmatch(patron, valor):
            raise ErrorPublicacion(f"Valor no válido para {nombre}: {valor!r}")
    _validar_build(args.dist)


def _validar_build(dist: Path) -> None:
    """Exige que existan index.html y todos los assets que referencia."""
    index = dist / "index.html"
    if not index.is_file():
        raise ErrorPublicacion(f"No existe {index}. Construye la web.")
    html = index.read_text(encoding="utf-8", errors="replace")
    referencias = re.findall(REFERENCIA_ASSET, html)
    if not referencias:
        raise ErrorPublicacion(f"{index} no referencia ningún archivo de /assets/.")
    faltan = [r for r in referencias if not (dist / "assets" / r).is_file()]
    if faltan:
        nombres = ", ".join(faltan)
        raise ErrorPublicacion(f"Faltan en assets: {nombres}. Construye la web.")


def _copiar(origen: Path, destino: str, cache: str, *extra: str) -> list[str]:
    tipo = TIPOS.get(origen.suffix.lower())
    con_tipo = ["--content-type", tipo] if tipo else []
    base = ["s3", "cp", str(origen), destino, "--cache-control", cache]
    return [*base, *con_tipo, *extra]


def _copiar_assets(assets: Path, destino: str) -> list[list[str]]:
    """Una pasada por extensión conocida y una última para todo lo demás."""
    presentes = {a.suffix.lower() for a in assets.rglob("*") if a.is_file()}
    conocidas = sorted(presentes & TIPOS.keys())
    # cp y no sync: sync omite lo que no cambió y lo dejaría sin cabeceras
    base = ["s3", "cp", str(assets), destino, "--recursive"]
    base += ["--cache-control", INMUTABLE]
    pasadas = [
        [*base, "--exclude", "*", "--include", f"*{ext}", "--content-type", TIPOS[ext]]
        for ext in conocidas
    ]
    resto = [arg for ext in conocidas for arg in ("--exclude", f"*{ext}")]
    return [*pasadas, [*base, *resto]]


def _comandos(args: argparse.Namespace) -> list[list[str]]:
    """Comandos en el orden en que deben correr."""
    dist: Path = args.dist
    sitio = f"s3://{args.bucket}"
    assets = dist / "assets"
    index = dist / "index.html"
    resto = sorted(
        archivo
        for archivo in dist.rglob("*")
        if archivo.is_file() and archivo != index and assets not in archivo.parents
    )
    return [
        *_copiar_assets(assets, f"{sitio}/assets"),
        *(
            _copiar(a, f"{sitio}/{a.relative_to(dist).as_posix()}", SIN_CACHE)
            for a in [*resto, index]
        ),
        [
            "cloudfront",
            "create-invalidation",
            "--distribution-id",
            args.distribucion,
            "--paths",
            "/",
            "/index.html",
        ],
    ]


def publicar(args: argparse.Namespace, ejecutar: Ejecutor) -> None:
    """Valida y publica; se detiene en el primer comando que falle."""
    _validar(args)
    comunes = ["--profile", args.perfil, "--region", args.region, "--no-cli-pager"]
    for comando in _comandos(args):
        try:
            codigo = ejecutar([*comando, *comunes])
        except OSError as error:
            raise _fallo(comando, f"No se pudo ejecutar la CLI ({error})") from error
        if codigo != 0:
            raise _fallo(comando, f"Falló con código {codigo}")


def _fallo(comando: list[str], motivo: str) -> ErrorPublicacion:
    mensaje = f"{motivo}: aws {' '.join(comando)}\n"
    if comando[0] == "cloudfront":
        mensaje += "index.html ya quedó publicado; solo faltó invalidar. "
    return ErrorPublicacion(mensaje + "Puedes volver a ejecutar el script.")


def main(argv: list[str] | None = None, ejecutar: Ejecutor = ejecutar_aws) -> int:
    args = _leer_argumentos(argv)
    try:
        publicar(args, ejecutar)
    except ErrorPublicacion as error:
        print(error, file=sys.stderr)
        return 1
    print("Publicación terminada.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
