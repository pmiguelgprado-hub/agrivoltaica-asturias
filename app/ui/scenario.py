"""Escenario compartido: barra de datos horizontal + cómputo del núcleo (1× por escenario).

`render_toolbar()` dibuja los controles globales como popovers en una barra horizontal
bajo la navegación (corren antes de cada página) y devuelve las entradas; `compute()`
ejecuta el núcleo intacto. La única llamada cara (PVGIS) va cacheada. Presets de
concejo = datos horneados (sin red); "otra ubicación" = PVGIS en vivo.
"""
from __future__ import annotations

from dataclasses import dataclass

import streamlit as st

from app.core.solar import (produccion_fv, ubicacion, ubicacion_pvgis, concejos,
                            Ubicacion, PvgisError, MESES, SLOPE_CONCEJOS)
from app.core.agrivoltaic import evaluar_por_potencia
from app.core.economics import (evaluar_economia, consumo_granja, flujo_caja_25a,
                                ResultadoEconomico, FlujoCaja, PRECIO_COMPRA)
from app.core.perfil import (simular_autoconsumo, matriz_generacion_horaria,
                            generacion_horaria_dia, perfil_carga_diaria,
                            DIAS_MES, HORAS_LUZ_MES)
from app.core.confort import thi, clasifica_thi, ASTURIAS_VERANO_T, ASTURIAS_VERANO_RH
from app.core.geocodificador import buscar_lugar, GeocodeError, Lugar
from app.core.red_electrica import precio_pvpc_hoy, RedElectricaError
from app.core.impacto import impacto_agregado, GRANJAS_LECHE_CONCEJO
from app.core.importador import parse_consumo
from app.ui.theme import es

# Coordenadas aproximadas de los concejos horneados (solo para mostrar; el recurso de
# preset sale del dato horneado, no de la red).
COORDS_CONCEJOS = {
    "Tineo": (43.34, -6.41), "Cangas del Narcea": (43.18, -6.55),
    "Somiedo": (43.10, -6.26), "Teverga": (43.16, -6.09), "Grado": (43.39, -6.07),
}
OTRA = "Otra ubicación (PVGIS)"

# Opciones del slider de luz al pasto (GCR de mayor a menor => % de luz creciente).
GCR_OPCIONES = [0.50, 0.45, 0.40, 0.35, 0.30, 0.25, 0.20]


def _num(qp: dict, clave: str, lo: float, hi: float, cast=float):
    """Lee un número de la query string, acotado al rango; None si falta o no es número."""
    try:
        v = cast(str(qp[clave]))
    except (KeyError, TypeError, ValueError):
        return None
    return min(hi, max(lo, v))


def escenario_de_url(qp: dict, concejos_validos: list[str]) -> dict:
    """Defaults de widget desde la URL (?vacas=60&kwp=25…), validados y acotados.

    Devuelve solo las claves presentes y válidas; lo demás usa el default de la app.
    Así un enlace compartido restaura el escenario completo sin ejecutar nada del enlace.
    """
    out: dict = {}
    loc = qp.get("loc")
    if loc in concejos_validos:
        out["loc"] = loc
    elif loc == "otra":
        out["loc"] = OTRA
        lat = _num(qp, "lat", -60.0, 75.0)
        lon = _num(qp, "lon", -180.0, 180.0)
        if lat is not None and lon is not None:
            out["lat"], out["lon"] = lat, lon
        q = str(qp.get("q", "")).strip()
        if q:
            out["q"] = q[:80]
    v = _num(qp, "vacas", 5, 200, int)
    if v is not None:
        out["vacas"] = 5 * round(v / 5)
    v = _num(qp, "kwp", 3, 100, int)
    if v is not None:
        out["kwp"] = v
    v = _num(qp, "luz", 50, 80, int)
    if v is not None:                      # % de luz -> GCR más cercano de las opciones
        out["gcr"] = min(GCR_OPCIONES, key=lambda g: abs((1 - g) * 100 - v))
    v = _num(qp, "pergola", 30, 100, int)
    if v is not None:
        out["pergola"] = 5 * round(v / 5)
    v = _num(qp, "compra", 0.05, 0.60)
    if v is not None:
        out["compra"] = round(v, 2)
    v = _num(qp, "exc", 0.0, 0.30)
    if v is not None:
        out["exc"] = round(v, 2)
    v = _num(qp, "ayuda", 0, 65, int)
    if v is not None:
        out["ayuda"] = 5 * round(v / 5)
    v = _num(qp, "capex", 800, 1400, int)
    if v is not None:
        out["capex"] = 50 * round(v / 50)
    v = _num(qp, "anios", 15, 30, int)
    if v is not None:
        out["anios"] = v
    v = _num(qp, "deg", 0.3, 0.8)
    if v is not None:
        out["deg"] = round(v, 1)
    return out


