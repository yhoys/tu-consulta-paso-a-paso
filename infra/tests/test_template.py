"""Comprobaciones estáticas de template.yaml (no toca AWS)."""

import re
from pathlib import Path

import pytest
import yaml

PLANTILLA = Path(__file__).resolve().parents[2] / "template.yaml"
FUNCIONES = {
    "FuncionGenerar": "generar.handler",
    "FuncionAprobar": "aprobar.handler",
    "FuncionConsultar": "consultar.handler",
}


class Cargador(yaml.SafeLoader):
    """Lee las funciones cortas de CloudFormation (!Ref, !Sub...)."""


def _intrinseca(cargador, etiqueta, nodo):
    if isinstance(nodo, yaml.ScalarNode):
        valor = cargador.construct_scalar(nodo)
    elif isinstance(nodo, yaml.SequenceNode):
        valor = cargador.construct_sequence(nodo, deep=True)
    else:
        valor = cargador.construct_mapping(nodo, deep=True)
    return {etiqueta: valor}


Cargador.add_multi_constructor("!", _intrinseca)


@pytest.fixture(scope="module")
def texto():
    return PLANTILLA.read_text(encoding="utf-8")


@pytest.fixture(scope="module")
def plantilla(texto):
    return yaml.load(texto, Loader=Cargador)


def de_tipo(plantilla, tipo):
    return {n: r for n, r in plantilla["Resources"].items() if r["Type"] == tipo}


def props(plantilla, nombre):
    return plantilla["Resources"][nombre]["Properties"]


def sentencias(plantilla, funcion):
    resultado = []
    for politica in props(plantilla, funcion)["Policies"]:
        # Solo políticas escritas a mano: se puede leer cada permiso.
        assert set(politica) == {"Statement"}, politica
        resultado.extend(politica["Statement"])
    return resultado


def como_lista(valor):
    return valor if isinstance(valor, list) else [valor]


def acciones(plantilla, funcion):
    return {a for s in sentencias(plantilla, funcion) for a in como_lista(s["Action"])}


def recorrer(nodo):
    yield nodo
    hijos = nodo.values() if isinstance(nodo, dict) else nodo if isinstance(nodo, list) else []
    for hijo in hijos:
        yield from recorrer(hijo)


# Almacenamiento

def test_los_dos_buckets_bloquean_acceso_publico(plantilla):
    buckets = de_tipo(plantilla, "AWS::S3::Bucket")
    assert set(buckets) == {"BucketSitio", "BucketAudios"}
    for bucket in buckets.values():
        bloqueo = bucket["Properties"]["PublicAccessBlockConfiguration"]
        assert bloqueo == {
            "BlockPublicAcls": True,
            "BlockPublicPolicy": True,
            "IgnorePublicAcls": True,
            "RestrictPublicBuckets": True,
        }


def test_solo_esta_distribucion_lee_los_buckets(plantilla):
    politicas = de_tipo(plantilla, "AWS::S3::BucketPolicy")
    assert len(politicas) == 2
    for politica in politicas.values():
        (sentencia,) = politica["Properties"]["PolicyDocument"]["Statement"]
        assert sentencia["Principal"] == {"Service": "cloudfront.amazonaws.com"}
        assert sentencia["Action"] == "s3:GetObject"
        origen = sentencia["Condition"]["StringEquals"]["AWS:SourceArn"]
        assert "distribution/${Distribucion}" in origen["Sub"]


def test_tabla_bajo_demanda_con_clave_id(plantilla):
    (tabla,) = de_tipo(plantilla, "AWS::DynamoDB::Table").values()
    p = tabla["Properties"]
    assert p["BillingMode"] == "PAY_PER_REQUEST"
    assert p["KeySchema"] == [{"AttributeName": "id", "KeyType": "HASH"}]
    assert p["AttributeDefinitions"] == [{"AttributeName": "id", "AttributeType": "S"}]


# Funciones

def test_contrato_con_el_backend(plantilla):
    funciones = de_tipo(plantilla, "AWS::Serverless::Function")
    assert set(funciones) == set(FUNCIONES)
    comunes = plantilla["Globals"]["Function"]
    assert comunes["Runtime"] == "python3.14"
    assert comunes["CodeUri"] == "backend/src/"
    assert set(comunes["Environment"]["Variables"]) == {"TABLA", "BUCKET_AUDIOS", "MODELO_BEDROCK"}
    for nombre, handler in FUNCIONES.items():
        assert funciones[nombre]["Properties"]["Handler"] == handler


