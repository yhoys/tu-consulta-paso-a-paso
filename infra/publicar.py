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
    if not (args.dist / "index.html").is_file():
        raise ErrorPublicacion(f"No existe {args.dist / 'index.html'}. Construye la web.")
    if not (args.dist / "assets").is_dir():
        raise ErrorPublicacion(f"No existe la carpeta {args.dist / 'assets'}.")


def _copiar(origen: Path, destino: str, cache: str, *extra: str) -> list[str]:
    return ["s3", "cp", str(origen), destino, "--cache-control", cache, *extra]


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
        # cp y no sync: sync omite lo que no cambió y lo dejaría sin cabecera
        _copiar(assets, f"{sitio}/assets", INMUTABLE, "--recursive"),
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
        codigo = ejecutar([*comando, *comunes])
        if codigo != 0:
            detalle = " ".join(comando)
            raise ErrorPublicacion(f"Falló (código {codigo}): aws {detalle}")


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
