"""
prepare_banner.py — convierte la ilustración de IA en pixel art "de verdad".

Se ejecuta UNA SOLA VEZ en tu PC (necesita Pillow: pip install pillow).
La GitHub Action NO lo usa: solo usa el resultado, assets/src/banner_base.png.

Pasos:
  1. Recorta assets/src/banner_ai.png a la proporción del banner (1200:340).
  2. Lo reduce con "vecino más cercano" a una cuadrícula pequeña (cada
     píxel nuevo = un bloque de la imagen original).
  3. Reduce la paleta a pocos colores (como en las consolas retro).
  4. Guarda assets/src/banner_base.png (pequeño, ideal para incrustar).

Uso:  python scripts/prepare_banner.py
"""
from pathlib import Path

from PIL import Image

SRC = Path(__file__).resolve().parent.parent / "assets" / "src"
CROP_TOP = 30          # píxeles a recortar arriba en la imagen original
GRID_W = 480           # ancho en "píxeles de pixel art" (480×136 → ×2.5 = 1200×340)
COLORS = 96            # tamaño de la paleta

img = Image.open(SRC / "banner_ai.png").convert("RGB")
w = img.width
h = round(w * 340 / 1200)
img = img.crop((0, CROP_TOP, w, CROP_TOP + h))

small = img.resize((GRID_W, round(GRID_W * 340 / 1200)), Image.Resampling.BOX)
pal = small.quantize(colors=COLORS, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
pal.save(SRC / "banner_base.png", optimize=True)
print("OK ->", SRC / "banner_base.png", pal.size, f"{(SRC / 'banner_base.png').stat().st_size // 1024} KB")
