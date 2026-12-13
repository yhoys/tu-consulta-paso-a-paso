"""Pruebas de infra/publicar.py con un ejecutor falso (no tocan AWS)."""

import subprocess
import sys
from fnmatch import fnmatch
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import publicar  # noqa: E402

BUCKET = "mi-stack-bucketsitio-abc123"
DISTRIBUCION = "E1ABCDEF2GHIJK"
INMUTABLE = "public,max-age=31536000,immutable"
HTML = (
    '<script type="module" crossorigin src="/assets/index-a1b2.js"></script>'
)


class EjecutorFalso:
    """Anota cada comando; devuelve 255 en el paso `falla_en` (desde 0)."""

    def __init__(self, falla_en: int | None = None) -> None:
        self.falla_en = falla_en
        self.comandos: list[list[str]] = []

    def __call__(self, comando: list[str]) -> int:
        self.comandos.append(comando)
        return 255 if len(self.comandos) - 1 == self.falla_en else 0

    @property
    def destinos(self) -> list[str]:
        return [c[3] for c in self.comandos if c[:2] == ["s3", "cp"]]


@pytest.fixture
def dist(tmp_path: Path) -> Path:
    carpeta = tmp_path / "con espacios" / "dist"
    for nombre in (
        "index.html",
        "assets/index-a1b2.js",
        "favicon.svg",
        "zz.txt",
        "fuentes/letra.woff2",
    ):
        archivo = carpeta / nombre
        archivo.parent.mkdir(parents=True, exist_ok=True)
        archivo.write_text("x", encoding="utf-8")
    (carpeta / "index.html").write_text(HTML, encoding="utf-8")
    return carpeta


def correr(dist: Path, ejecutor: EjecutorFalso, *extra: str) -> int:
    argumentos = [BUCKET, DISTRIBUCION, "--dist", str(dist), *extra]
    return publicar.main(argumentos, ejecutor)


def opcion(comando: list[str], nombre: str) -> str:
    return comando[comando.index(nombre) + 1]


def seleccionado(comando: list[str], relativo: str) -> bool:
    """Filtros de `aws s3 cp --recursive`: gana el último que coincide."""
    incluido = True
    for filtro, patron in zip(comando, comando[1:]):
        if filtro in ("--include", "--exclude") and fnmatch(relativo, patron):
            incluido = filtro == "--include"
    return incluido


def test_sube_assets_luego_raiz_luego_index_y_al_final_invalida(dist):
    ejecutor = EjecutorFalso()

    assert correr(dist, ejecutor) == 0

    assert ejecutor.destinos == [
        f"s3://{BUCKET}/assets",
        f"s3://{BUCKET}/assets",
        f"s3://{BUCKET}/favicon.svg",
        f"s3://{BUCKET}/fuentes/letra.woff2",
        f"s3://{BUCKET}/zz.txt",
        f"s3://{BUCKET}/index.html",
    ]
    assert len(ejecutor.comandos) == 7
    assert ejecutor.comandos[-1][:2] == ["cloudfront", "create-invalidation"]


def test_cada_asset_se_sube_una_sola_vez_con_su_tipo_e_inmutable(dist):
    esperados = {
        "index-a1b2.js": "text/javascript",
        "estilo.css": "text/css",
        "letra.woff2": "font/woff2",
        "icono.svg": "image/svg+xml",
        "sub/foto.png": "image/png",
        "dato.xyz": None,
        "LICENCIA": None,
    }
    for nombre in esperados:
        archivo = dist / "assets" / nombre
        archivo.parent.mkdir(exist_ok=True)
        archivo.write_text("x", encoding="utf-8")
    ejecutor = EjecutorFalso()

    assert correr(dist, ejecutor) == 0

    pasadas = [c for c in ejecutor.comandos if c[2] == str(dist / "assets")]
    for comando in pasadas:
        # cp y no sync: sync omite archivos sin cambios y no les pondria la cabecera
        assert comando[:2] == ["s3", "cp"]
        assert "--recursive" in comando
        assert opcion(comando, "--cache-control") == INMUTABLE
    for nombre, tipo in esperados.items():
        elegidas = [c for c in pasadas if seleccionado(c, nombre)]
        assert len(elegidas) == 1, nombre
        if tipo:
            assert opcion(elegidas[0], "--content-type") == tipo
        else:
            assert "--content-type" not in elegidas[0]


def test_todo_lo_demas_se_sube_sin_cache_y_con_su_tipo(dist):
    ejecutor = EjecutorFalso()

    assert correr(dist, ejecutor) == 0

    resto = ejecutor.comandos[2:-1]
    assert [opcion(c, "--cache-control") for c in resto] == ["no-cache"] * 4
    assert [opcion(c, "--content-type") for c in resto] == [
        "image/svg+xml",
        "font/woff2",
        "text/plain; charset=utf-8",
        "text/html; charset=utf-8",
    ]
    assert resto[-1][2] == str(dist / "index.html")


def test_invalida_la_raiz_y_el_index(dist):
    ejecutor = EjecutorFalso()

    assert correr(dist, ejecutor) == 0

    invalidacion = ejecutor.comandos[-1]
    assert opcion(invalidacion, "--distribution-id") == DISTRIBUCION
    inicio = invalidacion.index("--paths") + 1
    assert invalidacion[inicio : inicio + 2] == ["/", "/index.html"]


