"""Tests del precio de luz en vivo (parseo sin red, fixture real de REE REData)."""
import json
from pathlib import Path

import pytest

from app.core.red_electrica import parse_pvpc_hoy, RedElectricaError, USER_AGENT

FIXTURE = Path(__file__).parent / "fixtures" / "ree_pvpc_2026-07-06.json"


def test_parse_fixture_real_pvpc():
    data = json.loads(FIXTURE.read_text())
    precio = parse_pvpc_hoy(data)
    assert precio == pytest.approx(0.169, abs=0.005)


def test_precio_en_rango_razonable():
    """Blindaje contra un cambio de unidades silencioso (€/MWh vs €/kWh)."""
    data = json.loads(FIXTURE.read_text())
    precio = parse_pvpc_hoy(data)
    assert 0.05 < precio < 0.60


def test_sin_serie_pvpc_lanza_error():
    with pytest.raises(RedElectricaError):
        parse_pvpc_hoy({"included": [{"type": "Precio mercado spot",
                                       "attributes": {"values": [{"value": 100.0}]}}]})


def test_respuesta_rota_lanza_error():
    with pytest.raises(RedElectricaError):
        parse_pvpc_hoy({"included": []})


def test_user_agent_identificable():
    assert "cera-asturias" in USER_AGENT and "github.com" in USER_AGENT
