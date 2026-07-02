# 🐄☀️ Sol y pasto en la misma finca

**Calculadora de agrivoltaica ganadera para la Asturias rural.** Estima, para una granja de
vacuno concreta, cuánta energía produciría un sistema fotovoltaico elevado sobre el prado,
cuánto ahorraría, en cuántos años se pagaría y cuánta luz seguiría llegando al pasto — sin
retirar el suelo de la actividad ganadera.

Proyecto de respaldo para la idea de proyecto de las **Becas Excelencia de la Fundación Caja
Rural de Asturias** (reto de despoblación rural · modernización del sector primario).

![Calculadora](docs/screenshots/desktop.png)

## Qué hace, con rigor

- **Producción solar** con datos reales de **PVGIS v5.2** para cinco concejos ganaderos
  (Tineo, Cangas del Narcea, Somiedo, Teverga, Grado). Modelo físico POA→NOCT→γ→PR, de
  pérdidas coherente con PVGIS.
- **Doble uso del suelo**: reparto explícito de luz entre placa y pasto (GCR), índice LER.
- **Autoconsumo hora a hora**: cruza la generación solar con la curva real de ordeño
  (mañana/tarde) — aflora el desfase entre el sol del mediodía y el consumo de la granja.
  **Batería opcional** (ciclo diario, round-trip 90 %) para guardar el excedente del mediodía.
- **Economía a vida completa**: flujo de caja a **25 años** con degradación de módulos
  (0,4 %/año) y subida del precio eléctrico → **VAN, TIR, payback simple y descontado**,
  LCOE. La compensación de excedentes respeta el **tope legal del RD 244/2019** (nunca por
  encima del valor de la energía comprada), que es lo que hace antieconómico sobredimensionar.
  El sobrecoste de la estructura elevada se trata como **asunción ajustable**, no como dato.
- **Análisis de sensibilidad (tornado)**: cada supuesto a su extremo pesimista/optimista y
  su efecto en el VAN — se ve qué mueve de verdad el resultado.
- **Dimensionado recomendado**: barrido de potencias con la simulación horaria para
  encontrar el kWp que maximiza el VAN (no el que "cubre todo el consumo").
- **Confort animal (THI)**: verifica que en el clima oceánico el beneficio es **refugio**,
  no sombra contra el calor.
- **Impacto de concejo**: escala el resultado a un escenario de adopción (energía limpia,
  CO₂ evitado con el factor de la red española, ahorro que queda en el territorio).
- **Informe imprimible** descargable, con el bloque de inversión a 25 años y el marco legal
  citado en fuente oficial.

## Diseño de la interfaz

Dashboard **visual-first** (estilo balance de REE): banda hero personalizada con el nombre
de tu granja y un **dibujo de la finca que cambia con tus parámetros** (placas, luz al
pasto, vacas, batería), **Sankey de flujos de energía**, comparativa de tu concejo con
énfasis, presets de tamaño y botón de "usar el óptimo". Paleta categórica **validada para
daltonismo** (ΔE adyacente 25,0; script `validate_palette.js` del método dataviz),
medidores en lugar de donuts, marcas finas y rejilla recesiva, secuencial de un solo tono,
divergente rojo/azul solo para polaridad (tornado) y **vista de tabla accesible en cada
gráfico**. Español llano y texto grande: pensada para leerse en la mesa de la cocina.

## Honestidad por diseño

La herramienta no infla los números: muestra cuándo el sistema **no** se amortiza sin ayudas,
expone el desfase generación/ordeño, trata el sobrecoste de la estructura como incertidumbre
y etiqueta como escenario (no promesa) las cifras de adopción. Cada número lleva su fuente.

## Uso

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/streamlit run streamlit_app.py     # app en http://localhost:8501
.venv/bin/python -m pytest -q                 # 86 pruebas
```

## Estructura

```
app/core/    backbone puro y testeable (solar, agrivoltaic, perfil, economics, sensibilidad,
             confort, impacto, informe, legal, importador)
app/ui/      vista Streamlit (accesible: español llano, texto grande, imprimible)
docs/        spec de diseño, bases de la convocatoria, idea de proyecto, build-log, capturas
tests/       86 pruebas guard (rango físico, coherencia PVGIS, honestidad del trade-off,
             VAN/TIR, tope RD 244/2019, batería, tornado, dimensionado, smoke de UI)
```

## Fuentes

PVGIS v5.2 (JRC) · consumo lácteo 516 kWh/vaca·año (estudio Castilla y León) · CAPEX FV
800–1.400 €/kWp (mercado ES 2026) · THI NRC 1971 · factor CO₂ red España 0,258 kg/kWh
(MITECO 2025) · nº de explotaciones de leche (estadística ganadera de Asturias).
