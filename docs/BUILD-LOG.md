# BUILD-LOG — agrivoltaica ganadera asturiana

Registro vivo del loop autopautado. Cada entrada = un estado commiteado y revisable.

## 2026-06-27 · It-1 — arranque

- Decidida idea A (agrivoltaica ganadera) tras brainstorming (descartadas B atlas, C kit PV+aerotermia).
- Constraints fijados: PV+renovable, NO-EDP (independiente), simple de usar, núcleo preciso,
  visual, accesible ancianos+jóvenes, útil rural, innovador.
- Research inicial: casos ganado-PV (Minnesota dairy shade, reviews ScienceDirect, PVcase guide);
  agrovoltaica elegible PAC ES desde oct-2025 (criterios técnicos pendientes); calculadoras
  ref (PVGIS, Global Solar Atlas, ROI tools) para UX.
- Advisor pressure-test aplicado: spec-first + slice ejecutable temprano; clima oceánico
  (refugio, no calor); fork geometría fijado; accesibilidad como requisito duro; valor sin PAC.
- Escrito: spec de diseño, PROJECT.md, scaffold con git.

### It-1 hecho
- [x] Núcleo solar físico (POA→NOCT→γ→PR). yield 1070 kWh/kWp, PR 0,79 (realista Asturias).
- [x] 7 tests guard verde (rango yield, PR, linealidad, derating térmico, k_system).
- [x] Caché de bug propio: PR salía 0,90 (k_system optimista) → añadidas pérdidas baja-irradiancia/IAM/LID → 0,79. El guard lo cazó.
- [x] Slice Streamlit accesible (español, slider kWp, titulares grandes, gráfico mensual). Arranca HTTP 200.
- [x] Commit.

### It-2 hecho
- [x] **PVGIS real** (Tineo, API v5.2): POA 1.539 kWh/m², yield 1.219,5. Sustituye PROVISIONAL.
      Modelo físico propio cross-valida contra PVGIS con **0,65% de desvío** (test guard).
- [x] **Modelo agrivoltaico** (`agrivoltaic.py`): GCR→kWp/terreno vs luz al pasto (1-GCR), LER.
      Reconciliado escala: **kWp-first** (autoconsumo granja), área derivada = parche pequeño
      (cazado en sanity-check: 1 ha daba 735 kWp = utility, mal).
- [x] **Economía** (`economics.py`): consumo 516 kWh/vaca (scielo), CAPEX 1.000×1,3 €/kWp,
      autoconsumo heurístico, ahorro €, payback, LCOE, línea PAC upside separada.
- [x] **Confort/THI** (`confort.py`): catch clima verificado — verano asturiano THI~74
      (leve-moderado, NO severo) → beneficio = refugio, no sombra anti-calor. Test guard.
- [x] **App It-2**: calculadora completa (vacas+kWp+GCR+ayuda → ahorro/cobertura/payback/
      doble-uso/THI/mensual), accesible. Arranca HTTP 200. 27 tests verde.
- [x] Escenario 40 vacas: 17 kWp, 231 m² prado, luz 65%, LER 1,35, ahorro 2.160 €/año,
      payback 10,2 (6,1 con ayuda 40%), LCOE 0,084 €/kWh. Honesto y defendible.

### It-3 hecho
- [x] **Autoconsumo horario** (`perfil.py`): cruce generación FV (medio-seno por mes) vs
      carga láctea (2 picos ordeño, base refrigeración) sobre 12 días tipo. Sustituye la
      heurística. Da **42% autoconsumo** (vs 50% heurístico) = más honesto. Insight real:
      mismatch sol-mediodía / ordeño-alba-ocaso → argumenta batería o desplazar carga.
- [x] **Informe imprimible** (`informe.py`): HTML autocontenido con estilo print, formato
      número español, KPIs, fuentes. Botón de descarga en la app. Verificado por captura.
- [x] **Verificación headless real** (Playwright + Chrome sistema): desktop ✅ (captura
      `docs/screenshots/desktop.png`) + informe ✅ (`informe.png`). Accesible: titulares
      grandes, español llano, honesto.
- [x] App It-3 + 37 tests verde. Commit.
- [x] **Móvil verificado** (`docs/screenshots/movil.png`): renderiza accesible (columna única,
      texto grande). El blanco previo era artefacto MULTI-SESIÓN (2 páginas al mismo Streamlit
      → 2ª sesión vacía), no bug responsive. Captura en browser fresco = PASS.
- [ ] Selector de ubicación (varios concejos)→PVGIS. Diferido (opcional).

### It-3b — pase de honestidad (correcciones advisor)
- [x] **CAPEX premium = ASUNCIÓN, no dato**: estructura altura-vacuno real +50-100%, no +30%.
      Default subido a +60% y EXPUESTO como slider de sensibilidad. Headline honesto cambia:
      ahorro 1.897 €/año, payback **8,6 años con ayuda / 14,3 sin** (antes 6,7/11,2), LCOE 0,103.
- [x] **"Validado <1% vs PVGIS" era circular** (POA tomada de PVGIS + k_system ajustado a su
      modelo) → reescrito a "modelo de pérdidas coherente con PVGIS" en app, informe y test.
- [x] **LER 1,35× repositionado**: hueco en 231 m²; ahora se vende "esquina libre + refugio +
      ingreso extra", LER como métrica técnica secundaria. App + informe.
- [x] 37 tests verde. Commit.

