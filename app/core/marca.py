"""Identidad de producto, sin dependencias de UI.

Fuente única de verdad del nombre y el lema: la usa la capa Streamlit (theme.py) y el
informe imprimible (informe.py, que no puede importar theme por la separación core/UI).
CERA = Comunidades Energéticas Rurales Agroganaderas.
"""

BRAND = "CERA"
SUBTITULO = "Comunidades Energéticas Rurales Agroganaderas"
TAGLINE = "Sol, pasto y energía compartida"
# Mitades del wordmark, para pintar "CE" y "RA" en tonos distintos en la UI.
BRAND_A, BRAND_B = "CE", "RA"

# Tokens de color compartidos con app/ui/theme.py (allí está la paleta completa).
# Identidad institucional: verde Fundación Caja Rural de Asturias + Asturias.
VERDE = "#01603d"
PIZARRA = "#1c2a30"
GRIS = "#5c6b71"
LINEA = "#e3e9e7"
MUSGO = "#e7f1ec"
