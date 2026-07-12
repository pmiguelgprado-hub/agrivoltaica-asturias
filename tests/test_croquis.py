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


def test_croquis_sin_pictograma_de_ganado():
    """Regla de imagen del proyecto: nunca dibujar animales, ni geométricos ni de
    línea (incidente previo: silueta de vaca hecha de <ellipse>/<rect> en el
    croquis). El uso ganadero del suelo se comunica en texto, no en un pictograma:
    ninguna forma del SVG debe componer una figura animal."""
    import app.ui.croquis as croquis_mod

    assert not hasattr(croquis_mod, "_vaca")
    svg = pergola_svg(65.0)
    assert "<ellipse" not in svg
