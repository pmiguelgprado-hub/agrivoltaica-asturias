# DESIGN.md

Fuente de verdad de tokens: `app/ui/theme.py` (única capa de estilo; las vistas no
definen colores propios). Identidad (nombre, mitades del wordmark): `app/core/marca.py`.

## Marca

- Nombre: **PrauSolar** (junto). Wordmark dos tonos: "Prau" claro + "Solar" ámbar,
  Space Grotesk 700, en la cabecera del panel lateral (pseudos ::before/::after con
  `order` sobre `stSidebarHeader`).
- Tagline: "Sol y pasto en la misma finca".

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

Panel lateral (cabina, `[theme.sidebar]` en config.toml): fondo pino `#0e2b1f`,
superficies `#1b4433`, texto `#dcebe2`, control activo `#4fc48f`, nav activa con barra
ámbar `#eda73f`. El lienzo principal sigue claro (la app se usa de día, en cocina u
oficina de cooperativa, a menudo en pantallas viejas con brillo alto); el contraste
oscuro/claro separa "mis datos" (izquierda) de "los resultados" (derecha).

## Typography

- IBM Plex Sans (400/500/600/700) para todo el cuerpo.
- **Space Grotesk (500/700) solo display**: wordmark, títulos de ventana (.pagetitle)
  y valores de KPI (.kpi-v). Da carácter técnico-energético sin tocar la lectura.
- Escala contenida (producto): KPI hero 2.25rem, KPI 1.85rem, título ventana 1.65rem,
  sección 1.0rem/600, cuerpo .95rem, notas .75-.88rem. Numerales tabulares en datos.

## Layout

- `block-container` max 1180px. Sidebar = escenario global agrupado en expanders:
  Ubicación / Granja / Sistema solar / Precios y ayudas / **Ajuste fino** (CAPEX base,
  horizonte, degradación — cerrado por defecto; el que no lo toca no lo ve).
- Una gráfica protagonista por ventana, ancho completo; secundarias en 2 columnas.
- KPI tiles en fila (5 hero en Resumen, 3-4 en ventanas profundas); labels reservan
  2 líneas para que los valores de una fila queden a la misma altura.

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
