# Tu consulta, paso a paso: design system

Demostración con datos inventados. No es una indicación médica.

## Cómo abrirlo
Descomprima el .zip completo y haga doble clic en `index.html`. No hay que instalar nada ni tener internet.

| Archivo | Contenido |
|---|---|
| `index.html` | Índice: cada pantalla en ancho de celular y de computador |
| `tokens.css` | Todas las variables |
| `tokens-tailwind.css` | Opcional: los mismos valores como tema de Tailwind v4 para el proyecto Vue |
| `css/componentes.css` | Estilos de los componentes |
| `componentes.html` | Componentes con sus estados |
| `pantallas/` | Elegir, entender, actuar, alarmas, recordar, carga y error. Cada archivo se adapta a celular y computador |
| `hoja-impresa.html` | Hoja para carta o A4, en blanco y negro |
| `js/app.js` | Opcional: tamaño de texto, lectura en voz alta e impresión |
| `fuentes/OFL.txt` | Licencia de Atkinson Hyperlegible Next |

## Reglas de uso
**Color**
- Fondo blanco y colores plenos; sin tintes pastel. El gris neutro queda solo para lo deshabilitado y la carga.
- El rojo es exclusivo de alarmas y errores. Toda alarma lleva icono, encabezado con palabras y borde.
- Nada se comunica solo con color.

**Texto**
- Mínimo 18 px (`--text-base`) en pantalla, medido en rem. Ampliable a 200 %.
- Frases cortas, sin tecnicismos, tratando a la persona de «usted».

**Interacción**
- Una tarea por pantalla. Un solo botón primario.
- Zonas táctiles de 48 px como mínimo; botones de acción de 56 px.
- Foco visible: anillo de 4 px separado 3 px. No se quita.
- Con «reducir movimiento» no hay transiciones.
- El audio nunca empieza solo.
- Las señales de alarma se muestran todas juntas, sin paginar.

**Impresión**
- Negro sobre blanco. La hoja repite el aviso de demostración.

## Contrastes (WCAG 2.2)
Texto:

| Uso | Texto y fondo | Contraste | Nivel |
|---|---|---|---|
| Texto principal | `#12262B` sobre `#FFFFFF` | 15.70:1 | AAA |
| Texto secundario | `#2F454B` sobre `#FFFFFF` | 10.13:1 | AAA |
| Botón primario | `#FFFFFF` sobre `#0B5563` | 8.42:1 | AAA |
| Botón hover | `#FFFFFF` sobre `#08424E` | 11.05:1 | AAA |
| Botón activo | `#FFFFFF` sobre `#052F38` | 14.28:1 | AAA |
| Enlace y botón secundario | `#0B5563` sobre `#FFFFFF` | 8.42:1 | AAA |
| Alarma: encabezado y botón | `#FFFFFF` sobre `#86140F` | 9.90:1 | AAA |
| Alarma: título sobre blanco | `#86140F` sobre `#FFFFFF` | 9.90:1 | AAA |
| Aviso de demostración | `#FFFFFF` sobre `#4D3500` | 11.51:1 | AAA |
| Paso listo | `#FFFFFF` sobre `#17502D` | 9.45:1 | AAA |
| Deshabilitado | `#474747` sobre `#EBEBEB` | 7.79:1 | AAA |

El texto principal cumple AAA.

Elementos que no son texto:

| Uso | Color y fondo | Contraste | Requisito |
|---|---|---|---|
| Borde de control | `#5F767C` sobre `#FFFFFF` | 4.81:1 | mínimo 3:1 |
| Anillo de foco | `#1D46C8` sobre `#FFFFFF` | 7.60:1 | mínimo 3:1 |

`--color-borde-suave` es decorativo y no se usa como única señal de un control.

## Pendiente antes de usarlo con pacientes
- Un profesional de salud debe validar los textos clínicos y las señales de alarma.
- El número 123 supone que se usa en Colombia.
- Probar con lector de pantalla y con personas usuarias. Las revisiones automáticas no lo reemplazan.
- Solo la consulta de presión arterial tiene contenido; «Actuar» muestra el primer medicamento como patrón.
