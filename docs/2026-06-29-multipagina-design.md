---
type: design
status: approved
tags: [agrivoltaica, app, streamlit, multipage, ux, pvgis, design]
created: 2026-06-29
related: [handoffs/2026-06-29-app-multipagina-real.md, BUILD-LOG.md, ../PROJECT.md]
---

# Diseño — app multi-página, cualquier ubicación

Validado con Pablo vía mockup `docs/mockups/2026-06-29-multipagina-mockup.html` (v2).
Reemplaza el dashboard single-page It-8. Núcleo de cálculo intacto (`app/core/`, 58 tests).

## Goal

App **real multi-ventana** que sirve para **cualquier ubicación** (no solo 5 concejos),
donde **el usuario mete todos sus datos** y obtiene resultados. UI **profesional** con
paleta **renovable verde** ambientada en la Asturias rural. Cada ventana = un tema con su
propia información y **una gráfica protagonista** (fin del "todo amontonado").

## Decisiones (locked)

1. **5 ventanas** (no 7): `Resumen` · `Recurso y mercado` · `Economía` · `Doble uso` ·
   `Informe`. Impacto agregado → dentro de Resumen (con nº de granjas que indica el usuario).
2. **Cualquier ubicación = PVGIS en vivo por coordenadas**, cacheado (`st.cache_data`,
   key = lat/lon redondeadas), con **override manual** (producción anual) como fallback y
   para offline. Verificado en fuente 2026-06-29: PVcalc v5.2 reproduce el yield horneado
   (Teverga 1.158,5 vs 1.159,5 kWh/kWp). Tradeoff aceptado: red en runtime (mitigado: 1
   llamada/ubicación + degradación elegante si PVGIS falla). Rompe el "sin red" del It-8,
   inevitable para "cualquier ubicación".
3. **Precio = lo mete el usuario** (compra + excedente), con **referencia oficial citada**
   (PVPC 2026 REE/ESIOS) como valor por defecto y orientación. Una sola fuente de verdad:
   la ventana de Precios y `economics.py` leen el MISMO precio (hoy hardcodeado → pasa a
   input de escenario).
4. **Accesibilidad híbrida**: `Resumen` accesible (texto grande, español llano, 5 cifras
   claras, frase-veredicto); ventanas profundas técnicas (densas, jerga OK).
5. **Radiación sólida y enfocada**: POA + irradiación mensual + firma hora×mes + detalle de
   recurso (coordenadas, inclinación óptima, pérdidas, base de datos). Sin comparativa de
   concejos (no generaliza a cualquier ubicación).
6. **Identidad**: blanco + **verde natural asturiano** (`#15734a` brand, `#2e9e6b` energía,
   `#eaf3ee` tinte), secundario teal `#2b7a78`, acento solar `#d98a26` MUY puntual.
   IBM Plex Sans. Sin emojis ni imágenes. Más jerarquía/espaciado que It-8.

## Arquitectura

- **Mecanismo**: `st.navigation` + `st.Page`, un fichero por ventana en `app/ui/pages/`.
  Confirmar API con context7 (`streamlit` 1.58) antes de codear.
- **Escenario global** en sidebar persistente (`st.session_state`): ubicación (lat/lon +
  buscador), vacas, kWp, luz al pasto, precio compra/excedente, ayuda %, sobrecoste pérgola %,
  uploader factura/CSV. Todas las ventanas leen el mismo escenario.
- **Una capa de cómputo cacheada** (`app/ui/scenario.py`): toma el escenario → corre el
  núcleo (`ubicacion_pvgis` → `produccion_fv` → `evaluar_por_potencia` →
  `simular_autoconsumo` → `evaluar_economia` + nuevo cashflow) UNA vez por escenario; las
  ventanas solo renderizan. Reusa TODO el core, no se reescribe.
- **Componentes de gráfica** = canteados de `app/ui/app.py` (donut, gauge THI, firma,
  barras, día-curva, land-use) → módulo `app/ui/charts.py` reutilizable por ventanas.

## Riesgo crítico y verificación

