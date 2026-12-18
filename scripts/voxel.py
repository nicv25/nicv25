"""
voxel.py — mini motor de "voxel art" isométrico que produce SVG.

Idea: el mundo es una cuadrícula 3D (x, y, z). Cada bloque (cubo o caja)
se proyecta a 2D con proyección isométrica y se dibuja con 3 caras:
  - top   (arriba)          -> color base aclarado
  - left  (cara que mira +y)-> color base
  - right (cara que mira +x)-> color base oscurecido
Así se consigue el efecto 3D sin ningún programa de 3D.

Solo usa la librería estándar de Python.
"""


def shade(hex_color, factor):
    """Aclara (factor > 1) u oscurece (factor < 1) un color #rrggbb."""
    h = hex_color.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    r, g, b = (max(0, min(255, round(c * factor))) for c in (r, g, b))
    return f"#{r:02x}{g:02x}{b:02x}"


class Scene:
    def __init__(self, ox, oy, unit):
        # ox, oy: dónde cae el punto (0,0,0) en la imagen
        # unit:   tamaño en píxeles de un bloque
        self.ox, self.oy, self.a = ox, oy, unit
        self.items = []  # (orden_de_dibujo, svg)

    def p(self, x, y, z):
        """Proyección isométrica: coordenada 3D -> punto 2D."""
        a = self.a
        return (self.ox + (x - y) * a, self.oy + (x + y) * a / 2 - z * a)

    def _poly(self, pts, fill, extra=""):
        s = " ".join(f"{px:.1f},{py:.1f}" for px, py in pts)
        return f'<polygon points="{s}" fill="{fill}"{extra}/>'

    def box(self, x, y, z, w=1, d=1, h=1, color="#7aa2f7", cls="", glow=False,
            order=None, style="", top=1.18, side=0.72, stroke_opacity=0.35):
        """Caja de w (eje x) × d (eje y) × h (alto) bloques.
        'order' fuerza el orden de dibujo (más alto = se dibuja encima)."""
        P = self.p
        x2, y2, z2 = x + w, y + d, z + h
        top_pts = [P(x, y, z2), P(x2, y, z2), P(x2, y2, z2), P(x, y2, z2)]
        left = [P(x, y2, z2), P(x2, y2, z2), P(x2, y2, z), P(x, y2, z)]
        right = [P(x2, y, z2), P(x2, y2, z2), P(x2, y2, z), P(x2, y, z)]
        stroke = f' stroke="#0f111a" stroke-opacity="{stroke_opacity}" stroke-width="0.6"'
        svg = (self._poly(top_pts, shade(color, top), stroke)
               + self._poly(left, color, stroke)
               + self._poly(right, shade(color, side), stroke))
        if glow:
            svg = f'<g filter="url(#glow)">{svg}</g>'
        if cls or style:
            svg = f'<g class="{cls}" style="{style}">{svg}</g>'
        # "algoritmo del pintor": lo más lejano (x+y+z pequeño) se dibuja
        # primero y lo cercano encima.
        self.items.append((order if order is not None else x + y + z, svg))

    def face_y(self, x, y, z, w, h, fill, cls="", order=None, inner="", style=""):
        """Rectángulo pegado a un plano y = cte (pantallas, ventanas, carteles).
        (x, z) es la esquina superior izquierda; w ancho, h alto, en bloques."""
        P = self.p
        pts = [P(x, y, z), P(x + w, y, z), P(x + w, y, z - h), P(x, y, z - h)]
        svg = self._poly(pts, fill)
        if inner:
            # 'inner' se dibuja en coordenadas locales del plano:
            # u hacia la derecha, v hacia abajo, ambos en bloques.
            ex, ey = P(x, y, z)
            a = self.a
            svg += (f'<g transform="matrix({a} {a/2} 0 {a} {ex:.1f} {ey:.1f})">'
                    f'{inner}</g>')
        if cls or style:
            svg = f'<g class="{cls}" style="{style}">{svg}</g>'
        self.items.append((order if order is not None else x + w + y + 0.5, svg))

    def face_x(self, x, y, z, d, h, fill, cls="", order=None, inner=""):
        """Rectángulo pegado a un plano x = cte."""
        P = self.p
        pts = [P(x, y, z), P(x, y + d, z), P(x, y + d, z - h), P(x, y, z - h)]
        svg = self._poly(pts, fill)
        if inner:
            ex, ey = P(x, y, z)
            a = self.a
            svg += (f'<g transform="matrix({-a} {a/2} 0 {a} {ex:.1f} {ey:.1f})">'
                    f'{inner}</g>')
        if cls:
            svg = f'<g class="{cls}">{svg}</g>'
        self.items.append((order if order is not None else x + y + d + 0.5, svg))

    def raw(self, svg, order):
        """SVG libre con un orden de dibujo manual."""
        self.items.append((order, svg))

    def render(self):
        return "\n".join(s for _, s in sorted(self.items, key=lambda t: t[0]))


# ---------------------------------------------------------------------------
# VoxelModel: modelo de vóxeles "de verdad" (cuadrícula 3D de cubitos 1×1×1).
#
# A diferencia de Scene.box (que dibuja cajas enteras), aquí cada cubito se
# guarda en un diccionario {(x, y, z): (color, clase_css)} y al dibujar solo
# se emiten las caras que se pueden ver:
#   - top   si no hay vóxel encima        (x, y, z+1)
#   - left  si no hay vóxel en y+1        (cara que mira +y)
#   - right si no hay vóxel en x+1        (cara que mira +x)
# Los cubitos se ordenan por x+y+z (algoritmo del pintor): los de igual suma
# nunca se tapan entre sí en isométrico, así que el orden es exacto.
# ---------------------------------------------------------------------------

