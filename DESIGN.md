# DESIGN.md

Fuente de verdad de tokens: `app/ui/theme.py` (única capa de estilo; las vistas no
definen colores propios). Identidad (nombre, mitades del wordmark): `app/core/marca.py`.

## Marca

- Nombre: **CERA** (Comunidades Energéticas Rurales Agroganaderas). Wordmark en la
  cabecera de navegación superior: pseudo `::before` sobre `stToolbar`, Space Grotesk
  700 verde. En la portada, dos tonos "CE" verde + "RA" ámbar (`.hero-brand`).
- Tagline: "Sol, pasto y energía compartida". Subtítulo = el acrónimo desarrollado.

## Color

| Token | Hex | Uso |
|---|---|---|
| VERDE | #15734a | brand primario, acciones, protagonismo |
| VERDE2 | #2e9e6b | energía / positivo (barras, donuts) |
| MUSGO | #eaf3ee | tinte de superficie destacada (veredicto) |
| TEAL | #2b7a78 | secundario frío (consumo, mercado) |
| SOL | #d98a26 | acento solar, MUY puntual (generación, payback) |
| PIZARRA | #1c2a30 | texto principal |
| GRIS | #5c6b71 | texto secundario |
| LINEA | #e3e9e7 | bordes |
| GRIS_CLARO | #eef2f0 | fondos neutros de gráfica |

Cabecera de navegación superior (`stHeader`): blanco translúcido con blur y borde
inferior LINEA; página activa con subrayado ámbar (`inset box-shadow`). El lienzo
principal sigue claro (la app se usa de día, en cocina u oficina de cooperativa, a
menudo en pantallas viejas con brillo alto). Ya no hay panel lateral: los datos del
usuario viven en la barra horizontal "Tus datos" (chips píldora `stPopover`), como la
fila de filtros de un SaaS.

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

## Prohibido

- Emojis e imágenes. Em dashes en copy de UI.
- Colores hardcodeados en vistas (siempre tokens de theme.py).
- Texto interno del proyecto (beca, fuentes pendientes, jerga de handoff) visible al usuario.
- **Ilustraciones de animales/ganado**, ni geométricas ni de línea (incidente real: silueta
  de vaca en `croquis.py`, retirada en It-17). Por defecto no hay imágenes en absoluto (todo
  a código: gradientes, SVG técnico); si hace falta representar ganado, texto o una foto
  real de LUGAR con licencia documentada en `docs/LICENSES.md` (nunca de producto/animales,
  nunca stock genérico), vía `theme.foto_b64()` sin red en tiempo de ejecución.
