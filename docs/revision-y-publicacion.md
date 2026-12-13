# Revisión y publicación de las consultas

"Tu consulta, paso a paso" es una demostración con datos inventados. Esta guía explica cómo preparar una consulta, revisarla, publicarla y guardar una copia.

> **Aviso: los bloques de PowerShell de esta guía, tal como están escritos, no se han ejecutado contra AWS.** Se ensayaron en el computador, con un servidor de prueba que imita las respuestas. El 12-12-2026 sí se desplegó, se generó, se aprobó, se copió y se restauró en AWS, con comandos equivalentes desde Git Bash. Revise cada resultado antes de seguir.

Hay tres consultas:

| Nombre que se usa en los comandos | Tema |
|---|---|
| `presion-arterial` | Presión arterial |
| `diabetes-tipo-2` | Diabetes tipo 2 |
| `infeccion-respiratoria` | Infección respiratoria |

## 1. Cómo funciona

Es como una revista: primero se arma un borrador, alguien lo lee, y solo entonces se imprime.

1. **Generar.** Se prepara la explicación y sus audios. La consulta queda **pendiente**: los pacientes todavía no la ven.
2. **Revisar.** Una persona lee los textos y escucha los audios.
3. **Aprobar.** Se publica **solo la versión que se revisó**. Cada versión tiene un código (la "versión"). Si el código no coincide con el guardado, no se publica nada.

Solo la explicación la redacta la IA (Amazon Bedrock) o una persona (origen `manual`). Los medicamentos, horarios, cuidados, exámenes, alarmas, cita y preguntas se copian del documento, con las abreviaturas traducidas mediante una tabla fija.

> **Cuidado: generar de nuevo retira la consulta.**
> Si genera otra vez una consulta ya publicada, los pacientes dejan de verla hasta que la apruebe de nuevo. Es intencional: nada se muestra sin revisión. Pasa incluso si el texto sale igual.

**Regla: no vuelva a generar después de aprobar, salvo para corregir algo, y guarde una copia antes** (sección 4).

## 2. Lista de revisión

**El filtro automático no sabe si una frase es verdadera.** Revisa cosas de forma: cantidad y largo de las frases, palabras de consejo o de medicamentos y cifras que no estén en las observaciones del documento. En una prueba con el caso de presión arterial, el filtro **aceptó** "Su presión está baja", "Hoy hubo señales de urgencia" y "Usted no tiene presión alta". Las tres dicen lo contrario del documento. **La revisión de una persona es el control real**, y aun así conviene leer con calma: la IA puede equivocarse.

El documento de cada consulta está en `backend/src/datos/<nombre-de-la-consulta>.json`.

### Cómo leer el documento

El documento está escrito en formato técnico, así que no se ve igual que la consulta. Estas diferencias son correctas.

**Abreviaturas** (el sistema las traduce con esta tabla fija):

| En el documento | En la consulta |
|---|---|
| `tab` | tableta |
| `c/6h` | cada 6 horas |
| `c/8h` | cada 8 horas |
| `c/12h` | cada 12 horas |
| `VO` | por vía oral |
| `HTA` | presión alta |
| `DM2` | diabetes tipo 2 |
| `IRA` | infección respiratoria |

**La cita** (`start`): `2027-01-12T09:30:00-05:00` quiere decir año 2027, mes 01 (enero), día 12, a las 9:30. La hora va de 0 a 23: `14:00` son las 2 de la tarde. El `-05:00` es la zona horaria y no cambia la hora. El día de la semana no está en el documento: compruébelo en un calendario.

**Dónde está cada cosa:**

| En la consulta | En el documento |
|---|---|
| Explicación | `Condition` y `Observation` |
| Título | `title` |
| Nombre y edad del paciente | `Patient` |
| Nombre del medicamento | `medicationCodeableConcept` |
| Para qué es | `reasonCode` |
| Cuánto | `doseText` |
| A qué hora | `timingText` |
| Cada cuánto | `frequencyText` |
| Cuidados y exámenes | `activity` |
| Alarmas | `alarmas` |
| Preguntas | `preguntas` |
| Cita | `Appointment` |

Algunos textos aparecen en la consulta con la primera letra en mayúscula.

### La lista

Copie esta lista para **cada consulta**, antes de aprobarla:

Consulta: ______________  Versión revisada: ______________  Fecha: ______________

**La explicación**
- [ ] Cada frase está respaldada por el documento.
- [ ] No falta ningún dato del diagnóstico ni de las observaciones.
- [ ] No hay un "no" de más o de menos que cambie el sentido.
- [ ] No se agregaron diagnósticos ni promesas.
- [ ] No hay consejos, órdenes ni recomendaciones.
- [ ] Las cifras son iguales a las del documento.

