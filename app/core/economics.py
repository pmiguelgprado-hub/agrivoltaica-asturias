"""Núcleo económico: ahorro, payback y LCOE para la granja.

Valor anclado en INGENIERÍA + ECONOMÍA (no en ayudas pendientes). La línea PAC se
calcula aparte como UPSIDE, nunca como cimiento del payback (lección Sreca, spec §5).

Fuentes de los datos (ES 2026):
- Consumo eléctrico granja vacuno lechero: 516 kWh/vaca·año (estudio Castilla y León,
  scielo S0004-05922013000300013; ~51 kWh por 1.000 kg de leche).
- CAPEX FV autoconsumo: 800-1.400 €/kWp (Cambio Energético 2026); base media usada 1.000.
- Precio compra electricidad agraria/PVPC ~0,18 €/kWh; excedente compensado ~0,06 €/kWh.

ASUNCIÓN (no citada, expuesta como sensibilidad en la UI): el sobrecoste de la estructura
agrivoltaica ELEVADA a altura de vacuno (pérgola alta ~4 m, cargas de viento, protección
frente al ganado) NO está tomado de una fuente. La literatura sitúa el premium entre +50 %
y +100 % sobre ground-mount; aquí el default es +60 % y el usuario lo ajusta con un control
de sensibilidad. Es el número que más afecta al payback -> se trata como variable, no dato.
"""
from __future__ import annotations

from dataclasses import dataclass

# --- Defaults (editables en la UI) ---
KWH_POR_VACA_ANIO = 516.0       # consumo eléctrico medio por vaca productora (citado)
CAPEX_BASE_KWP = 1000.0         # €/kWp instalación FV estándar (citado)
PREMIUM_AGRIVOLTAICO = 1.60     # ASUNCIÓN: sobrecoste estructura elevada (rango 1,3-2,0)
OPEX_FRAC_CAPEX = 0.015         # O&M anual como fracción del CAPEX
PRECIO_COMPRA = 0.18            # €/kWh
PRECIO_EXCEDENTE = 0.06         # €/kWh
VIDA_UTIL_ANIOS = 25
TASA_DESCUENTO = 0.04
# Degradación anual de módulos de silicio: ~0,4 %/año (mediana NREL/Fraunhofer para
# c-Si moderno; las garantías de fabricante suelen asegurar ≥84,8 % a los 25 años).
DEGRADACION_ANUAL = 0.004
# Escalada anual del precio de la electricidad. Conservador frente al histórico ES
# (el IPC eléctrico de la última década lo supera); tratado como sensibilidad.
INFLACION_ELECTRICIDAD = 0.02


@dataclass
class FlujoCaja:
    """Flujo de caja de la inversión a lo largo de la vida útil.

    El año 0 es el desembolso (CAPEX neto de ayuda); los años 1..n son el ahorro
    anual con degradación de módulos y escalada del precio eléctrico.
    """
    flujo_eur: list[float]               # año 0..n (año 0 negativo = inversión)
    acumulado_eur: list[float]           # suma corriente (sin descontar)
    van_eur: float                       # valor actual neto a la tasa de descuento
    tir_frac: float | None               # tasa interna de retorno (None si no converge)
    payback_descontado_anios: float | None   # con valor del dinero; None si no llega


@dataclass
class ResultadoEconomico:
    consumo_anual_kwh: float
    energia_anual_kwh: float
    fraccion_autoconsumo: float     # fracción de la GENERACIÓN autoconsumida
    autoconsumida_kwh: float
    excedente_kwh: float
    cobertura_demanda: float        # autoconsumida / consumo
    capex_eur: float
    opex_anual_eur: float
    ahorro_anual_eur: float
    payback_anios: float            # simple, sin ayudas
    lcoe_eur_kwh: float
    # Upside (separado): con ayuda a fondo perdido
    payback_con_ayuda_anios: float
    ayuda_eur: float
    # Inversión a vida completa (25 años, degradación + inflación eléctrica)
    flujo_sin_ayuda: FlujoCaja | None = None
    flujo_con_ayuda: FlujoCaja | None = None


def consumo_granja(n_vacas: float, kwh_vaca: float = KWH_POR_VACA_ANIO) -> float:
    if n_vacas < 0:
        raise ValueError("n_vacas debe ser >= 0")
    return n_vacas * kwh_vaca


def fraccion_autoconsumo(generacion_kwh: float, consumo_kwh: float) -> float:
    """Fracción de la generación que se autoconsume (heurística sin batería).

    Decrece al sobredimensionar el FV respecto a la carga. Aproximación documentada
    (a refinar con perfil horario de ordeño en It-3). Acotada a [0,25 ; 0,90].
    """
    if generacion_kwh <= 0 or consumo_kwh <= 0:
        return 0.0
    ratio = generacion_kwh / consumo_kwh
    return max(0.25, min(0.90, 0.95 - 0.45 * ratio))


