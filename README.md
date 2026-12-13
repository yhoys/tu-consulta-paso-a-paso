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

En el paso **Entender** hay además un desplegable **"Ver el documento original"**, para comparar.

Unas etiquetas dicen de dónde sale cada texto:

- En **Entender**: **"Explicado con IA y revisado por una persona"**, o **"Escrito y revisado por una persona"** si el texto se escribió a mano.
- En **Actuar** (medicamentos, cuidados y exámenes) y en las señales de alarma: **"Copiado de su documento"**.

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
- Un filtro automático busca palabras y terminaciones de una lista fija para rechazar consejos, medicamentos, dosis y cifras ajenas; se le pueden escapar casos.
- **Ese filtro tampoco sabe si una frase es verdadera.** En una prueba aceptó frases que decían lo contrario del documento, como "Su presión está baja" en un caso de presión alta. Por eso una persona lee y escucha todo antes de aprobarlo.
- La página pública solo muestra lo aprobado, y solo la versión exacta que se revisó.

## ¿Por qué no usar un lector de pantalla o pegar el documento en un chat?

Las dos opciones son útiles y este proyecto no las reemplaza. La diferencia está en lo que cada una asegura.

- **Un lector de pantalla** lee lo que está escrito. No está pensado para explicar qué quiere decir una consulta ni para ordenar qué hacer primero.
- **Un chat de IA** puede explicar casi cualquier documento, algo que esta demostración no hace (solo tiene tres ejemplos). Pero hay que saber qué pedirle, y su respuesta llega sin que nadie la revise: podría cambiar una dosis o un horario al reescribirlos.
- **Aquí** los datos delicados no se reescriben con IA, la explicación la revisa una persona antes de publicarse y el recorrido es siempre el mismo, sin tener que escribir nada.

Esto no garantiza que no haya errores: el documento original puede tenerlos, y quien revisa también se puede equivocar.

## Arquitectura en AWS

<img src="docs/figuras/arquitectura.svg" width="830" alt="Diagrama de arquitectura en dos partes. 1, preparar la consulta (una sola vez): la función Lambda generar lee un documento, que es un resumen de ejemplo, copia los medicamentos y las alarmas, y llama en este orden a Amazon Bedrock (paso 1, explica solo el diagnóstico y las observaciones), Amazon Polly (paso 2, graba los audios), Amazon S3 (paso 3, guarda los audios) y DynamoDB (paso 4, la consulta queda pendiente). Después una persona lee, escucha y aprueba (paso 5) con la función Lambda aprobar, que marca la consulta como aprobada en DynamoDB (paso 6). 2, cuando el paciente la abre: el paciente entra por CloudFront, que entrega la página desde un almacén de Amazon S3 y los audios desde el almacén de audios, y pasa el pedido de la consulta a API Gateway, que llama a la función Lambda consultar; esta lee DynamoDB y entrega solo lo aprobado. Aparte: CloudWatch vigila los errores y avisa por correo con Amazon SNS, y AWS Budgets vigila el gasto.">

La parte 1 la hace el dueño de la demostración antes de publicar. La parte 2 es lo que pasa cuando alguien visita la página: ahí no se llama a Bedrock ni a Polly.

| Servicio | Para qué se usa |
|---|---|
| Amazon CloudFront | Dirección pública con HTTPS para la página, los audios y la consulta |
| Amazon S3 (página) | Almacén privado de la página |
| Amazon S3 (audios) | Almacén privado de los audios |
| Amazon API Gateway | Recibe el pedido de una consulta y limita la frecuencia |
| AWS Lambda: generar | Privada. Prepara la explicación y los audios, y los deja pendientes |
| AWS Lambda: aprobar | Privada. Publica la versión que se revisó |
| AWS Lambda: consultar | Pública. Entrega solo consultas aprobadas |
| Amazon DynamoDB | Guarda cada consulta, su versión y si está pendiente o aprobada |
| Amazon Bedrock | Redacta la explicación en lenguaje sencillo (por defecto, Amazon Nova Lite) |
| Amazon Polly | Crea los audios en español |
| Amazon CloudWatch | Registros durante 7 días y alarmas de errores |
| Amazon SNS | Envía las alarmas por correo |
| AWS Budgets | Avisa sobre el gasto del mes |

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

No necesita cuenta de AWS. Necesita Node.js 22.12 o más nuevo.

```bash
cd web
npm ci
npm run dev
```

Abra la dirección que aparece en la pantalla. En este modo se usan datos de ejemplo escritos a mano y, como no hay audios grabados, se escucha la voz del navegador.

## Desplegar en su cuenta de AWS

> El 12-12-2026 el proyecto se desplegó, y sus consultas se generaron, aprobaron, copiaron y restauraron, con comandos equivalentes desde Git Bash. Los bloques de PowerShell de la [guía de revisión](docs/revision-y-publicacion.md), tal como están escritos, no se han ejecutado contra AWS. Los pasos de borrado no se incluyeron en esa prueba. Revise el resultado de cada comando antes de seguir.

Necesita AWS CLI, AWS SAM CLI, Python 3.14, Node.js 22.12 o más nuevo, PowerShell 7.4 o más nuevo (para la guía de revisión) y acceso al modelo en Amazon Bedrock en una región de Estados Unidos (los ejemplos usan `us-east-1`).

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

Borra la página, los audios y las consultas, sin vuelta atrás. La [copia de seguridad](docs/revision-y-publicacion.md#4-copia-de-seguridad) conserva los textos, **no los audios**.

Primero se vacían los dos almacenes de S3 y luego se elimina el stack.

```bash
aws cloudformation describe-stack-resource --stack-name <nombre-del-stack> --logical-resource-id BucketSitio --query StackResourceDetail.PhysicalResourceId --output text --profile <su-perfil> --region us-east-1
aws cloudformation describe-stack-resource --stack-name <nombre-del-stack> --logical-resource-id BucketAudios --query StackResourceDetail.PhysicalResourceId --output text --profile <su-perfil> --region us-east-1

aws s3 rm s3://<bucket-del-sitio> --recursive --profile <su-perfil> --region us-east-1
aws s3 rm s3://<bucket-de-audios> --recursive --profile <su-perfil> --region us-east-1

sam delete --stack-name <nombre-del-stack> --profile <su-perfil> --region us-east-1
```

`sam deploy --guided` crea además un stack auxiliar, `aws-sam-cli-managed-default`, con su propio bucket, y los pasos anteriores no lo borran. Si ningún otro proyecto lo usa, vacíe ese bucket desde la consola de S3 (botón **Vaciar**) y elimine el stack desde CloudFormation.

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