def url_del_escenario(base_url: str, params: dict) -> str:
    """URL compartible: base sin query + parámetros del escenario actual."""
    from urllib.parse import urlencode
    base = base_url.split("?")[0].split("#")[0]
    return f"{base}?{urlencode(params)}"


@dataclass
class ScenarioInputs:
    ubic: Ubicacion
    loc_label: str
    vacas: int
    kwp: int
    gcr: float
    precio_compra: float
    precio_excedente: float
    ayuda_pct: int
    premium_pct: int
    consumo_anual: float
    pesos_carga: list[float] | None
    fuente_consumo: str
    aviso_recurso: str = ""
    # Panel "Ajuste fino" (defaults = los del núcleo)
    base_kwp: float = 1000.0
    horizonte: int = 25
    degradacion_pct: float = 0.5


@st.cache_data(show_spinner="Consultando recurso solar (PVGIS)…")
def _pvgis_cached(lat: float, lon: float) -> Ubicacion:
    # cache_data NO cachea excepciones: un fallo de red reintenta en el siguiente rerun.
    return ubicacion_pvgis(lat, lon)


@st.cache_data(show_spinner="Buscando el lugar…")
def _lugar_cached(texto: str) -> Lugar:
    # una llamada por texto buscado (cacheada) → muy por debajo del 1 req/s de Nominatim
    return buscar_lugar(texto)


@st.cache_data(ttl=3600, show_spinner="Consultando precio de la luz (REE)…")
def _pvpc_cached() -> float:
    # 1 llamada por hora compartida por todas las sesiones (TTL), no por usuario.
    return precio_pvpc_hoy()


def _resolver_ubicacion(eleccion: str, lat: float, lon: float) -> tuple[Ubicacion, str, str]:
    """Devuelve (ubicacion, etiqueta, aviso). Preset = horneado; otra = PVGIS con fallback."""
    if eleccion != OTRA:
        u = ubicacion(eleccion)
        lat_c, lon_c = COORDS_CONCEJOS.get(eleccion, (None, None))
        u.lat, u.lon = lat_c, lon_c
        u.slope = SLOPE_CONCEJOS.get(eleccion)
        u.azimuth = 0.0
        u.fuente = "PVGIS v5.2 (Asturias, horneado)"
        u.perdidas_pct = 14.0
        return u, f"{eleccion}, Asturias", ""
    try:
        u = _pvgis_cached(round(lat, 3), round(lon, 3))
        return u, f"{lat:.3f}, {lon:.3f}", ""
    except PvgisError:
        u = ubicacion("Tineo")
        return u, f"{lat:.3f}, {lon:.3f}", (
            "No se pudo contactar con PVGIS para esa coordenada. Usando Tineo (Asturias) "
            "como referencia provisional: reintenta o elige un concejo.")


