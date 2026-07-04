---
type: handoff
status: active
tags: [agrivoltaica, app, streamlit, multipage, ux, ia, handoff]
created: 2026-06-29
related: [../../PROJECT.md, ../BUILD-LOG.md, 2026-06-28-perfeccionar-app.md]
---

# Handoff — convertir la calculadora en una app REAL multi-página

## Goal de la próxima sesión

Rediseñar la app de **una sola página** (el dashboard It-8) a una **app real
multi-página / multi-ventana** con arquitectura de información en profundidad. Cada
ventana = un tema con su propia información y sus propias gráficas, bien organizadas.

Ventanas propuestas (ajustar con Pablo, ver Open decisions):
1. **Resumen** — el caso y los 4-5 KPI clave (ahorro, cobertura, payback, LCOE).
2. **Radiación / recurso solar** — POA, irradiación mensual, horas de sol, firma solar
   hora×mes, comparativa entre concejos. (Datos: PVGIS, ya en `app/core/solar.py`.)
3. **Precios / mercado** — precio de la electricidad (PVPC/mercado), excedente, evolución;
   hoy `PRECIO_COMPRA=0.18` y `PRECIO_EXCEDENTE=0.06` están **hardcodeados** en
   `economics.py` → esta ventana necesita **datos reales con fuente** (ver Open decisions).
4. **Economía** — CAPEX/OPEX, payback con/sin ayuda, LCOE, sensibilidad (sliders premium/
   ayuda), curva de flujo de caja a 25 años (aún no existe).
5. **Doble uso / agronomía** — uso del suelo, luz al pasto, LER, confort térmico (THI),
   refugio. (Núcleo en `agrivoltaic.py` + `confort.py`.)
6. **Impacto del concejo** — agregación, CO₂, retención. (`impacto.py`.)
7. **Informe / datos** — descarga del informe + el `st.file_uploader` de factura/CSV +
   marco legal (ya está en el informe, `legal.py`).

## Qué pidió Pablo (la razón del rediseño)

El look **enterprise It-8 NO le gusta**: *"los KPIs y las gráficas están muy mal
organizadas, no hay diferentes ventanas ni diferente información y es todo súper básico.
Necesito que profundices más… app con diferentes ventanas, diferente información… piensa
cómo hacerlo bien para que sea una app real."* Ejemplos suyos: una ventana de radiación,
otra de precio. **El problema no era la paleta** (le valen referencias EDP/PowerBI/AWS/
Oracle) **sino la falta de profundidad y de organización**: todo amontonado en una vista.

## State of play

- **It-8 está commiteado y PUSHEADO público** (Pablo autorizó): repo
  `https://github.com/pmiguelgprado-hub/agrivoltaica-asturias` (rama `main`). Deploy-ready
  para Streamlit Cloud (root `streamlit_app.py`, `requirements.txt`=streamlit+plotly, sin
  secretos, sin llamadas de red). El deploy en share.streamlit.io es paso manual de Pablo.
- **App actual** = single-page en `app/ui/app.py` (dashboard visual: KPI cards, donuts,
  gauge THI, barra uso del suelo, curva generación-vs-consumo, barras, heatmap). **Sirve de
  cantera de componentes** — reutilizar las gráficas, repartirlas en ventanas.
- **Núcleo de cálculo intacto y testeado** (`app/core/`: solar, agrivoltaic, economics,
  perfil, confort, impacto, informe, legal, importador). **58 tests verde**
  (`.venv/bin/python -m pytest -q`). Detalle de cada módulo: NO duplicar → ver `BUILD-LOG.md`.
- **Import de consumo real funciona** (`importador.py` + `file_uploader`): factura/CSV →
  consumo y forma horaria reales alimentan autoconsumo+economía. Verificado e2e en Python.
- **Marco legal verificado en fuente** y movido al informe imprimible (`legal.py`→`informe.py`).

## Open decisions (a decidir con Pablo / el próximo agente)

1. **Mecanismo multi-página.** Recomendado: **`st.navigation` + `st.Page`** (Streamlit ≥1.36,
   aquí 1.58) con un fichero por ventana en `app/ui/pages/`, o el clásico directorio
   `pages/`. Alternativa ligera: `st.tabs` dentro de una página (menos "app real"). Inputs
   compartidos (concejo/vacas/kWp) → `st.session_state` o sidebar global persistente.
2. **Datos de la ventana de Precios.** Hoy el precio es un único número fijo. Para que sea
   "una app real" hace falta **fuente real con cita**: PVPC (REE/ESIOS API), mercado OMIE,
   o al menos series oficiales. Decidir: ¿API en vivo, CSV embebido, o que el usuario lo
   meta? Disciplina del proyecto = **citar EN FUENTE, no de memoria** (histórico de catches).