**Lo copiado del documento** ("igual" quiere decir que dice lo mismo, con las abreviaturas traducidas)
- [ ] El título, el nombre del paciente y la edad son iguales.
- [ ] Medicamentos: nombre, para qué es, cuánto y cada cuánto son iguales.
- [ ] Los horarios son iguales.
- [ ] Las señales de alarma son iguales y están todas.
- [ ] La cita (fecha, hora y motivo) es igual.
- [ ] Los cuidados, exámenes y preguntas son iguales.

**Los audios**
- [ ] Existen todos: ninguno aparece vacío (`null`).
- [ ] Escuché cada uno **completo**.
- [ ] Dicen lo mismo que el texto.

Si una casilla no se puede marcar, **no apruebe**.

Los audios agregan algunas frases fijas, y eso es normal:

- Los de medicamentos (`actuar-1`, `actuar-2`...) dicen "Cuánto", "A qué hora" y "Cada cuánto". El último también lee los cuidados y exámenes, anunciados con "Sus cuidados" y "Sus exámenes".
- El de alarmas empieza con "Llame al uno, dos, tres si le pasa cualquiera de estas cosas" y anuncia cada una: "Primera señal", "Segunda señal"... El número se escribe en palabras para que no se lea "ciento veintitrés"; en pantalla sigue "123".
- El de recordar lee la cita, anunciada con "Próxima cita", y luego "Preguntas para el médico".

Si falta un audio, la página usa la voz del navegador sin avisar. Por eso se revisa en los archivos y no solo escuchando la página.

Las explicaciones escritas a mano (`explicaciones-manuales.json`) solo cuentan el diagnóstico y las observaciones, sin prometer resultados. Revíselas con la misma lista. Si alguna frase promete algo ("se puede controlar", "puede mejorar"), **no la apruebe**.

### Cómo corregir un texto

- **Falla una frase de la IA:** genere de nuevo y revise otra vez.
- **Falla un dato copiado o una frase escrita a mano:** corrija el archivo en `backend/src/datos/`. Esos archivos viajan dentro de la función de AWS (Lambda), así que guardarlos en su computador no basta: **vuelva a desplegar** (publicar el cambio en AWS), y después genere, revise y apruebe.

Si la consulta ya estaba publicada, guarde una copia antes (sección 4). Cuando apruebe la corrección, haga una copia nueva.

## 3. Comandos para generar y aprobar

### Preparar la ventana (una vez cada vez que abra PowerShell)

Use **PowerShell 7.4 o más nuevo** (el programa `pwsh`; solo se ensayó con la 7.7). No use "Windows PowerShell" 5.1: guarda los archivos en otro formato y la restauración falla. Para saber cuál tiene abierto, escriba `$PSVersionTable.PSVersion`.

Primero ponga su perfil de la CLI de AWS (el nombre con el que inicia sesión). Cambie `<su-perfil>`; los demás comandos usan esta variable:

```powershell
$perfil = "<su-perfil>"
```

Cambie `<nombre-del-stack>` por el nombre real (el "stack" es el paquete de recursos del proyecto en AWS). Si no lo sabe, este comando lo busca:

```powershell
aws cloudformation describe-stacks --query "Stacks[?contains(to_string(Description), 'Tu consulta')].StackName" --output text --profile $perfil --region us-east-1
```

```powershell
# Carpeta de trabajo, fuera del repositorio
New-Item -ItemType Directory -Force "$HOME\consultas-trabajo" | Out-Null
Set-Location "$HOME\consultas-trabajo"

# Para que las tildes se guarden y se lean bien
$env:AWS_CLI_FILE_ENCODING = "UTF-8"
$env:AWS_CLI_OUTPUT_ENCODING = "UTF-8"
[Console]::OutputEncoding = [Text.UTF8Encoding]::new()

$stack = "<nombre-del-stack>"
$generar = aws cloudformation describe-stacks --stack-name $stack --query "Stacks[0].Outputs[?OutputKey=='FuncionGenerar'].OutputValue" --output text --profile $perfil --region us-east-1
$aprobar = aws cloudformation describe-stacks --stack-name $stack --query "Stacks[0].Outputs[?OutputKey=='FuncionAprobar'].OutputValue" --output text --profile $perfil --region us-east-1
$sitio = aws cloudformation describe-stacks --stack-name $stack --query "Stacks[0].Outputs[?OutputKey=='UrlSitio'].OutputValue" --output text --profile $perfil --region us-east-1

# Deben aparecer tres valores
$generar; $aprobar; $sitio
```

