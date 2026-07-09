"""Guard de coherencia: la nav superior con barra "Tus datos" sustituyó a la sidebar
(It-13). Ningún texto de la interfaz debe volver a mandar al usuario a un "panel lateral"
o "barra lateral" que ya no existe — el escenario vive arriba, en la barra "Tus datos".
"""
from pathlib import Path

UI = Path(__file__).resolve().parent.parent / "app" / "ui"
PROHIBIDO = ("panel lateral", "barra lateral", "panel de la izquierda")


def test_sin_referencias_a_la_sidebar_extinta():
    fallos = []
    for py in UI.rglob("*.py"):
        texto = py.read_text(encoding="utf-8").lower()
        for termino in PROHIBIDO:
            if termino in texto:
                fallos.append(f"{py.relative_to(UI.parent.parent)}: '{termino}'")
    assert not fallos, (
        "Vocabulario de sidebar extinta en la UI (usar «barra Tus datos»): "
        + "; ".join(fallos))