def test_solo_consultar_es_publica(plantilla):
    for nombre in ("FuncionGenerar", "FuncionAprobar"):
        assert "Events" not in props(plantilla, nombre)
        assert "FunctionUrlConfig" not in props(plantilla, nombre)
    (evento,) = props(plantilla, "FuncionConsultar")["Events"].values()
    assert evento["Type"] == "HttpApi"
    assert evento["Properties"]["Method"] == "GET"
    assert evento["Properties"]["Path"] == "/api/consultas/{id}"
    assert not de_tipo(plantilla, "AWS::Lambda::Url")


def test_consultar_solo_lee_la_tabla(plantilla):
    assert acciones(plantilla, "FuncionConsultar") == {"dynamodb:GetItem"}


def test_aprobar_solo_usa_la_tabla(plantilla):
    assert acciones(plantilla, "FuncionAprobar") == {"dynamodb:UpdateItem"}


def test_generar_tiene_lo_justo(plantilla):
    assert acciones(plantilla, "FuncionGenerar") == {
        "dynamodb:PutItem",
        "s3:PutObject",
        "polly:SynthesizeSpeech",
        "bedrock:InvokeModel",
    }
    for s in sentencias(plantilla, "FuncionGenerar"):
        if "s3:PutObject" in como_lista(s["Action"]):
            assert s["Resource"] == {"Sub": "${BucketAudios.Arn}/audios/*"}


def test_ninguna_accion_comodin_y_resource_comodin_solo_en_polly(plantilla):
    for nodo in recorrer(plantilla):
        if not (isinstance(nodo, dict) and "Effect" in nodo and "Action" in nodo):
            continue
        assert not any("*" in a for a in como_lista(nodo["Action"])), nodo
        if "*" in como_lista(nodo.get("Resource")):
            assert como_lista(nodo["Action"]) == ["polly:SynthesizeSpeech"]


def test_bedrock_cubre_perfil_y_modelos_de_cada_region(plantilla):
    recursos = [
        str(r)
        for s in sentencias(plantilla, "FuncionGenerar")
        if "bedrock:InvokeModel" in como_lista(s["Action"])
        for r in como_lista(s["Resource"])
    ]
    assert any("inference-profile/${ModeloBedrock}" in r for r in recursos)
    modelos = [r for r in recursos if "foundation-model/" in r]
    for region in ("us-east-1", "us-east-2", "us-west-2"):
        assert any(f":bedrock:{region}::foundation-model/" in r for r in modelos)
    # El identificador del modelo sale del parámetro, no está escrito a mano.
    assert all("ModeloBedrock" in r and "nova" not in r for r in recursos)


def test_parametros(plantilla):
    parametros = plantilla["Parameters"]
    assert "Default" not in parametros["CorreoAlertas"]
    modelo = parametros["ModeloBedrock"]
    assert modelo["Default"] == "us.amazon.nova-lite-v1:0"
    # La política de IAM asume el prefijo "us.".
    assert re.match(modelo["AllowedPattern"], modelo["Default"])
    assert not re.match(modelo["AllowedPattern"], "amazon.nova-lite-v1:0")


# API y CloudFront

def test_api_con_limite_de_frecuencia(plantilla):
    (api,) = de_tipo(plantilla, "AWS::Serverless::HttpApi").values()
    p = api["Properties"]
    assert p["DefaultRouteSettings"] == {"ThrottlingRateLimit": 10, "ThrottlingBurstLimit": 20}
    assert "CorsConfiguration" not in p


def test_distribucion(plantilla):
    config = props(plantilla, "Distribucion")["DistributionConfig"]
    assert config["DefaultRootObject"] == "index.html"
    assert config["PriceClass"] == "PriceClass_All"
    # Convertiría el 404 JSON de la API en la página de inicio.
    assert "CustomErrorResponses" not in config
    rutas = {c["PathPattern"]: c for c in config["CacheBehaviors"]}
    assert set(rutas) == {"/audios/*", "/api/*"}
    assert rutas["/audios/*"]["TargetOriginId"] == "audios"
    assert rutas["/api/*"]["TargetOriginId"] == "api"
    assert config["DefaultCacheBehavior"]["TargetOriginId"] == "sitio"
    for comportamiento in [config["DefaultCacheBehavior"], *rutas.values()]:
        assert comportamiento["ViewerProtocolPolicy"] in ("redirect-to-https", "https-only")
    origenes = {o["Id"]: o for o in config["Origins"]}
    for nombre in ("sitio", "audios"):
        assert "OriginAccessControlId" in origenes[nombre]
    assert origenes["api"]["CustomOriginConfig"]["OriginProtocolPolicy"] == "https-only"
    # CloudFront guarda la API unos segundos para no gastar el límite de frecuencia.
    assert rutas["/api/*"]["CachePolicyId"] == {"Ref": "CacheApi"}
    assert rutas["/api/*"]["Compress"] is True
    assert rutas["/api/*"]["OriginRequestPolicyId"] == "b689b0a8-53d0-40ab-baf2-68738e2966ac"
    assert rutas["/api/*"]["ResponseHeadersPolicyId"] == "67f7725c-6f97-4210-82d7-5512b31e9d03"


