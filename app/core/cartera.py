"""Cartera de granjas: la comunidad energética como pipeline gestionable.

Convierte escenarios calculados en fichas de granja con estado de avance (el pipeline
clásico de un CRM: prospecto → estudio → propuesta → instalada) y produce los formatos
que ya usa la industria en vez de inventar integraciones:

- JSON propio (guardar/cargar la cartera; la app corre sin base de datos).
- CSV de negocios compatible con la importación estándar de un CRM de mercado
  (HubSpot/Odoo CRM: nombre del negocio, fase, importe, descripción).
- CSV de líneas de presupuesto importable en un ERP de mercado (Odoo/Holded:
  cliente, concepto, cantidad, precio unitario, importe).

Función pura, sin dependencias de UI. Los números vienen del núcleo (scenario.compute).
"""
from __future__ import annotations

import csv
import io
import json
from dataclasses import dataclass, asdict, field

from app.core.impacto import FACTOR_CO2_RED

# Fases del pipeline (mismo vocabulario que un CRM comercial, en llano).
ESTADOS_CARTERA = ["Prospecto", "Estudio", "Propuesta", "Instalada"]


@dataclass
class GranjaCartera:
    nombre: str
    ubicacion: str
    vacas: int
    kwp: float
    estado: str = "Prospecto"
    ahorro_anual_eur: float = 0.0
    capex_eur: float = 0.0
    payback_anios: float = 0.0
    energia_anual_kwh: float = 0.0
    area_m2: float = 0.0
    notas: str = ""


@dataclass
class AgregadosCartera:
    n_granjas: int
    kwp_total: float
    ahorro_total_eur: float
    energia_total_kwh: float
    capex_total_eur: float
    co2_evitado_t_anio: float


def agregados(granjas: list[GranjaCartera]) -> AgregadosCartera:
    """Totales de la cartera. El CO₂ usa el factor de red oficial (MITECO 2025)."""
    energia = sum(g.energia_anual_kwh for g in granjas)
    return AgregadosCartera(
        n_granjas=len(granjas),
        kwp_total=sum(g.kwp for g in granjas),
        ahorro_total_eur=sum(g.ahorro_anual_eur for g in granjas),
        energia_total_kwh=energia,
        capex_total_eur=sum(g.capex_eur for g in granjas),
        co2_evitado_t_anio=energia * FACTOR_CO2_RED / 1000.0,
    )


def a_json(granjas: list[GranjaCartera]) -> str:
    """Serializa la cartera (guardar en archivo; la app no tiene base de datos)."""
    return json.dumps({"version": 1, "granjas": [asdict(g) for g in granjas]},
                      ensure_ascii=False, indent=1)


def de_json(texto: str) -> list[GranjaCartera]:
    """Carga una cartera guardada. Ignora claves desconocidas y valida el estado."""
    datos = json.loads(texto)
    campos = GranjaCartera.__dataclass_fields__.keys()
    out = []
    for fila in datos.get("granjas", []):
        limpio = {k: v for k, v in fila.items() if k in campos}
        g = GranjaCartera(**limpio)
        if g.estado not in ESTADOS_CARTERA:
            g.estado = "Prospecto"
        out.append(g)
    return out


def csv_crm(granjas: list[GranjaCartera]) -> str:
    """CSV de negocios para un CRM de mercado (importación estándar HubSpot/Odoo CRM).

    Una fila por granja: nombre del negocio, fase del pipeline, importe (la inversión)
    y descripción con las cifras clave del estudio.
    """
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["Nombre del negocio", "Fase", "Importe (EUR)", "Descripción"])
    for g in granjas:
        desc = (f"{g.ubicacion} · {g.vacas} vacas · {g.kwp:g} kWp · "
                f"ahorro {g.ahorro_anual_eur:.0f} EUR/año · "
                f"retorno {g.payback_anios:.1f} años. {g.notas}".strip())
        w.writerow([g.nombre, g.estado, f"{g.capex_eur:.0f}", desc])
    return buf.getvalue()


def csv_erp(granjas: list[GranjaCartera]) -> str:
    """CSV de líneas de presupuesto para un ERP de mercado (Odoo/Holded).

    Una línea por granja: cliente, concepto, cantidad (kWp), precio unitario (EUR/kWp)
    e importe. Es el formato de importación de presupuestos/facturas de esos ERP.
    """
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["Cliente", "Concepto", "Cantidad (kWp)", "Precio unitario (EUR/kWp)",
                "Importe (EUR)"])
    for g in granjas:
        unitario = g.capex_eur / g.kwp if g.kwp else 0.0
        w.writerow([g.nombre, f"Pérgola agrivoltaica {g.kwp:g} kWp — {g.ubicacion}",
                    f"{g.kwp:g}", f"{unitario:.0f}", f"{g.capex_eur:.0f}"])
    return buf.getvalue()
