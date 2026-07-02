"""Tests del flujo de caja a 25 años (VAN, TIR, payback descontado)."""
import pytest

from app.core.economics import (
    flujo_caja,
    van,
    tir,
    lcoe,
    evaluar_economia,
    VIDA_UTIL_ANIOS,
    TASA_DESCUENTO,
)


def test_flujo_estructura_basica():
    fc = flujo_caja(15_000, 9_000, 9_000, 250)
    assert len(fc.flujo_eur) == VIDA_UTIL_ANIOS + 1
    assert fc.flujo_eur[0] == -15_000
    assert fc.acumulado_eur[0] == -15_000
    assert all(f > 0 for f in fc.flujo_eur[1:])


def test_degradacion_reduce_flujo_final():
    con = flujo_caja(15_000, 9_000, 9_000, 250, degradacion=0.004, inflacion_elec=0.0)
    sin = flujo_caja(15_000, 9_000, 9_000, 250, degradacion=0.0, inflacion_elec=0.0)
    assert con.flujo_eur[-1] < sin.flujo_eur[-1]
    assert con.flujo_eur[1] == pytest.approx(sin.flujo_eur[1])  # año 1 aún sin degradar


def test_inflacion_electrica_sube_flujo():
    con = flujo_caja(15_000, 9_000, 9_000, 250, degradacion=0.0, inflacion_elec=0.02)
    sin = flujo_caja(15_000, 9_000, 9_000, 250, degradacion=0.0, inflacion_elec=0.0)
    assert con.flujo_eur[-1] > sin.flujo_eur[-1]
    assert con.van_eur > sin.van_eur


def test_van_positivo_proyecto_sano_y_tir_supera_tasa():
    # Proyecto típico de la calculadora: 17 kWp, ahorro ~2.400 €/año, CAPEX 27k.
    fc = flujo_caja(27_200, 11_000, 8_000, 400)
    assert fc.van_eur > 0
    assert fc.tir_frac is not None and fc.tir_frac > TASA_DESCUENTO
    assert fc.payback_descontado_anios is not None
    # El payback descontado siempre es más tardío que el simple.
    ahorro_a1 = fc.flujo_eur[1]
    assert fc.payback_descontado_anios > 27_200 / ahorro_a1 * 0.9


def test_proyecto_ruinoso_sin_payback():
    fc = flujo_caja(500_000, 1_000, 500, 5_000)
    assert fc.van_eur < 0
    assert fc.payback_descontado_anios is None


def test_van_tasa_cero_es_suma():
    flujo = [-100.0, 60.0, 60.0]
    assert van(flujo, 0.0) == pytest.approx(20.0)


def test_tir_caso_conocido():
    # -100 hoy, +110 en un año -> TIR = 10 %.
    assert tir([-100.0, 110.0]) == pytest.approx(0.10, abs=1e-4)


def test_tir_sin_solucion():
    assert tir([-100.0, -50.0]) is None


def test_lcoe_con_degradacion_mayor_que_sin():
    # Menos energía a lo largo de la vida -> kWh propio algo más caro.
    sin = lcoe(24_000, 360, 19_000)
    con = lcoe(24_000, 360, 19_000, degradacion=0.004)
    assert con > sin
    assert con == pytest.approx(sin, rel=0.10)  # efecto pequeño, no un vuelco


def test_lcoe_degradacion_cero_coincide_con_formula_crf():
    assert lcoe(24_000, 360, 19_000, degradacion=0.0) == pytest.approx(
        lcoe(24_000, 360, 19_000))


def test_compensacion_excedente_topa_en_energia_comprada():
    from app.core.economics import compensacion_excedente
    # Poco excedente: se paga entero a 0,06.
    assert compensacion_excedente(1_000, 10_000) == pytest.approx(60.0)
    # Excedente enorme frente a poca compra: topa en el valor de lo comprado.
    assert compensacion_excedente(100_000, 1_000) == pytest.approx(1_000 * 0.18)
    # Sin compra de red no hay nada que compensar.
    assert compensacion_excedente(5_000, 0) == 0.0


def test_sobredimensionar_no_infla_van():
    """Con el tope RD 244/2019, duplicar el FV más allá del óptimo no duplica el VAN."""
    chico = evaluar_economia(15, 18_000, 40, ayuda_frac=0.40,
                             fraccion_autoconsumo_override=0.60)
    enorme = evaluar_economia(60, 72_000, 40, ayuda_frac=0.40,
                              fraccion_autoconsumo_override=0.25)
    assert enorme.flujo_con_ayuda.van_eur < 4 * max(chico.flujo_con_ayuda.van_eur, 1.0)


def test_evaluar_economia_incluye_flujos():
    r = evaluar_economia(15, 18_000, 40, ayuda_frac=0.40)
    assert r.flujo_sin_ayuda is not None and r.flujo_con_ayuda is not None
    # La ayuda reduce el desembolso -> mejor VAN y mejor TIR.
    assert r.flujo_con_ayuda.van_eur > r.flujo_sin_ayuda.van_eur
    assert r.flujo_con_ayuda.flujo_eur[0] == pytest.approx(-(r.capex_eur - r.ayuda_eur))