### It-4 — bases verificadas + entregable redactado (2026-06-28)
- [x] **GATE 1 resuelto:** Pablo confirma idea A.
- [x] **GATE 2 resuelto:** bases reales obtenidas (PDF oficial vía pdftotext). RECALIBRACIÓN:
      es **Beca Excelencia** (no "convocatoria de proyecto"). Modalidad C máster = 12×6.000 €,
      **80% expediente + 5% vídeo + 15% idea de proyecto** (texto ≤3.000 palabras). Marco
      obligatorio = despoblación rural / **modernización sector primario + tecnología +
      jóvenes** (encaje pleno). Plazo 31-jul-2026. Doc: `docs/2026-06-28-convocatoria-bases.md`.
- [x] **Entregable real redactado:** `docs/2026-06-28-idea-proyecto-impacto.md` — idea de
      proyecto a los 5 puntos de Anexo 2 (1.105/3.000 palabras), con números de la calculadora
      como respaldo. La calculadora = soporte de credibilidad, NO el entregable.

### It-5 — perfeccionar el RESPALDO (Pablo: "que funcione e impresione")
- [x] **It-5a multi-concejo**: 5 concejos ganaderos con PVGIS real (Tineo, Cangas, Somiedo,
      Teverga, Grado), coherentes con PVGIS <3%. Selector en la app.
- [x] **It-5b pulido visual**: tema rural cálido + **heatmap hora×mes "firma solar"** (Plotly)
      + barras mensuales en orden cronológico (st.bar_chart las ordenaba alfabético).
- [x] **It-5c módulo de impacto** (`impacto.py`): escala 1 granja → concejo con disciplina de
      honestidad (advisor): **retención/relevo, NO empleo creado**; denominador real (Tineo
      ~374 granjas leche, dato oficial); CO₂ con factor red ES 0,258 kg/kWh (MITECO 2025).
      Escenario 10% Tineo = **780 MWh/año, 201 t CO₂/año, 70.935 €/año** en el concejo.
      Sección en la app (hero figure para el vídeo) + bloque en el informe imprimible.
- [x] **Reconciliado pitch ↔ herramienta**: §5 del entregable reescrito con impacto agregado
      (retención no empleo) + replicabilidad con números reales por concejo. Cifras §1/§3
      verificadas contra la salida actual. 47 tests verde.

### Definición de DONE del respaldo (advisor)
Acabado cuando cada cifra del texto ≤3.000 palabras esté (a) producida por la herramienta y
(b) citada o marcada como asunción. ✅ cumplido. Más gráficos = rendimientos decrecientes.

### It-6 — pulido de entregables (a petición de Pablo)
- [x] **Pitch humanizado + más cercano**: pasada anti-IA (paralelismos negativos rotos,
      0 guiones largos, menos negrita, reglas de tres deshechas) + voz de autor en 1ª persona
      + tono más cercano en intro y cierre. 1.335/3.000 palabras. Commits `b70befa` + (este).
- [x] **Guion del vídeo de motivación** (`docs/2026-06-28-guion-video.md`): plantilla a la
      estructura del Anexo 2 (presentación, criterios máster, valor para él y su entorno,
      planes, CV no académico), con tiempos, versión seguida y notas de grabación. Huecos
      `[PABLO: ...]` para datos personales reales (NO inventados).

### Pendiente (de Pablo, no autónomo)
- [ ] Rellenar los huecos `[PABLO: ...]` del guion con datos reales + grabar (≤2 min).
- [ ] Leer/validar el pitch (¿voz OK?).
- [ ] **VERIFICAR si el formulario FCRA admite adjunto/enlace** (decide si el jurado ve la app).
- [ ] **GATE elegibilidad (duro):** residencia Asturias + matrícula ≥60 cr + cuenta/ruralvia/
      débito Caja Rural antes del cierre (o Fyin).
- [ ] Rellenar el formulario telemático FCRA.
- [ ] Opcional: push GitHub (GATED, esperar OK Pablo).

## 2026-06-28 · Vídeo animado (Remotion) + limpieza de proyectos

- [x] **Vídeo de 2 min animado estilo Nate Herk** en `video/` (Remotion + ffmpeg, node ya
      instalado). Composición `BecaVideo` (120 s, 1920×1080, 30 fps): cabeza parlante +
      overlays (chips de sección, titulares, palabras-clave con *pop* escalonado, **mapa
      mental** Máster→Energía/Sistemas/Inversiones/Territorio, rótulo, barra de progreso) +
      **cierre con la app** (capturas con zoom Ken Burns). Estilo **Equilibrado** (Pablo lo
      eligió): los overlays ilustran SU historia; el proyecto protagoniza solo el final
      (respeta el baremo personal del Anexo 2).
- [x] Cámara: `OffthreadVideo` de `public/pablo.mp4`, *gated* por prop `hasFootage`
      (placeholder con instrucciones mientras no haya clip).
- [x] **Bug cazado por advisor + corregido:** la cámara se montaba dentro de cada `<Sequence>`
      → el clip se **reiniciaba en cada sección** (y se perdía el audio del cierre). Arreglo:
      una sola instancia a nivel raíz, 120 s; el cierre la tapa con fondo opaco pero el audio
      sigue. **Verificado** con un clip-señuelo cronometrado: el contador sube 14→15 cruzando
      el límite de los 15 s (antes se reiniciaba a 0).
- [x] Verificación empírica: `Sample` 5 s → mp4 (ffprobe h264/aac); `BecaVideo` completo →
      `out/beca-video.mp4` (120,04 s, 1920×1080); stills de intro/mapa-mental/cierre revisados.
- [x] `README.md` de uso + skill global reutilizable `~/.claude/skills/video-animado/`.
- [x] **Limpieza AIOS** (fuera de este proyecto): borrados `sreca` (reemplazado por este),
      `synertia` y `aios-second-brain` (Pablo aprobó); `kinesis` conservado (sin backup).
