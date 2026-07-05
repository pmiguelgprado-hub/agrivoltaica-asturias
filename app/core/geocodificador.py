"""Búsqueda de lugar por nombre (geocodificación) con Nominatim / OpenStreetMap.

El usuario común no sabe sus coordenadas: escribe "Vegadeo" y obtiene lat/lon para
PVGIS. Mismo patrón que solar.ubicacion_pvgis: fetch separado del parseo (testeable
sin red, fixture real), error tipado y degradación en la UI a entrada manual.

Política de uso del API público de Nominatim (verificada en fuente 2026-07-04,
operations.osmfoundation.org/policies/nominatim/): máximo absoluto 1 petición/segundo,
User-Agent identificable (los de librería no valen), atribución visible y prohibido el
autocompletado cliente. Esta app cumple: una búsqueda por Intro (no por tecla), cacheada
por texto en la UI, User-Agent propio y "© OpenStreetMap" junto al buscador.
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from urllib import error, parse, request

NOMINATIM_API = "https://nominatim.openstreetmap.org/search"
USER_AGENT = ("cera-asturias/1.0 (calculadora agrivoltaica ganadera; "
              "https://github.com/pmiguelgprado-hub/agrivoltaica-asturias)")


class GeocodeError(RuntimeError):
    """Fallo al buscar el lugar (red, timeout, sin resultados o respuesta inválida)."""


@dataclass(frozen=True)
class Lugar:
    nombre: str      # nombre corto ("Vegadeo, Asturias / Asturies, España" recortado)
    lat: float
    lon: float


def _nombre_corto(display_name: str, partes: int = 3) -> str:
    """Recorta el display_name de Nominatim a las primeras `partes` piezas legibles."""
    trozos = [t.strip() for t in display_name.split(",") if t.strip()]
    return ", ".join(trozos[:partes]) if trozos else display_name


def parse_nominatim(data: list) -> Lugar:
    """Extrae el primer resultado de una respuesta de /search (format=json).

    Separado del fetch para testear el parseo sin red (fixture real en
    tests/fixtures/nominatim_vegadeo.json).
    """
    if not isinstance(data, list) or not data:
        raise GeocodeError("sin resultados para esa búsqueda")
    try:
        primero = data[0]
        return Lugar(
            nombre=_nombre_corto(str(primero["display_name"])),
            lat=float(primero["lat"]),
            lon=float(primero["lon"]),
        )
    except (KeyError, TypeError, ValueError) as exc:
        raise GeocodeError(f"respuesta de Nominatim inesperada: {exc}") from exc


def buscar_lugar(texto: str, *, timeout: float = 10.0) -> Lugar:
    """Geocodifica un nombre de lugar. Lanza GeocodeError ante cualquier fallo.

    La UI cachea por texto (st.cache_data) y solo llama al cambiar la búsqueda,
    muy por debajo del límite de 1 petición/segundo de la política de Nominatim.
    """
    q = texto.strip()
    if not q:
        raise GeocodeError("búsqueda vacía")
    url = f"{NOMINATIM_API}?{parse.urlencode({'q': q, 'format': 'json', 'limit': 1})}"
    req = request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with request.urlopen(req, timeout=timeout) as resp:
            if resp.status != 200:
                raise GeocodeError(f"Nominatim HTTP {resp.status}")
            data = json.loads(resp.read().decode("utf-8"))
    except (error.URLError, TimeoutError, ValueError, OSError) as exc:
        raise GeocodeError(f"no se pudo buscar '{q}': {exc}") from exc
    return parse_nominatim(data)
