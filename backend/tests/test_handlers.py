import io
import json
from pathlib import Path
from typing import Any

import boto3
import pytest
from botocore.exceptions import ClientError, EndpointConnectionError
from botocore.stub import Stubber

import aprobar
import aws
import consultar
import generar
from repositorio import Repositorio, VersionNoCoincide

ID = "presion-arterial"
DEV_DATOS = Path(__file__).resolve().parents[2] / "web" / "dev-datos"


def error_aws(codigo: str, operacion: str) -> ClientError:
    return ClientError({"Error": {"Code": codigo, "Message": "detalle secreto"}}, operacion)


class TablaFalsa:
    def __init__(self) -> None:
        self.items: dict[str, dict[str, Any]] = {}
        self.lecturas = 0
        self.falla = False

    def _revisar(self) -> None:
        if self.falla:
            raise error_aws("InternalServerError", "DynamoDB")

    def put_item(self, *, Item):
        self._revisar()
        self.items[Item["id"]] = dict(Item)

    def get_item(self, *, Key, **_):
        self._revisar()
        self.lecturas += 1
        item = self.items.get(Key["id"])
        return {"Item": dict(item)} if item else {}

    def update_item(self, *, Key, ExpressionAttributeValues, **_):
        self._revisar()
        item = self.items.get(Key["id"])
        if not item or item["version"] != ExpressionAttributeValues[":version"]:
            raise error_aws("ConditionalCheckFailedException", "UpdateItem")
        item["estado"] = ExpressionAttributeValues[":estado"]


class S3Falso:
    def __init__(self) -> None:
        self.objetos: dict[str, dict[str, Any]] = {}

    def put_object(self, **objeto):
        assert objeto["Bucket"] == "audios-de-prueba"
        self.objetos[objeto["Key"]] = objeto


class PollyFalso:
    def __init__(self) -> None:
        self.textos: list[str] = []
        self.error: Exception | None = None
        self.audio = b"mp3"

    def synthesize_speech(self, *, Text, **_):
        if self.error:
            raise self.error
        self.textos.append(Text)
        return {"AudioStream": io.BytesIO(self.audio)}


class BedrockFalso:
    def __init__(self) -> None:
        self.modelos: list[str] = []

    def converse(self, *, modelId, **_):
        self.modelos.append(modelId)
        texto = json.dumps(["Su presión está alta.", "Hoy marcó 150/95.", "Se puede controlar."])
        return {"output": {"message": {"content": [{"text": texto}]}}}


@pytest.fixture(autouse=True)
def nube(monkeypatch):
    class Nube:
        tabla = TablaFalsa()
        s3 = S3Falso()
        polly = PollyFalso()
        bedrock = BedrockFalso()

    monkeypatch.setenv("TABLA", "tabla-de-prueba")
    monkeypatch.setenv("BUCKET_AUDIOS", "audios-de-prueba")
    monkeypatch.setenv("MODELO_BEDROCK", "modelo-de-prueba")
    for nombre in ("tabla", "s3", "polly", "bedrock"):
        cliente = getattr(Nube, nombre)
        monkeypatch.setattr(aws, nombre, lambda cliente=cliente: cliente)
    return Nube


def evento(id_consulta):
    return {"version": "2.0", "pathParameters": {"id": id_consulta}}


def crear(origen="manual", id_consulta=ID):
    return generar.handler({"id": id_consulta, "origen": origen}, None)


def publicar(id_consulta=ID):
    version = crear(id_consulta=id_consulta)["version"]
    return aprobar.handler({"id": id_consulta, "version": version}, None)


def pedir(id_consulta=ID):
    respuesta = consultar.handler(evento(id_consulta), None)
    return respuesta["statusCode"], json.loads(respuesta["body"])


def test_no_entrega_pendiente():
    crear()
    assert pedir() == (404, {"error": "no_encontrada"})


def test_no_entrega_lo_que_no_existe():
    assert pedir()[0] == 404


def test_entrega_aprobado():
    assert publicar() == {"estado": "aprobado"}
    estado, cuerpo = pedir()
    assert estado == 200 and cuerpo["origen"] == "manual"


@pytest.mark.parametrize(
    "id_consulta", ["presion-arterial", "diabetes-tipo-2", "infeccion-respiratoria"]
)
def test_los_tres_cumplen_el_contrato(id_consulta):
    publicar(id_consulta)
    estado, cuerpo = pedir(id_consulta)
    assert estado == 200
    assert set(cuerpo) == {
        "id", "titulo", "paciente", "explicacion", "origen", "medicamentos", "cuidados",
        "examenes", "alarmas", "cita", "preguntas", "audios",
    }  # fmt: skip
    assert set(cuerpo["audios"]) == {"entender", "actuar", "alarmas", "recordar"}
    assert len(cuerpo["audios"]["actuar"]) == len(cuerpo["medicamentos"])