- [x] Calculadora sigue **47/47 tests verde**; PROJECT.md actualizado.

### Pendiente de Pablo (vídeo)
- [ ] Grabar el clip (horizontal, cara y hombros, 2 min) → `video/public/pablo.mp4`.
- [ ] Poner `hasFootage: true` en `src/Root.tsx` y `npm run render`.
- [ ] Ajustar tiempos de sección en `src/script.ts` para que cuadren con su locución real
      (previsualizar con `npm run studio`).

## 2026-06-29 · It-7 — perfeccionar la app (UI pro-limpia + marco legal con fuentes)

Foco del handoff `docs/handoffs/2026-06-28-perfeccionar-app.md`: app más amigable+pro,
lectura del marco legal con fuentes, benchmark de competidores. Trabajo **view-only**
(núcleo de cálculo intacto → los 47 tests siguen verde).

- [x] **Investigación legal verificada EN FUENTE** (no de memoria; el caveat del handoff se
      confirmó, no estaba stale):
  - Autoconsumo: **RD 244/2019** (BOE-A-2019-5089), vigente, modificado por **RDL 7/2026**.
  - Agrivoltaica + PAC: **RD 916/2025** (14-oct-2025, BOE-A-2025-20583) modifica el art.
    9.12 del RD 1048/2022 → la parcela agrivoltaica mantiene el **100% de superficie
    elegible** (vs solar normal = improductiva) *si la agricultura sigue siendo la principal*.
    **Criterios técnicos (altura, ocupación, merma) = POR CONCRETAR** por desarrollo posterior
    → confirma la disciplina "ayuda = upside, no cimiento".
  - Ayudas jóvenes Asturias: **AYUD0518T01** (oficial) — prima 25.000-50.000 € + incrementos
    (láctea, extensiva, mujer, ecológica); marco PEPAC 2023-27 / Reg. (UE) 2021/2115.
- [x] **Benchmark de competidores** (firecrawl): EnergySage (dirección→factura→ahorro, ultra
      simple, lidera con el ahorro), Clean Energy Project Builder (payback + valor 10 años +
      TIR). Patrón adoptado: **pocos inputs + resultado-primero + transparencia de fuentes**.
- [x] **Identidad visual = pro-limpia** (Pablo lo eligió; hand-drawn se queda en el vídeo).
      Diseño con `ui-ux-pro-max`: paleta verde bosque #0f7a47 + oro solar + crema, fuente
      **Fira Sans**, KPI cards (borde lateral de color, label en mayúsculas + valor grande),
      chips numerados de sección. Accesibilidad mantenida como **suelo duro** (columna única,
      texto grande, español llano) — NO se convirtió en rejilla BI densa.
- [x] **Nuevo `.streamlit/config.toml`** (tema pro), **vista `app/ui/app.py` rediseñada**
      (8 secciones, banda hero de 3 KPI, inputs en card, panel legal).
- [x] **NUEVO `app/core/legal.py`** — marco legal como datos estructurados (tema/resumen/
      estado/norma/fuente_url) con etiqueta de estado (`vigente`/`principio`/`por_concretar`)
      y enlace a la fuente oficial. La rentabilidad se sostiene **sin** ayudas (texto explícito).
- [x] **NUEVO `tests/test_legal.py`** (4 guards): toda entrada con fuente https, dominio
      oficial (boe.es/asturias.es/europa.eu/…), estado válido, y el caveat agrivoltaico
      presente y etiquetado. Blinda la disciplina "citar en fuente". **51/51 tests verde.**
- [x] **Verificación headless** (Playwright bundled + Chrome vía CDP): desktop ✅
      (hero, KPI band 1.897 €/43%/8,6 años, secciones 3-5, cards legales con badges+enlaces
      BOE, informe, footer) + **móvil** ✅ (reflow a columna única, cards apiladas, texto
      grande). Capturas en `/tmp/agri-final-*.png`, `/tmp/agri-mobile*.png`.
      GOTCHA observado: Streamlit 1.58.0 sirve UNA sesión buena y al hacer `reload` se queda
      en blanco → verificar siempre en **primer load** de un server fresco, sin recargar.

### Done-bar de "perfeccionar" (cumplido salvo visto bueno de Pablo)
(a) lee pro Y pasa accesibilidad ✅ · (b) panel legal con cada cifra en fuente + estado +
"upside" explícito ✅ · (c) 51/51 verde + guard legal ✅ · (d) **Pablo aprueba el look**
(pendiente — revisar capturas).

### Pendiente / posible siguiente iteración
- [ ] Visto bueno de Pablo al look pro-limpio.
- [ ] (opcional) Subir más el listón del benchmark: comparador lado a lado, o un “¿y si…?”
      con escenarios guardados.
- [ ] (opcional) Deploy 1-click a Streamlit Community Cloud para que el jurado lo abra.

## 2026-06-29 · It-8 — rediseño VISUAL-FIRST enterprise (Pablo redirigió)

Pablo, tras pedir verla: **"demasiado texto; todo implícito en gráficas/modelos; nada de
prosa; fondo blanco, verde/azul/naranja tipo EDP/PowerBI/AWS/Oracle; sin emojis ni imágenes;
todo calculado desde los datos que se importen".** Forks clavados con él (AskUserQuestion):
import = mínimos + CSV opcional · texto = visual puro 0 prosa · legal = FUERA de la app
(va al informe). It-7 (panel legal en la app, look cálido) → descartado.

- [x] **Tema enterprise** (`.streamlit/config.toml` + CSS): fondo BLANCO, **IBM Plex Sans**,
      paleta verde `#107c41` / azul `#0a6ed1` / naranja `#ea7600` sobre blanco. Sin emojis,
      sin imágenes. `layout="wide"`.
