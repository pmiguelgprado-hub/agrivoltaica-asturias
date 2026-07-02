"""Tests de la batería opcional en la simulación horaria de autoconsumo."""
import pytest

from app.core.perfil import simular_autoconsumo


def test_bateria_sube_autoconsumo():
    sin = simular_autoconsumo(17, 20_640, bateria_kwh=0.0)
    con = simular_autoconsumo(17, 20_640, bateria_kwh=10.0)
    assert con.fraccion_autoconsumo > sin.fraccion_autoconsumo
    assert con.aporte_bateria_kwh > 0
    assert sin.aporte_bateria_kwh == 0.0


def test_bateria_conserva_energia():
    r = simular_autoconsumo(17, 20_640, bateria_kwh=10.0)
    # generación = autoconsumida + excedente + pérdidas de batería (± resto almacenado)
    balance = r.autoconsumida_kwh + r.excedente_kwh + r.perdidas_bateria_kwh
    assert balance == pytest.approx(r.generacion_anual_kwh, rel=0.02)
    # Pérdidas coherentes con el round-trip del 90 %: ~11 % de lo entregado
    # (más un pequeño residuo almacenado al cierre del día tipo).
    assert 0 <= r.perdidas_bateria_kwh <= 0.25 * r.aporte_bateria_kwh


def test_bateria_grande_rendimientos_decrecientes():
    b10 = simular_autoconsumo(17, 20_640, bateria_kwh=10.0)
    b40 = simular_autoconsumo(17, 20_640, bateria_kwh=40.0)
    ganancia_10 = b10.fraccion_autoconsumo
    ganancia_40 = b40.fraccion_autoconsumo
    assert ganancia_40 >= ganancia_10
    # Cuadruplicar la batería no cuadruplica el beneficio (el exceso diario es finito).
    sin = simular_autoconsumo(17, 20_640).fraccion_autoconsumo
    assert (ganancia_40 - sin) < 4 * (ganancia_10 - sin)


def test_bateria_negativa_falla():
    with pytest.raises(ValueError):
        simular_autoconsumo(17, 20_640, bateria_kwh=-1.0)


def test_sin_bateria_comportamiento_identico_al_previo():
    r = simular_autoconsumo(17, 20_640)
    assert r.autoconsumida_kwh + r.excedente_kwh == pytest.approx(r.generacion_anual_kwh)
    assert r.perdidas_bateria_kwh == 0.0
