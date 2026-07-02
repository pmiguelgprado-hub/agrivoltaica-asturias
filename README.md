# Teitu — sol y pasto en la misma finca

**Calculadora de agrivoltaica ganadera para la Asturias rural.** Estima, para una granja de
vacuno concreta, cuánta energía produciría un sistema fotovoltaico elevado sobre el prado,
cuánto ahorraría, en cuántos años se pagaría y cuánta luz seguiría llegando al pasto — sin
retirar el suelo de la actividad ganadera.

**¿Por qué "Teitu"?** El *teitu* es el techo vegetal de las cabañas de Somiedo y Teverga
que lleva siglos dando refugio al ganado en las brañas. La placa elevada es un teitu
moderno: refugio para las vacas, energía para la granja.

Proyecto de respaldo para la idea de proyecto de las **Becas Excelencia de la Fundación Caja
Rural de Asturias** (reto de despoblación rural · modernización del sector primario).

![Calculadora](docs/screenshots/desktop.png)

## Qué hace, con rigor

- **Producción solar** con datos reales de **PVGIS v5.2** para cinco concejos ganaderos
  (Tineo, Cangas del Narcea, Somiedo, Teverga, Grado). Modelo físico POA→NOCT→γ→PR, de
  pérdidas coherente con PVGIS. Comparativa de productividad entre concejos.
- **Doble uso del suelo**: reparto explícito de luz entre placa y pasto (GCR), índice LER.
- **Autoconsumo hora a hora**: cruza la generación solar con la curva real de ordeño
  (mañana/tarde) — aflora el desfase entre el sol del mediodía y el consumo de la granja.
- **Economía honesta**: ahorro, amortización (flujo de caja a 25 años, con y sin ayuda) y
  LCOE con precios citados (ES 2026). El sobrecoste de la estructura elevada se trata como
  **asunción ajustable**, no como dato. Si no se amortiza en la vida útil, lo dice.
- **Confort animal (THI)**: verifica que en el clima oceánico el beneficio es **refugio**,
  no sombra contra el calor.
- **Impacto de concejo**: escala el resultado a un escenario de adopción (energía limpia,
  CO₂ evitado con el factor de la red española, ahorro que queda en el territorio).
- **Marco legal y ayudas** en pestaña propia: autoconsumo (RD 244/2019), agrivoltaica
  elegible PAC (RD 916/2025), ayudas de modernización e incorporación de jóvenes
  (Asturias) — cada afirmación con su enlace al BOE / Principado, con estado
  (vigente / por concretar).
- **Consumo real importable**: sube tu factura/CSV (24 h, 12 meses u horario anual) y el
  cálculo usa tus datos; hay plantilla de ejemplo descargable.
- **Informe imprimible** descargable, con la tabla de supuestos y el marco legal citado.

## Honestidad por diseño

La herramienta no infla los números: muestra cuándo el sistema **no** se amortiza sin ayudas
(o nunca), expone el desfase generación/ordeño, trata el sobrecoste de la estructura como
incertidumbre y etiqueta como escenario (no promesa) las cifras de adopción. Cada número
lleva su fuente.

## Uso

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/streamlit run streamlit_app.py     # app en http://localhost:8501
.venv/bin/python -m pytest -q                 # 63 pruebas
```

## Estructura

```
app/core/    backbone puro y testeable (solar, agrivoltaic, perfil, economics, confort, impacto, legal, informe)
app/ui/      vista Streamlit (accesible: español llano, texto grande, imprimible)
docs/        spec de diseño, bases de la convocatoria, idea de proyecto, build-log, capturas
tests/       63 pruebas guard (rango físico, coherencia PVGIS, honestidad del trade-off)
```

## Fuentes

PVGIS v5.2 (JRC) · consumo lácteo 516 kWh/vaca·año (estudio Castilla y León) · CAPEX FV
800–1.400 €/kWp (mercado ES 2026) · THI NRC 1971 · factor CO₂ red España 0,258 kg/kWh
(MITECO 2025) · nº de explotaciones de leche (estadística ganadera de Asturias) ·
BOE (RD 244/2019, RD 916/2025) · Principado de Asturias (modernización, AYUD0518T01).