def render_toolbar() -> ScenarioInputs:
    # Un enlace compartido (?vacas=60&kwp=25…) restaura el escenario completo. Se parsea
    # UNA vez por sesión: al cambiar de página el enlace interno no lleva la query y,
    # sin la caché, los controles volverían a los defaults. Al final del render se
    # vuelca el escenario vigente a la misma caché: la portada no pinta la barra y,
    # sin ese volcado, visitar Inicio descartaría los widgets y con ellos tus cambios.
    if "_escenario_url" not in st.session_state:
        st.session_state["_escenario_url"] = escenario_de_url(dict(st.query_params),
                                                              concejos())
    url = st.session_state["_escenario_url"]
    barra = st.container(horizontal=True, vertical_alignment="center", gap="small")
    with barra:
        st.markdown('<span class="tb-label">Tus datos</span>', unsafe_allow_html=True)
        with st.popover("Ubicación", icon=":material/location_on:"):
            opciones = concejos() + [OTRA]
            eleccion = st.selectbox("Concejo o lugar", opciones,
                                    index=opciones.index(url.get("loc", "Teverga")),
                                    label_visibility="collapsed")
            lat, lon = COORDS_CONCEJOS.get(eleccion, (43.16, -6.09))
            lugar_encontrado = None
            busqueda = ""
            if eleccion == OTRA:
                lat = url.get("lat", 43.16)
                lon = url.get("lon", -6.09)
                busqueda = st.text_input(
                    "Busca tu pueblo o lugar", value=url.get("q", ""),
                    placeholder="p. ej. Vegadeo, Asturias",
                    help="Escribe el pueblo o concejo y pulsa Intro. Si no aparece, "
                         "mete las coordenadas a mano.")
                if busqueda.strip():
                    try:
                        lugar_encontrado = _lugar_cached(busqueda.strip())
                        lat, lon = lugar_encontrado.lat, lugar_encontrado.lon
                        st.caption(f"{lugar_encontrado.nombre} · © OpenStreetMap")
                    except GeocodeError:
                        st.warning("No se encontró ese lugar. Prueba con \"pueblo, "
                                   "provincia\" o mete las coordenadas.")
                if lugar_encontrado is None:
                    c1, c2 = st.columns(2)
                    lat = c1.number_input("Latitud", -60.0, 75.0, float(lat), step=0.01,
                                          format="%.3f")
                    lon = c2.number_input("Longitud", -180.0, 180.0, float(lon), step=0.01,
                                          format="%.3f")
        ubic, loc_label, aviso = _resolver_ubicacion(eleccion, lat, lon)
        if lugar_encontrado is not None and not aviso:
            loc_label = lugar_encontrado.nombre
        yield_kwp = produccion_fv(1.0, ubic).yield_kwh_kwp

        with st.popover("Granja", icon=":material/agriculture:"):
            vacas = st.slider("Vacas", 5, 200, url.get("vacas", 40), step=5,
                              help="Vacas en ordeño. Fija la estimación de consumo eléctrico "
                                   "(516 kWh por vaca y año) si no subes tu factura.")
            up = st.file_uploader("Factura / CSV de consumo (opcional)",
                                  type=["csv", "txt"])

        with st.popover("Sistema solar", icon=":material/solar_power:"):
            # clamp al rango del slider: con muchas vacas y poco yield, el sugerido
            # podría pasar de 100
            sugerido = min(100, max(3, round(consumo_granja(vacas) / yield_kwp)))
            kwp = st.slider("Potencia FV (kWp)", 3, 100, url.get("kwp", int(sugerido)),
                            step=1,
                            help="Tamaño del sistema. El valor inicial produce al año "
                                 "aproximadamente lo que consume tu granja.")
            # opciones de mayor a menor GCR: el slider crece hacia la derecha en % de luz
            gcr = st.select_slider("Luz al pasto", options=GCR_OPCIONES,
                                   value=url.get("gcr", 0.35),
                                   format_func=lambda g: f"{int((1 - g) * 100)} %",
                                   help="Parte de la luz que sigue llegando al pasto en la "
                                        "franja con placas. Más luz: mejor pasto, más "
                                        "terreno ocupado.")
            premium_pct = st.slider("Sobrecoste pérgola", 30, 100, url.get("pergola", 60),
                                    step=5, format="+%d %%",
                                    help="Sobrecoste de la estructura elevada frente a una "
                                         "instalación en suelo. Es la asunción más incierta: "
                                         "pruébala en la ventana Economía.")

        with st.popover("Precios y ayudas", icon=":material/payments:"):
            try:
                precio_ree = _pvpc_cached()
                precio_ree_nota = f"PVPC hoy (REE, en vivo): {es(precio_ree, 3)} €/kWh"
            except RedElectricaError:
                precio_ree = PRECIO_COMPRA
                precio_ree_nota = ("No se pudo consultar REE ahora mismo; referencia "
                                   f"estática {es(PRECIO_COMPRA, 2)} €/kWh")
            c3, c4 = st.columns(2)
            precio_compra = c3.number_input("Compra €/kWh", 0.05, 0.60,
                                            url.get("compra", round(precio_ree, 2)), step=0.01,
                                            format="%.2f",
                                            help="Precio final que pagas por kWh, con peajes "
                                                 "e impuestos. Sale en tu factura. Precargado "
                                                 "con el precio PVPC de hoy (Red Eléctrica de "
                                                 "España); edítalo si tu tarifa es distinta.")
            st.caption(precio_ree_nota)
            precio_excedente = c4.number_input("Excedente €/kWh", 0.0, 0.30,
                                               url.get("exc", 0.06), step=0.01,
                                               format="%.2f",
                                               help="Lo que te compensan por cada kWh vertido "
                                                    "a la red (compensación simplificada).")
            ayuda_pct = st.slider("Ayuda a fondo perdido", 0, 65, url.get("ayuda", 40),
                                  step=5, format="%d %%",
                                  help="Porcentaje de la inversión cubierto a fondo perdido "
                                       "(p. ej. ayudas de modernización de explotaciones).")

        with st.popover("Ajuste fino", icon=":material/tune:"):
            base_kwp = st.slider("CAPEX base €/kWp", 800, 1400, url.get("capex", 1000),
                                 step=50,
                                 help="Coste de una instalación FV estándar en suelo, antes "
                                      "del sobrecoste de la pérgola. Mercado ES 2026: "
                                      "800-1.400 €/kWp según tamaño.")
            horizonte = st.slider("Horizonte de análisis", 15, 30, url.get("anios", 25),
                                  step=1, format="%d años",
                                  help="Años del flujo de caja. 25 es la vida útil típica "
                                       "garantizada de los módulos.")
            degradacion_pct = st.slider("Degradación anual", 0.3, 0.8, url.get("deg", 0.5),
                                        step=0.1, format="%.1f %%",
                                        help="Pérdida de rendimiento de los módulos por "
                                             "envejecimiento. Garantías típicas: ~0,5 %/año.")

        # El enlace refleja el escenario actual: compartirlo lo reabre tal cual.
        params = {"loc": "otra" if eleccion == OTRA else eleccion,
                  "vacas": str(vacas), "kwp": str(kwp), "luz": str(int((1 - gcr) * 100)),
                  "pergola": str(premium_pct), "compra": f"{precio_compra:.2f}",
                  "exc": f"{precio_excedente:.2f}", "ayuda": str(ayuda_pct),
                  "capex": str(int(base_kwp)), "anios": str(horizonte),
                  "deg": f"{degradacion_pct:.1f}"}
        if eleccion == OTRA:
            params["lat"], params["lon"] = f"{lat:.3f}", f"{lon:.3f}"
            if busqueda.strip():
                params["q"] = busqueda.strip()[:80]
        st.query_params.from_dict(params)
        with st.popover("Compartir", icon=":material/share:"):
            st.caption("Este enlace guarda todos tus datos: mándalo por WhatsApp o "
                       "guárdalo en favoritos.")
            base_url = getattr(st.context, "url", "") or ""
            st.code(url_del_escenario(base_url, params), language=None,
                    wrap_lines=True)

    # Escenario vigente a la caché de sesión (mismas claves que escenario_de_url):
    # los defaults de los widgets sobreviven a páginas sin barra (portada).
    vivo: dict = {"loc": eleccion, "vacas": int(vacas), "kwp": int(kwp),
                  "gcr": float(gcr), "pergola": int(premium_pct),
                  "compra": float(precio_compra), "exc": float(precio_excedente),
                  "ayuda": int(ayuda_pct), "capex": int(base_kwp),
                  "anios": int(horizonte), "deg": float(degradacion_pct)}
    if eleccion == OTRA:
        vivo["lat"], vivo["lon"] = float(lat), float(lon)
        if busqueda.strip():
            vivo["q"] = busqueda.strip()[:80]
    st.session_state["_escenario_url"] = vivo

    # consumo: importado si hay CSV, si no estimado por vacas
    consumo_anual = consumo_granja(vacas)
    pesos_carga = None
    fuente_consumo = f"Estimado: {es(consumo_anual)} kWh/año ({vacas} vacas)"
    if up is not None:
        try:
            imp = parse_consumo(up.getvalue().decode("utf-8", errors="ignore"))
            if imp.consumo_anual_kwh and imp.consumo_anual_kwh > 0:
                consumo_anual = imp.consumo_anual_kwh
                pesos_carga = imp.perfil_24h
                fuente_consumo = f"Importado ({imp.fuente}): {es(consumo_anual)} kWh/año"
        except Exception:
            fuente_consumo = "No se pudo leer el archivo; usando la estimación por vacas"

    return ScenarioInputs(
        ubic=ubic, loc_label=loc_label, vacas=int(vacas), kwp=int(kwp), gcr=float(gcr),
        precio_compra=float(precio_compra), precio_excedente=float(precio_excedente),
        ayuda_pct=int(ayuda_pct), premium_pct=int(premium_pct),
        consumo_anual=float(consumo_anual), pesos_carga=pesos_carga,
        fuente_consumo=fuente_consumo, aviso_recurso=aviso,
        base_kwp=float(base_kwp), horizonte=int(horizonte),
        degradacion_pct=float(degradacion_pct),
    )


