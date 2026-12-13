# Tu consulta, paso a paso

Convierte el resumen de una consulta médica, con siglas y abreviaturas, en lenguaje sencillo, audio y una hoja impresa.

**Demo en línea:** <https://d3jsu4doof6ou2.cloudfront.net>

Proyecto para la Hackathon AWS desde Cero, Reto 3 (impacto social).

> Es una demostración. Los datos son inventados y no es una indicación médica.

## El problema y para quién es

Al salir de una consulta, una persona puede recibir un papel que dice cosas como `DM2`, `c/8h` o `VO`. Si no las entiende, puede quedarse sin saber qué tiene, qué tomar, cuándo pedir ayuda o cuándo volver.

Pensamos en:

- Adultos mayores.
- Personas con baja visión.
- Personas a quienes les cuesta el lenguaje técnico.
- Familiares y cuidadores que ayudan a seguir las indicaciones.

## Los cuatro pasos

| Paso | Qué ve la persona | Qué hace |
|---|---|---|
| 1. Elegir | Tres consultas de ejemplo | Escoge una |
| 2. Entender | Qué le encontraron, en frases cortas | Lee o escucha |
| 3. Actuar | Un medicamento por pantalla, cuidados, exámenes y señales de alarma | Avanza a su ritmo |
| 4. Recordar | Próxima cita y preguntas para el médico | Imprime su hoja |

En el paso **Entender** hay además:

- Un desplegable **"Ver el documento original"**, para comparar.
- Etiquetas que dicen de dónde sale cada texto: **"Explicado con IA y revisado por una persona"** o **"Copiado de su documento"**.

El audio nunca empieza solo: la persona decide cuándo escuchar, pausar o repetir.

## Qué hace la IA y qué no

| Parte | Quién la hace |
|---|---|
| Explicar el diagnóstico y las observaciones | Amazon Bedrock redacta. Existe también un texto escrito a mano como alternativa |
| Medicamentos, dosis y horarios | Se copian del documento **por código** |
| Señales de alarma, cuidados, exámenes, cita y preguntas | Se copian del documento **por código** |
| Abreviaturas (`c/8h`, `VO`, `DM2`...) | Una tabla fija escrita en el código |
| Leer en voz alta | Amazon Polly convierte en audio el texto ya preparado |
| Decidir qué se publica | **Una persona** |

- A Bedrock solo se le envían el **nombre del diagnóstico y las observaciones**. No se le envían el nombre del paciente, la edad ni los medicamentos.
- Un filtro automático rechaza respuestas con consejos, menciones de medicamentos o dosis, o cifras que no están en el documento.
- **Ese filtro no sabe si una frase es verdadera.** En una prueba aceptó frases que decían lo contrario del documento, como "Su presión está baja" en un caso de presión alta. Por eso una persona lee y escucha todo antes de aprobarlo.
- La página pública solo muestra lo aprobado, y solo la versión exacta que se revisó.

## ¿Por qué no usar un lector de pantalla o pegar el documento en un chat?

Las dos opciones son útiles y este proyecto no las reemplaza. La diferencia está en lo que cada una asegura.

- **Un lector de pantalla** lee lo que está escrito. No está pensado para explicar qué quiere decir una consulta ni para ordenar qué hacer primero.
- **Un chat de IA** puede explicar casi cualquier documento, algo que esta demostración no hace (solo tiene tres ejemplos). Pero hay que saber qué pedirle, y su respuesta llega sin que nadie la revise: podría cambiar una dosis o un horario al reescribirlos.
- **Aquí** los datos delicados no se reescriben con IA, la explicación la revisa una persona antes de publicarse y el recorrido es siempre el mismo, sin tener que escribir nada.

Esto no garantiza que no haya errores: el documento original puede tenerlos, y quien revisa también se puede equivocar.