@pytest.mark.parametrize(
    "id_consulta", ["presion-arterial", "diabetes-tipo-2", "infeccion-respiratoria"]
)
def test_la_explicacion_manual_no_promete_resultados(id_consulta):
    explicacion = crear(id_consulta=id_consulta)["consulta"]["explicacion"]
    for promesa in ("se puede controlar", "puede mejorar"):
        assert not [frase for frase in explicacion if promesa in frase.lower()]
    desarrollo = json.loads((DEV_DATOS / f"{id_consulta}.json").read_text(encoding="utf-8"))
    assert explicacion == desarrollo["explicacion"]


def test_cabeceras(nube):
    publicar()
    ok = consultar.handler(evento(ID), None)["headers"]
    assert ok["content-type"] == "application/json; charset=utf-8"
    # CloudFront guarda 30 s; el navegador siempre vuelve a preguntar.
    assert ok["cache-control"] == "public, max-age=0, s-maxage=30"
    no = consultar.handler(evento("otro"), None)["headers"]
    assert no["cache-control"] == "no-store"
    nube.tabla.falla = True
    fallo = consultar.handler(evento(ID), None)
    assert fallo["statusCode"] == 500
    assert fallo["headers"]["cache-control"] == "no-store"


def test_el_404_de_una_consulta_pendiente_no_se_guarda():
    # Si se guardara, al aprobarla el paciente seguiría viendo "no encontrada".
    crear()
    respuesta = consultar.handler(evento(ID), None)
    assert respuesta["statusCode"] == 404
    assert respuesta["headers"]["cache-control"] == "no-store"


def test_generar_devuelve_version_y_consulta(nube):
    resultado = crear()
    assert len(resultado["version"]) >= 16
    assert resultado["consulta"]["id"] == ID
    assert nube.tabla.items[ID]["estado"] == "pendiente"
    assert nube.bedrock.modelos == []


def test_generar_con_bedrock(nube):
    consulta = crear("bedrock")["consulta"]
    assert consulta["origen"] == "bedrock"
    assert consulta["explicacion"][1] == "Hoy marcó 150/95."
    assert nube.bedrock.modelos == ["modelo-de-prueba"]


def test_audios_en_s3_con_url_relativa(nube):
    resultado = crear()
    version, audios = resultado["version"], resultado["consulta"]["audios"]
    assert audios["entender"] == f"/audios/{ID}/{version}/entender.mp3"
    assert audios["actuar"] == [f"/audios/{ID}/{version}/actuar-1.mp3"]
    assert audios["alarmas"] == f"/audios/{ID}/{version}/alarmas.mp3"
    assert audios["recordar"] == f"/audios/{ID}/{version}/recordar.mp3"
    guardado = nube.s3.objetos[f"audios/{ID}/{version}/entender.mp3"]
    assert guardado["Body"] == b"mp3" and guardado["ContentType"] == "audio/mpeg"
    assert len(nube.s3.objetos) == 4


def test_los_audios_leen_lo_copiado_del_documento(nube):
    crear()
    entender, actuar, alarmas, recordar = nube.polly.textos
    assert "Hoy marcó 150/95." in entender
    for texto in ["Losartán 50 mg", "1 tableta", "8:00 de la mañana", "Comer con menos sal."]:
        assert texto in actuar
    assert alarmas == (
        "Llame al uno, dos, tres si le pasa cualquiera de estas cosas. "
        "Primera señal: dolor en el pecho, presión o ardor que no se quita. "
        "Segunda señal: le cuesta respirar, aun estando en reposo. "
        "Tercera señal: dolor de cabeza muy fuerte, que empieza de repente. "
        "Cuarta señal: no puede hablar o mover un lado, de la cara, el brazo o la pierna."
    )
    assert "12 de enero de 2027" in recordar and "¿Qué hago si olvido una dosis?" in recordar


@pytest.mark.parametrize(
    "error",
    [error_aws("ThrottlingException", "SynthesizeSpeech"), EndpointConnectionError(endpoint_url="x")],
)
def test_si_polly_falla_la_generacion_sigue(nube, error):
    nube.polly.error = error
    consulta = crear()["consulta"]
    assert consulta["audios"] == {
        "entender": None, "actuar": [None], "alarmas": None, "recordar": None,
    }  # fmt: skip
    assert nube.s3.objetos == {}
    assert nube.tabla.items[ID]["estado"] == "pendiente"


def test_la_version_es_el_hash_del_contenido(nube):
    primera = crear()["version"]
    assert crear()["version"] == primera
    nube.polly.audio = b"otro audio"
    con_otro_audio = crear()["version"]
    assert con_otro_audio != primera
    assert crear("bedrock")["version"] != con_otro_audio


def test_no_aprueba_version_distinta():
    crear()
    with pytest.raises(VersionNoCoincide):
        aprobar.handler({"id": ID, "version": "otra"}, None)
    assert pedir()[0] == 404


def test_no_aprueba_lo_que_no_se_genero():
    with pytest.raises(VersionNoCoincide):
        aprobar.handler({"id": ID, "version": "otra"}, None)