def capex(kwp: float, base_kwp: float = CAPEX_BASE_KWP,
          premium: float = PREMIUM_AGRIVOLTAICO) -> float:
    if kwp <= 0:
        raise ValueError("kwp debe ser > 0")
    return kwp * base_kwp * premium


def factor_recuperacion_capital(r: float = TASA_DESCUENTO, n: int = VIDA_UTIL_ANIOS) -> float:
    if r == 0:
        return 1.0 / n
    return r * (1 + r) ** n / ((1 + r) ** n - 1)


def lcoe(capex_eur: float, opex_anual_eur: float, energia_anual_kwh: float,
         r: float = TASA_DESCUENTO, n: int = VIDA_UTIL_ANIOS,
         degradacion: float = 0.0) -> float:
    """Coste nivelado de la energía [€/kWh].

    Con `degradacion` > 0 usa la definición completa (costes descontados / energía
    descontada); con 0 se reduce exactamente a la fórmula clásica CRF.
    """
    if energia_anual_kwh <= 0:
        raise ValueError("energia_anual_kwh debe ser > 0")
    if degradacion == 0.0:
        crf = factor_recuperacion_capital(r, n)
        return (capex_eur * crf + opex_anual_eur) / energia_anual_kwh
    costes = capex_eur + sum(opex_anual_eur / (1 + r) ** t for t in range(1, n + 1))
    energia = sum(energia_anual_kwh * (1 - degradacion) ** (t - 1) / (1 + r) ** t
                  for t in range(1, n + 1))
    return costes / energia


def van(flujo_eur: list[float], r: float = TASA_DESCUENTO) -> float:
    """Valor actual neto de un flujo (índice = año; el año 0 no se descuenta)."""
    return sum(f / (1 + r) ** t for t, f in enumerate(flujo_eur))


def tir(flujo_eur: list[float], precision: float = 1e-6) -> float | None:
    """Tasa interna de retorno por bisección. None si no hay cambio de signo en (-0,99; 3)."""
    lo, hi = -0.99, 3.0
    v_lo, v_hi = van(flujo_eur, lo), van(flujo_eur, hi)
    if v_lo * v_hi > 0:
        return None
    for _ in range(200):
        mid = (lo + hi) / 2
        v_mid = van(flujo_eur, mid)
        if abs(v_mid) < precision or (hi - lo) < precision:
            return mid
        if v_lo * v_mid <= 0:
            hi, v_hi = mid, v_mid
        else:
            lo, v_lo = mid, v_mid
    return (lo + hi) / 2


def compensacion_excedente(excedente_kwh: float, comprada_kwh: float,
                           precio_compra: float = PRECIO_COMPRA,
                           precio_excedente: float = PRECIO_EXCEDENTE) -> float:
    """Valor del excedente bajo compensación simplificada (RD 244/2019).

    La norma impide que lo compensado supere el valor de la energía comprada a la
    red en el periodo: el excedente que sobra de ahí no se paga. Es lo que hace
    antieconómico sobredimensionar un autoconsumo sin batería.
    """
    return min(excedente_kwh * precio_excedente, max(comprada_kwh, 0.0) * precio_compra)


