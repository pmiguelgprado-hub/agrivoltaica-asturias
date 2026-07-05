"""Núcleo de cálculo solar fotovoltaico (modelo físico mensual).

Modelo: irradiación en plano (POA) -> corrección de temperatura de célula por el
modelo NOCT con coeficiente gamma -> pérdidas de sistema -> energía AC.

    E_ac = kWp * SUM_m [ H_poa,m * (1 - gamma*(Tcell,m - 25)) ] * k_system
    Tcell,m = Tamb,m + (NOCT - 20)/800 * G_ref

Referencias del modelo:
- Definición de kWp a STC (1000 W/m2, 25 C, AM1.5) -> E_dc_ideal = kWp * H_poa.
- Modelo NOCT para temperatura de célula (norma IEC 61215 / práctica habitual PVsyst).
- gamma_pmax típico de silicio cristalino ~ -0,0035 a -0,0040 /K.

PROVENANCIA DE DATOS (It-1): los perfiles mensuales de POA y Tamb son PROVISIONALES,
representativos de la Asturias central, a la espera de verificación con PVGIS para la
ubicación exacta (tarea It-2). Marcados con PROVISIONAL para no anclar números sin fuente.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from urllib import error, request

MESES = ["Ene", "Feb", "Mar", "Abr", "May", "Jun",
         "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"]

# --- Constantes físicas del modelo (silicio cristalino moderno) ---
GAMMA_PMAX = -0.0037     # coef. de temperatura de potencia [1/K]
NOCT = 44.0              # Nominal Operating Cell Temperature [C]
G_REF = 500.0           # irradiancia efectiva media diurna mensual [W/m2] (modelo NOCT)
T_STC = 25.0            # temperatura de célula a STC [C]

# Pérdidas de sistema (factores multiplicativos, sin la térmica que es mensual).
# Categorías estándar de PVsyst. Valores ajustados a un clima OCEÁNICO NUBOSO
# (Asturias): la baja irradiancia/espectral y angular pesan más que en el sur seco.
# Producto -> k_system ~ 0,81  =>  PR global ~ 0,80 (coherente con Sreca: PR 76,5 %).
PERDIDAS_SISTEMA = {
    "suciedad_soiling": 0.97,                  # ensuciamiento
    "mismatch_modulos": 0.98,                  # dispersión entre módulos
    "perdidas_ohmicas_dc_ac": 0.98,            # cableado
    "eficiencia_inversor": 0.97,               # eficiencia europea media
    "baja_irradiancia_espectral": 0.96,        # clima nuboso: mucha luz difusa/baja
    "angular_iam": 0.97,                       # incidencia angular (IAM)
    "calidad_lid_degradacion_inicial": 0.98,   # calidad módulo + LID año 1
    "disponibilidad": 0.98,                    # availability
}


def k_system() -> float:
    """Producto de pérdidas de sistema (sin la térmica, que es mensual)."""
    k = 1.0
    for v in PERDIDAS_SISTEMA.values():
        k *= v
    return k


# --- Recurso solar REAL de concejos ganaderos de Asturias ---
# Fuente: PVGIS v5.2 (JRC), plano fijo a inclinación óptima, azimut sur. H(i)_m =
# irradiación mensual en plano [kWh/m2]. Verificado 2026-06-27/28 vía API PVcalc.
# Nota: Somiedo, en valle de montaña, tiene un horizonte que recorta el invierno (PVGIS
# lo modela) -> menor yield; es una variación real del territorio, no un error.
POA_CONCEJOS = {
    "Tineo":             [80.5, 96.8, 132.7, 142.0, 154.3, 149.5, 167.1, 172.5, 151.2, 125.4, 83.4, 83.9],
    "Cangas del Narcea": [75.0, 91.1, 131.2, 144.7, 162.1, 161.7, 183.6, 187.3, 156.1, 124.4, 76.9, 72.2],
    "Somiedo":           [22.0, 47.2, 99.6, 135.2, 165.9, 176.9, 206.9, 196.5, 153.9, 95.4, 24.4, 20.7],
    "Teverga":           [63.2, 80.3, 121.2, 136.6, 152.0, 151.6, 171.1, 172.1, 150.6, 117.8, 70.7, 69.3],
    "Grado":             [84.3, 100.2, 133.1, 133.2, 140.8, 132.6, 144.8, 151.6, 142.7, 121.9, 86.2, 86.2],
}
# Inclinación óptima por concejo (PVGIS) y yield de referencia PVGIS (1 kWp, 14 % pérdidas).
SLOPE_CONCEJOS = {"Tineo": 37, "Cangas del Narcea": 35, "Somiedo": 25, "Teverga": 34, "Grado": 38}
PVGIS_YIELD_REF_CONCEJOS = {"Tineo": 1219.5, "Cangas del Narcea": 1243.4, "Somiedo": 1054.8,
                            "Teverga": 1159.5, "Grado": 1156.9}
PVGIS_YIELD_REF = PVGIS_YIELD_REF_CONCEJOS["Tineo"]  # compat con tests existentes

# Variabilidad interanual RELATIVA del recurso (SD_y / E_y de PVGIS PVcalc v5.2, misma
# llamada para numerador y denominador; consultado 2026-07-05 en las coordenadas de
# COORDS_CONCEJOS). Adimensional: se aplica al yield del modelo para estimar el P90.
PVGIS_SD_REL_CONCEJOS = {"Tineo": 0.0272, "Cangas del Narcea": 0.0309, "Somiedo": 0.0371,
                         "Teverga": 0.0390, "Grado": 0.0323}

# Cuantil 90 de la normal estándar: P90 = P50 - 1,282·σ (convención bancaria FV).
Z_P90 = 1.282


def yield_p90(yield_kwh_kwp: float, sd_rel: float | None) -> float | None:
    """Producción anual que se supera 9 de cada 10 años (variabilidad interanual).

    `sd_rel` = SD_y/E_y de PVGIS (misma llamada). None si no hay dato: mejor no
    enseñar un P90 que inventarlo.
    """
    if sd_rel is None or sd_rel <= 0:
        return None
    return yield_kwh_kwp * (1.0 - Z_P90 * sd_rel)

# Temperatura ambiente media mensual [C]. Fuente: AEMET, normales 1991-2020 (Oviedo, estación
# de referencia; los concejos de montaña son algo más frescos -> conservador para el derating
# térmico). Efecto de 2º orden frente a la POA; se usa la misma serie para todos los concejos.
TAMB_ASTURIAS = [7.6, 8.1, 9.9, 10.9, 13.7, 16.5,
                 18.5, 18.8, 16.8, 13.6, 10.0, 8.2]


@dataclass
class Ubicacion:
    """Recurso solar mensual de una ubicación."""
    nombre: str
    poa_mensual: list[float]      # kWh/m2/mes en plano
    tamb_mensual: list[float]     # C, media mensual
    provisional: bool = True
    # Metadatos opcionales (rellenados por PVGIS) para la ventana de recurso.
    fuente: str = ""
    lat: float | None = None
    lon: float | None = None
    slope: float | None = None        # inclinación [°]
    azimuth: float | None = None      # orientación [°] (0 = sur)
    elevacion: float | None = None    # altitud [m]
    perdidas_pct: float | None = None # pérdidas totales PVGIS [%]
    tamb_estimada: bool = False       # True si Tamb es un default regional, no de la ubicación
    sd_rel: float | None = None       # variabilidad interanual relativa (SD_y/E_y, PVGIS)

    def __post_init__(self) -> None:
        if len(self.poa_mensual) != 12 or len(self.tamb_mensual) != 12:
            raise ValueError("poa_mensual y tamb_mensual deben tener 12 valores")

    @property
    def poa_anual(self) -> float:
        return sum(self.poa_mensual)


def ubicacion(nombre: str = "Tineo") -> Ubicacion:
    """Concejo asturiano con recurso solar real de PVGIS v5.2."""
    if nombre not in POA_CONCEJOS:
        raise ValueError(f"concejo desconocido: {nombre}. Opciones: {list(POA_CONCEJOS)}")
    return Ubicacion(
        nombre=f"{nombre}, Asturias (PVGIS v5.2)",
        poa_mensual=list(POA_CONCEJOS[nombre]),
        tamb_mensual=list(TAMB_ASTURIAS),
        provisional=False,
        sd_rel=PVGIS_SD_REL_CONCEJOS.get(nombre),
    )


def concejos() -> list[str]:
    """Lista de concejos disponibles."""
    return list(POA_CONCEJOS)


def ubicacion_asturias_central() -> Ubicacion:
    """Compat: Tineo por defecto."""
    return ubicacion("Tineo")


# --- Recurso para CUALQUIER ubicación vía PVGIS en vivo ---
# La app sirve cualquier coordenada (no solo los concejos horneados). PVGIS PVcalc
# (JRC, v5.2, gratis, sin clave) devuelve la irradiación mensual en plano H(i)_m para
# inclinación óptima, que es justo la entrada del modelo físico de produccion_fv.
PVGIS_API = "https://re.jrc.ec.europa.eu/api/v5_2/PVcalc"


class PvgisError(RuntimeError):
    """Fallo al obtener el recurso solar de PVGIS (red, timeout o respuesta inválida)."""


def parse_pvgis(data: dict) -> dict:
    """Extrae POA mensual y metadatos de la respuesta JSON de PVGIS PVcalc.

    Separado del fetch para poder testear el parseo sin red (fixture).
    """
    out = data["outputs"]
    meses = sorted(out["monthly"]["fixed"], key=lambda d: d["month"])
    poa_mensual = [float(m["H(i)_m"]) for m in meses]
    if len(poa_mensual) != 12:
        raise PvgisError(f"PVGIS devolvió {len(poa_mensual)} meses, esperaba 12")
    tot = out["totals"]["fixed"]
    fixed = data["inputs"]["mounting_system"]["fixed"]
    loc = data["inputs"]["location"]
    sd_y = tot.get("SD_y")
    e_y = float(tot["E_y"])
    return {
        "poa_mensual": poa_mensual,
        "poa_anual": float(tot["H(i)_y"]),
        "yield_ref": e_y,                        # kWh/kWp·año (referencia PVGIS)
        "sd_rel": float(sd_y) / e_y if sd_y and e_y > 0 else None,
        "perdidas_pct": abs(float(tot.get("l_total", 0.0))),
        "slope": float(fixed["slope"]["value"]),
        "azimuth": float(fixed["azimuth"]["value"]),
        "lat": float(loc["latitude"]),
        "lon": float(loc["longitude"]),
        "elevacion": float(loc.get("elevation")) if loc.get("elevation") is not None else None,
    }


def ubicacion_pvgis(lat: float, lon: float, *, loss: float = 14.0,
                    tamb_mensual: list[float] | None = None,
                    timeout: float = 20.0) -> Ubicacion:
    """Recurso solar real de PVGIS para unas coordenadas cualesquiera.

    Inclinación óptima, azimut sur. `loss` = pérdidas de sistema PVGIS (solo afectan al
    yield de referencia, NO al POA que usa nuestro modelo). Si no se pasa `tamb_mensual`,
    se usa una climatología del norte de España (efecto de 2º orden en el derating térmico;
    se marca `tamb_estimada=True`). Lanza `PvgisError` ante cualquier fallo de red/datos;
    la UI degrada a entrada manual o a un concejo horneado.
    """
    params = (f"?lat={lat}&lon={lon}&peakpower=1&loss={loss}"
              f"&optimalinclination=1&outputformat=json")
    try:
        with request.urlopen(PVGIS_API + params, timeout=timeout) as resp:
            if resp.status != 200:
                raise PvgisError(f"PVGIS HTTP {resp.status}")
            data = json.loads(resp.read().decode("utf-8"))
    except (error.URLError, TimeoutError, ValueError, OSError) as exc:
        raise PvgisError(f"no se pudo obtener PVGIS para ({lat}, {lon}): {exc}") from exc

    p = parse_pvgis(data)
    tamb = list(tamb_mensual) if tamb_mensual is not None else list(TAMB_ASTURIAS)
    return Ubicacion(
        nombre=f"{p['lat']:.3f}, {p['lon']:.3f} (PVGIS v5.2)",
        poa_mensual=p["poa_mensual"],
        tamb_mensual=tamb,
        provisional=False,
        fuente="PVGIS v5.2 (PVcalc, JRC)",
        lat=p["lat"], lon=p["lon"], slope=p["slope"], azimuth=p["azimuth"],
        elevacion=p["elevacion"], perdidas_pct=p["perdidas_pct"],
        tamb_estimada=tamb_mensual is None,
        sd_rel=p["sd_rel"],
    )


@dataclass
class ResultadoSolar:
    energia_anual_kwh: float
    energia_mensual_kwh: list[float]
    yield_kwh_kwp: float            # productividad específica
    performance_ratio: float        # PR global
    kwp: float


def t_celula(tamb: float) -> float:
    """Temperatura de célula por modelo NOCT a irradiancia de referencia."""
    return tamb + (NOCT - 20.0) / 800.0 * G_REF


def factor_temperatura(tamb: float) -> float:
    """Factor de derating térmico mensual (<=1 cuando Tcell>25)."""
    return 1.0 + GAMMA_PMAX * (t_celula(tamb) - T_STC)


def produccion_fv(kwp: float, ubic: Ubicacion | None = None) -> ResultadoSolar:
    """Producción FV anual de un sistema de `kwp` en una ubicación.

    >>> r = produccion_fv(1.0)
    >>> 1000 < r.yield_kwh_kwp < 1250   # rango Asturias plausible
    True
    """
    if kwp <= 0:
        raise ValueError("kwp debe ser > 0")
    ubic = ubic or ubicacion_asturias_central()
    ks = k_system()
    mensual: list[float] = []
    for poa_m, tamb_m in zip(ubic.poa_mensual, ubic.tamb_mensual):
        e_m = kwp * poa_m * factor_temperatura(tamb_m) * ks
        mensual.append(e_m)
    anual = sum(mensual)
    yield_esp = anual / kwp
    pr = yield_esp / ubic.poa_anual   # PR = yield / irradiación en plano
    return ResultadoSolar(
        energia_anual_kwh=anual,
        energia_mensual_kwh=mensual,
        yield_kwh_kwp=yield_esp,
        performance_ratio=pr,
        kwp=kwp,
    )