- **`st.navigation` = cada cambio de página es un rerun**, y esta máquina deja el server en
  blanco tras rerun/reload (gotcha It-8). → **Tarea 0 = esqueleto** (nav + 2 stubs +
  sidebar) para confirmar que la navegación sobrevive ANTES de portar contenido. Si NO
  sobrevive → fallback `st.tabs` en una sola página.
- **Verificación por página**: matar+arrancar server, cargar la URL directa de la página
  (primer load), screenshot. El comportamiento multi-página completo se valida en **deploy
  Streamlit Cloud** (paso manual de Pablo).
- **Datos**: PVGIS y PVPC **citados en fuente**, nunca de memoria (histórico de catches).

## Lo nuevo vs lo reusado

- **NUEVO (con tests propios)**: `ubicacion_pvgis(lat,lon)` (módulo PVGIS + caché +
  fallback); `flujo_caja_25a` (degradación módulo + reemplazo inversor ~año 12); buscador
  de ubicación (geocode opcional). 25y cashflow = la única computación realmente nueva → su
  propio test, disciplina de los 58.
- **REUSADO intacto**: `solar.produccion_fv`, `agrivoltaic`, `economics` (precio pasa a
  param ya existente), `perfil`, `confort`, `impacto`, `informe`, `legal`, `importador`.

## Plan de tareas

0. ✅ **Esqueleto nav** (gate) — HECHO. Spike headless (Playwright+Chrome): `st.navigation`
   sobrevive nav-switch, slider Y reload(F5) en server fresco. Blank-gotcha NO reprodujo →
   mecanismo `st.navigation` confirmado, sin fallback `st.tabs`.
1. ✅ **Módulo PVGIS** — HECHO. `ubicacion_pvgis(lat,lon)` (stdlib urllib+json, sin deps
   nuevas) en `solar.py`; `Ubicacion` extendida (slope/azimuth/lat/lon/pérdidas);
   `PvgisError` + fallback en UI; Tamb default norte-España (`tamb_estimada`); 3 tests sobre
   fixture real `tests/fixtures/pvgis_teverga.json` (reproduce Teverga ±3 %). 61 tests verde.
2. ✅ **Escenario + cómputo**: `scenario.py` (sidebar → núcleo 1×; presets horneados,
   "Otra ubicación"=PVGIS cacheado+fallback). `charts.py` (gráficas canteadas, paleta verde).
3. ✅ **Ventana Resumen** (accesible): 5 hero KPIs, día-curva, veredicto, impacto (nº granjas).
4. ✅ **Ventana Recurso y mercado**: KPIs recurso, firma protagonista, mensual, detalle
   recurso; sección precio (inputs usuario + referencia PVPC — PENDIENTE fijar en fuente).
5. ✅ **Ventana Economía**: KPIs, flujo caja 25a (NUEVO + 3 tests), reparto CAPEX, sensibilidad.
6. ✅ **Ventana Doble uso**: uso suelo, LER, THI/confort, agronomía.
7. ✅ **Ventana Informe**: descarga informe, marco legal (uploader global en sidebar).
8. ✅ **Tema verde profesional**: `theme.py` CSS/paleta compartida; fix ligaduras iconos.
9. ✅ **Verificación**: 5 páginas fresh-load + screenshot (Playwright headless, sin Chrome de
   Pablo), 0 excepciones; PVGIS live Teverga/Madrid/Sevilla coherente; **64 tests verde**.
10. ⏳ **Deploy**: re-push + Streamlit Cloud (cuando Pablo lo pida).

## Pendiente tras este hito

- **Precio PVPC en fuente**: hoy default 0,18/0,06 editable + referencia citada de texto;
  falta el snapshot/serie real verificado en fuente (REE/ESIOS).
- **`app/ui/app.py`** (dashboard single-page It-8) queda superseded → borrar o archivar.
- **Override manual de recurso** si PVGIS cae: hoy fallback = Tineo + aviso; valorar input
  de producción manual.
- Deploy y validación en Cloud (comportamiento multi-página completo).
