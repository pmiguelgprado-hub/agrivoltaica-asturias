# DESIGN.md

Fuente de verdad de tokens: `app/ui/theme.py` (única capa de estilo; las vistas no
definen colores propios). Identidad (nombre, mitades del wordmark): `app/core/marca.py`.

## Marca

- Nombre: **CERA** (Comunidades Energéticas Rurales Agroganaderas). Wordmark en la
  cabecera de navegación superior: pseudo `::before` sobre `stToolbar`, Space Grotesk
  700 verde. En la portada, dos tonos "CE" verde + "RA" ámbar (`.hero-brand`).
- Tagline: "Sol, pasto y energía compartida". Subtítulo = el acrónimo desarrollado.

## Color

Paleta institucional (2026-07-06): verde de la **Fundación Caja Rural de Asturias**
+ azul y dorado de la **bandera de Asturias** (cruz dorada sobre azul), en vez de un
verde genérico "renovable". Fuente: hex extraídos de cajaruraldeasturias.com/
fundacioncajaruraldeasturias.com (verde `#01603d`) y de la bandera oficial de
Asturias (dorado de la cruz).

| Token | Hex | Uso |
|---|---|---|
| VERDE | #01603d | brand primario — verde institucional FCR Asturias |
| VERDE2 | #3d8f63 | energía / positivo (barras, donuts) |
| MUSGO | #e7f1ec | tinte de superficie destacada (veredicto) |
| TEAL | #2f5f8a | secundario frío — azul de la bandera de Asturias, atenuado |
| SOL | #c9960f | acento dorado — cruz de Asturias / amarillo corporativo FCR |
| PIZARRA | #1c2a30 | texto principal |
| GRIS | #5c6b71 | texto secundario |
| LINEA | #e3e9e7 | bordes |
| GRIS_CLARO | #eef2f0 | fondos neutros de gráfica |

Tokens duplicados a mano en 3 sitios (mantener en sync si se retinta de nuevo):
`app/ui/theme.py` (paleta completa + CSS), `app/core/marca.py` (subset para el
informe imprimible, que no puede importar theme por la separación core/UI),
`app/core/legal.py` (hex sueltos en `ESTADOS`, comentados con su origen).

Cabecera de navegación superior (`stHeader`): blanco translúcido con blur y borde
inferior LINEA; página activa con subrayado dorado (`inset box-shadow`). El lienzo
principal sigue claro (la app se usa de día, en cocina u oficina de cooperativa, a
menudo en pantallas viejas con brillo alto), pero ya no es blanco plano: todas las
ventanas interiores llevan una veladura radial muy tenue verde+azul (`[data-testid=
"stMain"]`), la portada sube la intensidad con su propio degradado cálido. Ya no hay
panel lateral: los datos del usuario viven en la barra horizontal "Tus datos" (chips
píldora `stPopover`) dentro de una banda con marco y tinte suave, como la fila de
filtros de un SaaS — ya no flota sobre blanco.

**Profundidad (2026-07-06)**: las gráficas Plotly (`[data-testid="stPlotlyChart"]`)
llevan tarjeta (fondo blanco, borde LINEA, radio, sombra) para no flotar sobre el
fondo — mismo lenguaje visual que los KPI. Sin padding propio: el margin interno de
`PLOT` (charts.py) ya da aire; añadir padding en la tarjeta recorta títulos/anotaciones
del propio Plotly. Los separadores (`st.divider()`) desvanecen en vez de cortar en seco.

## Typography

- IBM Plex Sans (400/500/600/700) para todo el cuerpo.
- **Space Grotesk (500/700) solo display**: wordmark, títulos de ventana (.pagetitle)
  y valores de KPI (.kpi-v). Da carácter técnico-energético sin tocar la lectura.
- Escala contenida (producto): KPI hero 2.25rem, KPI 1.85rem, título ventana 1.65rem,
  sección 1.0rem/600, cuerpo .95rem, notas .75-.88rem. Numerales tabulares en datos.

