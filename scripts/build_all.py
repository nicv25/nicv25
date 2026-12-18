"""
build_all.py — regenera TODAS las imágenes del perfil de una vez.

Uso:  python scripts/build_all.py
(En GitHub Actions se ejecuta solo; en tu PC necesita `gh` con sesión
iniciada para leer tus datos reales de GitHub.)
"""
import runpy
import sys
from pathlib import Path

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here))  # para que los scripts encuentren voxel.py
for name in ("build_banner.py", "build_cards.py", "build_galaxy.py", "build_city.py"):
    print("->", name)
    runpy.run_path(str(here / name), run_name="__main__")