Si dice que la sesión venció: `aws login --profile $perfil`.

### Generar

> **Recuerde:** si la consulta ya está publicada, generar la **retira** hasta que la apruebe otra vez. Guarde una copia antes (sección 4).

Elija la consulta y el origen: `bedrock` (la redacta la IA) o `manual` (texto escrito a mano).

El pedido va en un archivo, para no pelear con las comillas en PowerShell.

```powershell
$id = "presion-arterial"
$origen = "bedrock"

[IO.File]::WriteAllText("$PWD\evento.json", (@{ id = $id; origen = $origen } | ConvertTo-Json -Compress))

# Borra la respuesta anterior, para no confundirla con la nueva
Remove-Item "generada-$id.json" -ErrorAction SilentlyContinue

aws lambda invoke --function-name $generar --cli-binary-format raw-in-base64-out --cli-read-timeout 90 --payload file://evento.json --profile $perfil --region us-east-1 "generada-$id.json"
```

El archivo `evento.json` tiene la forma `{"id": "...", "origen": "..."}`.

> **Muy importante:** hay dos señales de fallo, al generar y al aprobar:
> - `FunctionError` en la pantalla: **falló**, aunque el comando parezca terminar bien. El archivo de respuesta dice el motivo.
> - Una línea que empieza con `aws: [ERROR]` (por ejemplo, sesión vencida): el pedido **no se completó**. Si no se creó el archivo de respuesta, no hay nada nuevo.
>
> Los errores de la función también envían un correo de alarma, pero solo si alguien confirmó la suscripción (AWS manda un correo para confirmarla).

### Leer y escuchar lo que quedó pendiente

La página web solo muestra lo aprobado. Lo pendiente se revisa así:

```powershell
$r = Get-Content "generada-$id.json" -Raw -Encoding utf8 | ConvertFrom-Json

# El código de versión (anótelo en la lista de revisión)
$r.version

# La explicación y todo lo demás
$r.consulta.explicacion
$r.consulta | ConvertTo-Json -Depth 6

# Direcciones de los audios: ábralas una por una en el navegador
$a = $r.consulta.audios
@($a.entender) + @($a.actuar) + @($a.alarmas, $a.recordar) | ForEach-Object { if ($_) { "$sitio$_" } else { "FALTA UN AUDIO" } }
```

Si falta un audio, no apruebe. Genere de nuevo.

### Aprobar

Solo cuando **todas** las casillas estén marcadas. Pegue la versión que anotó.

```powershell
$version = "<version-revisada>"

[IO.File]::WriteAllText("$PWD\aprobar.json", (@{ id = $id; version = $version } | ConvertTo-Json -Compress))

Remove-Item "aprobada-$id.json" -ErrorAction SilentlyContinue

aws lambda invoke --function-name $aprobar --cli-binary-format raw-in-base64-out --cli-read-timeout 90 --payload file://aprobar.json --profile $perfil --region us-east-1 "aprobada-$id.json"

Get-Content "aprobada-$id.json" -Encoding utf8
```

El archivo `aprobar.json` tiene la forma `{"id": "...", "version": "..."}`.

- Si salió bien, verá `{"estado": "aprobado"}` y no aparecerá `FunctionError`.
- Si aparece `VersionNoCoincide`, el código no es el que está guardado (está mal copiado o alguien generó de nuevo). No se publicó nada: revise la versión más reciente.

Después, recargue la página. El cambio puede tardar hasta 30 segundos, y una pestaña que ya estaba abierta sigue mostrando lo anterior hasta que la recargue. Lo mismo pasa cuando una consulta se retira.

## 4. Copia de seguridad

Haga la copia **apenas apruebe las tres consultas**. Es como sacarle fotocopia a un documento firmado.

Si abrió una ventana nueva, primero repita "Preparar la ventana" (sección 3).

### Saber el nombre de la tabla

La "tabla" es el archivador donde se guardan las consultas. En el proyecto se llama `Tabla`, pero AWS le pone un nombre más largo.

```powershell
$tabla = aws cloudformation describe-stack-resource --stack-name $stack --logical-resource-id Tabla --query StackResourceDetail.PhysicalResourceId --output text --profile $perfil --region us-east-1
$tabla
```

### Guardar las tres