## Arquitectura en AWS

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/figuras/arquitectura-oscuro.svg">
  <img src="docs/figuras/arquitectura-claro.svg" width="640" alt="Diagrama isométrico. Camino de quien visita: CloudFront (1) entrega la página y los audios desde S3 (2) y pasa las consultas por API Gateway (3) a una función Lambda (4) que lee DynamoDB (5). Camino privado del dueño: otra función Lambda (4) pide el texto a Bedrock (6) y el audio a Polly (7), guarda el audio en S3 y la consulta pendiente en DynamoDB; una tercera función la aprueba. Aparte están CloudWatch (8), SNS (9) y Budgets (10).">
</picture>

Línea continua: lo que pasa cuando alguien visita la página (y los avisos de error). Línea punteada: lo que hace el dueño para preparar y aprobar una consulta. Bedrock y Polly no se llaman con cada visita.

| N.º | Servicio | Para qué se usa |
|---|---|---|
| 1 | Amazon CloudFront | Dirección pública con HTTPS para la página, los audios y la consulta |
| 2 | Amazon S3 | Dos almacenes privados: uno para la página y otro para los audios |
| 3 | Amazon API Gateway | Recibe el pedido de una consulta y limita la frecuencia |
| 4 | AWS Lambda | Tres funciones: generar, aprobar (privadas) y consultar (pública) |
| 5 | Amazon DynamoDB | Guarda cada consulta, su versión y si está pendiente o aprobada |
| 6 | Amazon Bedrock | Redacta la explicación en lenguaje sencillo (por defecto, Amazon Nova Lite) |
| 7 | Amazon Polly | Crea los audios en español |
| 8 | Amazon CloudWatch | Registros durante 7 días y alarmas de errores |
| 9 | Amazon SNS | Envía las alarmas por correo |
| 10 | AWS Budgets | Avisa sobre el gasto del mes |

Todo se describe en [`template.yaml`](template.yaml) con AWS SAM. La página está hecha con Vue 3 y las funciones con Python.

## Accesibilidad

**Probado en un navegador:**

- Recorrido con teclado.
- Pantalla de 360 px de ancho con el texto al 200 %.

**Incluido en el diseño:**

- Botones para agrandar el texto, de 100 % a 200 %.
- Foco visible y sin animaciones si el sistema pide reducir el movimiento.
- Colores con contraste calculado (tabla en el [sistema de diseño](design-system/README.md)).
- Audio con pausar y repetir.
- Hoja para imprimir en blanco y negro.

**No probado:** no se ha probado con un lector de pantalla real, ni con personas del público al que va dirigido.

## Seguridad

- No pide datos a quien visita: solo se escoge uno de tres ejemplos.
- La API solo entrega consultas aprobadas. Generar y aprobar no tienen dirección en internet.
- Los audios se entregan a quien tenga su dirección exacta, incluidos los de versiones pendientes o anteriores. Esa dirección lleva un código largo y los archivos no se pueden listar.
- Los dos almacenes de S3 están cerrados al público y cifrados; solo CloudFront los lee.
- Cada función tiene solo los permisos que usa.
- La API tiene un límite de frecuencia (10 pedidos por segundo, con picos de 20). Es un límite total, no por persona.

## Costos

- No hay servidores ni bases de datos que cobren por hora. El cobro depende del uso y del espacio guardado.
- Bedrock y Polly se usan al generar una consulta, no al visitarla.
- CloudFront guarda la respuesta de la consulta durante 30 segundos para repetir menos trabajo.
- Hay un aviso por correo sobre un presupuesto de 10 USD al mes: al pasar el 50 % de gasto real y si el pronóstico supera el 100 %. **Es un aviso, no un tope:** no detiene el gasto.

## Probar en su computador

No necesita cuenta de AWS. Necesita Node.js (probado con la versión 22).

```bash
cd web
npm ci
npm run dev
```

Abra la dirección que aparece en la pantalla. En este modo se usan datos de ejemplo escritos a mano y, como no hay audios grabados, se escucha la voz del navegador.

## Desplegar en su cuenta de AWS

> Revise el resultado de cada comando antes de seguir. La [guía de revisión](docs/revision-y-publicacion.md) advierte que sus comandos solo se ensayaron en el computador, no contra AWS.

