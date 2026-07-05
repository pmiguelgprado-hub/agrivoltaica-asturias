# Fundamentos técnicos de CERA — mapa modelo → teoría → asignatura

Objetivo: que cada cifra del informe y de la app se pueda **defender** delante de un
tribunal con los contenidos del Máster en Ingeniería Industrial (EPI Gijón) y del grado.
Cada fila dice qué calcula la app, en qué teoría estándar se apoya, dónde vive en el
código y con qué asignatura se defiende.

| Modelo en la app | Teoría estándar (referencia citable) | Código | Asignatura de defensa |
|---|---|---|---|
| Irradiación en plano inclinado (POA) y producción anual por ubicación | Base de datos PVGIS v5.2 del JRC (Comisión Europea); metodología Huld et al. 2012, *Solar Energy* 86 | `app/core/solar.py` (`ubicacion_pvgis`, presets horneados) | Tecnología Energética (MUII) |
| Temperatura de célula y pérdida por temperatura (NOCT, coeficiente γ) | Modelo NOCT clásico: balance térmico del módulo; Duffie & Beckman, *Solar Engineering of Thermal Processes*, cap. 23 | `app/core/solar.py` | Tecnología Energética (MUII) · Termodinámica y Transferencia de Calor (grado) |
| Performance Ratio y cadena de pérdidas (14 % sistema) | Definición IEC 61724-1; valor por defecto coherente con PVGIS | `app/core/solar.py` | Tecnología Energética (MUII) |
| Autoconsumo calculado hora a hora (perfil de ordeño vs. curva solar) | Análisis de curvas de carga y simultaneidad, estándar en sistemas de autoconsumo bajo RD 244/2019 (compensación simplificada) | `app/core/perfil.py` (`simular_autoconsumo`) | Análisis y Diseño de Sistemas Eléctricos (MUII) |
| Consumo eléctrico de la granja (516 kWh/vaca·año) | Estudio de consumos en explotaciones lecheras (Castilla y León); editable con la factura real (CSV) | `app/core/economics.py` (`consumo_granja`) + `app/core/importador.py` | Dato con fuente, no modelo |
| CAPEX/OPEX, ahorro anual, payback simple, flujo de caja a 25 años con degradación y reposición de inversor | Matemática financiera de proyectos (valoración de inversiones); práctica estándar de valoración FV (CAPEX €/kWp de mercado ES 2026) | `app/core/economics.py` (`evaluar_economia`, `flujo_caja_25a`) | Economía de la empresa / valoración de inversiones (grado) · práctica profesional de valoración FV |
| LCOE (coste nivelado de la energía) | Definición estándar IEA/NREL: coste total descontado / energía descontada | `app/core/economics.py` | Tecnología Energética (MUII) |
| Geometría agrivoltaica: GCR, luz al pasto, kWp por superficie | GCR (ground coverage ratio) = estándar de diseño FV; transmitancia al cultivo, práctica agrivoltaica | `app/core/agrivoltaic.py` | Tecnología Energética (MUII) |
| LER (Land Equivalent Ratio, doble uso del suelo) | Dupraz et al. 2011, *Renewable Energy* 36 — primer marco agrivoltaico con LER | `app/core/agrivoltaic.py` | Tecnología Energética (MUII), literatura agrivoltaica citada |
| Confort térmico del ganado (THI) | Índice temperatura-humedad, NRC 1971 (Thom 1959); umbrales de estrés en vacuno lechero | `app/core/confort.py` | Literatura zootécnica citada (apoyo, no núcleo) |
| P90 interanual del recurso | Variabilidad interanual de PVGIS (`SD_y`); P90 = P50 · (1 − 1,282·σ) con hipótesis normal — práctica de bancabilidad solar (NREL P50/P90) | `app/core/solar.py` (`yield_p90`) | Estadística (grado) · Tecnología Energética (MUII) |
| CO₂ evitado | Factor de emisión del mix eléctrico ES sin GdO: 0,258 kg/kWh (MITECO 2025) | `app/core/impacto.py` | Dato oficial con fuente |
| Marco legal (RD 244/2019, RD 916/2025, ayudas modernización 65 %) | Normas en vigor enlazadas a fuente oficial, con estado (vigente / por concretar) | `app/core/legal.py` | Normativa citada en fuente |

## Cómo defenderlo en 30 segundos

1. **El recurso no es mío**: es PVGIS (JRC), la referencia europea; yo aplico el modelo
   NOCT/γ/PR que está en cualquier texto de energía solar (Duffie & Beckman) y en
   Tecnología Energética.
2. **El autoconsumo no es un porcentaje inventado**: se simula hora a hora cruzando la
   curva de ordeño con la curva solar, como pide el análisis de cargas de Sistemas
   Eléctricos; el mismatch alba/mediodía sale solo.
3. **La economía es matemática financiera de primero**: flujo de caja, payback y LCOE con
   las definiciones estándar (IEA/NREL); los precios los pone el usuario y el CAPEX
   premium está declarado como asunción con slider de sensibilidad.
4. **El doble uso tiene literatura**: LER de Dupraz 2011; el THI y sus umbrales son NRC
   1971. Lo que no tiene dato (criterios técnicos del RD 916/2025) está marcado
   "por concretar", no se asume.

## Qué NO defiende la app (honestidad)

- No es un proyecto de detalle: no dimensiona estructura, cimentación ni protecciones
  (lo dice el descargo del informe; corresponde a instalador autorizado).
- El sobrecoste de pérgola (+30–100 %) es **asunción explícita**, no dato de mercado.
- El beneficio ganadero en clima oceánico es **refugio** (lluvia/viento), no sombra
  anti-calor; el THI asturiano de verano no llega a estrés severo.