## Layout

- Navegación **superior horizontal** (`st.navigation(position="top")`): Inicio ·
  Resumen · Estudio ▾ (Recurso, Economía, Doble uso, Comparar) · Comunidad ▾
  (Cartera, Cuadro de mando) · Informe ▾. Los testids reales del top-nav son
  `stTopNavLink`/`stTopNavSection`; el wrapper de la fila es `.rc-overflow`
  (los `stTopNavLinkContainer` son uno POR enlace).
- `block-container` max 1180px, `padding-top` 4.4rem (deja sitio a la cabecera fija).
- Barra "Tus datos" = escenario global en popovers píldora: Ubicación / Granja /
  Sistema solar / Precios y ayudas / **Ajuste fino** / Compartir. Corre en todas las
  páginas menos la portada; el escenario vigente se vuelca a
  `st.session_state["_escenario_url"]` para sobrevivir a la portada (sin barra, los
  widgets se descartan).
- Una gráfica protagonista por ventana, ancho completo; secundarias en 2 columnas.
- KPI tiles en fila (5 hero en Resumen, 3-4 en ventanas profundas, 6 en Cuadro de
  mando); labels reservan 2 líneas para que los valores queden a la misma altura.
- Cuadro de mando = gramática Power BI: fila de segmentadores (st.pills multi),
  banda de KPI, gráficas que responden al filtro (barras por granja coloreadas por
  fase, donut de potencia por fase, dispersión retorno-inversión).

## Principios de web real (síntesis de referencia, 2026-07-06)

Destilado de estudiar cómo diseñan webs los profesionales que construyen con IA
(vídeos: Apex Studio "Premium Websites in Lovable"; Payton Clark Smith "7 Minutes";
Tuncay "AI design workflow"; Ming×Liam Ottley "Gemini 3 websites"):

- **Jerarquía visual, no patrón F**: lo más importante, lo más grande y lo más negrita;
  el resto baja el volumen. CTA sólido de alto contraste (nunca ghost buttons).
- **60/30/10**: ~60 % neutros (blanco/crema), ~30 % marca (verde), ~10 % acento (ámbar,
  solo CTAs y protagonismo).
- **El hero es el 50 % del esfuerzo**: titular display con frase-acento, subtítulo
  corto, CTA primario + secundario, y la "demo" del producto debajo.
- **Secciones con nombre propio** (hero → prueba social/datos → features → demo →
  fuentes/FAQ → footer) en vez de texto plano corrido.
- **Animación sutil con propósito**: fade-up de entrada, micro-interacciones al cursor,
  nada flashy; consistente con el tono de marca.
- **Referencia visual + sistema de diseño escrito** antes de construir; la IA cocina,
  tú das los ingredientes (colores, fuente, layout, vocabulario: bento/split/flat).

## Components

- `kpi()` tile: etiqueta uppercase pequeña + valor grande + unidad; hover con lift de
  2px y sombra tintada de verde (transición 200ms).
- `sech()/subc()`: título de sección + nota gris.
- `verdict`: caja MUSGO con la frase-resumen accesible.
- `croquis.pergola_svg()`: sección técnica de la pérgola dibujada a código (Doble uso).
  Siempre envuelto en un `<div>` (`.croq-tec` hoja de plano, `.croq` escena portada):
  un `<svg>` desnudo rompe el parser markdown de Streamlit.
- Tabla A/B `.cmp` (Comparar): valores display tabulares + pill `.delta`
  mejor/peor/igual; siempre dentro de `.cmp-wrap` (scroll horizontal en móvil).
- Gráficas Plotly con layout compartido `PLOT` (fondo blanco, Plex, márgenes cortos,
  `separators=",."` = decimales españoles).

## Motion

Solo micro-respuesta al cursor en cards (transform+shadow); nada más (Streamlit
rerenderiza). Las transiciones de Plotly por defecto.