Necesita AWS CLI, AWS SAM CLI, Python 3.14, Node.js y acceso al modelo en Amazon Bedrock en una región de Estados Unidos (los ejemplos usan `us-east-1`).

Cambie lo que está entre `< >`.

**1. Crear los recursos**

```bash
sam build
sam deploy --guided --profile <su-perfil> --region us-east-1 --parameter-overrides CorreoAlertas=<su-correo>
```

Responda las preguntas de SAM: pedirá el nombre del paquete de recursos (el "stack"), permiso para crear permisos de IAM y confirmar que la consulta es pública sin contraseña. Después, **confirme el correo que envía AWS** para recibir las alarmas.

**2. Publicar la página**

```bash
cd web
npm ci
npm run build
cd ..
sam list stack-outputs --stack-name <nombre-del-stack> --profile <su-perfil> --region us-east-1
python infra/publicar.py <BucketSitio> <Distribucion> --perfil <su-perfil> --region us-east-1
```

`<BucketSitio>` y `<Distribucion>` son dos de los valores que muestra el comando anterior.

**3. Generar, revisar y aprobar las consultas**

Recién desplegada, la página no muestra ninguna consulta. Siga la [guía de revisión y publicación](docs/revision-y-publicacion.md) para cada uno de los tres ejemplos.

**Borrar todo**

Borra la página, los audios y las consultas, sin vuelta atrás. Si quiere conservarlas, haga antes la [copia de seguridad](docs/revision-y-publicacion.md#4-copia-de-seguridad).

Primero se vacían los dos almacenes de S3 y luego se elimina el stack.

```bash
aws cloudformation describe-stack-resource --stack-name <nombre-del-stack> --logical-resource-id BucketSitio --query StackResourceDetail.PhysicalResourceId --output text --profile <su-perfil> --region us-east-1
aws cloudformation describe-stack-resource --stack-name <nombre-del-stack> --logical-resource-id BucketAudios --query StackResourceDetail.PhysicalResourceId --output text --profile <su-perfil> --region us-east-1

aws s3 rm s3://<bucket-del-sitio> --recursive --profile <su-perfil> --region us-east-1
aws s3 rm s3://<bucket-de-audios> --recursive --profile <su-perfil> --region us-east-1

sam delete --stack-name <nombre-del-stack> --profile <su-perfil> --region us-east-1
```

## Pruebas

Las pruebas no llaman a AWS. Desde la carpeta principal:

```bash
python -m pip install pytest pyyaml boto3
python -m pytest backend/tests infra/tests
```

```bash
cd web
npm ci
npm test
```

Cubren las funciones, la plantilla de AWS, el script de publicación y las pantallas.

## Datos

Los tres ejemplos (presión arterial, diabetes tipo 2 e infección respiratoria) son **inventados**. Ninguno corresponde a una persona real.

Usan un formato **FHIR simplificado** (FHIR es un estándar para intercambiar datos de salud). **No cumple los perfiles oficiales** y **no se conecta a ningún sistema de salud**. Están en [`backend/src/datos/`](backend/src/datos/).

## Límites conocidos

- Solo funciona con los tres ejemplos. **Subir documentos propios quedó fuera a propósito:** los datos de salud necesitan protecciones que esta demostración no tiene.
- La tabla de abreviaturas es corta (ocho entradas): una abreviatura que no esté ahí queda sin traducir.
- Solo está en español, y el número de emergencias (123) es el de Colombia.
- Si falta un audio grabado, la página usa la voz del navegador, que cambia según el equipo.
- La revisión de cada texto depende de una persona.

## Siguientes pasos

- Probar con lector de pantalla y con personas mayores o con baja visión.
- Recibir el resumen desde un sistema de salud, con las protecciones necesarias.
- Otros idiomas, incluidas lenguas indígenas, revisados por hablantes.
- Recordatorios de medicamentos y citas.

## Licencia

Código bajo licencia [MIT](LICENSE). La tipografía Atkinson Hyperlegible Next tiene su propia [licencia OFL](web/src/compartido/estilos/OFL.txt).
