"""
pixel.py — mini motor de PIXEL ART que produce SVG.

Se dibuja en una cuadrícula pequeña (por ejemplo 300×85 píxeles) y al
exportar cada píxel se agranda `scale` veces. Para que el SVG pese poco,
los píxeles del mismo color seguidos en una fila se unen en un solo <rect>.

Uso básico:
    c = Canvas(32, 16)
    c.rect(0, 0, 32, 16, "#1a1b26")
    c.sprite(["..x..", ".xxx.", "xxxxx"], {"x": "#e0af68"}, 4, 4)
    svg = c.to_svg(scale=4)

Solo usa la librería estándar de Python.
"""


class Canvas:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.px = [[None] * w for _ in range(h)]  # None = transparente

    # ---------- primitivas ----------
    def set(self, x, y, color):
        x, y = int(x), int(y)
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = color

    def get(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return None

    def rect(self, x, y, w, h, color):
        for yy in range(int(y), int(y + h)):
            for xx in range(int(x), int(x + w)):
                self.set(xx, yy, color)

    def hline(self, x, y, w, color):
        self.rect(x, y, w, 1, color)

    def vline(self, x, y, h, color):
        self.rect(x, y, 1, h, color)

    def line(self, x0, y0, x1, y1, color):
        """Línea de Bresenham (la clásica de pixel art)."""
        x0, y0, x1, y1 = int(x0), int(y0), int(x1), int(y1)
        dx, dy = abs(x1 - x0), -abs(y1 - y0)
        sx, sy = (1 if x0 < x1 else -1), (1 if y0 < y1 else -1)
        err = dx + dy
        while True:
            self.set(x0, y0, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def disc(self, cx, cy, r, color):
        for y in range(int(cy - r), int(cy + r) + 1):
            for x in range(int(cx - r), int(cx + r) + 1):
                if (x - cx) ** 2 + (y - cy) ** 2 <= r * r:
                    self.set(x, y, color)

    def dither(self, x, y, w, h, color, phase=0):
        """Tramado de tablero de ajedrez: mezcla dos tonos al estilo retro."""
        for yy in range(int(y), int(y + h)):
            for xx in range(int(x), int(x + w)):
                if (xx + yy + phase) % 2 == 0:
                    self.set(xx, yy, color)

    def sprite(self, rows, palette, x, y, flip=False):
        """Dibuja un sprite escrito como texto. Cada carácter es una clave
        de `palette`; '.' o ' ' son transparentes."""
        for j, row in enumerate(rows):
            if flip:
                row = row[::-1]
            for i, ch in enumerate(row):
                if ch in palette:
                    self.set(x + i, y + j, palette[ch])

    def text(self, s, x, y, color, font=None, spacing=1):
        """Texto con la fuente pixel de 3×5 de abajo. Devuelve el ancho."""
        font = font or FONT3x5
        cx = x
        for ch in s.upper():
            glyph = font.get(ch, font["?"])
            for j, row in enumerate(glyph):
                for i, bit in enumerate(row):
                    if bit == "#":
                        self.set(cx + i, y + j, color)
            cx += len(glyph[0]) + spacing
        return cx - x - spacing

    # ---------- exportar ----------
    def to_svg(self, scale=4, ox=0, oy=0, cls="", style=""):
        """Convierte el lienzo en <rect> (uniendo píxeles iguales por fila)."""
        out = []
        for y, row in enumerate(self.px):
            x = 0
            while x < self.w:
                c = row[x]
                if c is None:
                    x += 1
                    continue
                start = x
                while x < self.w and row[x] == c:
                    x += 1
                out.append(f'<rect x="{ox + start*scale}" y="{oy + y*scale}" '
                           f'width="{(x-start)*scale}" height="{scale}" fill="{c}"/>')
        attrs = ' shape-rendering="crispEdges"'
        if cls:
            attrs += f' class="{cls}"'
        if style:
            attrs += f' style="{style}"'
        return f'<g{attrs}>{"".join(out)}</g>'


def text_width(s, font=None, spacing=1):
    font = font or FONT3x5
    return sum(len(font.get(ch, font["?"])[0]) + spacing for ch in s.upper()) - spacing


# Fuente pixel 3×5 (mayúsculas, números y algunos signos)
_F = {
    "A": "###|#.#|###|#.#|#.#", "B": "##.|#.#|##.|#.#|##.", "C": "###|#..|#..|#..|###",
    "D": "##.|#.#|#.#|#.#|##.", "E": "###|#..|##.|#..|###", "F": "###|#..|##.|#..|#..",
    "G": "###|#..|#.#|#.#|###", "H": "#.#|#.#|###|#.#|#.#", "I": "###|.#.|.#.|.#.|###",
    "J": "..#|..#|..#|#.#|###", "K": "#.#|#.#|##.|#.#|#.#", "L": "#..|#..|#..|#..|###",
    "M": "#.#|###|###|#.#|#.#", "N": "##.|#.#|#.#|#.#|#.#", "O": "###|#.#|#.#|#.#|###",
    "P": "###|#.#|###|#..|#..", "Q": "###|#.#|#.#|###|..#", "R": "###|#.#|##.|#.#|#.#",
    "S": "###|#..|###|..#|###", "T": "###|.#.|.#.|.#.|.#.", "U": "#.#|#.#|#.#|#.#|###",
    "V": "#.#|#.#|#.#|#.#|.#.", "W": "#.#|#.#|###|###|#.#", "X": "#.#|#.#|.#.|#.#|#.#",
    "Y": "#.#|#.#|.#.|.#.|.#.", "Z": "###|..#|.#.|#..|###",
    "Á": ".#.|###|#.#|###|#.#", "É": ".#.|###|##.|#..|###", "Í": ".#.|###|.#.|.#.|###",
    "Ó": ".#.|###|#.#|#.#|###", "Ú": ".#.|#.#|#.#|#.#|###", "Ñ": "###|##.|#.#|#.#|#.#",
    "0": "###|#.#|#.#|#.#|###", "1": ".#.|##.|.#.|.#.|###", "2": "###|..#|###|#..|###",
    "3": "###|..#|.##|..#|###", "4": "#.#|#.#|###|..#|..#", "5": "###|#..|###|..#|###",
    "6": "###|#..|###|#.#|###", "7": "###|..#|..#|.#.|.#.", "8": "###|#.#|###|#.#|###",
    "9": "###|#.#|###|..#|###",
    " ": "...|...|...|...|...", "/": "..#|..#|.#.|#..|#..", ".": "...|...|...|...|.#.",
    ":": "...|.#.|...|.#.|...", "-": "...|...|###|...|...", "_": "...|...|...|...|###",
    ">": "#..|.#.|..#|.#.|#..", "<": "..#|.#.|#..|.#.|..#", "!": ".#.|.#.|.#.|...|.#.",
    "?": "###|..#|.##|...|.#.", "·": "...|...|.#.|...|...", "▶": "#..|##.|###|##.|#..",
}
FONT3x5 = {k: v.split("|") for k, v in _F.items()}
