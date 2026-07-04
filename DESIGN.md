# DESIGN.md

Fuente de verdad de tokens: `app/ui/theme.py` (única capa de estilo; las vistas no
definen colores propios).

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

Estrategia: Restrained (neutros tintados a verde + acento). Tema claro: la app se usa
de día, en cocina u oficina de cooperativa, a menudo en pantallas viejas con brillo alto.

## Typography

- IBM Plex Sans (400/500/600/700), una sola familia para todo.
- Escala contenida (producto): KPI hero 2.25rem, KPI 1.85rem, título ventana 1.5rem,
  sección 1.0rem/600, cuerpo .95rem, notas .75-.88rem.

## Layout

- `block-container` max 1140px. Sidebar = escenario global (todas las entradas).
- Una gráfica protagonista por ventana, ancho completo; secundarias en 2 columnas.
- KPI tiles en fila (5 hero en Resumen, 3-4 en ventanas profundas).

## Components

- `kpi()` tile: etiqueta uppercase pequeña + valor grande + unidad.
- `sech()/subc()`: título de sección + nota gris.
- `verdict`: caja MUSGO con la frase-resumen accesible.
- Gráficas Plotly con layout compartido `PLOT` (fondo blanco, Plex, márgenes cortos).

## Motion

Ninguna animación propia (Streamlit rerenderiza); las transiciones de Plotly por defecto.

## Prohibido

- Emojis e imágenes. Em dashes en copy de UI.
- Colores hardcodeados en vistas (siempre tokens de theme.py).
- Texto interno del proyecto (beca, fuentes pendientes, jerga de handoff) visible al usuario.