def test_cache_corta_para_la_api(plantilla):
    (politica,) = de_tipo(plantilla, "AWS::CloudFront::CachePolicy").values()
    p = politica["Properties"]["CachePolicyConfig"]
    # Mínimo 0: se respeta el no-store del origen. Por defecto 0: sin cabecera no se guarda.
    assert (p["MinTTL"], p["DefaultTTL"], p["MaxTTL"]) == (0, 0, 30)
    assert p["ParametersInCacheKeyAndForwardedToOrigin"] == {
        "HeadersConfig": {"HeaderBehavior": "none"},
        "CookiesConfig": {"CookieBehavior": "none"},
        "QueryStringsConfig": {"QueryStringBehavior": "none"},
        "EnableAcceptEncodingGzip": True,
        "EnableAcceptEncodingBrotli": True,
    }
    # Los nombres de política son únicos en toda la cuenta, también entre regiones.
    assert "${AWS::StackName}" in p["Name"]["Sub"]
    assert "${AWS::Region}" in p["Name"]["Sub"]


# Operación y costo

def test_logs_a_siete_dias(plantilla):
    grupos = de_tipo(plantilla, "AWS::Logs::LogGroup")
    assert len(grupos) == 3
    assert all(g["Properties"]["RetentionInDays"] == 7 for g in grupos.values())
    usados = {props(plantilla, f)["LoggingConfig"]["LogGroup"]["Ref"] for f in FUNCIONES}
    assert usados == set(grupos)


def test_alarmas_de_errores_avisan_por_correo(plantilla):
    alarmas = [
        a["Properties"]
        for a in de_tipo(plantilla, "AWS::CloudWatch::Alarm").values()
        if a["Properties"]["Namespace"] == "AWS/Lambda"
    ]
    assert {a["Dimensions"][0]["Value"]["Ref"] for a in alarmas} == set(FUNCIONES)
    for alarma in alarmas:
        assert alarma["MetricName"] == "Errors"
        assert alarma["AlarmActions"] == [{"Ref": "TemaAlertas"}]
    (suscripcion,) = props(plantilla, "TemaAlertas")["Subscription"]
    assert suscripcion == {"Protocol": "email", "Endpoint": {"Ref": "CorreoAlertas"}}


def test_alarma_de_respuestas_5xx_de_la_api(plantilla):
    # consultar atrapa sus excepciones y responde 500: la métrica Errors no sube.
    (alarma,) = [
        a["Properties"]
        for a in de_tipo(plantilla, "AWS::CloudWatch::Alarm").values()
        if a["Properties"]["Namespace"] == "AWS/ApiGateway"
    ]
    assert alarma["MetricName"] == "5xx"
    assert alarma["Dimensions"] == [{"Name": "ApiId", "Value": {"Ref": "Api"}}]
    assert alarma["Statistic"] == "Sum"
    assert alarma["Period"] == 300
    assert alarma["Threshold"] == 1
    assert alarma["ComparisonOperator"] == "GreaterThanOrEqualToThreshold"
    assert alarma["TreatMissingData"] == "notBreaching"
    assert alarma["AlarmActions"] == [{"Ref": "TemaAlertas"}]


def test_presupuesto_de_10_usd(plantilla):
    (presupuesto,) = de_tipo(plantilla, "AWS::Budgets::Budget").values()
    p = presupuesto["Properties"]
    assert p["Budget"]["BudgetLimit"] == {"Amount": 10, "Unit": "USD"}
    for aviso in p["NotificationsWithSubscribers"]:
        assert aviso["Subscribers"] == [
            {"SubscriptionType": "EMAIL", "Address": {"Ref": "CorreoAlertas"}}
        ]


def test_nada_que_cobre_por_hora_ni_concurrencia_reservada(plantilla, texto):
    prohibidos = ("AWS::EC2::", "AWS::RDS::", "AWS::WAFv2::", "AWS::KMS::", "AWS::ElasticLoadBalancing")
    for recurso in plantilla["Resources"].values():
        assert not recurso["Type"].startswith(prohibidos)
    assert "ReservedConcurrentExecutions" not in texto
    assert "ProvisionedConcurrency" not in texto


def test_salidas(plantilla):
    assert set(plantilla["Outputs"]) == {
        "UrlSitio", "BucketSitio", "Distribucion", "FuncionGenerar", "FuncionAprobar"
    }


def test_sin_correos_cuentas_ni_guiones_largos(texto):
    assert not re.search(r"[\w.+-]+@[\w-]+\.\w+", texto)
    assert not re.search(r"(?<!\d)\d{12}(?!\d)", texto)
    assert "—" not in texto and "–" not in texto
