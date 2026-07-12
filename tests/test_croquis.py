"""El croquis de la pérgola debe reflejar el escenario, no ser un dibujo estático."""
from app.ui.croquis import pergola_svg


def test_croquis_es_svg_valido():
    svg = pergola_svg(65.0)
    assert svg.startswith("<svg")
    assert svg.rstrip().endswith("</svg>")
    assert 'viewBox="0 0 720 300"' in svg


def test_croquis_lleva_la_luz_del_escenario():
    assert "65 %" in pergola_svg(65.0)
    assert "42 %" in pergola_svg(42.4)


def test_croquis_acota_la_altura():
    svg = pergola_svg(65.0, altura_m=4.0)
    assert ">4 m</text>" in svg
    # la viga queda a 4 m * 35 px = 140 px sobre el suelo (y=252)
    assert 'y2="112.0"' in svg


def test_croquis_sin_texto_ingles_ni_placeholder():
    svg = pergola_svg(65.0).lower()
    assert "lorem" not in svg and "todo" not in svg and "placeholder" not in svg


def test_croquis_sin_pictograma_de_animal():
    """El dueño del proyecto rechazó cualquier ilustración de vaca: nada de siluetas
    dibujadas, solo la estructura, el pasto y el texto que la describe."""
    svg = pergola_svg(65.0)
    assert "_vaca" not in svg
    assert "<ellipse" not in svg
