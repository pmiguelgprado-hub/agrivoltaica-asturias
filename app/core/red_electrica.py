"""Precio de la luz en vivo — REData API de Red Eléctrica de España (REE).

Mismo patrón que geocodificador.py: fetch separado del parseo (testeable sin red,
fixture real), error tipado, degradación en la UI al precio de referencia estático
si falla. API pública (apidatos.ree.es), sin token ni registro.
"""
from __future__ import annotations

import json
from datetime import date
from urllib import error, parse, request

REDATA_API = "https://apidatos.ree.es/es/datos/mercados/precios-mercados-tiempo-real"
USER_AGENT = ("cera-asturias/1.0 (calculadora agrivoltaica ganadera; "
              "https://github.com/pmiguelgprado-hub/agrivoltaica-asturias)")


class RedElectricaError(RuntimeError):
    """Fallo al consultar el precio de la luz (red, timeout o respuesta inválida)."""


def parse_pvpc_hoy(data: dict) -> float:
    """Media del día del precio PVPC (€/kWh) a partir de la respuesta de REData.

    Separado del fetch para testear el parseo sin red (fixture real en
    tests/fixtures/ree_pvpc_2026-07-06.json). La serie "PVPC" es el precio regulado
    que paga el consumidor final; la serie "Precio mercado spot" es mayorista y no
    se usa aquí.
    """
    try:
        series = next(s for s in data["included"] if s["type"] == "PVPC")
        valores = series["attributes"]["values"]
        if not valores:
            raise RedElectricaError("REE no devolvió valores de PVPC para ese día")
        media_mwh = sum(v["value"] for v in valores) / len(valores)
    except (KeyError, TypeError, StopIteration) as exc:
        raise RedElectricaError(f"respuesta de REE inesperada: {exc}") from exc
    return round(media_mwh / 1000, 3)   # €/MWh -> €/kWh


def precio_pvpc_hoy(*, fecha: date | None = None, timeout: float = 10.0) -> float:
    """Precio medio PVPC (€/kWh) del día dado (hoy por defecto). Lanza RedElectricaError."""
    d = fecha or date.today()
    inicio, fin = f"{d}T00:00", f"{d}T23:59"
    url = f"{REDATA_API}?{parse.urlencode({'start_date': inicio, 'end_date': fin, 'time_trunc': 'hour'})}"
    req = request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
    try:
        with request.urlopen(req, timeout=timeout) as resp:
            if resp.status != 200:
                raise RedElectricaError(f"REE HTTP {resp.status}")
            data = json.loads(resp.read().decode("utf-8"))
    except (error.URLError, TimeoutError, ValueError, OSError) as exc:
        raise RedElectricaError(f"no se pudo consultar el precio de REE: {exc}") from exc
    return parse_pvpc_hoy(data)