3. **Radiación: cuánta profundidad.** PVGIS ya da POA y mensual; ¿añadir P50/P90, pérdidas
   desglosadas, comparador de concejos? (Skill `solar-fotovoltaica`.)
4. **Accesibilidad vs "app real".** El requisito viejo era "ancianos+jóvenes, español llano,
   texto grande". Una app multi-ventana densa tira en contra. **Confirmar con Pablo** dónde
   queda la accesibilidad (¿sigue siendo requisito duro o pasa a segundo plano?).
5. **Identidad visual.** Mantener blanco + verde/azul/naranja + IBM Plex Sans (no rechazó la
   paleta), pero **subir mucho la organización**: jerarquía, agrupación, espaciado, una
   gráfica protagonista por ventana en vez de rejilla uniforme. Usar `ui-ux-pro-max`/`taste`
   para IA y layout, no solo colores.
6. **Deploy.** Tras el rediseño, re-push y desplegar (o reusar la app de Streamlit Cloud si
   Pablo ya la conectó).

## Gotchas que arrastrar (ahorran horas)

- **Streamlit 1.58 en esta máquina sirve UNA sesión buena**; cualquier rerun/reload/subir CSV
  deja el server en blanco. Verificar SIEMPRE en **server recién arrancado, primer load, sin
  recargar** — o desplegar a Cloud y verificar allí. (Multi-página hará MÁS reruns → el deploy
  pasa a ser casi obligatorio para validar de verdad.)
- **browser-harness usa el Chrome REAL de Pablo** (tabs privados: Alpaca/Gmail/trading). NO
  usar `ensure_real_tab()` (salta a sus tabs). Targetear con `new_tab`+`current_tab`. La
  conexión CDP pide pulsar **Allow** en `chrome://inspect` (acción manual de Pablo).
- **Decimales españoles**: usar el helper `es()` (punto miles, coma decimal). Plotly Indicator
  necesita `valueformat`. Hay precedente de regresiones punto/coma.
- **Sin emojis ni imágenes** (requisito de Pablo).

## Skills to use

- **`ui-ux-pro-max`** / **`impeccable`** / **`taste`** — arquitectura de información
  multi-página, jerarquía, layout de cada ventana (el núcleo del encargo).
- **`solar-fotovoltaica`** + **`pv-valuation`** — profundizar radiación, LCOE, flujo de caja.
- **`investigador`** + `firecrawl_search` — **fuentes reales de precio** (PVPC/ESIOS/OMIE) y
  radiación; citar en fuente.
- **`browser`** (CDP) — verificar headless cada ventana (con los gotchas de arriba).
- **`advisor`** — antes de fijar la arquitectura y antes de declarar done (red-team datos+citas).
- **`loop`** — modo de trabajo autopautado.
- Antes de codear multi-página, consultar **context7** (`streamlit`) para la API actual de
  `st.navigation`/`st.Page` (no de memoria).

## Artifacts (referencias, NO duplicar)

- Repo (público): `https://github.com/pmiguelgprado-hub/agrivoltaica-asturias`
- Estado/decisiones/iteraciones (incl. detalle completo It-7/It-8): `docs/BUILD-LOG.md`
- Proyecto: `PROJECT.md`
- App actual (cantera de componentes a repartir): `app/ui/app.py`
- Núcleo: `app/core/*.py` · Tests: `tests/`
- Entregable beca + cifras: `docs/2026-06-28-idea-proyecto-impacto.md`
- Bases convocatoria: `docs/2026-06-28-convocatoria-bases.md`
- Handoff previo (contexto del respaldo): `docs/handoffs/2026-06-28-perfeccionar-app.md`
- Memoria viva: `project-agrivoltaica-asturias` (auto-memory)

## Notas de arranque

- Leer `BUILD-LOG.md` (It-8) + `PROJECT.md`; correr los 58 tests como línea base.
- **Reuse-first**: el cálculo y las gráficas existen y son correctos — el trabajo es de
  **arquitectura/organización** (repartir en ventanas, profundizar), no reescribir el núcleo.
- Empezar por acordar con Pablo el mapa de ventanas (Open decision 1) y la fuente de precios
  (Open decision 2) antes de construir.
- Pablo: caveman mode; pide evidencia, no sycophancy; **commit/push solo cuando lo pida**
  (esta vez sí autorizó). Ha redirigido el estilo 2 veces → enseñar un mockup/primera ventana
  y validar antes de construirlo todo.