- [x] **`app/ui/app.py` reescrita visual-first** — fuera TODA la prosa (`st.caption`/`st.info`/
      párrafos). La información vive en gráficas + títulos cortos + leyendas:
      KPI cards (borde superior de color) · **donuts** cobertura/autoconsumo (Plotly) ·
      **gauge THI** con zonas verde/ámbar/naranja/rojo + aguja · **barra de uso del suelo**
      (pasto con luz vs sombra) + LER · **curva generación-vs-consumo** del día medio (el
      desfase sol-mediodía / ordeño-alba-ocaso se VE, sin explicarlo) · barras mensuales ·
      heatmap firma solar · KPIs de impacto. Botón de informe sin emoji.
- [x] **Import de consumo real** (lo que pidió): `app/core/importador.py` `parse_consumo()`
      (CSV robusto: `;`/`,`, coma decimal ES, cabecera; toma la última columna numérica; 24
      valores→curva diaria, 8760→horario anual con perfil medio, 12→mensual, otro→suma anual).
      `st.file_uploader` → si hay CSV, **consumo y forma horaria reales** alimentan autoconsumo
      y economía; si no, estimación por vacas. Caption "Importado/Estimado".
- [x] **Núcleo extendido (aditivo, núcleo de cálculo intacto):** `perfil.simular_autoconsumo`
      acepta `pesos_carga` (curva 24 h real); `economics.evaluar_economia` acepta
      `consumo_anual_override`. Nuevos tests: `test_importador.py` (6, incl. **integración
      glue import→cálculo mueve KPI**) + `test_consumo_override_se_usa`. **58/58 verde.**
- [x] **Legal movido al INFORME** (Pablo): `informe.py` ahora monta `MARCO_LEGAL` (badges de
      estado + enlaces oficiales) → `legal.py` deja de estar huérfano y `test_legal` sigue vivo.
      Emoji del título del informe quitado.
- [x] **Advisor cazó 4 (corregidos):** (1) **CSV sin probar e2e** → verificado la ruta exacta
      de la app en Python (24h: autoconsumo 42→74%, ahorro 1.897→2.696 €; 8760: cobertura
      42,5→43,9%) + test de integración; (2) THI gauge "74.4"→`valueformat=".0f"`="74";
      (3) texto inglés del uploader ("200MB per file") → CSS oculta las instrucciones;
      (4) `legal.py` huérfano → cableado al informe.
- [x] **Verificación visual** (browser-harness, first-load): dashboard enterprise OK — KPIs,
      donuts (cobertura azul / autoconsumo naranja), gauge THI con zonas, barra uso del suelo,
      **curva gen-vs-consumo** (el money shot), barras + heatmap. Capturas `/tmp/it8-1..4.png`.

### BLOQUEO de visualización (importante)
Streamlit 1.58.0 en esta máquina sirve **UNA sesión buena**; cualquier **rerun o reload**
(incluido subir un CSV) deja el server **en blanco** para todos. Verificado con flags
robustos (CORS/XSRF off, fileWatcher none) — persiste. Por eso:
- **Para ver la app local:** abrir un server **recién arrancado, primer load, SIN recargar**.
- **Fix permanente recomendado:** desplegar a **Streamlit Community Cloud** (URL estable, sin
  el quirk de WS local, el jurado la abre). Requiere push a GitHub público = **GATED** (OK Pablo).
- browser-harness usa el Chrome REAL de Pablo (tabs privados Alpaca/Gmail/trading) → NO usar
  `ensure_real_tab`; targetear con `new_tab`+`current_tab`. La conexión CDP pide "Allow" en
  chrome://inspect (acción manual de Pablo). Móvil = CDP `setDeviceMetricsOverride`.

### Done-bar It-8: (a) visual-first 0 prosa ✅ (b) enterprise blanco+verde/azul/naranja, sin
emojis/imágenes ✅ (c) import CSV funcionando+probado ✅ (d) legal en el informe ✅ (e) 58/58 ✅
(f) **Pablo aprueba el look + decide deploy = PENDIENTE.**

## Checkpoints para Pablo (revisar cuando vuelva)
- ¿Idea A correcta? (si no, revertir barato — spec §0).
- ¿Geometría v1 = bajo-panel-elevado OK? (spec §6).
- **¿Aprobado el look enterprise visual-first (It-8)?**
- **¿Desplegar a Streamlit Cloud (push GitHub público) para verla/que la abra el jurado?**

## 2026-06-30 · It-9 — app multi-página, cualquier ubicación

Pablo redirigió It-8: "muy mal organizada, todo amontonado, una sola vista" + (s2) "que
sirva para diferentes ubicaciones, que el usuario meta todos los datos" + UI más profesional
+ paleta renovable verde Asturias. Validado por mockup antes de construir
(`docs/mockups/2026-06-29-multipagina-mockup.html` v2). Diseño:
`docs/2026-06-29-multipagina-design.md`.

- **Mecanismo**: `st.navigation` + `st.Page` (5 ventanas: Resumen·Recurso y mercado·
  Economía·Doble uso·Informe), sidebar global "Tus datos" → cómputo del núcleo 1× por
  escenario. Nuevos módulos UI: `theme.py` (paleta verde), `charts.py` (gráficas canteadas),
  `scenario.py` (entradas + cómputo), `app/ui/views/*.py` (una por ventana). Entry
  `streamlit_app.py` reescrito (antes importaba el dashboard single-page).