## Fotografía (excepción puntual, 2026-07-08)

Regla por defecto: sin imágenes — todo dibujado a código (gradientes, grano SVG,
`croquis.pergola_svg()`). Única excepción: **una** foto real por ventana como mucho,
de lugar (no de producto), con licencia Unsplash/Pexels documentada en
`docs/LICENSES.md`, embebida como data URI vía `theme.foto_b64()` (sin depender de
CDN externo en tiempo de ejecución). Nunca stock genérico — el criterio es el mismo
que en una web de energía seria (Iberdrola/Naturgy/Ørsted): lugar real, identificable,
con crédito. La ilustración de línea (`croquis.pergola_svg()`) sigue siendo código, no
foto — explica el mecanismo del producto; la foto da autenticidad de lugar. No mezclar
los dos papeles en la misma pieza.

**Sin animales dibujados (decisión firme, 2026-07-09, no reabrir sin pedirlo Pablo
explícitamente).** El croquis tuvo vacas en dos versiones (primitivas geométricas,
después un icono de cápsulas más cuidado) y las dos veces Pablo las rechazó por
infantiles/poco profesionales. La versión actual de `pergola_svg()` NO dibuja ganado:
el texto de la leyenda ("el pasto sigue debajo: pasan las vacas y el tractor") ya
comunica la idea sin el riesgo de un dibujo que no acierte el tono. Cualquier iteración
que reintroduzca un animal dibujado — aunque sea "más profesional" — está incumpliendo
una decisión ya tomada dos veces, no proponiendo una mejora.

## Inicio (portada) — estructura 2026-07-09

Landing de producto, no bloque de texto suelto: gramática de una web de energía seria
(referencia externa estudiada: Oppidum Energía, comunidades-energeticas), adaptada a la
identidad de CERA, nunca copiada literal (paleta/tipografía propias, sin su naranja ni
su zigzag, sin fotos de stock de gente). Secciones, en orden:

1. **Hero en dos columnas** (`.hero-grid`): texto + `.hero-visual` (la demo de la
   pérgola sobre un círculo `MUSGO` de fondo — el "producto real" hace de foto de
   producto). Titular con `.mark` (subrayado tipo rotulador en `SOL`, no amarillo
   genérico) sobre una palabra clave del tagline.
2. **`.photo-band`**: foto real de lugar (ver Fotografía arriba).
3. **`.preset-row`**: 3 tarjetas de granja tipo con cifras reales del núcleo.
4. **Bandas alternas blanco/`.band-mint`** (`.band`): beneficios (`.benef-grid`, 4
   iconos de línea propios en `inicio.py`, sin fuente de iconos externa), concejos
   verificados (`.concejo-chip`), servicios (`.serv-grid` 3 columnas numeradas), FAQ
   (`.faq-item` — `<details>/<summary>` nativo, cero JS, 6 preguntas reales sin
   afirmaciones inventadas), cita-manifiesto (`.manif` — declarativa, sin testimonio
   inventado: CERA no tiene usuarios reales todavía, fabricar uno sería deshonesto
   ante un jurado).

Patrones de Oppidum deliberadamente NO trasladados: sección de blog (CERA no tiene
contenido editorial — no fabricar), testimonios de clientes (no existen, no inventar),
redes sociales en el footer (no existen, no inventar enlaces).

## Prohibido

- Emojis. Stock genérico o imágenes de producto (solo lugar real, ver arriba).
  Em dashes en copy de UI.
- Colores hardcodeados en vistas (siempre tokens de theme.py).
- Texto interno del proyecto (beca, fuentes pendientes, jerga de handoff) visible al usuario.
- **Animales dibujados** (vacas u otro ganado ilustrado) en cualquier parte de la UI —
  decisión firme, rechazada dos veces por Pablo, ver "Sin animales dibujados" arriba.
- Testimonios, reseñas o cifras de uso fabricadas — CERA no tiene usuarios reales
  todavía; no simular que los tiene.