def flujo_caja(capex_neto_eur: float, autoconsumida_kwh: float, excedente_kwh: float,
               opex_anual_eur: float,
               precio_compra: float = PRECIO_COMPRA,
               precio_excedente: float = PRECIO_EXCEDENTE,
               degradacion: float = DEGRADACION_ANUAL,
               inflacion_elec: float = INFLACION_ELECTRICIDAD,
               r: float = TASA_DESCUENTO, n: int = VIDA_UTIL_ANIOS,
               consumo_anual_kwh: float | None = None) -> FlujoCaja:
    """Flujo de caja a `n` años: la energía decae (degradación) y el precio sube.

    Si se pasa `consumo_anual_kwh`, la compensación del excedente se limita cada año
    al valor de la energía comprada a la red (tope del RD 244/2019).

    >>> fc = flujo_caja(15_000, 9_000, 9_000, 250)
    >>> fc.flujo_eur[0] == -15_000 and fc.van_eur != 0
    True
    """
    if capex_neto_eur < 0:
        raise ValueError("capex_neto_eur debe ser >= 0")
    flujo = [-capex_neto_eur]
    for t in range(1, n + 1):
        f_energia = (1 - degradacion) ** (t - 1)
        f_precio = (1 + inflacion_elec) ** (t - 1)
        autoc_t = autoconsumida_kwh * f_energia
        exced_t = excedente_kwh * f_energia
        if consumo_anual_kwh is None:
            valor_exced = exced_t * precio_excedente
        else:
            valor_exced = compensacion_excedente(
                exced_t, consumo_anual_kwh - autoc_t, precio_compra, precio_excedente)
        flujo.append((autoc_t * precio_compra + valor_exced) * f_precio - opex_anual_eur)

    acumulado: list[float] = []
    s = 0.0
    for f in flujo:
        s += f
        acumulado.append(s)

    v = van(flujo, r)
    # payback descontado con interpolación lineal dentro del año de cruce
    pb: float | None = None
    acum_desc = 0.0
    prev = -capex_neto_eur
    for t in range(1, n + 1):
        acum_desc = prev + flujo[t] / (1 + r) ** t
        if prev < 0 <= acum_desc:
            paso = acum_desc - prev
            pb = (t - 1) + (-prev / paso if paso > 0 else 0.0)
            break
        prev = acum_desc
    return FlujoCaja(flujo_eur=flujo, acumulado_eur=acumulado, van_eur=v,
                     tir_frac=tir(flujo), payback_descontado_anios=pb)


def evaluar_economia(kwp: float, energia_anual_kwh: float, n_vacas: float,
                     precio_compra: float = PRECIO_COMPRA,
                     precio_excedente: float = PRECIO_EXCEDENTE,
                     base_kwp: float = CAPEX_BASE_KWP,
                     premium: float = PREMIUM_AGRIVOLTAICO,
                     ayuda_frac: float = 0.0,
                     fraccion_autoconsumo_override: float | None = None,
                     consumo_anual_override: float | None = None,
                     degradacion: float = DEGRADACION_ANUAL,
                     inflacion_elec: float = INFLACION_ELECTRICIDAD,
                     tasa: float = TASA_DESCUENTO) -> ResultadoEconomico:
    """Economía completa. `ayuda_frac` = fracción de CAPEX a fondo perdido (upside).

    `fraccion_autoconsumo_override`: si se pasa (p.ej. de la simulación horaria en
    perfil.simular_autoconsumo), se usa en vez de la heurística.
    `consumo_anual_override`: consumo real (p.ej. importado de la factura/CSV); si no, se
    estima desde el número de vacas.
    """
    consumo = (consumo_anual_override if consumo_anual_override is not None
               else consumo_granja(n_vacas))
    sc = (fraccion_autoconsumo_override if fraccion_autoconsumo_override is not None
          else fraccion_autoconsumo(energia_anual_kwh, consumo))
    autoc = energia_anual_kwh * sc
    exced = energia_anual_kwh * (1 - sc)
    cobertura = (autoc / consumo) if consumo > 0 else 0.0

    cap = capex(kwp, base_kwp, premium)
    opex = cap * OPEX_FRAC_CAPEX
    valor_exced = compensacion_excedente(exced, consumo - autoc,
                                         precio_compra, precio_excedente)
    ahorro = autoc * precio_compra + valor_exced - opex
    payback = cap / ahorro if ahorro > 0 else float("inf")

    ayuda = cap * max(0.0, min(ayuda_frac, 0.65))   # tope 65 % fondo perdido
    cap_neto = cap - ayuda
    payback_ayuda = cap_neto / ahorro if ahorro > 0 else float("inf")

    fc_sin = flujo_caja(cap, autoc, exced, opex, precio_compra, precio_excedente,
                        degradacion, inflacion_elec, tasa, consumo_anual_kwh=consumo)
    fc_con = flujo_caja(cap_neto, autoc, exced, opex, precio_compra, precio_excedente,
                        degradacion, inflacion_elec, tasa, consumo_anual_kwh=consumo)

    return ResultadoEconomico(
        consumo_anual_kwh=consumo,
        energia_anual_kwh=energia_anual_kwh,
        fraccion_autoconsumo=sc,
        autoconsumida_kwh=autoc,
        excedente_kwh=exced,
        cobertura_demanda=cobertura,
        capex_eur=cap,
        opex_anual_eur=opex,
        ahorro_anual_eur=ahorro,
        payback_anios=payback,
        lcoe_eur_kwh=lcoe(cap, opex, energia_anual_kwh, tasa, degradacion=degradacion),
        payback_con_ayuda_anios=payback_ayuda,
        ayuda_eur=ayuda,
        flujo_sin_ayuda=fc_sin,
        flujo_con_ayuda=fc_con,
    )
