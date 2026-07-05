"""Tema visual compartido — paleta renovable verde, Asturias rural, profesional.

Sin emojis ni imágenes. IBM Plex Sans. Una sola fuente de verdad de color/estilo para
todas las ventanas (streamlit_app + app/ui/views/*).
"""
from __future__ import annotations

import streamlit as st

# Identidad de producto: fuente única en core (la comparte el informe imprimible).
from app.core.marca import BRAND, TAGLINE

# Paleta (verde natural asturiano + teal secundario + acento solar puntual)
VERDE = "#15734a"      # brand primario
VERDE2 = "#2e9e6b"     # energía / positivo
MUSGO = "#eaf3ee"      # tinte verde claro
TEAL = "#2b7a78"       # secundario frío
SOL = "#d98a26"        # acento solar (uso puntual)
PIZARRA = "#1c2a30"    # texto
GRIS = "#5c6b71"
LINEA = "#e3e9e7"
GRIS_CLARO = "#eef2f0"

# Layout común de las figuras Plotly
PLOT = dict(
    paper_bgcolor="white", plot_bgcolor="white",
    font=dict(family="IBM Plex Sans, sans-serif", size=14, color=PIZARRA),
    margin=dict(l=10, r=10, t=44, b=10),
)

_CSS = f"""
<style>
  @import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600;700&display=swap');
  html, body, [class*="css"], [class*="st-"] {{ font-family: 'IBM Plex Sans', sans-serif; }}
  /* no romper las ligaduras de los iconos Material (botón colapsar sidebar, etc.) */
  [data-testid="stIconMaterial"], .material-icons, .material-symbols-rounded,
  .material-symbols-outlined {{
    font-family: 'Material Symbols Rounded', 'Material Symbols Outlined', 'Material Icons' !important;
  }}
  .stApp {{ background: #ffffff; }}
  .block-container {{ max-width: 1140px; padding-top: 3.4rem; }}
  /* sidebar (escenario) */
  [data-testid="stSidebar"] {{ background: #f3f7f5; border-right: 1px solid {LINEA}; }}
  [data-testid="stSidebar"] h2, [data-testid="stSidebar"] h3 {{ color: {PIZARRA}; }}
  /* wordmark en el panel lateral, encima de la navegación */
  [data-testid="stSidebarNav"]::before {{
    content: "{BRAND}"; display: block; font-weight: 700; font-size: 1.2rem;
    color: {VERDE}; letter-spacing: -.01em; padding: .35rem .95rem .55rem;
  }}
  /* navegación: página activa en verde sobre tinte musgo */
  [data-testid="stSidebarNav"] a span {{ color: {PIZARRA}; font-weight: 500; }}
  [data-testid="stSidebarNav"] a:hover {{ background: #e9f1ec; }}
  [data-testid="stSidebarNav"] a[aria-current="page"] {{ background: {MUSGO}; }}
  [data-testid="stSidebarNav"] a[aria-current="page"] span {{ color: {VERDE}; font-weight: 700; }}
  /* sin botón Deploy (chrome de Streamlit) */
  [data-testid="stAppDeployButton"] {{ display: none; }}
  /* marca sobre el título de cada página */
  .brandline {{ font-size: .72rem; font-weight: 700; color: {VERDE}; text-transform: uppercase;
               letter-spacing: .12em; margin-bottom: .35rem; }}
  /* títulos de sección: etiqueta alta, sin adornos */
  .sech {{ font-size: .8rem; font-weight: 700; color: {VERDE}; text-transform: uppercase;
          letter-spacing: .08em; margin: 1.7rem 0 .2rem 0; }}
  .sech.teal {{ color: {TEAL}; }} .sech.sol {{ color: #8f5a10; }}
  .subc {{ color: {GRIS}; font-size: .88rem; margin: .15rem 0 .9rem 0; }}
  /* KPI cards */
  .kpi {{ background:#fff; border:1px solid {LINEA}; border-top:3px solid {GRIS};
         border-radius:.7rem; padding:.95rem 1.05rem; box-shadow:0 1px 3px rgba(28,42,48,.06); }}
  .kpi.green {{ border-top-color:{VERDE}; }} .kpi.g2 {{ border-top-color:{VERDE2}; }}
  .kpi.teal {{ border-top-color:{TEAL}; }} .kpi.sol {{ border-top-color:{SOL}; }}
  .kpi-l {{ font-size:.74rem; font-weight:600; color:{GRIS}; text-transform:uppercase;
           letter-spacing:.045em; }}
  /* el valor nunca parte el número: nowrap + tamaño fluido según ancho de ventana */
  .kpi-v {{ font-size:clamp(1.25rem, 1.1vw + .85rem, 1.85rem); font-weight:700;
           color:{PIZARRA}; line-height:1.1; margin-top:.15rem; letter-spacing:-.01em;
           white-space:nowrap; font-variant-numeric:tabular-nums; }}
  .kpi-u {{ font-size:.8rem; color:{GRIS}; }}
  .kpi.hero .kpi-v {{ font-size:clamp(1.35rem, 1.5vw + .85rem, 2.25rem); }}
  /* veredicto accesible */
  .verdict {{ background:{MUSGO}; border:1px solid #cfe6da;
             border-radius:.7rem; padding:1.15rem 1.3rem; font-size:1.05rem; line-height:1.6;
             color:{PIZARRA}; }}
  .srcnote {{ font-size:.75rem; color:{GRIS}; margin-top:.4rem; line-height:1.5; }}
  .srcnote a {{ color:{TEAL}; }}
  /* pie de página */
  .foot {{ margin-top:3rem; border-top:1px solid {LINEA}; padding-top:.8rem;
          font-size:.75rem; color:{GRIS}; line-height:1.5; }}
  /* tablas markdown de dos columnas sin cabecera: fuera la fila de th vacíos */
  [data-testid="stMarkdownContainer"] table thead tr:not(:has(th:not(:empty))) {{ display: none; }}
  /* En pantallas pequeñas la sidebar arranca cerrada y el ganadero no ve dónde están
     sus datos: aviso una línea, solo móvil y solo con el panel cerrado. */
  @media (max-width: 640px) {{
    .stApp:has([data-testid="stSidebar"][aria-expanded="false"])
    [data-testid="stMainBlockContainer"]::before {{
      content: "Tus datos (vacas, placas, precio) están en el menú: toca las flechas de arriba a la izquierda.";
      display: block; background: {MUSGO}; border: 1px solid #cfe6da; border-radius: .6rem;
      padding: .6rem .8rem; margin-bottom: 1rem; font-size: .84rem; color: {PIZARRA};
      line-height: 1.45;
    }}
  }}
  /* file_uploader en español: fuera instrucciones en inglés, botón "Elegir archivo" */
  [data-testid="stFileUploaderDropzoneInstructions"] {{ display:none; }}
  [data-testid="stFileUploaderDropzone"] {{ padding:.5rem 1rem; }}
  [data-testid="stFileUploaderDropzone"] button p {{ font-size:0; }}
  [data-testid="stFileUploaderDropzone"] button p::after {{ content:"Elegir archivo"; font-size:.9rem; }}
</style>
"""