def test_regenerar_vuelve_a_pendiente():
    anterior = crear()["version"]
    aprobar.handler({"id": ID, "version": anterior}, None)
    crear("bedrock")
    assert pedir()[0] == 404
    with pytest.raises(VersionNoCoincide):
        aprobar.handler({"id": ID, "version": anterior}, None)


@pytest.mark.parametrize(
    "entrada",
    [
        None, {}, {"id": ID}, {"id": "otro", "origen": "manual"},
        {"id": "../secreto", "origen": "manual"}, {"id": ["x"], "origen": "manual"},
        {"id": ID, "origen": "otro"}, {"id": ID, "origen": None},
    ],
)  # fmt: skip
def test_generar_valida_la_entrada(nube, entrada):
    with pytest.raises(ValueError):
        generar.handler(entrada, None)
    assert nube.tabla.items == {} and nube.s3.objetos == {}


@pytest.mark.parametrize(
    "entrada",
    [None, {}, {"id": ID}, {"id": "otro", "version": "v"}, {"id": ID, "version": 1},
     {"id": ID, "version": ""}],
)  # fmt: skip
def test_aprobar_valida_la_entrada(entrada):
    with pytest.raises(ValueError):
        aprobar.handler(entrada, None)


@pytest.mark.parametrize("id_consulta", ["otro", "../secreto", "", "a" * 5000, None, 5])
def test_id_invalido(nube, id_consulta):
    assert consultar.handler(evento(id_consulta), None)["statusCode"] == 404
    assert nube.tabla.lecturas == 0


@pytest.mark.parametrize("sin_id", [{}, {"pathParameters": None}, {"pathParameters": {}}])
def test_evento_sin_id(sin_id):
    assert consultar.handler(sin_id, None)["statusCode"] == 404


def test_error_de_dynamodb_sin_detalles(nube):
    nube.tabla.falla = True
    respuesta = consultar.handler(evento(ID), None)
    assert respuesta["statusCode"] == 500
    assert json.loads(respuesta["body"]) == {"error": "interno"}
    assert "secreto" not in str(respuesta)


def test_registro_corrupto_responde_500(nube):
    nube.tabla.items[ID] = {"id": ID, "estado": "aprobado"}
    assert pedir() == (500, {"error": "interno"})


def test_peticiones_validas_para_dynamodb():
    """El cliente real de boto3 revisa la forma de cada petición; Stubber no usa la red."""
    tabla = boto3.resource(
        "dynamodb",
        region_name="us-east-1",
        aws_access_key_id="prueba",
        aws_secret_access_key="prueba",
    ).Table("tabla-de-prueba")
    repositorio = Repositorio(tabla)

    def aprobacion(version: str) -> dict[str, Any]:
        return {
            "TableName": "tabla-de-prueba",
            "Key": {"id": ID},
            "UpdateExpression": "SET #estado = :estado",
            "ConditionExpression": "#version = :version",
            "ExpressionAttributeNames": {"#estado": "estado", "#version": "version"},
            "ExpressionAttributeValues": {":estado": "aprobado", ":version": version},
        }

    with Stubber(tabla.meta.client) as simulado:
        simulado.add_response("put_item", {})
        simulado.add_response("get_item", {})
        # Cada aprobación exige la condición: sin ella se publicaría una versión no leída.
        simulado.add_response("update_item", {}, aprobacion("v1"))
        simulado.add_client_error(
            "update_item", "ConditionalCheckFailedException", expected_params=aprobacion("v2")
        )
        simulado.add_client_error(
            "update_item",
            "ProvisionedThroughputExceededException",
            expected_params=aprobacion("v1"),
        )
        repositorio.guardar_pendiente(ID, "v1", {"paciente": {"edad": 68}})
        assert repositorio.obtener(ID) is None
        repositorio.aprobar(ID, "v1")
        with pytest.raises(VersionNoCoincide):
            repositorio.aprobar(ID, "v2")
        with pytest.raises(ClientError):
            repositorio.aprobar(ID, "v1")
        simulado.assert_no_pending_responses()


def test_audio_vacio_queda_en_null(nube):
    nube.polly.audio = b""
    consulta = crear()["consulta"]
    assert consulta["audios"] == {
        "entender": None, "actuar": [None], "alarmas": None, "recordar": None,
    }  # fmt: skip
    assert nube.s3.objetos == {}
    assert nube.tabla.items[ID]["estado"] == "pendiente"


def test_generar_rechaza_medicamentos_del_documento(monkeypatch, nube):
    leer = generar.leer_documento

    def con_otro_medicamento(bundle):
        documento = leer(bundle)
        documento["medicamentos"][0]["nombre"] = "Presión 100 mg"
        return documento

    monkeypatch.setattr(generar, "leer_documento", con_otro_medicamento)
    with pytest.raises(ValueError, match="medicamento"):
        crear()
    assert nube.tabla.items == {}