```powershell
$copias = "$HOME\copias-consultas\$(Get-Date -Format 'yyyy-MM-dd_HH-mm-ss')"
New-Item -ItemType Directory -Force $copias | Out-Null

foreach ($c in "presion-arterial", "diabetes-tipo-2", "infeccion-respiratoria") {
    [IO.File]::WriteAllText("$PWD\clave.json", "{`"id`":{`"S`":`"$c`"}}")
    aws dynamodb get-item --table-name $tabla --key file://clave.json --consistent-read --query Item --output json --profile $perfil --region us-east-1 > "$copias\$c.json"

    $copia = Get-Content "$copias\$c.json" -Raw -Encoding utf8 | ConvertFrom-Json
    "$c -> estado: $($copia.estado.S), versión: $($copia.version.S)"
}
```

Compruebe:

- Las tres dicen `estado: aprobado`. Si una dice `pendiente`, o el estado sale en blanco (copia vacía), **esa copia no sirve**.
- Abra un archivo: debe leerse "presión", no algo como "presiÃ³n" o con signos raros.

Las copias quedan en su carpeta personal, **fuera del repositorio**. No las suba a ningún lado.

**Sobre el formato:** normalmente `get-item` responde `{"Item": {...}}`, como una carta dentro de un sobre, y `put-item` solo acepta la carta. La opción `--query Item` ya la saca del sobre, así que el archivo se puede restaurar tal cual.

### Restaurar

> **Advertencia:** restaurar **reemplaza toda la consulta actual** por la de la copia. **Si corrigió algo después de hacer la copia, esa corrección se pierde.** Además escribe directo en la base de datos, sin pasar por la revisión: los pacientes la ven enseguida. Use **la copia más reciente** que usted ya había aprobado, y no edite el archivo.

Si abrió una ventana nueva, primero repita "Preparar la ventana" (sección 3) y "Saber el nombre de la tabla".

**Primero compare.** Este bloque guarda lo que hay ahora en la tabla y lo muestra junto a la copia. Todavía no cambia nada.

```powershell
# Las carpetas de copias: la última de la lista es la más reciente
Get-ChildItem "$HOME\copias-consultas" -Directory | Sort-Object Name | Select-Object Name

# Elija la consulta y la carpeta de la copia
$id = "presion-arterial"
$archivo = "$HOME\copias-consultas\<carpeta-de-la-copia>\$id.json"

# Copia de lo que hay ahora, por si necesita volver atrás
$antes = "$HOME\copias-consultas\antes-de-restaurar-$id-$(Get-Date -Format 'yyyy-MM-dd_HH-mm-ss').json"
[IO.File]::WriteAllText("$PWD\clave.json", "{`"id`":{`"S`":`"$id`"}}")
aws dynamodb get-item --table-name $tabla --key file://clave.json --consistent-read --query Item --output json --profile $perfil --region us-east-1 > $antes

$actual = Get-Content $antes -Raw -Encoding utf8 | ConvertFrom-Json
$copia = Get-Content $archivo -Raw -Encoding utf8 | ConvertFrom-Json
"En la tabla -> estado: $($actual.estado.S), versión: $($actual.version.S)"
"En la copia -> estado: $($copia.estado.S), versión: $($copia.version.S)"
```

**Deténgase** si la copia no dice `aprobado`, o si alguna línea sale en blanco o aparece `aws: [ERROR]`.

- **Misma versión en las dos líneas y ambas `aprobado`:** no hace falta restaurar.
- **La tabla dice `aprobado` con otra versión:** son aprobaciones distintas. Si la de la tabla es posterior a su copia, restaurar la borra. Siga solo si está seguro.

Si de verdad quiere cambiar lo de la tabla por lo de la copia:

```powershell
aws dynamodb put-item --table-name $tabla --item "file://$archivo" --profile $perfil --region us-east-1
```

Si no aparece ningún error, espere 30 segundos, recargue la página y compruebe la consulta.

### Por qué la copia sigue funcionando

La copia guarda los textos y las **direcciones** de los audios, no los sonidos. Aun así funciona, porque cada versión guarda sus audios en su propia carpeta: `audios/<consulta>/<versión>/`. Generar una versión distinta crea otra carpeta y no borra la anterior.

Esto se comprobó en el código:

- `generar.py` calcula la versión a partir de los textos y los audios, y la usa como nombre de carpeta.
- `audios.py` solo sube archivos; el código no borra ninguno.
- `template.yaml` no tiene reglas que borren audios por antigüedad.

La copia **deja de servir** si alguien borra los audios a mano o si se elimina el stack y se crea otro: para eliminarlo hay que borrar antes los audios, y la copia no los incluye.
