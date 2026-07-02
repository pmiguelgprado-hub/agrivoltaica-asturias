"""Análisis de sensibilidad y dimensionado recomendado.

Defiende el criterio de VIABILIDAD de la memoria: en vez de un único número, se
muestra cómo se mueve el VAN cuando cada supuesto va a su extremo pesimista/optimista
con todo lo demás fijo (diagrama de tornado, práctica estándar en evaluación de
proyectos). Los rangos son los mismos que la documentación de cada dato:

- Sobrecoste pérgola: 1,3–2,0 (literatura agrivoltaica; el supuesto más incierto).
- CAPEX base FV: 800–1.400 €/kWp (mercado ES 2026).
- Precio de compra: 0,14–0,25 €/kWh (variabilidad tarifaria reciente).
- Precio del excedente: 0,03–0,10 €/kWh.
- Producción anual: ±10 % (variabilidad interanual del recurso + incertidumbre PVGIS).

El dimensionado recomendado barre potencias y elige la que maximiza el VAN con la
simulación horaria de autoconsumo — el criterio financiero correcto, en lugar del
"cubrir todo el consumo" que sobredimensiona.
"""
from __future__ import annotations

from dataclasses import dataclass

from app.core.economics import evaluar_economia
from app.core.perfil import simular_autoconsumo
from app.core.solar import Ubicacion, produccion_fv


@dataclass(frozen=True)
class VariableSensibilidad:
    nombre: str          # etiqueta para la UI
    van_pesimista: float
    van_optimista: float
    etiqueta_pesimista: str
    etiqueta_optimista: str

    @property
    def amplitud(self) -> float:
        return abs(self.van_optimista - self.van_pesimista)


# (nombre, kwarg de evaluar_economia, pesimista, optimista, formato)
_RANGOS = (
    ("Sobrecoste pérgola", "premium", 2.0, 1.3, lambda v: f"×{v:.1f}".replace(".", ",")),
    ("Precio electricidad", "precio_compra", 0.14, 0.25,
     lambda v: f"{v:.2f} €/kWh".replace(".", ",")),
    ("Coste base FV", "base_kwp", 1400.0, 800.0, lambda v: f"{v:.0f} €/kWp"),
    ("Producción anual", "_energia_factor", 0.90, 1.10, lambda v: f"{(v-1)*100:+.0f} %"),
    ("Precio excedente", "precio_excedente", 0.03, 0.10,
     lambda v: f"{v:.2f} €/kWh".replace(".", ",")),
)


def tornado_van(kwp: float, energia_anual_kwh: float, n_vacas: float,
                fraccion_autoconsumo: float, consumo_anual_kwh: float,
                ayuda_frac: float = 0.0, **base_kwargs) -> list[VariableSensibilidad]:
    """VAN (con ayuda) en el extremo pesimista/optimista de cada variable.

    Devuelve la lista ordenada de mayor a menor amplitud (formato tornado). La
    fracción de autoconsumo se mantiene fija al variar la producción (segundo orden).

    >>> vs = tornado_van(17, 19_000, 40, 0.6, 20_640, ayuda_frac=0.4)
    >>> vs[0].amplitud >= vs[-1].amplitud
    True
    """
    def _van(**overrides) -> float:
        factor = overrides.pop("_energia_factor", 1.0)
        ec = evaluar_economia(
            kwp, energia_anual_kwh * factor, n_vacas, ayuda_frac=ayuda_frac,
            fraccion_autoconsumo_override=fraccion_autoconsumo,
            consumo_anual_override=consumo_anual_kwh,
            **{**base_kwargs, **overrides})
        assert ec.flujo_con_ayuda is not None
        return ec.flujo_con_ayuda.van_eur

    resultado = []
    for nombre, kwarg, pes, opt, fmt in _RANGOS:
        resultado.append(VariableSensibilidad(
            nombre=nombre,
            van_pesimista=_van(**{kwarg: pes}),
            van_optimista=_van(**{kwarg: opt}),
            etiqueta_pesimista=fmt(pes),
            etiqueta_optimista=fmt(opt),
        ))
    resultado.sort(key=lambda v: v.amplitud, reverse=True)
    return resultado


@dataclass(frozen=True)
class PuntoDimensionado:
    kwp: float
    van_eur: float
    cobertura_demanda: float


@dataclass(frozen=True)
class ResultadoDimensionado:
    kwp_recomendado: float
    van_maximo_eur: float
    curva: list[PuntoDimensionado]   # kwp vs VAN, para graficar


def dimensionado_recomendado(consumo_anual_kwh: float, n_vacas: float, ubic: Ubicacion,
                             ayuda_frac: float = 0.0, kwp_min: int = 3, kwp_max: int = 60,
                             paso: int = 1, **eco_kwargs) -> ResultadoDimensionado:
    """Barre potencias y devuelve la que maximiza el VAN (con ayuda).

    >>> from app.core.solar import ubicacion
    >>> r = dimensionado_recomendado(20_640, 40, ubicacion("Tineo"), ayuda_frac=0.4)
    >>> r.kwp_recomendado > 0 and len(r.curva) > 10
    True
    """
    if consumo_anual_kwh <= 0:
        raise ValueError("consumo_anual_kwh debe ser > 0")
    curva: list[PuntoDimensionado] = []
    for kwp in range(kwp_min, kwp_max + 1, paso):
        sc = simular_autoconsumo(kwp, consumo_anual_kwh, ubic)
        prod = produccion_fv(kwp, ubic)
        ec = evaluar_economia(kwp, prod.energia_anual_kwh, n_vacas,
                              ayuda_frac=ayuda_frac,
                              fraccion_autoconsumo_override=sc.fraccion_autoconsumo,
                              consumo_anual_override=consumo_anual_kwh, **eco_kwargs)
        assert ec.flujo_con_ayuda is not None
        curva.append(PuntoDimensionado(kwp=float(kwp), van_eur=ec.flujo_con_ayuda.van_eur,
                                       cobertura_demanda=ec.cobertura_demanda))
    mejor = max(curva, key=lambda p: p.van_eur)
    return ResultadoDimensionado(kwp_recomendado=mejor.kwp, van_maximo_eur=mejor.van_eur,
                                 curva=curva)
