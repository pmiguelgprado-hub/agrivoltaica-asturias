"""Tests del geocodificador (parseo sin red, fixture real de Nominatim)."""
import json
from pathlib import Path

import pytest

from app.core.geocodificador import parse_nominatim, GeocodeError, USER_AGENT

FIXTURE = Path(__file__).parent / "fixtures" / "nominatim_vegadeo.json"


def test_parse_fixture_real_vegadeo():
    data = json.loads(FIXTURE.read_text())
    lugar = parse_nominatim(data)
    assert "Vegadeo" in lugar.nombre
    assert lugar.lat == pytest.approx(43.415, abs=0.01)
    assert lugar.lon == pytest.approx(-6.999, abs=0.01)


def test_nombre_recortado_legible():
    """display_name kilométrico de Nominatim se recorta a algo mostrable."""
    data = json.loads(FIXTURE.read_text())
    lugar = parse_nominatim(data)
    assert lugar.nombre.count(",") <= 2


def test_sin_resultados_lanza_error():
    with pytest.raises(GeocodeError):
        parse_nominatim([])


def test_respuesta_rota_lanza_error():
    with pytest.raises(GeocodeError):
        parse_nominatim([{"display_name": "X"}])   # sin lat/lon


def test_user_agent_identificable():
    """Política Nominatim: User-Agent propio, no el de la librería."""
    assert "cera-asturias" in USER_AGENT and "github.com" in USER_AGENT
