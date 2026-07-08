# CERA — Comunidades Energéticas Rurales Agroganaderas

**Sol, pasto y energía compartida.** Plataforma de estudio y gestión de agrivoltaica
ganadera: estima, para una granja de vacuno concreta, cuánta energía produciría un
sistema fotovoltaico elevado sobre el prado, cuánto ahorraría, en cuántos años se
pagaría y cuánta luz seguiría llegando al pasto, sin retirar el suelo de la actividad
ganadera. Y da el salto de la granja a la comunidad: cartera de granjas con estados
tipo CRM, cuadro de mando económico y exportación a las herramientas de mercado.

Nacida para la Asturias rural (concejos ganaderos con datos verificados), funciona para
cualquier ubicación gracias a PVGIS. Proyecto de respaldo para las Becas Excelencia de la
Fundación Caja Rural de Asturias (reto de despoblación rural y modernización del sector
primario).

![CERA](docs/screenshots/desktop.png)

## Navegación superior, nueve ventanas y una portada

| Ventana | Qué cuenta |
|---|---|
| **Inicio** | Portada: qué hace la herramienta, tres granjas tipo con cifras reales y los tres pasos de uso. |
| **Resumen** | Las cinco cifras que importan, el día tipo de la granja y una frase-veredicto. Español llano y texto grande. |
| **Estudio ▾ Recurso y mercado** | Irradiación y firma solar hora a hora de tu ubicación (PVGIS en vivo por coordenadas), P90 interanual, tu finca en el mapa y el precio de la electricidad con referencia oficial citada. |
| **Estudio ▾ Economía** | Inversión, flujo de caja a 25 años (degradación y reemplazo de inversor incluidos) y sensibilidad al sobrecoste de la estructura. |
| **Estudio ▾ Doble uso** | Croquis técnico de la pérgola, reparto de luz entre placa y pasto, índice LER y confort del ganado (THI). |
| **Estudio ▾ Comparar** | Tu escenario frente a una variante (tamaño, ayuda, sobrecoste, precio): tabla de diferencias y flujos de caja superpuestos. |
| **Comunidad ▾ Cartera de granjas** | Cada granja estudiada, con su estado de avance (prospecto → estudio → propuesta → instalada), editable en tabla; guarda/carga en JSON y exporta negocios (CSV para CRM: HubSpot/Odoo) y líneas de presupuesto (CSV para ERP: Odoo/Holded). |
| **Comunidad ▾ Cuadro de mando** | Seguimiento económico de la comunidad al estilo Power BI: segmentadores por fase y ubicación, banda de KPI y gráficas que responden al filtro. |
| **Informe ▾** | Memoria imprimible con todas las cifras, sus fuentes, el marco legal enlazado al BOE y el fundamento técnico de cada modelo. |

Todas las ventanas leen el mismo escenario: tus datos van en la barra horizontal
**Tus datos** (ubicación, vacas, potencia, precios, ayuda) y puedes subir tu factura o
CSV de consumo real.

## Con rigor

- **Producción solar** con PVGIS v5.2: cinco concejos ganaderos con datos horneados y
  verificados (Tineo, Cangas del Narcea, Somiedo, Teverga, Grado) o cualquier coordenada
  con consulta en vivo. Modelo físico POA, NOCT, coeficiente de temperatura y PR.
- **Autoconsumo hora a hora**: cruza la generación solar con la curva real de ordeño
  (mañana y tarde) y aflora el desfase entre el sol del mediodía y el consumo.
- **Economía honesta**: muestra cuándo el sistema no se amortiza sin ayudas. El sobrecoste
  de la estructura elevada se trata como asunción ajustable, no como dato.
- **Confort animal (THI)**: en clima oceánico el beneficio de la placa elevada es el
  refugio de lluvia y viento, no la sombra contra el calor.
- **Marco legal citado en fuente**: autoconsumo (RD 244/2019), elegibilidad PAC de la
  agrivoltaica (RD 916/2025) y ayudas del Principado, cada uno con su enlace oficial.
- **Teoría defendible**: cada modelo mapeado a su referencia estándar y a la asignatura
  que lo respalda en `docs/fundamentos-muii.md`.

## Uso

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/streamlit run streamlit_app.py --server.port 8511   # http://localhost:8511
.venv/bin/python -m pytest -q                                   # 97 pruebas
```

## Estructura

```
app/core/    cálculo puro y testeado (solar, agrivoltaic, perfil, economics, confort, impacto, informe, legal, importador, cartera)
app/ui/      capa Streamlit: theme, charts, scenario (barra Tus datos) y una vista por ventana (views/)
docs/        spec de diseño, fundamentos MUII, build-log, bases de la convocatoria, capturas
tests/       97 pruebas guard (rango físico, coherencia PVGIS, honestidad del trade-off, cartera)
```

## Fuentes

PVGIS v5.2 (JRC, Comisión Europea) · precio medio final del mercado eléctrico 2025:
83,45 €/MWh (Red Eléctrica, Informe del sistema eléctrico) · consumo lácteo 516
kWh/vaca·año (estudio Castilla y León) · CAPEX FV 800-1.400 €/kWp (mercado ES 2026) ·
THI NRC 1971 · factor CO₂ red España 0,258 kg/kWh (MITECO 2025) · marco legal: BOE y
Principado de Asturias (enlaces en la app).
