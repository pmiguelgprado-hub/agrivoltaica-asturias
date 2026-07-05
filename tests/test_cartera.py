"""Tests de la cartera de granjas (comunidad como pipeline)."""
import csv
import io

import pytest

from app.core.cartera import (GranjaCartera, ESTADOS_CARTERA, agregados,
                              a_json, de_json, csv_crm, csv_erp)


def _granjas():
    return [
        GranjaCartera(nombre="Casa Xuan", ubicacion="Tineo, Asturias", vacas=40,
                      kwp=17, estado="Estudio", ahorro_anual_eur=1973,
                      capex_eur=22100, payback_anios=8.6, energia_anual_kwh=20866,
                      area_m2=231),
        GranjaCartera(nombre="La Braña", ubicacion="Teverga, Asturias", vacas=90,
                      kwp=40, estado="Propuesta", ahorro_anual_eur=4195,
                      capex_eur=51000, payback_anios=9.2, energia_anual_kwh=46000,
                      area_m2=544),
    ]


def test_agregados_suma_y_co2():
    a = agregados(_granjas())
    assert a.n_granjas == 2
    assert a.kwp_total == 57
    assert a.ahorro_total_eur == pytest.approx(6168)
    assert a.energia_total_kwh == pytest.approx(66866)
    # CO2 = kWh * 0,258 / 1000 (factor de red MITECO)
    assert a.co2_evitado_t_anio == pytest.approx(66866 * 0.258 / 1000)


def test_json_ida_y_vuelta():
    g = _granjas()
    otra = de_json(a_json(g))
    assert otra == g


def test_de_json_sanea_estado_y_claves_extra():
    texto = ('{"granjas": [{"nombre": "X", "ubicacion": "Y", "vacas": 10, '
             '"kwp": 5, "estado": "lo-que-sea", "campo_raro": 1}]}')
    out = de_json(texto)
    assert out[0].estado == "Prospecto"          # estado inválido -> default
    assert out[0].nombre == "X"


def test_csv_crm_columnas_y_filas():
    filas = list(csv.reader(io.StringIO(csv_crm(_granjas()))))
    assert filas[0] == ["Nombre del negocio", "Fase", "Importe (EUR)", "Descripción"]
    assert filas[1][0] == "Casa Xuan" and filas[1][1] == "Estudio"
    assert filas[1][2] == "22100"
    assert "17 kWp" in filas[1][3]


def test_csv_erp_lineas_de_presupuesto():
    filas = list(csv.reader(io.StringIO(csv_erp(_granjas()))))
    assert filas[0][0] == "Cliente"
    assert filas[2][0] == "La Braña"
    # unitario = capex / kwp
    assert filas[2][3] == "1275"
    assert filas[2][4] == "51000"


def test_estados_pipeline():
    assert ESTADOS_CARTERA == ["Prospecto", "Estudio", "Propuesta", "Instalada"]