- **Cualquier ubicación** (núcleo): `solar.ubicacion_pvgis(lat,lon)` (stdlib urllib+json,
  **sin deps nuevas**) → PVGIS PVcalc v5.2 en vivo, cacheado (`st.cache_data`), con fallback.
  `Ubicacion` extendida (slope/azimuth/lat/lon/pérdidas/tamb_estimada). Presets de concejo =
  dato horneado (sin red); "Otra ubicación" = PVGIS. Tamb = default norte-España (2º orden).
- **Precio = lo mete el usuario** (compra/excedente editables, default 0,18/0,06 + referencia
  PVPC citada de texto). PENDIENTE: snapshot/serie PVPC verificada en fuente.
- **NUEVO cálculo**: `economics.flujo_caja_25a` (degradación 0,5 %/año + reemplazo inversor
  año 12) + 3 tests. Núcleo reutilizado intacto.
- **Verificación** (Playwright headless + Chrome del sistema, NO el Chrome de Pablo):
  - 5 ventanas renderizan, **0 excepciones**, server recién arrancado.
  - **Interacción** (lo que de verdad importa): slider→KPIs cambian (1.878→3.756 €), **subir
    CSV** sin blank, **PVGIS-on-rerun** (Otra ubicación→Madrid) sin blank, coords 40,4 en
    Recurso. → **El blank-gotcha de It-8 NO reprodujo** en server fresco con reruns/CSV/PVGIS
    (era específico del código/sesión de It-8, no de todo rerun). Cloud sigue recomendado
    (PVGIS necesita red; jurado abre URL estable).
  - PVGIS live coherente: Teverga 1.160 / Madrid 1.676 / Sevilla 1.739 kWh/kWp.
  - **64 tests verde** (58 + 3 PVGIS + 3 cashflow). Fixes: clamp kwp (default>max crash),
    ligaduras de iconos Material, `split_bar` parametrizado, títulos duplicados.

### Pendiente It-9
- Fijar **precio PVPC en fuente** (decisión de Pablo: ¿shippear con default+cita o verificar
  serie antes de deploy?).
- Borrar/archivar `app/ui/app.py` (single-page It-8, superseded).
- Deploy a Streamlit Cloud (push GitHub) — manual de Pablo.

## 2026-07-04 · It-10 — identidad Prau Solar + profundidad técnica + pulido de producto

Goal de sesión: app completa lista para desplegar, con personalidad y sin rastro de
plantilla. Skill `impeccable` (registro product) como guía del pulido; PRODUCT.md y
DESIGN.md creados en raíz como contexto de diseño durable.

- **Identidad**: nombre de producto **Prau Solar** ("prau" = prado en asturiano; propuesta,
  1 constante en `theme.py`), tagline reutiliza "Sol y pasto en la misma finca". Wordmark
  en sidebar (CSS ::before sobre stSidebarNav), overline de marca sobre el título de cada
  página, `footer()` con fuentes y descargo, `page_title` + menú About. Nav estilizada
  (activa verde sobre musgo).
- **Precio EN FUENTE (cerrado el pendiente It-9)**: referencia oficial en Recurso y mercado:
  precio medio final del mercado 2025 = **83,45 €/MWh** (+9,4 % vs 2024), Red Eléctrica,
  Informe del sistema eléctrico (datos provisionales enero 2026), enlazado; excedente
  referido al PVPC/ESIOS (enlace al indicador vivo). El cálculo sigue usando el precio del
  usuario; el informe HTML ahora imprime ese precio (`DatosInforme.precio_red_eur_kwh`),
  no el 0,18 fijo.
- **Profundidad Economía**: `economics.sensibilidad_payback` (rejilla ayuda × sobrecoste)
  + test de monotonía/coherencia; gráfica de sensibilidad real (línea por nivel de ayuda,
  punto SOL = tu escenario) en vez del st.info de texto.
- **Recurso**: KPI duplicado (horas sol ≡ yield) → **Estacionalidad** (mejor mes / peor);
  coordenadas "43,16° N · 6,09° O" (antes "43,160" que parecía miles).