def test_nunca_borra_ni_sincroniza(dist):
    ejecutor = EjecutorFalso()

    assert correr(dist, ejecutor) == 0

    assert not any({"--delete", "sync", "rm"} & set(c) for c in ejecutor.comandos)


def test_ningun_comando_abre_paginador(dist):
    ejecutor = EjecutorFalso()

    assert correr(dist, ejecutor) == 0

    assert all("--no-cli-pager" in c for c in ejecutor.comandos)


@pytest.mark.parametrize(
    ("extra", "perfil", "region"),
    [
        ((), "admin-personal", "us-east-1"),
        (("--perfil", "otro", "--region", "us-west-2"), "otro", "us-west-2"),
    ],
)
def test_cada_comando_lleva_perfil_y_region(dist, extra, perfil, region):
    ejecutor = EjecutorFalso()

    assert correr(dist, ejecutor, *extra) == 0

    assert all(opcion(c, "--profile") == perfil for c in ejecutor.comandos)
    assert all(opcion(c, "--region") == region for c in ejecutor.comandos)


def test_sin_index_html_falla_sin_ejecutar_nada(dist, capsys):
    (dist / "index.html").unlink()
    ejecutor = EjecutorFalso()

    assert correr(dist, ejecutor) != 0

    assert ejecutor.comandos == []
    assert "index.html" in capsys.readouterr().err


@pytest.mark.parametrize(
    "html",
    [
        "<p>sin referencias</p>",
        '<script src="/assets/no-existe.js"></script>',
        HTML + '<link rel="stylesheet" href="/assets/falta.css">',
        HTML + "<link href='/assets/falta.css'>",
    ],
)
def test_index_con_assets_incompletos_no_ejecuta_nada(dist, html, capsys):
    (dist / "index.html").write_text(html, encoding="utf-8")
    ejecutor = EjecutorFalso()

    assert correr(dist, ejecutor) != 0

    assert ejecutor.comandos == []
    assert "assets" in capsys.readouterr().err


def test_assets_vacia_no_ejecuta_nada(dist, capsys):
    (dist / "assets" / "index-a1b2.js").unlink()
    ejecutor = EjecutorFalso()

    assert correr(dist, ejecutor) != 0

    assert ejecutor.comandos == []
    assert "index-a1b2.js" in capsys.readouterr().err


@pytest.mark.parametrize(
    "argumentos",
    [
        ["Mi_Bucket", DISTRIBUCION],
        ["ab", DISTRIBUCION],
        ["s3://mi-bucket", DISTRIBUCION],
        ["mi..bucket", DISTRIBUCION],
        [BUCKET, "e1abcdef2ghijk"],
        [BUCKET, "E1"],
        [BUCKET, "https://d111.cloudfront.net"],
        [BUCKET, DISTRIBUCION, "--perfil=--debug"],
        [BUCKET, DISTRIBUCION, "--region=us east"],
    ],
)
def test_entradas_con_mal_formato_no_ejecutan_nada(dist, argumentos, capsys):
    ejecutor = EjecutorFalso()

    assert publicar.main([*argumentos, "--dist", str(dist)], ejecutor) != 0

    assert ejecutor.comandos == []
    assert "no válid" in capsys.readouterr().err


@pytest.mark.parametrize("paso", range(7))
def test_un_fallo_detiene_la_publicacion_y_dice_como_seguir(dist, paso, capsys):
    ejecutor = EjecutorFalso(falla_en=paso)

    assert correr(dist, ejecutor) != 0

    assert len(ejecutor.comandos) == paso + 1
    error = capsys.readouterr().err
    assert "255" in error
    assert "volver a ejecutar" in error
    # El paso 6 es la invalidación: es el único con index.html ya arriba
    assert ("index.html ya quedó publicado" in error) == (paso == 6)


def test_un_oserror_al_ejecutar_da_un_mensaje_claro(dist, monkeypatch, capsys):
    def run_roto(comando, **opciones):
        raise OSError("acceso denegado")

    monkeypatch.setattr(publicar.shutil, "which", lambda _: r"C:\AWS\aws.exe")
    monkeypatch.setattr(publicar.subprocess, "run", run_roto)
    argumentos = [BUCKET, DISTRIBUCION, "--dist", str(dist)]

    assert publicar.main(argumentos) != 0

    error = capsys.readouterr().err
    assert "No se pudo ejecutar" in error
    assert "acceso denegado" in error
    assert "volver a ejecutar" in error


def test_ejecutor_real_usa_la_ruta_de_aws_y_no_usa_shell(monkeypatch):
    llamadas = []

    def run_falso(comando, **opciones):
        llamadas.append((comando, opciones))
        return subprocess.CompletedProcess(comando, 3)

    monkeypatch.setattr(publicar.shutil, "which", lambda _: r"C:\AWS\aws.exe")
    monkeypatch.setattr(publicar.subprocess, "run", run_falso)

    assert publicar.ejecutar_aws(["s3", "ls"]) == 3
    comando, opciones = llamadas[0]
    assert comando == [r"C:\AWS\aws.exe", "s3", "ls"]
    assert not opciones.get("shell")


def test_sin_la_cli_de_aws_falla_con_mensaje(dist, monkeypatch, capsys):
    monkeypatch.setattr(publicar.shutil, "which", lambda _: None)
    argumentos = [BUCKET, DISTRIBUCION, "--dist", str(dist)]

    assert publicar.main(argumentos) != 0

    assert "CLI de AWS" in capsys.readouterr().err