@dataclass
class ScenarioResults:
    inp: ScenarioInputs
    ubic: Ubicacion
    prod: object
    ag: object
    sc: object
    ec: ResultadoEconomico
    fc: FlujoCaja
    thi_valor: float
    thi_nivel: str
    gen_dia: list[float]
    carga: list[float]
    matriz: list[list[float]]
    yield_kwp: float


def compute(inp: ScenarioInputs) -> ScenarioResults:
    ubic = inp.ubic
    prod = produccion_fv(inp.kwp, ubic)
    ag = evaluar_por_potencia(inp.kwp, inp.gcr, ubic)
    sc = simular_autoconsumo(inp.kwp, inp.consumo_anual, ubic, pesos_carga=inp.pesos_carga)
    ec = evaluar_economia(
        inp.kwp, ag.energia_anual_kwh, inp.vacas, precio_compra=inp.precio_compra,
        precio_excedente=inp.precio_excedente, base_kwp=inp.base_kwp,
        ayuda_frac=inp.ayuda_pct / 100,
        premium=1 + inp.premium_pct / 100,
        fraccion_autoconsumo_override=sc.fraccion_autoconsumo,
        consumo_anual_override=inp.consumo_anual)
    fc = flujo_caja_25a(ec.capex_eur, ec.ayuda_eur, ec.ahorro_anual_eur, ec.opex_anual_eur,
                        n=inp.horizonte, degradacion=inp.degradacion_pct / 100)

    gen_dia = [sum(generacion_horaria_dia(prod.energia_mensual_kwh[m], DIAS_MES[m],
                   HORAS_LUZ_MES[m])[h] for m in range(12)) / 12 for h in range(24)]
    carga = perfil_carga_diaria(inp.consumo_anual, inp.pesos_carga)
    matriz = matriz_generacion_horaria(inp.kwp, ubic)
    tv = thi(ASTURIAS_VERANO_T, ASTURIAS_VERANO_RH)

    return ScenarioResults(
        inp=inp, ubic=ubic, prod=prod, ag=ag, sc=sc, ec=ec, fc=fc,
        thi_valor=tv, thi_nivel=clasifica_thi(tv), gen_dia=gen_dia, carga=carga,
        matriz=matriz, yield_kwp=produccion_fv(1.0, ubic).yield_kwh_kwp)