- **Informe**: marco legal renderizado desde `legal.MARCO_LEGAL` (5 normas con badge de
  estado y enlace BOE/Principado) en vez de la tabla plana con jerga interna ("Upside, no
  cimiento", "listo para la beca" fuera del copy de usuario).
- **Pulido anti-plantilla** (bans de impeccable): fuera side-stripes (sech → kicker
  uppercase, verdict → tinte + borde completo), copy sin em dashes en todo lo visible,
  file_uploader con botón "Elegir archivo" (CSS), slider Luz al pasto corre 50→80 % (antes
  invertido), tooltips de ayuda en todos los controles, KPI "9,2 a" → "9,2" + unidad en
  subtítulo, `.streamlit/config.toml` alineado a los tokens de theme.py (antes paleta crema
  divergente).
- **Limpieza**: `app/ui/app.py` (It-8) retirado; README reescrito (Prau Solar, 5 ventanas,
  65 tests, sin emojis); capturas regeneradas (desktop/informe/móvil).
- **Verificación**: 65 tests verde; server fresco + Playwright: 5 páginas renderizan sin
  errores de consola (los 404 `/pagina/_stcore/*` en deep-load son ruido interno de
  Streamlit, reintenta en raíz); uploader "Elegir archivo" y coords verificados en DOM;
  móvil 390px apila correcto. Informe HTML: precio dinámico, sin leaks, sin em dashes
  (verificado por script).
- **Gotcha de sesión**: `pkill -f "streamlit run"` mató el dashboard de regime-trader
  (launchd lo relevantó solo). Matar por PID/cwd, nunca por patrón global; la app de
  desarrollo va en 8511, no 8501 (ocupado por regime-trader).

### Pendiente It-10
- Push a GitHub + deploy Streamlit Cloud (decisión de Pablo; el repo ya es público).
- Nombre "Prau Solar" = propuesta; cambiar en `theme.BRAND` si no convence.

## 2026-07-04 · It-11 — buscador de lugar por nombre (loop 2 h, iteración 1)

El mayor hueco para el usuario común: nadie sabe sus coordenadas. Ahora en "Otra
ubicación" escribe "Vegadeo, Asturias", pulsa Intro y la app geocodifica y consulta PVGIS.

- **Nuevo `app/core/geocodificador.py`**: Nominatim/OSM con el patrón de `ubicacion_pvgis`
  (fetch separado de `parse_nominatim` puro, `GeocodeError` tipado, fixture real
  `tests/fixtures/nominatim_vegadeo.json`). **Política Nominatim verificada en fuente**
  (operations.osmfoundation.org): máx 1 req/s, User-Agent propio, atribución, prohibido
  autocomplete → cumplimos (búsqueda al Intro, cacheada por texto, UA identificable,
  "© OpenStreetMap" junto al resultado). 5 tests nuevos (**70 verde**).
- **UI**: buscador en el sidebar con degradación a lat/lon manual si falla o no hay
  resultado; la etiqueta de ubicación pasa a ser el nombre encontrado (recortado a 3
  piezas del display_name).
- **Fix responsive KPI**: en ventana estrecha el valor partía el número ("1.80/5 €") →
  `white-space:nowrap` + `clamp()` fluido + `tabular-nums` en `.kpi-v`.
- **Verificado e2e headless**: server fresco → Otra ubicación → "Vegadeo, Asturias" →
  caption con © OSM → PVGIS vivo recalcula KPIs (payback 10,1 años, coherente con menos
  recurso en la costa occidental); live-check también Cangas de Onís (43,314/-5,066).
  KPIs enteros a 1150 y 1440 px.
- Loop de mejora activo: cron de sesión cada 2 h (job 93b66e1d).

## 2026-07-05 · It-12 — identidad, portada y escenario compartible (5 commits)

Sesión de diseño dirigida por feedback de Pablo ("diseño muy pobre, plano, poco animado;
nivel agencia"). Registrada a posteriori; detalle en los mensajes de commit.

- `294bbb4` croquis técnico SVG de la pérgola (`app/ui/croquis.py`, cifras del escenario
  real) + aviso móvil de sidebar cerrada + tests de croquis (75 verde).
- `4363581` marca pasa a **PrauSolar** (junto, wordmark dos tonos) + rediseño de la cabina
  (sidebar pino oscuro, nav con barra ámbar; `config.toml` [theme.sidebar]).
- `cd30cad` **escenario compartible por URL** (query params ⇄ sidebar) + mini-mapa OSM de
  la finca en Recurso (`charts.mapa_ubicacion`, Scattermap sin token). 79 tests.
- `538a001`+`f4dd8d5` **portada** (`views/inicio.py`): hero editorial crema con grano y
  orbes de luz, croquis animado (rayos girando, haces pulsando, nubes a la deriva),
  3 granjas tipo con cifras del núcleo real, CTAs pill con física de pulsación,
  fadeUp escalonado, `prefers-reduced-motion` respetado. 81 tests verde.

## 2026-07-05 · It-13 — pase de pulido impeccable (bugs visuales + consistencia)

Pase `impeccable polish` (registro product) con captura de las 6 ventanas en server
fresco. Cazados y corregidos:

- **BUG croquis en Doble uso**: el SVG no renderizaba (hueco en blanco + textos del SVG
  volcados como línea corrida). Causa: tag `<svg>` de apertura multilínea SIN envolver en
  `<div>` → el parser markdown de Streamlit lo destroza (en la portada funcionaba porque
  va dentro de un bloque `<div>`). Fix doble: tag de apertura en una línea (croquis.py) +
  envuelto en `<div class="croq-tec">` (hoja de plano con marco fino, token en theme.py).
- **Tarjetas de granja tipo**: las 3 decían "se paga en 9,2 años" (ratio kWp/vacas casi
  idéntico → mismo payback; olía a copy-paste). Ahora línea diferenciadora real: m² de
  pérgola (122/245/544) + "Ver esta granja" (antes "Ver su caso", rompía el tuteo).
- **Recurso reequilibrado**: el mapa sale de la columna derecha (dejaba un vacío enorme
  bajo las barras) y pasa a ancho completo bajo la fila barras|tabla ("Tu finca en el mapa").
- **Vocabulario consistente**: "Payback simple"/"Con ayuda" → "Retorno sin/con ayuda"
  (Economía); "Spread" → "Compra frente a vertido · sale a cuenta autoconsumir" (Recurso).
- **Gotcha de sesión**: `kill $(cat pidfile)` falló silencioso → el server viejo siguió
  sirviendo módulos cacheados (`theme`/`croquis` importados no se recargan; las views sí).
  Matar por puerto (`lsof -ti tcp:8511 | xargs kill`) antes de relanzar.
- Verificado en server fresco: 6 ventanas desktop + portada/Doble uso móvil 390 px.
  81 tests verde.

## 2026-07-05 · It-14 — segundo pase: fuga del lienzo de portada + craft de gráficas

- **BUG fondo crema en Resumen**: el lienzo cálido de la portada se activaba con
  `.stApp:has(.hero)`, pero los KPI destacados llevan `class="kpi hero"` → el fondo se
  colaba en Resumen (única ventana con KPIs hero). Wrapper renombrado a `.portada`.
  Verificado por computed style: Resumen `background:none`, portada con gradiente.
- **split_bar**: porcentaje dentro de cada segmento (blanco/pizarra según fondo), eje
  fuera; su fila de ticks chocaba con la leyenda en Economía y Doble uso.
- **mensual_bars**: mejor mes en VERDE, peor en tinte claro; la estacionalidad del KPI
  se ve en la propia gráfica.
- **Resumen en llano**: donuts "Aprovechas del sol" / "Te cubre el sol" + caption con
  las cifras del escenario ("De cada 100 kWh que producen las placas, la granja usa 42…").
- Capturas README regeneradas (desktop + móvil con la portada nueva). Push a origin
  (repo público ya autorizado): `main` al día en GitHub.
- **Decimales españoles en Plotly**: `separators=",."` añadido al layout compartido
  `PLOT` → tooltips y ejes de TODAS las gráficas en formato español. Verificado por
  hover programático (`Plotly.Fx.hover`): flujo de caja año 25 "23.451 €", sensibilidad
  "14,2 años" (antes "23,451" y "14.2").

## 2026-07-05 · It-15 — ventana Comparar (escenario A/B)

Backlog nº 1 del handoff (encaja con el feedback "personalizable como SAM"). Nueva
ventana entre Doble uso e Informe.

- **`app/ui/views/comparar.py`**: la variante = `dataclasses.replace` sobre los inputs
  del panel lateral (misma finca/vacas/consumo; palancas: kWp, ayuda, sobrecoste
  pérgola, precio compra) + segundo `scenario.compute()` (sin red: la ubicación se
  reutiliza ya resuelta).
- **Tabla A/B** (`.cmp` en theme.py): 6 métricas, valores Space Grotesk tabulares y
  pill de diferencia con semántica (verde=la variante mejora, rojo=empeora, gris=igual;
  la dirección "mejor" es por-métrica: ahorro alto bien, payback bajo bien). Veredicto
  en llano ("La variante se paga 0,8 años después."). Estado vacío explícito cuando la
  variante es idéntica.
- **`charts.cashflow_compare`**: dos flujos acumulados superpuestos (verde sólido vs
  teal punteado), título-insight "dónde cruza cero cada escenario".
- **Verificado e2e en server fresco**: interacción real (slider ayuda 40→35 %) →
  tabla recalcula (+0,8 años, +1.440 € = 5 % de 28.800 ✓ coherente), pills en rojo,
  veredicto correcto, gráfica con offset solo en año 0 (física correcta: la ayuda solo
  cambia el desembolso inicial). Móvil 390 px: tabla cabía 395>356 → wrapper
  `.cmp-wrap` overflow-x + paddings compactos <640 px; ahora 356=356 sin scroll.
  81 tests verde (sin core nuevo: la ventana solo compone piezas testeadas).

## 2026-07-05 · It-16 — P90 interanual en Recurso (con fuente PVGIS, no inventado)

Cierra el backlog "P50/P90". Decisiones de alcance del resto del backlog:
- **THI estacional: DESCARTADO con criterio técnico.** THI es un índice de estrés por
  CALOR; un "THI de invierno" sería pseudo-rigor. El beneficio invernal (refugio de
  lluvia/viento) ya está cualitativo en "Beneficio agronómico" y es el mensaje honesto
  para clima oceánico.
- **Export PNG: ya existía** (modebar de Plotly al pasar el cursor, icono cámara). Nada
  que construir.

P90:
- PVGIS PVcalc v5.2 devuelve `SD_y` (desviación estándar interanual). `parse_pvgis`
  extrae `sd_rel = SD_y/E_y` (misma llamada, coherente); para los 5 concejos horneados
  se consultó PVGIS en vivo (2026-07-05) y se horneó `PVGIS_SD_REL_CONCEJOS`
  (2,7-3,9 %). OJO: se hornea la variabilidad RELATIVA, no la absoluta — el E_y de la
  llamada actual de Somiedo no cuadra con el yield horneado (punto/horizonte distinto),
  pero el cociente es espacialmente suave y sí es transferible.
- `solar.yield_p90(yield, sd_rel)` = yield·(1 − 1,282·sd_rel) (cuantil 90 normal,
  convención bancaria FV). Devuelve None sin dato: la UI oculta la fila antes que
  inventar un número.
- Recurso: filas "Año malo (P90)" y "Variabilidad entre años" en el detalle + nota en
  llano ("producción que se supera 9 de cada 10 años").
- **4 tests nuevos (85 verde)**: sd_rel del fixture real, P90 Teverga = 1.102 kWh/kWp
  (verificado también en la UI), None sin dato, los 5 concejos tienen sd_rel.

## It-13 (2026-07-06) — CERA: rebrand, nav superior, comunidad (CRM/ERP) y cuadro de mando

Pablo redirigió el producto: nombre **CERA (Comunidades Energéticas Rurales
Agroganaderas)**, look de web real con desplegables horizontales arriba (no sidebar),
SaaS con integración estilo CRM/ERP de mercado, cuadro de mando económico tipo Power BI,
y teoría defendible desde MUII/grado. Antes de tocar diseño se estudiaron 4 vídeos de
diseñadores web con IA (/watch): jerarquía visual, 60/30/10, hero=50 % del esfuerzo,
CTA sólido, animación sutil — síntesis en DESIGN.md "Principios de web real".

- **Rebrand**: `marca.py` BRAND="CERA" + SUBTITULO + tagline "Sol, pasto y energía
  compartida"; User-Agent Nominatim `cera-asturias/1.0`; informe `cera_*.html`.
- **Nav superior**: `st.navigation(position="top")` con secciones desplegables
  (Estudio ▾, Comunidad ▾, Informe ▾). Wordmark = pseudo sobre `stToolbar` (los
  `stTopNavLinkContainer` son uno por enlace; el wrapper real es `.rc-overflow`).
- **Barra "Tus datos"**: el escenario dejó la sidebar y vive en popovers píldora
  horizontales (Ubicación/Granja/Sistema/Precios/Ajuste fino/Compartir). GOTCHA: la
  portada no pinta la barra → los widgets se descartarían al visitarla; el escenario
  vigente se vuelca cada rerun a `_escenario_url` (mismas claves que el parser URL).
- **Comunidad**: `app/core/cartera.py` (pipeline CRM: prospecto→estudio→propuesta→
  instalada; JSON ida/vuelta; CSV de negocios formato importación HubSpot/Odoo CRM;
  CSV de líneas de presupuesto para Odoo/Holded) + vista Cartera (data_editor con
  `_id` oculto para casar filas tras borrados; comunidad de ejemplo calculada con el
  núcleo sin red) + vista Cuadro de mando (st.pills segmentadores, 6 KPI, barras por
  granja, donut por fase, dispersión retorno-inversión).
- **Fundamento MUII**: `docs/fundamentos-muii.md` (modelo→teoría→código→asignatura) +
  sección "Fundamento técnico" en el informe HTML (Huld/PVGIS, NOCT, IEC 61724-1,
  Duffie&Beckman, RD 244/2019, IEA/NREL LCOE, Dupraz LER, NRC THI, P90 z=1,282).
- **92 tests verde** (7 nuevos de cartera + 1 de fundamento). Verificado Playwright en
  server fresco: 9 ventanas sin excepciones, dropdown superior, e2e cartera (ejemplo →
  tabla → cuadro con 66 kWp/7.029 €/20,1 t), móvil 390px (chips envuelven, nav en »).

## It-21 (2026-07-08) — precio eléctrico en vivo REE/PVPC + jerarquía KPI

- `app/core/red_electrica.py`: precio de compra en Resumen precargado con el PVPC
  medio de hoy vía REData de REE (sin token), degrada a la referencia estática si
  falla. Fetch/parse separados, fixture real en tests, User-Agent identificable.
- Rejilla de 5 KPIs idénticos en Resumen → 1 KPI protagonista (`.kpi.mega`, relleno
  verde sólido) + 4 compactos: jerarquía real en vez de "todo del mismo tamaño".
- Título de los donuts fuera de la figura Plotly (`.donut-label`): el `title` de
  Plotly no envuelve en columnas estrechas y se recortaba (bug pendiente desde It-20).
- 97 tests verde (5 nuevos de `red_electrica`).

## It-22 (2026-07-08/09) — paleta institucional completa, cows fuera, foto de lugar

- Migración de paleta (iniciada 2026-07-06) quedó a medias: `.streamlit/config.toml`
  y varias `rgba(21,115,74,...)` sueltas en `theme.py` seguían en el verde genérico
  viejo `#15734a`. Migradas todas al verde institucional `#01603d`.
- Tokens de color deduplicados: `theme.py` y `legal.py` importan de `marca.py` (fuente
  única) en vez de repetir hex a mano en 3 sitios.
- **Primer intento de rediseño del pictograma de vaca** (primitivas → icono geométrico
  de cápsulas, más cuidado que el original). Pablo lo rechazó igualmente: "NO PONGAS
  NINGUNA VACA QUE NO ES PROFESIONAL". Ver It-23 — se retiró del todo.
- Foto real (Picos de Europa, licencia Unsplash, ver `docs/LICENSES.md`) en `.photo-band`
  de la portada — excepción puntual y documentada a la regla "sin imágenes" (`DESIGN.md`).
- Accesibilidad: área táctil del nav superior y de los chips "Tus datos" subida a 44px
  (WCAG 2.5.5) — antes ~30px, corto para el público mayor objetivo.
- Docs desincronizados (README "92 pruebas", PROJECT.md "47 tests", puerto 8501 en el
  quickstart cuando el dev real es 8511) corregidos.

## It-23 (2026-07-09) — Inicio rediseñado a nivel landing de producto serio

Pablo pidió clonar el nivel de diseño de una web de energía real (referencia externa:
oppidumenergia.com/comunidades-energeticas), adaptando contenido y motivo a CERA — no
copia literal. Alcance acordado con Pablo: completar Inicio primero, decidir después
cuánto pasa a las 8 ventanas de datos (son calculadora, no marketing; Oppidum no tiene
equivalente ahí).

- Hero en dos columnas (`.hero-grid`): texto + la demo de la pérgola sobre un círculo
  `MUSGO` de fondo (`.hero-visual`) — el producto real hace de "foto de producto".
  Titular con subrayado tipo rotulador en dorado de marca (`.mark`), no amarillo
  genérico.
- Bandas alternas blanco/menta (`.band`/`.band-mint`): beneficios (4 iconos de línea
  propios, sin fuente de iconos externa — nada de Material Symbols sin verificar que
  esté cargado), concejos verificados (chips), "qué hace CERA" (3 pasos numerados),
  FAQ acordeón (`<details>/<summary>` nativo, 6 preguntas reales, cero JS), cita-
  manifiesto centrada.
- Deliberadamente NO trasladado de Oppidum: blog (sin contenido editorial que poner),
  testimonios de cliente (CERA no tiene usuarios reales — inventar uno sería
  deshonesto ante un jurado), redes sociales en footer (no existen).
- **La vaca se retiró del todo** (`_vaca()` eliminada de `croquis.py`), tras el rechazo
  de It-22. El texto de la leyenda ("pasan las vacas y el tractor") ya comunica la
  idea sin el riesgo de un dibujo. Regla firme documentada en `DESIGN.md` § Prohibido
  — no reabrir sin que Pablo lo pida explícitamente.
- 97 tests verde. Verificado Playwright desktop (1440px) y móvil (390px), acordeón FAQ
  probado interactivamente (abre/cierra, icono rota).
