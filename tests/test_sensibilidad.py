"""Tests del análisis de sensibilidad (tornado) y del dimensionado recomendado."""
import pytest

from app.core.sensibilidad import tornado_van, dimensionado_recomendado
from app.core.solar import ubicacion


def _tornado():
    return tornado_van(17, 19_000, 40, fraccion_autoconsumo=0.60,
                       consumo_anual_kwh=20_640, ayuda_frac=0.40)


def test_tornado_ordenado_por_amplitud():
    vs = _tornado()
    assert len(vs) == 5
    amplitudes = [v.amplitud for v in vs]
    assert amplitudes == sorted(amplitudes, reverse=True)


def test_tornado_direcciones_correctas():
    vs = {v.nombre: v for v in _tornado()}
    # Más sobrecoste de pérgola = peor VAN; electricidad más cara = mejor VAN (más ahorro).
    assert vs["Sobrecoste pérgola"].van_pesimista < vs["Sobrecoste pérgola"].van_optimista
    assert vs["Precio electricidad"].van_pesimista < vs["Precio electricidad"].van_optimista
    assert vs["Producción anual"].van_pesimista < vs["Producción anual"].van_optimista


def test_tornado_etiquetas_presentes():
    for v in _tornado():
        assert v.etiqueta_pesimista and v.etiqueta_optimista


def test_dimensionado_devuelve_maximo_de_su_curva():
    r = dimensionado_recomendado(20_640, 40, ubicacion("Tineo"), ayuda_frac=0.40,
                                 kwp_min=3, kwp_max=40)
    assert r.kwp_recomendado >= 3
    assert r.van_maximo_eur == pytest.approx(max(p.van_eur for p in r.curva))
    # La curva cubre el barrido completo.
    assert len(r.curva) == 38


def test_dimensionado_consumo_invalido():
    with pytest.raises(ValueError):
        dimensionado_recomendado(0, 40, ubicacion("Tineo"))


def test_mas_consumo_pide_mas_potencia():
    chica = dimensionado_recomendado(10_000, 20, ubicacion("Tineo"), ayuda_frac=0.40,
                                     kwp_max=50)
    grande = dimensionado_recomendado(40_000, 80, ubicacion("Tineo"), ayuda_frac=0.40,
                                      kwp_max=50)
    assert grande.kwp_recomendado > chica.kwp_recomendado
