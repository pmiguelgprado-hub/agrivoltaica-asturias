---
type: handoff
status: active
tags: [agrivoltaica, prausolar, handoff, deploy]
created: 2026-07-05
related: [../BUILD-LOG.md, 2026-06-29-app-multipagina-real.md]
---

# Handoff — PrauSolar deploy-ready (post pulido impeccable)

## Estado al cierre (2026-07-05, HEAD `c9801d1`+README, main PUSHEADO a GitHub)

App **PrauSolar** completa y verificada: portada animada + 6 ventanas (Resumen, Recurso
y mercado, Economía, Doble uso, **Comparar**, Informe), PVGIS en vivo para cualquier
ubicación, buscador Nominatim, escenario compartible por URL, croquis SVG de la pérgola,
**P90 interanual con SD de PVGIS**, informe imprimible con marca, marco legal citado en
fuente. **85 tests verde.** Capturas README al día. Cronología completa y detalle de
cada iteración: `docs/BUILD-LOG.md` (fuente de verdad; la numeración It-x de la
auto-memory va por delante — manda el hash).

## Qué hizo la última sesión (It-13/It-14 del BUILD-LOG, 4 commits)

Pase `impeccable polish` con captura de las 6 ventanas en server fresco. Tres bugs
visuales cazados y corregidos (croquis roto en Doble uso, lienzo de portada colándose en
Resumen, tarjetas de granja idénticas), reequilibrio de Recurso, vocabulario consistente
sin anglicismos, decimales españoles en todas las gráficas Plotly (`separators` en
`PLOT`). Detalle: BUILD-LOG It-13/It-14 y mensajes de commit.

## Pendiente de PABLO (no autónomo)

1. **Deploy**: share.streamlit.io → New app → repo `pmiguelgprado-hub/agrivoltaica-asturias`
   → branch `main` → file `streamlit_app.py`. El repo ya está al día; no hay secretos.
2. **Validar el nombre "PrauSolar"** (propuesta nuestra): cambiar = `BRAND` en
   `app/core/marca.py`.
3. Beca FCRA (el entregable REAL): gate de elegibilidad (cuenta Caja Rural + ruralvia +
   débito antes del 31-jul), vídeo 2 min (proyecto Remotion en `video/`), formulario.

## Backlog técnico — CERRADO en la sesión de la tarde (It-15/It-16 del BUILD-LOG)

1. ~~Comparador A/B~~ → **hecho** (`231cdeb`, ventana Comparar).
2. ~~THI estacional~~ → **descartado con criterio técnico**: THI es un índice de estrés
   por CALOR; un THI de invierno sería pseudo-rigor. El beneficio invernal ya está
   cualitativo en "Beneficio agronómico". NO reabrir sin dato nuevo.
3. ~~P50/P90~~ → **hecho** (`c9801d1`, SD_y de PVGIS; sd_rel horneada por concejo).
4. ~~Export PNG~~ → **ya existía** (modebar Plotly, icono cámara al pasar el cursor).

Sin backlog técnico abierto. Ideas nuevas solo si Pablo las pide (la app ya cumplió el
done-bar dos veces; no engordar sin dirección).

## Reglas y gotchas que ahorran horas (verificados, no supersticiones)

- **Puertos**: 8501 = regime-trader (NO tocar). Dev en **8511**. Matar SIEMPRE por puerto
  (`lsof -ti tcp:8511 | xargs kill`): un `kill $(cat pidfile)` fallido dejó un server
  zombi sirviendo módulos viejos (los módulos importados `theme/charts/croquis` NO se
  recargan entre reruns; las views sí — fuente de confusión).
- **SVG en st.markdown**: siempre dentro de un `<div>` y con el tag de apertura en UNA
  línea. Un `<svg>` desnudo multilínea se lo come el parser markdown.
- **`:has()` con clases genéricas**: el fondo de portada con `:has(.hero)` matcheó los
  KPI `class="kpi hero"`. El wrapper de portada se llama `.portada`.
- **Verificación**: server RECIÉN arrancado, primer load. Playwright MCP deja los
  screenshots en la raíz de ~/AIOS (borrarlos al acabar). Para verificar estilo sin
  screenshot: `browser_evaluate` + computed styles. Hovers Plotly: `Plotly.Fx.hover`.
- **Formato español**: `es()` en Python, `separators=",."` ya global en `theme.PLOT`.
- Contexto de diseño durable: `PRODUCT.md` + `DESIGN.md` en la raíz (los usa la skill
  `impeccable`). Prohibiciones: emojis, imágenes stock, em dashes en copy visible,
  colores fuera de theme.py.

## Arranque rápido de la próxima sesión

```bash
cd ~/AIOS/projects/agrivoltaica-asturias
.venv/bin/python -m pytest -q            # baseline 81 verde
lsof -ti tcp:8511 | xargs kill 2>/dev/null
.venv/bin/python -m streamlit run streamlit_app.py --server.port 8511 --server.headless true
```

Leer antes de codear: `docs/BUILD-LOG.md` (últimas 2 entradas) + `PRODUCT.md` + `DESIGN.md`.