class VoxelModel:
    def __init__(self):
        self.v = {}       # (x, y, z) -> (color, clase)
        self.extra = []   # (orden, función(p) -> svg) para líneas, sombras...

    # ---------- construir ----------
    def set(self, x, y, z, color, cls=""):
        self.v[(int(x), int(y), int(z))] = (color, cls)

    def remove(self, x, y, z):
        self.v.pop((int(x), int(y), int(z)), None)

    def _color(self, color, x, y, z):
        # 'color' puede ser un texto "#rrggbb" o una función (x, y, z) -> color
        return color(x, y, z) if callable(color) else color

    def fill_box(self, x, y, z, w, d, h, color, cls=""):
        """Rellena una caja de w (x) × d (y) × h (z) cubitos."""
        for xx in range(x, x + w):
            for yy in range(y, y + d):
                for zz in range(z, z + h):
                    self.set(xx, yy, zz, self._color(color, xx, yy, zz), cls)

    def sphere(self, cx, cy, cz, r, color, cls=""):
        """Esfera de radio r centrada en (cx, cy, cz) (copas de árboles)."""
        rr = r * r
        for xx in range(int(cx - r) - 1, int(cx + r) + 2):
            for yy in range(int(cy - r) - 1, int(cy + r) + 2):
                for zz in range(int(cz - r) - 1, int(cz + r) + 2):
                    if (xx + .5 - cx) ** 2 + (yy + .5 - cy) ** 2 + (zz + .5 - cz) ** 2 <= rr:
                        self.set(xx, yy, zz, self._color(color, xx, yy, zz), cls)

    def cylinder(self, cx, cy, z, r, h, color, cls=""):
        """Cilindro vertical (eje z) de radio r y alto h."""
        rr = r * r
        for xx in range(int(cx - r) - 1, int(cx + r) + 2):
            for yy in range(int(cy - r) - 1, int(cy + r) + 2):
                if (xx + .5 - cx) ** 2 + (yy + .5 - cy) ** 2 <= rr:
                    for zz in range(z, z + h):
                        self.set(xx, yy, zz, self._color(color, xx, yy, zz), cls)

    def raw(self, order, fn):
        """SVG libre: fn recibe la función de proyección p(x, y, z)."""
        self.extra.append((order, fn))

    # ---------- dibujar ----------
    @staticmethod
    def _jitter(x, y, z, amount):
        # ruido determinista (siempre igual para el mismo cubito)
        hsh = ((x * 73856093) ^ (y * 19349663) ^ (z * 83492791)) & 0xFFFF
        return 1 + amount * (hsh / 0xFFFF * 2 - 1)

    def bbox(self, a):
        """Caja 2D (minx, miny, maxx, maxy) del modelo con origen en (0, 0)."""
        xs, ys = [], []
        for (x, y, z) in self.v:
            xs += [(x - y - 1) * a, (x - y + 1) * a]
            ys += [(x + y) * a / 2 - (z + 1) * a, (x + y + 2) * a / 2 - z * a]
        return min(xs), min(ys), max(xs), max(ys)

    def render(self, ox, oy, a, jitter=0.05, ao=0.08):
        """Devuelve el SVG. (ox, oy) = dónde cae (0,0,0); a = tamaño del cubito.
        Con 'a' par y origen entero todas las coordenadas son enteras."""
        def p(x, y, z):
            return (ox + (x - y) * a, oy + (x + y) * a / 2 - z * a)

        def poly(pts, fill):
            s = " ".join(f"{px:g},{py:g}" for px, py in pts)
            return f'<polygon points="{s}" fill="{fill}"/>'

        has = self.v.__contains__
        items = []
        for (x, y, z), (color, cls) in self.v.items():
            show_top = not has((x, y, z + 1))
            show_left = not has((x, y + 1, z))
            show_right = not has((x + 1, y, z))
            if not (show_top or show_left or show_right):
                continue                      # cubito escondido: no se dibuja
            j = self._jitter(x, y, z, jitter)
            out = []
            x2, y2, z2 = x + 1, y + 1, z + 1
            if show_top:
                # oclusión ambiental: vecinos un nivel más arriba oscurecen
                n = sum(has((x + dx, y + dy, z + 1)) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
                n += 0.5 * sum(has((x + dx, y + dy, z + 1)) for dx, dy in ((1, 1), (-1, 1), (1, -1), (-1, -1)))
                f = 1.16 * j * (1 - ao * n)
                out.append(poly([p(x, y, z2), p(x2, y, z2), p(x2, y2, z2), p(x, y2, z2)], shade(color, f)))
            if show_left:
                n = has((x, y + 1, z + 1)) + 0.5 * (has((x - 1, y + 1, z)) + has((x + 1, y + 1, z)))
                f = 0.95 * j * (1 - ao * n)
                out.append(poly([p(x, y2, z2), p(x2, y2, z2), p(x2, y2, z), p(x, y2, z)], shade(color, f)))
            if show_right:
                n = has((x + 1, y, z + 1)) + 0.5 * (has((x + 1, y - 1, z)) + has((x + 1, y + 1, z)))
                f = 0.72 * j * (1 - ao * n)
                out.append(poly([p(x2, y, z2), p(x2, y2, z2), p(x2, y2, z), p(x2, y, z)], shade(color, f)))
            svg = "".join(out)
            if cls:
                svg = f'<g class="{cls}">{svg}</g>'
            items.append(((x + y + z, z), svg))
        for order, fn in self.extra:
            items.append(((order, 0), fn(p)))
        items.sort(key=lambda t: t[0])
        return "".join(s for _, s in items)
