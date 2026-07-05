"""Identidad de producto, sin dependencias de UI.

Fuente única de verdad del nombre y el lema: la usa la capa Streamlit (theme.py) y el
informe imprimible (informe.py, que no puede importar theme por la separación core/UI).
"prau" = prado en asturiano.
"""

BRAND = "PrauSolar"
TAGLINE = "Sol y pasto en la misma finca"
# Mitades del wordmark, para pintar "Prau" y "Solar" en tonos distintos en la UI.
BRAND_A, BRAND_B = "Prau", "Solar"

# Tokens de color compartidos con app/ui/theme.py (allí está la paleta completa).
VERDE = "#15734a"
PIZARRA = "#1c2a30"
GRIS = "#5c6b71"
LINEA = "#e3e9e7"
MUSGO = "#eaf3ee"
