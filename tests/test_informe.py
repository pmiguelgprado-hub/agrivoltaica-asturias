"""Tests del informe imprimible."""
from app.core.informe import DatosInforme, informe_html, _es


def _datos():
    return DatosInforme(
        vacas=40, kwp=17.0, gcr=0.35, ubicacion="Tineo, Asturias",
        energia_anual_kwh=20866, yield_kwh_kwp=1227,
        area_m2=231, luz_pasto_pct=65, ler=1.35,
        consumo_anual_kwh=20640, autoconsumo_pct=42, cobertura_pct=43,
        ahorro_anual_eur=1973, capex_eur=22100, payback_anios=11.2,
        payback_ayuda_anios=6.7, lcoe_eur_kwh=0.084, thi=74, thi_nivel="moderado",
    )


def test_formato_espanol():
    assert _es(22100) == "22.100"
    assert _es(0.084, 3) == "0,084"
    assert _es(1.35, 2) == "1,35"


def test_informe_html_valido_y_con_cifras():
    html = informe_html(_datos())
    assert html.startswith("<!doctype html>")
    assert 'lang="es"' in html
    assert "22.100" in html        # CAPEX formateado
    assert "1.973 €" in html       # ahorro
    assert "refugio" in html       # mensaje clima correcto
    assert "PVGIS" in html         # fuentes citadas


def test_informe_lleva_la_marca():
    html = informe_html(_datos())
    assert "CERA" in html
    assert "Sol, pasto y energía compartida" in html


def test_informe_imprimible_tiene_estilo_print():
    html = informe_html(_datos())
    assert "@media print" in html


def test_informe_un_clic_a_pdf_y_color_fiel():
    """Botón de imprimir/PDF (usa la regla .noprint) y fidelidad de color al guardar."""
    html = informe_html(_datos())
    assert "window.print()" in html          # acción de un clic
    assert 'class="actions noprint"' in html  # se oculta en el propio PDF
    assert "print-color-adjust: exact" in html  # el verde no sale descolorido
    assert "@page" in html                    # márgenes de página definidos


def test_informe_balance_produce_consume():
    """La memoria enseña el balance anual y no contradice el autoconsumo horario."""
    html = informe_html(_datos())
    assert "Produce al año" in html
    assert "Consume la granja" in html
    assert "20.866 kWh" in html               # produccion del escenario
    assert "20.640 kWh" in html               # consumo del escenario
    assert "no\n siempre a la vez" in html or "no siempre a la vez" in html.replace("\n", " ")


def test_informe_lleva_fundamento_tecnico():
    """La teoría es defendible: el informe cita los modelos y sus fuentes estándar."""
    html = informe_html(_datos())
    assert "Fundamento técnico" in html
    assert "Dupraz" in html            # LER agrivoltaico
    assert "IEC 61724" in html         # Performance Ratio
    assert "RD 244/2019" in html       # autoconsumo


def test_bloque_impacto_solo_si_hay_datos():
    # Sin datos de impacto: no aparece el bloque.
    sin = informe_html(_datos())
    assert "Y si el concejo se suma" not in sin
    # Con datos: aparece con cifras.
    d = _datos()
    d.impacto_granjas = 37
    d.impacto_mwh = 780
    d.impacto_co2_t = 201
    d.impacto_ahorro_eur = 70935
    d.impacto_concejo = "Tineo"
    con = informe_html(d)
    assert "Y si el concejo se suma" in con
    assert "780 MWh" in con
    assert "70.935" in con
