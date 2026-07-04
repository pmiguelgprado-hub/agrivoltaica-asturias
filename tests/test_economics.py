"""Tests del núcleo económico."""
import pytest

from app.core.economics import (
    consumo_granja,
    fraccion_autoconsumo,
    capex,
    lcoe,
    evaluar_economia,
    flujo_caja_25a,
    sensibilidad_payback,
    ANIO_REEMPLAZO_INVERSOR,
    PREMIUM_AGRIVOLTAICO,
)


def test_consumo_escala_con_vacas():
    assert consumo_granja(40) == pytest.approx(40 * 516)
    assert consumo_granja(0) == 0


def test_autoconsumo_decrece_y_acotado():
    alto = fraccion_autoconsumo(5_000, 20_000)    # poco FV vs carga
    bajo = fraccion_autoconsumo(40_000, 20_000)   # mucho FV vs carga
    assert alto > bajo
    assert 0.25 <= bajo <= 0.90
    assert 0.25 <= alto <= 0.90


def test_capex_incluye_premium_agrivoltaico():
    assert capex(10, premium=1.0) < capex(10, premium=PREMIUM_AGRIVOLTAICO)


def test_lcoe_en_rango_plausible():
    # Sistema 15 kWp, ~18 MWh/año -> LCOE típico FV 0,05-0,15 €/kWh.
    cap = capex(15)
    opex = cap * 0.015
    val = lcoe(cap, opex, 18_000)
    assert 0.04 < val < 0.18, val


def test_payback_con_ayuda_menor():
    sin = evaluar_economia(15, 18_000, 40, ayuda_frac=0.0)
    con = evaluar_economia(15, 18_000, 40, ayuda_frac=0.40)
    assert con.payback_con_ayuda_anios < sin.payback_anios
    assert con.ayuda_eur > 0


def test_evaluar_economia_coherente():
    r = evaluar_economia(15, 18_000, 40)
    assert r.autoconsumida_kwh + r.excedente_kwh == pytest.approx(18_000)
    assert r.ahorro_anual_eur > 0
    assert r.payback_anios > 0
    assert r.consumo_anual_kwh == pytest.approx(40 * 516)


def test_consumo_override_se_usa():
    # consumo real importado (CSV) manda sobre la estimación por vacas
    r = evaluar_economia(15, 18_000, 40, consumo_anual_override=30_000)
    assert r.consumo_anual_kwh == pytest.approx(30_000)


def test_flujo_caja_arranca_negativo_y_recupera():
    ec = evaluar_economia(18, 20_000, 40, ayuda_frac=0.40)
    fc = flujo_caja_25a(ec.capex_eur, ec.ayuda_eur, ec.ahorro_anual_eur, ec.opex_anual_eur)
    assert len(fc.acumulado_eur) == 26                 # año 0..25
    assert fc.acumulado_eur[0] < 0                      # inversión neta inicial
    assert fc.acumulado_eur[-1] > fc.acumulado_eur[0]   # crece con los años
    assert fc.payback_anio is not None and 0 < fc.payback_anio < 25


def test_flujo_caja_reemplazo_inversor_hace_mella():
    """En el año del reemplazo el flujo anual cae respecto al año anterior."""
    ec = evaluar_economia(18, 20_000, 40, ayuda_frac=0.40)
    fc = flujo_caja_25a(ec.capex_eur, ec.ayuda_eur, ec.ahorro_anual_eur, ec.opex_anual_eur)
    a = ANIO_REEMPLAZO_INVERSOR
    delta_reemplazo = fc.acumulado_eur[a] - fc.acumulado_eur[a - 1]
    delta_normal = fc.acumulado_eur[a - 1] - fc.acumulado_eur[a - 2]
    assert delta_reemplazo < delta_normal              # el reemplazo resta ese año


def test_flujo_caja_sin_ahorro_no_recupera():
    fc = flujo_caja_25a(20_000, 0, 0.0, 300.0)
    assert fc.payback_anio is None
    assert fc.acumulado_eur[-1] < 0


def test_sensibilidad_payback_monotona():
    """Más sobrecoste alarga el payback; más ayuda lo acorta. La rejilla es coherente
    con evaluar_economia punto a punto."""
    premiums, curvas = sensibilidad_payback(15, 18_000, 40)
    assert premiums[0] == 30 and premiums[-1] == 100
    for fila in curvas.values():
        assert all(b >= a for a, b in zip(fila, fila[1:]))     # crece con el sobrecoste
    for i in range(len(premiums)):
        assert curvas[65][i] <= curvas[0][i]                    # la ayuda acorta
    punto = evaluar_economia(15, 18_000, 40, premium=1.4, ayuda_frac=0.40)
    i40 = premiums.index(40)
    assert curvas[40][i40] == pytest.approx(punto.payback_con_ayuda_anios)
