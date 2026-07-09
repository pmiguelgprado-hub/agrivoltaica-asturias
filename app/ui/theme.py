"""Tema visual compartido — paleta renovable verde, Asturias rural, profesional.

Sin emojis ni imágenes. IBM Plex Sans. Una sola fuente de verdad de color/estilo para
todas las ventanas (streamlit_app + app/ui/views/*).
"""
from __future__ import annotations

import base64
from pathlib import Path

import streamlit as st

# Identidad de producto + paleta base: fuente única en core (la comparte el informe
# imprimible, que no puede depender de app/ui). Aquí solo se añaden los tonos que son
# exclusivos de la UI interactiva (no los usa el informe impreso).
from app.core.marca import BRAND, BRAND_A, BRAND_B, TAGLINE, VERDE, PIZARRA, GRIS, LINEA, MUSGO

# Acentos propios de la UI (bandera de Asturias) — no duplican marca.py.
VERDE2 = "#3d8f63"     # energía / positivo (derivado, más luz que el primario)
TEAL = "#2f5f8a"       # secundario frío — azul de la bandera de Asturias, atenuado
SOL = "#c9960f"        # acento dorado — cruz de Asturias / amarillo corporativo FCR
GRIS_CLARO = "#eef2f0"

# Layout común de las figuras Plotly. separators=",." = decimales españoles
# (coma decimal, punto de miles) en ejes y tooltips de TODAS las gráficas.
PLOT = dict(
    paper_bgcolor="white", plot_bgcolor="white",
    font=dict(family="IBM Plex Sans, sans-serif", size=14, color=PIZARRA),
    margin=dict(l=10, r=10, t=44, b=10), separators=",.",
)

