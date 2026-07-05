"""El enlace compartido debe restaurar el escenario sin tragarse basura de la URL."""
from app.ui.scenario import OTRA, escenario_de_url, url_del_escenario

CONCEJOS = ["Tineo", "Cangas del Narcea", "Somiedo", "Teverga", "Grado"]


def test_url_vacia_no_aporta_nada():
    assert escenario_de_url({}, CONCEJOS) == {}


def test_restaura_concejo_y_numeros():
    out = escenario_de_url({"loc": "Tineo", "vacas": "60", "kwp": "25", "ayuda": "20"},
                           CONCEJOS)
    assert out["loc"] == "Tineo"
    assert out["vacas"] == 60 and out["kwp"] == 25 and out["ayuda"] == 20


def test_otra_ubicacion_con_coordenadas():
    out = escenario_de_url({"loc": "otra", "lat": "42.5", "lon": "-5.9", "q": "León"},
                           CONCEJOS)
    assert out["loc"] == OTRA
    assert out["lat"] == 42.5 and out["lon"] == -5.9 and out["q"] == "León"


def test_acota_y_alinea_a_los_pasos():
    out = escenario_de_url({"vacas": "999", "kwp": "1", "luz": "63", "capex": "1234",
                            "compra": "9.99"}, CONCEJOS)
    assert out["vacas"] == 200          # tope del slider
    assert out["kwp"] == 3              # mínimo
    assert out["gcr"] == 0.35           # 63 % -> opción más cercana (65 %)
    assert out["capex"] == 1250         # alineado al paso de 50
    assert out["compra"] == 0.60        # tope de precio


def test_basura_ignorada_sin_romper():
    out = escenario_de_url({"loc": "<script>", "vacas": "muchas", "lat": "no",
                            "deg": ""}, CONCEJOS)
    assert out == {}


def test_url_compartible_limpia_la_query_previa():
    u = url_del_escenario("http://localhost:8511/?vacas=5#top", {"vacas": 60, "kwp": 25})
    assert u == "http://localhost:8511/?vacas=60&kwp=25"
