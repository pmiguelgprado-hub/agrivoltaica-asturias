"""Tests guard del núcleo solar. Verifican el rango físico, no un número mágico."""
import pytest

from app.core.solar import (
    produccion_fv,
    ubicacion_asturias_central,
    ubicacion,
    concejos,
    factor_temperatura,
    k_system,
    PVGIS_YIELD_REF,
    PVGIS_YIELD_REF_CONCEJOS,
)


def test_todos_los_concejos_coherentes_con_pvgis():
    """Cada concejo debe quedar dentro de ±3 % del yield de PVGIS."""
    for c in concejos():
        r = produccion_fv(1.0, ubicacion(c))
        ref = PVGIS_YIELD_REF_CONCEJOS[c]
        assert abs(r.yield_kwh_kwp - ref) / ref < 0.03, (c, r.yield_kwh_kwp, ref)


def test_concejo_desconocido_falla():
    import pytest
    with pytest.raises(ValueError):
        ubicacion("Madrid")


def test_hay_varios_concejos():
    assert len(concejos()) >= 5 and "Tineo" in concejos()


def test_yield_asturias_en_rango_plausible():
    """Yield específico de Asturias (Tineo) debe caer en rango oceánico plausible."""
    r = produccion_fv(1.0)
    assert 1150 < r.yield_kwh_kwp < 1280, r.yield_kwh_kwp


def test_coherencia_con_pvgis():
    """El yield del modelo debe quedar dentro de ±5 % del de PVGIS v5.2.

    NO es validación independiente: la POA se toma de PVGIS y k_system está ajustado
    al orden de pérdidas de PVGIS (14 %), así que el acuerdo es en parte por construcción.
    Sirve como guard de regresión y como chequeo de coherencia, no como prueba de exactitud.
    """
    r = produccion_fv(1.0)
    desvio = abs(r.yield_kwh_kwp - PVGIS_YIELD_REF) / PVGIS_YIELD_REF
    assert desvio < 0.05, f"desvío {desvio:.1%} vs PVGIS"


def test_performance_ratio_en_rango():
    """PR de un sistema FV bien diseñado: ~0,72-0,84."""
    r = produccion_fv(1.0)
    assert 0.72 < r.performance_ratio < 0.84, r.performance_ratio


def test_energia_escala_lineal_con_kwp():
    r1 = produccion_fv(1.0)
    r10 = produccion_fv(10.0)
    assert r10.energia_anual_kwh == pytest.approx(10 * r1.energia_anual_kwh, rel=1e-9)


def test_kwp_no_positivo_falla():
    with pytest.raises(ValueError):
        produccion_fv(0.0)


def test_factor_temperatura_penaliza_calor():
    """Mas calor ambiente -> menor factor (derating térmico)."""
    assert factor_temperatura(25.0) > factor_temperatura(30.0)


def test_k_system_en_rango():
    # Clima oceánico nuboso: pérdidas de sistema mayores que en el sur seco.
    assert 0.78 < k_system() < 0.85


def test_doce_meses():
    u = ubicacion_asturias_central()
    assert len(u.poa_mensual) == 12
    assert len(u.tamb_mensual) == 12


# --- PVGIS para cualquier ubicación (parseo sin red, sobre fixture real) ---
import json
from pathlib import Path

from app.core.solar import (
    parse_pvgis,
    Ubicacion,
    PvgisError,
    POA_CONCEJOS,
    TAMB_ASTURIAS,
)

_FIXT = Path(__file__).parent / "fixtures" / "pvgis_teverga.json"


def test_parse_pvgis_estructura():
    p = parse_pvgis(json.loads(_FIXT.read_text()))
    assert len(p["poa_mensual"]) == 12
    assert all(x > 0 for x in p["poa_mensual"])
    assert 20 < p["slope"] < 50
    assert 900 < p["yield_ref"] < 1400
    assert 0 <= p["perdidas_pct"] < 40


def test_pvgis_reproduce_concejo_horneado():
    """PVGIS en vivo (fixture Teverga) reproduce el POA y el yield horneados (±3 %).

    Es la garantía de que generalizar a cualquier ubicación no rompe los números: la
    misma coordenada por API da lo mismo que el dato horneado verificado en It-2.
    """
    p = parse_pvgis(json.loads(_FIXT.read_text()))
    u = Ubicacion(nombre="Teverga (PVGIS)", poa_mensual=p["poa_mensual"],
                  tamb_mensual=list(TAMB_ASTURIAS), provisional=False)
    r = produccion_fv(1.0, u)
    ref = PVGIS_YIELD_REF_CONCEJOS["Teverga"]
    assert abs(r.yield_kwh_kwp - ref) / ref < 0.03, (r.yield_kwh_kwp, ref)
    for vivo, horneado in zip(p["poa_mensual"], POA_CONCEJOS["Teverga"]):
        assert abs(vivo - horneado) < 6, (vivo, horneado)


def test_parse_pvgis_meses_incompletos_falla():
    data = {
        "outputs": {"monthly": {"fixed": [{"month": 1, "H(i)_m": 50.0}]},
                    "totals": {"fixed": {"H(i)_y": 1.0, "E_y": 1.0, "l_total": 0.0}}},
        "inputs": {"mounting_system": {"fixed": {"slope": {"value": 34}, "azimuth": {"value": 0}}},
                   "location": {"latitude": 43.0, "longitude": -6.0}},
    }
    with pytest.raises(PvgisError):
        parse_pvgis(data)


# --- P90 interanual (variabilidad SD_y/E_y de PVGIS) ---
from app.core.solar import yield_p90, ubicacion, PVGIS_SD_REL_CONCEJOS, Z_P90


def test_parse_pvgis_sd_rel():
    """El fixture real trae SD_y=45,16 con E_y=1158,51 → sd_rel ≈ 3,9 %."""
    p = parse_pvgis(json.loads(_FIXT.read_text()))
    assert p["sd_rel"] is not None
    assert abs(p["sd_rel"] - 45.16 / 1158.51) < 1e-6


def test_yield_p90_teverga():
    """P90 < P50 y en el orden correcto: 1.160 · (1 − 1,282·0,039) ≈ 1.102."""
    u = ubicacion("Teverga")
    y = produccion_fv(1.0, u).yield_kwh_kwp
    p90 = yield_p90(y, u.sd_rel)
    assert p90 is not None and p90 < y
    assert abs(p90 - y * (1 - Z_P90 * PVGIS_SD_REL_CONCEJOS["Teverga"])) < 1e-9
    assert 0.93 < p90 / y < 0.98  # variabilidad asturiana ~3-4 %: P90 recorta 3,5-5 %


def test_yield_p90_sin_dato_devuelve_none():
    """Sin SD no se inventa un P90: None (la UI oculta la fila)."""
    assert yield_p90(1200.0, None) is None
    assert yield_p90(1200.0, 0.0) is None


def test_todos_los_concejos_tienen_sd_rel():
    for c in POA_CONCEJOS:
        u = ubicacion(c)
        assert u.sd_rel is not None and 0.01 < u.sd_rel < 0.08, c