def inject() -> None:
    st.markdown(_CSS, unsafe_allow_html=True)


def es(n: float, dec: int = 0) -> str:
    """Formato español: punto de miles, coma decimal."""
    s = f"{n:,.{dec}f}"
    return s.replace(",", "·").replace(".", ",").replace("·", ".")


def kpi(col, clase: str, label: str, value: str, unit: str = "", hero: bool = False) -> None:
    h = " hero" if hero else ""
    col.markdown(
        f'<div class="kpi {clase}{h}"><div class="kpi-l">{label}</div>'
        f'<div class="kpi-v">{value}</div><div class="kpi-u">{unit}</div></div>',
        unsafe_allow_html=True,
    )


def header(titulo: str, sub: str) -> None:
    st.markdown(
        f'<div class="brandline">{BRAND}</div>'
        f'<div style="font-size:1.5rem;font-weight:700;letter-spacing:-.015em;color:{PIZARRA}">'
        f'{titulo}</div><div style="color:{GRIS};font-size:.95rem;margin:.3rem 0 .2rem">{sub}</div>',
        unsafe_allow_html=True)
    st.divider()


def footer() -> None:
    st.markdown(
        f'<div class="foot"><b>{BRAND}</b> · {TAGLINE}. Recurso solar: PVGIS v5.2 '
        '(JRC, Comisión Europea) · Mercado eléctrico: Red Eléctrica de España. '
        'Los resultados son una estimación para orientar la decisión; el proyecto '
        'de detalle corresponde a un instalador autorizado.</div>',
        unsafe_allow_html=True)


def sech(texto: str, clase: str = "") -> None:
    st.markdown(f'<div class="sech {clase}">{texto}</div>', unsafe_allow_html=True)


def subc(texto: str) -> None:
    st.markdown(f'<div class="subc">{texto}</div>', unsafe_allow_html=True)