_CSS = f"""
<style>
  @import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@500;700&display=swap');
  html, body, [class*="css"], [class*="st-"] {{ font-family: 'IBM Plex Sans', sans-serif; }}
  /* no romper las ligaduras de los iconos Material (botón colapsar sidebar, etc.) */
  [data-testid="stIconMaterial"], .material-icons, .material-symbols-rounded,
  .material-symbols-outlined {{
    font-family: 'Material Symbols Rounded', 'Material Symbols Outlined', 'Material Icons' !important;
  }}
  .stApp {{ background: #ffffff; }}
  /* lienzo de las ventanas interiores: verde + azul institucionales en veladura muy
     tenue, para que el fondo no lea como papel en blanco (la portada, más abajo,
     sube la intensidad con su propio degradado cálido). */
  [data-testid="stMain"] {{
    background:
      radial-gradient(52rem 30rem at 90% -10rem, rgba(1,96,61,.055), transparent 62%),
      radial-gradient(44rem 30rem at -12% 34%, rgba(47,95,138,.05), transparent 60%),
      #ffffff; }}
  .block-container {{ max-width: 1180px; padding-top: 4.4rem; }}
  /* franja "Tus datos": banda tenue con marco, para que los chips no floten en blanco */
  [data-testid="stHorizontalBlock"]:has(.tb-label) {{
    background: linear-gradient(135deg, rgba(1,96,61,.05), rgba(47,95,138,.045));
    border: 1px solid {LINEA}; border-radius: 999px;
    padding: .5rem .7rem; margin-bottom: .3rem; }}
  /* separadores de sección: desvanecen en vez de cortar en seco */
  [data-testid="stMain"] hr {{
    border: none; height: 1px; margin: 1.1rem 0;
    background: linear-gradient(90deg, {LINEA} 0%, {LINEA} 60%, transparent 100%); }}
  /* gráficas Plotly como tarjeta: mismo lenguaje que los KPI, no flotan sobre el fondo.
     Sin padding propio: el margin interno de PLOT (charts.py) ya da aire, y añadir
     padding aquí resta ancho al canvas y recorta títulos/anotaciones del propio Plotly. */
  [data-testid="stPlotlyChart"] {{
    background: #fff; border: 1px solid {LINEA}; border-radius: .85rem;
    box-shadow: 0 1px 3px rgba(15,43,31,.07); margin-bottom: .3rem; }}
  /* ---- navegación superior: cabecera de web real (wordmark + menús + borde) ---- */
  [data-testid="stHeader"] {{
    background: rgba(255,255,255,.92); backdrop-filter: blur(8px);
    border-bottom: 1px solid {LINEA}; }}
  /* wordmark delante de la navegación (un solo pseudo: el dos-tonos vive en la
     portada; aquí los stTopNavLinkContainer son uno POR enlace y no sirven) */
  [data-testid="stToolbar"] {{ align-items: center; }}
  [data-testid="stToolbar"]::before {{
    content: "{BRAND}"; font-family: 'Space Grotesk', sans-serif;
    font-weight: 700; font-size: 1.3rem; letter-spacing: -.02em; color: {VERDE};
    padding-left: .35rem; margin-right: 1.1rem; }}
  [data-testid="stToolbar"] .rc-overflow {{ align-items: center; }}
  /* área táctil >=44px (WCAG 2.5.5): el <a>/<button> del nav es el objetivo real del
     toque, no solo el texto — sin esto queda en ~30px, corto para el público mayor. */
  [data-testid="stTopNavLink"], [data-testid="stTopNavSection"] button {{
    display: inline-flex; align-items: center; min-height: 44px; padding: 0 .3rem; }}
  [data-testid="stTopNavLink"] span, [data-testid="stTopNavSection"] button span {{
    color: {PIZARRA}; font-weight: 500; }}
  [data-testid="stTopNavLink"][aria-current="page"] span {{
    color: {VERDE}; font-weight: 700; }}
  [data-testid="stTopNavLink"][aria-current="page"] {{
    box-shadow: inset 0 -2px 0 {SOL}; border-radius: 0; }}
  /* barra "Tus datos": chips píldora tipo filtros SaaS */
  .tb-label {{ font-size: .72rem; font-weight: 700; color: {GRIS}; text-transform: uppercase;
              letter-spacing: .1em; margin-right: .2rem; }}
  [data-testid="stPopover"] > div > button {{
    border-radius: 999px; border: 1px solid {LINEA}; background: #fff;
    color: {PIZARRA}; font-weight: 600; font-size: .85rem; padding: .3rem .7rem;
    min-height: 44px; box-shadow: 0 1px 2px rgba(15,43,31,.06);
    transition: border-color .2s ease, box-shadow .2s ease, transform .2s ease; }}
  [data-testid="stPopover"] > div > button:hover {{
    border-color: {VERDE}; color: {VERDE};
    box-shadow: 0 2px 6px rgba(15,43,31,.12); transform: translateY(-1px); }}
  /* sin botón Deploy (chrome de Streamlit) */
  [data-testid="stAppDeployButton"] {{ display: none; }}
  /* marca sobre el título de cada página */
  .brandline {{ font-size: .72rem; font-weight: 700; color: {VERDE}; text-transform: uppercase;
               letter-spacing: .12em; margin-bottom: .35rem; }}
  /* títulos de sección: etiqueta alta, sin adornos */
  .sech {{ font-size: .8rem; font-weight: 700; color: {VERDE}; text-transform: uppercase;
          letter-spacing: .08em; margin: 1.7rem 0 .2rem 0; }}
  .sech.teal {{ color: {TEAL}; }} .sech.sol {{ color: #8a6d00; }}
  .subc {{ color: {GRIS}; font-size: .88rem; margin: .15rem 0 .9rem 0; }}
  /* KPI cards: sombra tintada de verde, respuesta al cursor, numerales display */
  .kpi {{ background:#fff; border:1px solid {LINEA}; border-top:3px solid {GRIS};
         border-radius:.7rem; padding:.95rem 1.05rem;
         box-shadow:0 1px 3px rgba(15,43,31,.08);
         transition: box-shadow .2s ease, transform .2s ease; }}
  .kpi:hover {{ transform: translateY(-2px); box-shadow:0 6px 16px rgba(15,43,31,.14); }}
  .kpi.green {{ border-top-color:{VERDE}; }} .kpi.g2 {{ border-top-color:{VERDE2}; }}
  .kpi.teal {{ border-top-color:{TEAL}; }} .kpi.sol {{ border-top-color:{SOL}; }}
  /* label reserva 2 líneas exactas: los valores de una fila quedan a la misma altura */
  .kpi-l {{ font-size:.74rem; font-weight:600; color:{GRIS}; text-transform:uppercase;
           letter-spacing:.045em; line-height:1.35; min-height:2.7em;
           display:flex; align-items:flex-end; }}
  .kpi.hero {{ min-height:8.6rem; display:flex; flex-direction:column; }}
  .kpi.hero .kpi-u {{ margin-top:auto; }}
  /* el valor nunca parte el número: nowrap + tamaño fluido según ancho de ventana */
  .kpi-v {{ font-family:'Space Grotesk', sans-serif;
           font-size:clamp(1.25rem, 1.1vw + .85rem, 1.85rem); font-weight:700;
           color:{PIZARRA}; line-height:1.1; margin-top:.15rem; letter-spacing:-.01em;
           white-space:nowrap; font-variant-numeric:tabular-nums; }}
  .kpi-u {{ font-size:.8rem; color:{GRIS}; }}
  .kpi.hero .kpi-v {{ font-size:clamp(1.35rem, 1.5vw + .85rem, 2.25rem); }}
  /* KPI protagonista: relleno sólido, jerarquía real frente a la rejilla uniforme
     de KPIs idénticos (patrón a evitar). Una sola cifra se lleva el peso visual;
     el resto la acompaña en formato compacto. Sin degradado: relleno plano. */
  .kpi.mega {{ background:{VERDE}; border:1px solid {VERDE}; border-top:1px solid {VERDE};
              min-height:9.4rem; display:flex; flex-direction:column;
              padding:1.3rem 1.5rem; }}
  .kpi.mega:hover {{ box-shadow:0 12px 28px -10px rgba(1,96,61,.5); }}
  .kpi.mega .kpi-l {{ color:rgba(255,255,255,.75); }}
  .kpi.mega .kpi-v {{ color:#fff; font-size:clamp(2.1rem, 2vw + 1.4rem, 3.1rem);
                     margin-top:.25rem; }}
  .kpi.mega .kpi-u {{ color:rgba(255,255,255,.8); margin-top:auto; }}
  /* etiqueta de donut: fuera de la figura Plotly para que envuelva en columnas
     estrechas en vez de recortarse (bug It-20: título Plotly no hace wrap) */
  .donut-label {{ text-align:center; font-size:.85rem; font-weight:600; color:{PIZARRA};
                 margin:0 0 -.3rem; }}
  /* título de página en tipografía display */
  .pagetitle {{ font-family:'Space Grotesk', sans-serif; font-size:1.65rem; font-weight:700;
               letter-spacing:-.02em; color:{PIZARRA}; }}
  /* veredicto accesible */
  .verdict {{ background:{MUSGO}; border:1px solid #cfe6da;
             border-radius:.7rem; padding:1.15rem 1.3rem; font-size:1.05rem; line-height:1.6;
             color:{PIZARRA}; }}
  .srcnote {{ font-size:.75rem; color:{GRIS}; margin-top:.4rem; line-height:1.5; }}
  .srcnote a {{ color:{TEAL}; }}
  /* croquis técnico (Doble uso): hoja de plano con marco fino */
  .croq-tec {{ background:#fdfcf7; border:1px solid {LINEA}; border-radius:.7rem;
              padding:1.1rem 1.3rem .4rem; margin:.2rem 0 .6rem; }}
  /* tabla A/B de la ventana Comparar */
  .cmp {{ width:100%; border-collapse:collapse; margin:.2rem 0 1.1rem; }}
  .cmp th {{ font-size:.74rem; font-weight:600; color:{GRIS}; text-transform:uppercase;
            letter-spacing:.045em; text-align:right; padding:.45rem .6rem;
            border-bottom:1px solid {LINEA}; }}
  .cmp th:first-child {{ text-align:left; }}
  .cmp td {{ padding:.55rem .6rem; border-bottom:1px solid {LINEA}; text-align:right;
            font-variant-numeric:tabular-nums; }}
  .cmp td:first-child {{ text-align:left; color:{GRIS}; font-size:.9rem; }}
  .cmp td.v {{ font-family:'Space Grotesk', sans-serif; font-weight:700;
              font-size:1.05rem; color:{PIZARRA}; white-space:nowrap; }}
  .cmp .delta {{ display:inline-block; border-radius:999px; padding:.15rem .6rem;
                font-size:.8rem; font-weight:600; white-space:nowrap; }}
  .cmp .mejor {{ background:{MUSGO}; color:{VERDE}; }}
  .cmp .peor {{ background:#f9ecec; color:#a94436; }}
  .cmp .igual {{ background:{GRIS_CLARO}; color:{GRIS}; }}
  .cmp-wrap {{ overflow-x:auto; }}
  @media (max-width: 640px) {{
    .cmp td, .cmp th {{ padding:.45rem .35rem; }}
    .cmp td.v {{ font-size:.95rem; }}
    .cmp td:first-child {{ font-size:.82rem; }}
  }}
  /* pie de página */
  .foot {{ margin-top:3rem; border-top:1px solid {LINEA}; padding-top:.8rem;
          font-size:.75rem; color:{GRIS}; line-height:1.5; }}
  /* ---- portada (Editorial Luxury: crema, glow, grain, profundidad) ---- */
  @keyframes fadeUp {{ from {{ opacity:0; transform:translateY(22px); filter:blur(6px); }}
                       to {{ opacity:1; transform:none; filter:blur(0); }} }}
  @keyframes girar {{ to {{ transform:rotate(360deg); }} }}
  @keyframes pulso {{ from {{ opacity:.35; }} to {{ opacity:.9; }} }}
  @keyframes deriva {{ from {{ transform:translateX(-8%); }} to {{ transform:translateX(108%); }} }}
  .anim {{ opacity:0; animation:fadeUp .9s cubic-bezier(.32,.72,0,1) forwards; }}
  .a1 {{ animation-delay:.05s; }} .a2 {{ animation-delay:.16s; }}
  .a3 {{ animation-delay:.30s; }} .a4 {{ animation-delay:.44s; }}
  .a5 {{ animation-delay:.60s; }} .a6 {{ animation-delay:.76s; }}
  .croq .rayos {{ animation:girar 48s linear infinite; }}
  .croq .haz {{ animation:pulso 3.6s cubic-bezier(.45,0,.55,1) infinite alternate; }}
  @media (prefers-reduced-motion: reduce) {{
    .anim {{ animation:none; opacity:1; }}
    .croq .rayos, .croq .haz, .nube {{ animation:none !important; }}
  }}
  /* lienzo cálido con orbes de luz y grano de papel, solo cuando hay portada.
     OJO: la clase del wrapper es .portada, NO .hero — los KPI destacados llevan
     class="kpi hero" y un :has(.hero) encendía este fondo en Resumen. */
  .stApp:has(.portada) [data-testid="stMain"] {{
    background:
      radial-gradient(46rem 30rem at 82% -6rem, rgba(217,138,38,.13), transparent 60%),
      radial-gradient(40rem 26rem at -8% 30%, rgba(1,96,61,.08), transparent 60%),
      #fbf9f4; }}
  .stApp:has(.portada) [data-testid="stMain"]::after {{
    content:""; position:fixed; inset:0; pointer-events:none; opacity:.05; z-index:1;
    background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='140' height='140'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='.85' numOctaves='2'/%3E%3C/filter%3E%3Crect width='140' height='140' filter='url(%23n)' opacity='.5'/%3E%3C/svg%3E"); }}
  .portada {{ padding-top:2.6rem; }}
  /* hero en dos columnas: texto + "foto de producto" (la demo de la pérgola hace de
     foto de producto — mismo papel que la imagen de equipo en una web de energía). */
  .hero-grid {{ display:grid; grid-template-columns:1.08fr .92fr; gap:2.4rem;
               align-items:center; }}
  @media (max-width:900px) {{ .hero-grid {{ grid-template-columns:1fr; }} }}
  .hero-visual {{ position:relative; }}
  .hero-visual::before {{ content:""; position:absolute; top:-8%; right:-10%;
                          width:78%; height:78%; border-radius:50%;
                          background:radial-gradient(circle, {MUSGO} 0%, {MUSGO} 55%,
                            transparent 72%); z-index:0; }}
  .hero-visual .stage-shell {{ position:relative; z-index:1; margin:0; }}
  /* subrayado tipo rotulador: acento de marca, no genérico amarillo */
  .mark {{ position:relative; white-space:nowrap; }}
  .mark::before {{ content:""; position:absolute; left:-.12em; right:-.1em;
                   top:.5em; bottom:.02em; background:{SOL}; opacity:.28;
                   transform:rotate(-1.2deg); z-index:-1;
                   border-radius:.2em .6em .3em .5em/.5em .3em .6em .2em; }}
  .eyebrow {{ display:inline-block; font-size:.66rem; font-weight:600; color:{VERDE};
             text-transform:uppercase; letter-spacing:.22em; background:rgba(1,96,61,.08);
             border:1px solid rgba(1,96,61,.16); border-radius:999px;
             padding:.32rem .85rem; }}
  .hero-brand {{ font-family:'Space Grotesk', sans-serif; font-weight:700;
                font-size:1.3rem; letter-spacing:-.02em; color:{VERDE}; margin-top:1rem; }}
  .hero-brand span {{ color:{SOL}; }}
  .hero-h1 {{ font-family:'Space Grotesk', sans-serif; font-size:clamp(2.3rem, 4.6vw, 3.7rem);
             font-weight:700; letter-spacing:-.03em; line-height:1.04; color:{PIZARRA};
             margin:.5rem 0 .8rem; text-wrap:balance; }}
  .hero-sub {{ color:{GRIS}; font-size:1.08rem; line-height:1.65; max-width:37rem;
              margin:0 0 1.4rem; }}
  .hero-sec {{ font-size:.95rem; color:{GRIS}; margin:2.4rem 0 .9rem; }}
  /* CTA pill con flecha anidada (isla) y física de pulsación */
  .cta-row {{ display:flex; gap:.8rem; flex-wrap:wrap; margin-bottom:1rem; }}
  .cta {{ display:inline-flex; align-items:center; gap:.7rem; background:{VERDE};
         color:#fff !important; font-weight:600; text-decoration:none !important;
         border-radius:999px; padding:.62rem .62rem .62rem 1.35rem;
         box-shadow:0 1px 2px rgba(15,43,31,.18), 0 8px 24px -8px rgba(1,96,61,.45);
         transition:transform .5s cubic-bezier(.32,.72,0,1),
                    box-shadow .5s cubic-bezier(.32,.72,0,1); }}
  .cta:hover {{ transform:translateY(-2px);
               box-shadow:0 2px 3px rgba(15,43,31,.16), 0 14px 34px -8px rgba(1,96,61,.55); }}
  .cta:active {{ transform:scale(.98); }}
  .cta-ico {{ width:1.9rem; height:1.9rem; border-radius:999px; background:rgba(255,255,255,.16);
             display:inline-flex; align-items:center; justify-content:center;
             transition:transform .5s cubic-bezier(.32,.72,0,1); }}
  .cta:hover .cta-ico {{ transform:translateX(3px); }}
  .cta-sec {{ background:#fff; color:{PIZARRA} !important;
             box-shadow:0 1px 2px rgba(15,43,31,.10), 0 8px 24px -10px rgba(28,42,48,.28),
                        inset 0 0 0 1px rgba(28,42,48,.10); }}
  .cta-sec .cta-ico {{ background:rgba(28,42,48,.06); }}
  .cta-sec:hover {{ box-shadow:0 2px 3px rgba(15,43,31,.10),
                              0 14px 34px -10px rgba(28,42,48,.34),
                              inset 0 0 0 1px rgba(28,42,48,.14); }}
  /* escena del croquis: doble bisel (bandeja + placa) con cielo de amanecer y nubes */
  .stage-shell {{ background:rgba(28,42,48,.045); border:1px solid rgba(28,42,48,.07);
                 border-radius:2rem; padding:.55rem; margin:.6rem 0 0;
                 box-shadow:0 30px 60px -30px rgba(15,43,31,.25); }}
  .stage {{ position:relative; overflow:hidden; border-radius:calc(2rem - .55rem);
           background:linear-gradient(180deg, #fdf6e8 0%, #fbf9f2 46%, #f4f7f1 100%);
           box-shadow:inset 0 1px 1px rgba(255,255,255,.7); padding:1.2rem 1.2rem .5rem; }}
  .nube {{ position:absolute; top:9%; width:9rem; height:2.1rem; border-radius:999px;
          background:#fff; filter:blur(10px); opacity:.75; }}
  .n1 {{ animation:deriva 68s linear infinite; }}
  .n2 {{ top:20%; width:6rem; animation:deriva 94s linear infinite;
        animation-delay:-40s; opacity:.55; }}
  /* tarjetas de granja tipo: doble bisel + tensión al hover */
  .preset-row {{ display:grid; grid-template-columns:repeat(auto-fit, minmax(210px, 1fr));
                gap:1.1rem; margin:.2rem 0 2rem; }}
  .preset {{ display:block; background:rgba(28,42,48,.045); text-decoration:none !important;
            border:1px solid rgba(28,42,48,.07); border-radius:1.4rem; padding:.45rem;
            transition:transform .55s cubic-bezier(.32,.72,0,1),
                       box-shadow .55s cubic-bezier(.32,.72,0,1);
            box-shadow:0 14px 34px -22px rgba(15,43,31,.30); }}
  .preset:hover {{ transform:translateY(-4px);
                  box-shadow:0 26px 48px -22px rgba(15,43,31,.42); }}
  .preset:active {{ transform:scale(.99); }}
  .preset-in {{ background:#fff; border-radius:calc(1.4rem - .45rem);
               padding:1.05rem 1.15rem; box-shadow:inset 0 1px 1px rgba(255,255,255,.8); }}
  .preset-n {{ font-weight:700; color:{PIZARRA}; }}
  .preset-d {{ font-size:.83rem; color:{GRIS}; margin-top:.15rem; }}
  .preset-v {{ font-family:'Space Grotesk', sans-serif; font-size:1.65rem; font-weight:700;
              color:{VERDE}; margin-top:.45rem; font-variant-numeric:tabular-nums;
              letter-spacing:-.01em; }}
  .preset-v span {{ font-size:.85rem; color:{GRIS}; font-family:'IBM Plex Sans', sans-serif;
                   font-weight:500; }}
  .preset-go {{ margin-top:.75rem; font-size:.85rem; font-weight:600; color:{VERDE};
               display:flex; align-items:center; gap:.35rem; }}
  .preset .flecha {{ transition:transform .5s cubic-bezier(.32,.72,0,1); }}
  .preset:hover .flecha {{ transform:translateX(4px); }}
  /* banda fotográfica (portada): lugar real, no ilustración — Picos de Europa */
  .photo-band {{ position:relative; border-radius:1.4rem; overflow:hidden;
                margin:1.6rem 0 2rem; box-shadow:0 24px 48px -28px rgba(15,43,31,.38); }}
  .photo-band img {{ display:block; width:100%; height:clamp(200px, 30vw, 360px);
                     object-fit:cover; }}
  .photo-band::after {{ content:""; position:absolute; inset:0;
                        background:linear-gradient(0deg, rgba(15,43,31,.6), transparent 44%); }}
  .photo-cap {{ position:absolute; left:1.2rem; bottom:1rem; z-index:2; color:#fff;
               font-size:.82rem; font-weight:600; letter-spacing:.01em;
               text-shadow:0 1px 4px rgba(0,0,0,.35); }}
  /* bandas de sección (ritmo blanco/menta, como una web de producto seria) */
  .band {{ margin:3.2rem -1.5rem 0; padding:2.6rem 1.5rem; }}
  .band-mint {{ background:{MUSGO}; border-radius:1.6rem; }}
  .band-inner {{ max-width:1180px; margin:0 auto; }}
  .band-h {{ font-family:'Space Grotesk', sans-serif; font-size:1.7rem; font-weight:700;
            letter-spacing:-.02em; color:{PIZARRA}; text-align:center; margin-bottom:.4rem; }}
  .band-h .ital {{ color:{VERDE}; font-style:italic; }}
  .band-sub {{ text-align:center; color:{GRIS}; font-size:.98rem; max-width:34rem;
              margin:0 auto 2rem; }}
  .benef-grid {{ display:grid; grid-template-columns:repeat(auto-fit, minmax(200px,1fr));
                gap:1.6rem; }}
  .benef {{ text-align:center; }}
  .benef-ico {{ width:3.2rem; height:3.2rem; border-radius:50%; background:#fff;
               display:flex; align-items:center; justify-content:center; margin:0 auto .8rem;
               box-shadow:0 1px 2px rgba(15,43,31,.1), 0 8px 20px -10px rgba(15,43,31,.22); }}
  .benef-t {{ font-weight:700; color:{PIZARRA}; margin-bottom:.3rem; }}
  .benef-d {{ font-size:.88rem; color:{GRIS}; line-height:1.5; }}
  .serv-grid {{ display:grid; grid-template-columns:repeat(auto-fit, minmax(220px,1fr));
               gap:1.8rem; }}
  .serv-n {{ font-family:'Space Grotesk', sans-serif; font-weight:700; color:{VERDE};
            font-size:1.3rem; margin-bottom:.4rem; }}
  .serv-t {{ font-weight:700; color:{PIZARRA}; margin-bottom:.3rem; }}
  .serv-d {{ font-size:.88rem; color:{GRIS}; line-height:1.5; }}
  .concejos {{ display:flex; flex-wrap:wrap; gap:.6rem; justify-content:center; margin-top:1rem; }}
  .concejo-chip {{ background:#fff; border:1px solid {LINEA}; border-radius:999px;
                   padding:.4rem 1rem; font-size:.88rem; font-weight:600; color:{PIZARRA}; }}
  .faq {{ max-width:44rem; margin:0 auto; }}
  .faq-item {{ border-bottom:1px solid {LINEA}; padding:.2rem 0; }}
  .faq-item summary {{ list-style:none; cursor:pointer; display:flex;
                       justify-content:space-between; align-items:center;
                       padding:1rem .2rem; font-weight:600; color:{PIZARRA}; }}
  .faq-item summary::-webkit-details-marker {{ display:none; }}
  .faq-ico {{ font-family:'Space Grotesk', sans-serif; font-size:1.3rem; color:{VERDE};
             transition:transform .3s ease; flex:none; margin-left:1rem; }}
  .faq-item[open] .faq-ico {{ transform:rotate(45deg); }}
  .faq-a {{ color:{GRIS}; font-size:.92rem; line-height:1.6; padding:0 .2rem 1.1rem; }}
  .manif {{ text-align:center; max-width:36rem; margin:0 auto; }}
  .manif-q {{ font-family:'Space Grotesk', sans-serif; font-style:italic; font-size:1.5rem;
             font-weight:700; color:{PIZARRA}; line-height:1.35; }}
  .manif-q span {{ color:{VERDE}; }}
  /* pasos */
  .pasos {{ display:flex; gap:1.6rem; flex-wrap:wrap; margin:1.2rem 0 2rem; }}
  .paso {{ color:{GRIS}; font-size:.92rem; display:flex; align-items:center; gap:.6rem; }}
  .paso b {{ font-family:'Space Grotesk', sans-serif; color:{VERDE}; font-size:1.1rem;
            background:#fff; border-radius:50%; width:2.1rem; height:2.1rem;
            display:inline-flex; align-items:center; justify-content:center;
            box-shadow:0 1px 2px rgba(15,43,31,.12), 0 6px 14px -6px rgba(15,43,31,.25); }}
  /* tablas markdown de dos columnas sin cabecera: fuera la fila de th vacíos */
  [data-testid="stMarkdownContainer"] table thead tr:not(:has(th:not(:empty))) {{ display: none; }}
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


def kpi(col, clase: str, label: str, value: str, unit: str = "",
        hero: bool = False, mega: bool = False) -> None:
    h = " hero" if hero else " mega" if mega else ""
    col.markdown(
        f'<div class="kpi {clase}{h}"><div class="kpi-l">{label}</div>'
        f'<div class="kpi-v">{value}</div><div class="kpi-u">{unit}</div></div>',
        unsafe_allow_html=True,
    )


def header(titulo: str, sub: str) -> None:
    st.markdown(
        f'<div class="brandline">{BRAND}</div>'
        f'<div class="pagetitle">{titulo}</div>'
        f'<div style="color:{GRIS};font-size:.95rem;margin:.3rem 0 .2rem">{sub}</div>',
        unsafe_allow_html=True)
    st.divider()


def footer() -> None:
    st.markdown(
        f'<div class="foot"><b>{BRAND}</b> · {TAGLINE}. Recurso solar: PVGIS v5.2 '
        '(JRC, Comisión Europea) · Precio de la luz: PVPC en vivo, Red Eléctrica de '
        'España (REData API). '
        'Los resultados son una estimación para orientar la decisión; el proyecto '
        'de detalle corresponde a un instalador autorizado.</div>',
        unsafe_allow_html=True)


@st.cache_data
def foto_b64(nombre: str) -> str:
    """Foto de app/ui/assets/ como data URI — sin dependencia de red en tiempo de
    ejecución ni de servido estático de Streamlit. Fuente y licencia: docs/LICENSES.md."""
    ruta = Path(__file__).parent / "assets" / nombre
    return base64.b64encode(ruta.read_bytes()).decode("ascii")


def sech(texto: str, clase: str = "") -> None:
    st.markdown(f'<div class="sech {clase}">{texto}</div>', unsafe_allow_html=True)


def subc(texto: str) -> None:
    st.markdown(f'<div class="subc">{texto}</div>', unsafe_allow_html=True)
