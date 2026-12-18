"""
build_banner.py — genera assets/banner.svg (1200×340).

Fondo: ilustración pixel art ORIGINAL generada con IA (Figma AI) y pixelada
con prepare_banner.py → assets/src/banner_base.png.

Este script la incrusta en el SVG (los SVG mostrados como imagen en GitHub no
pueden cargar archivos externos) y le pone encima:
  · Tarjeta de nombre y píldoras de estado/ubicación en "PIXEL-CLAY":
    pixel art con el volumen de la plastilina (claymorphism): esquinas
    redondeadas en escalón, brillo interior arriba-izquierda, sombra interior
    abajo-derecha, un reflejo y sombra proyectada, todo en píxeles.
  · Animaciones: lluvia, sirenas, código en el CRT, lámpara que "tose",
    vapor del café y LED del PC. Puff gigante de relleno dibujado en pixel art.

Las posiciones (píxeles del banner, 1200×340) están como constantes:
si cambias la imagen de fondo, ajusta estos números.

Solo usa la librería estándar (por eso puede correr en GitHub Actions).
Uso:  python scripts/build_banner.py
"""
import base64
from pathlib import Path

from pixel import Canvas, text_width
from voxel import shade

ROOT = Path(__file__).resolve().parent.parent
W, H = 1200, 340
PX = 2.5                   # tamaño de cada "píxel" clay (= píxel de la escena)

# ---------- Textos (fuente pixel: solo mayúsculas, sin comas) ----------
NAME = "NICOLÁS VARGAS"
ROLE = "DESARROLLADOR · SENA ADSO"
STATUS = "SYS_STATUS: ONLINE"
LOCATION = "BOGOTÁ · COLOMBIA"

# ---------- Colores clay: (base, texto) ----------
CARD = ("#34407a", "#ffc777")      # índigo + ámbar
ROLE_C = "#a9c1ff"
PILL_OK = ("#245b4b", "#b8f5c8")
PILL_LOC = ("#6e3b3f", "#ffd2a8")

# ---------- Posiciones (medidas sobre la ilustración) ----------
CARD_XY = (14, 20)                                  # tarjeta de nombre (pared izquierda)
PILLS_XY = (14, 116)                                # píldoras, una debajo de otra
WINDOW_CLIP = "342,0 533,0 533,213 342,213"         # vidrio de la ventana
POLICE = [(484, 168), (505, 135)]                   # patrullas en la calle
SCREEN = (668, 134, 70, 72)                         # parte visible del CRT
LAMP = (914, 172)                                   # bombillo de la lámpara
MUG = (625, 200)                                    # taza (sale vapor)
PC_LED = (1019, 220)                                # LED de la torre
LAMP_HEAD = (893, 128, 56, 58)                      # pantalla de la lámpara (la que "tose")
POUF_XY = (282, 205)                                # puff gigante bajo la ventana

CODE = "#d6e6ff"
b64 = base64.b64encode((ROOT / "assets" / "src" / "banner_base.png").read_bytes()).decode()


# ---------------- Pixel-clay ----------------
def clay_canvas(w, h, base, r=4):
    """Bloque de plastilina en píxeles (w×h unidades) con sombra proyectada."""
    c = Canvas(w + 2, h + 3)

    def inside(x, y):
        if not (0 <= x < w and 0 <= y < h):
            return False
        cx = min(max(x, r), w - 1 - r)          # esquina redondeada (círculo)
        cy = min(max(y, r), h - 1 - r)
        return (x - cx) ** 2 + (y - cy) ** 2 <= r * r + r

    # sombra proyectada (abajo-derecha)
    for y in range(h):
        for x in range(w):
            if inside(x, y):
                c.set(x + 2, y + 3, "#070912")

    def ring(x, y):
        """Distancia (en píxeles) al borde más cercano, hasta 3."""
        for d in (1, 2, 3):
            if not all(inside(x + dx, y + dy) for dx, dy in ((d, 0), (-d, 0), (0, d), (0, -d))):
                return d
        return 4

    for y in range(h):
        for x in range(w):
            if not inside(x, y):
                continue
            d = ring(x, y)
            col = shade(base, 1.18) if y < h * 0.4 else base       # volumen: arriba más claro
            if abs(y - h * 0.4) < 1 and (x + y) % 2 == 0:
                col = shade(base, 1.06)                            # tramado en el cambio de tono
            if d == 1:
                col = shade(base, 0.45)                            # contorno
            elif d in (2, 3):
                up_left = not inside(x - d, y) or not inside(x, y - d)
                down_right = not inside(x + d, y) or not inside(x, y + d)
                if up_left and not down_right:
                    col = shade(base, 1.55 if d == 2 else 1.3)     # brillo interior
                elif down_right and not up_left:
                    col = shade(base, 0.7 if d == 2 else 0.85)     # sombra interior
            c.set(x, y, col)
    # reflejo de plastilina arriba a la izquierda
    c.hline(r + 1, 2, 4, shade(base, 1.9))
    c.vline(2, r + 1, 3, shade(base, 1.9))
    return c


def emboss(c, s, x, y, color, k=1):
    """Texto pixel 'hundido' en la plastilina, k = tamaño (1 = 3×5, 2 = 6×10)."""
    plain = s.translate(str.maketrans("ÁÉÍÓÚ", "AEIOU"))      # letra base + tilde aparte
    tmp = Canvas(text_width(plain) + 1, 6)
    tmp.text(plain, 0, 0, "#")
    for n, ch in enumerate(s):                                  # tilde: 1 píxel encima
        if ch in "ÁÉÍÓÚ":
            ax = text_width(s[:n] + "A") - 1 if n else 2
            for a in range(k):
                for b in range(k):
                    c.set(x + ax * k + a, y - 2 * k + b, color)
    for j in range(5):
        for i in range(tmp.w):
            if tmp.get(i, j):
                for a in range(k):
                    for b in range(k):
                        c.set(x + i * k + a, y + j * k + b + 1, "#0d1022")   # sombra del texto
    for j in range(5):
        for i in range(tmp.w):
            if tmp.get(i, j):
                for a in range(k):
                    for b in range(k):
                        c.set(x + i * k + a, y + j * k + b, color)


# ----- Tarjeta de nombre -----
name_w = text_width(NAME) * 2
role_w = text_width(ROLE)
cw = 9 + max(name_w, role_w) + 9
card = clay_canvas(cw, 31, CARD[0], r=5)
emboss(card, NAME, 9, 7, CARD[1], k=2)
emboss(card, ROLE, 9 + (name_w - role_w) // 2, 20, ROLE_C)
name_svg = card.to_svg(PX, ox=CARD_XY[0], oy=CARD_XY[1])


# ----- Píldoras -----
def pill(text, base, color, icon):
    c = clay_canvas(text_width(text) + 24, 15, base, r=6)
    c.sprite(icon, {"r": "#e2683c", "w": "#ffe6d0", "g": "#0e2a20"}, 7, 4)
    emboss(c, text, 16, 5, color)
    return c


DOT = [".ggg.", "ggggg", "ggggg", "ggggg", ".ggg."]
PIN = [".rrr.", "rrwrr", "rrrrr", ".rrr.", "..r.."]
ok = pill(STATUS, PILL_OK[0], PILL_OK[1], DOT)
loc = pill(LOCATION, PILL_LOC[0], PILL_LOC[1], PIN)
ok_x, ok_y = PILLS_XY
loc_y = ok_y + ok.h * PX + 6
pills_svg = (ok.to_svg(PX, ox=ok_x, oy=ok_y)
             + f'<rect class="blink" x="{ok_x + 8*PX}" y="{ok_y + 5*PX}" width="{3*PX}" height="{3*PX}" fill="#4dff8f"/>'
             + loc.to_svg(PX, ox=ok_x, oy=loc_y))

# ----- Puff gigante de relleno (bean bag) bajo la ventana -----
def big_pouf():
    """Puff tipo 'bean bag' en pixel art: el volumen sale de un mapa de alturas
    (unión de elipses + hundimiento del asiento) iluminado como si fuera 3D."""
    import math
    SC = 1.18                                         # tamaño del puff (1 = 86×46 píxeles)
    W_, H_ = int(86 * SC), int(46 * SC)
    c = Canvas(W_, H_)
    tones = ["#120d05", "#241a0b", "#3a2a12", "#54401b", "#6e5524", "#8a6b2e", "#a6843b"]
    rim = "#4a6296"                                   # luz azul de la ventana

    def height(x, y):
        x, y = x / SC, y / SC
        # "metaballs": las bolsas de relleno se funden suavemente entre sí
        f = 0.0
        for ex, ey, rx_, ry_, w in ((43, 33, 44, 13, 1.0),      # base ancha que toca el piso
                                    (29, 19, 26, 17, 1.0),      # respaldo alto (izquierda)
                                    (60, 28, 24, 11, 0.8)):     # bulto del asiento (derecha)
            f += w * math.exp(-(((x - ex) / rx_) ** 2 + ((y - ey) / ry_) ** 2) * 2.2)
        f = min(f, 1.0 - (y - 39) * 0.2) if y > 39 else f       # base plana sobre el piso
        if f < 0.42:
            return None
        return math.sqrt(f - 0.42) * 24 - 3.5 * math.exp(-((x - 50) ** 2) / 80 - ((y - 24) ** 2) / 30)

    for x in range(W_):                               # sombra en el piso
        d = abs(x / SC - 45) / 42
        if d < 1:
            c.set(x, H_ - 2, "#06080d")
            if d < 0.85:
                c.set(x, H_ - 1, "#06080d")
    L = (-0.55, -0.75, 0.9)
    ln = math.sqrt(sum(v * v for v in L))
    for y in range(H_ - 2):
        for x in range(W_):
            h = height(x, y)
            if h is None:
                continue
            hx0, hx1 = height(x - 1, y), height(x + 1, y)
            hy0, hy1 = height(x, y - 1), height(x, y + 1)
            if None in (hx0, hx1, hy0, hy1):
                c.set(x, y, tones[0])                 # contorno
                continue
            nx, ny, nz = hx0 - hx1, hy0 - hy1, 2.0
            nl = math.sqrt(nx * nx + ny * ny + nz * nz)
            lit = (nx * L[0] + ny * L[1] + nz * L[2]) / (nl * ln)
            lit -= max(0, y / SC - 36) * 0.06              # oscurece junto al piso
            i = max(1, min(6, int((lit + 0.02) * 5.4)))
            if (x + y) % 2 and abs((lit + 0.02) * 5.4 - i) < 0.18:
                i = max(1, i - 1)                     # tramado entre tonos
            col = tones[i]
            if (height(x - 2, y) is None or height(x, y - 2) is None) and y / SC < 22 and x / SC < 42:
                col = rim                             # borde iluminado por la ventana
            c.set(x, y, col)
    # arrugas de la tela
    for pts in (((40, 14), (44, 17), (46, 21)), ((22, 27), (27, 30), (33, 31)),
                ((60, 33), (66, 34), (71, 33)), ((15, 16), (18, 20))):
        for x, y in pts:
            x, y = round(x * SC), round(y * SC)
            if c.get(x, y) not in (None, tones[0]):
                c.set(x, y, tones[2])
    return c.to_svg(PX, ox=POUF_XY[0], oy=POUF_XY[1])


pouf_svg = big_pouf()

# ----- Lámpara que "tose": tiembla, parpadea y suelta polvito -----
lx, ly, lw, lh = LAMP_HEAD
dust = "".join(
    f'<rect class="dust" style="--dx:{dx}px;--dy:{dy}px;animation-delay:{d}s" x="{LAMP[0] + ox}" y="{LAMP[1] + 4}" '
    f'width="3" height="3" fill="#c9b79a"/>'
    for ox, dx, dy, d in ((-6, -10, 8, 0), (0, 2, 12, 0.08), (6, 12, 7, 0.16)))

# ----- Lluvia (líneas inclinadas, dos capas) -----
rain = "".join(
    f'<line x1="{x}" y1="{y}" x2="{x-5}" y2="{y+16}"/>'
    for x, y in [((i * 53) % 200 + 340, (i * 97) % 240 - 40) for i in range(36)])

# ----- Pantalla del CRT: líneas de código que aparecen -----
sx, sy, sw, sh = SCREEN
code = "".join(
    f'<rect class="code" style="animation-delay:{i*0.45:.2f}s" x="{sx + (i % 3) * 5}" '
    f'y="{sy + 4 + i * 10}" width="{w}" height="3" fill="{c}"/>'
    for i, (w, c) in enumerate([(38, CODE), (24, "#9ece6a"), (44, CODE), (20, "#e0af68"),
                                (32, CODE), (40, "#7dcfff")]))

sirens = ""
for i, (x, y) in enumerate(POLICE):
    a, b = ("sr", "sb") if i % 2 == 0 else ("sb", "sr")
    sirens += (f'<g class="{a}"><ellipse cx="{x}" cy="{y}" rx="26" ry="16" fill="url(#red)"/>'
               f'<rect x="{x-4}" y="{y-3}" width="4" height="3" fill="#ff5a6a"/></g>'
               f'<g class="{b}"><ellipse cx="{x}" cy="{y}" rx="26" ry="16" fill="url(#blue)"/>'
               f'<rect x="{x}" y="{y-3}" width="4" height="3" fill="#5a8bff"/></g>')

steam = "".join(
    f'<rect class="steam" style="animation-delay:{i*0.8}s" x="{MUG[0] + d}" y="{MUG[1]}" width="3" height="3" fill="#c0caf5"/>'
    for i, d in enumerate((-2, 2, 0)))

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Banner: Nicolás Vargas, desarrollador de software · SENA ADSO · Bogotá, Colombia">
<!-- Generado por scripts/build_banner.py — edita el script, no este archivo.
     Fondo: ilustración original generada con IA (Figma AI) y pixelada. -->
<defs>
  <clipPath id="frame"><rect width="{W}" height="{H}" rx="24"/></clipPath>
  <clipPath id="lamphead"><rect x="{lx}" y="{ly}" width="{lw}" height="{lh}"/></clipPath>
  <clipPath id="win"><polygon points="{WINDOW_CLIP}"/></clipPath>
  <radialGradient id="red"><stop offset="0" stop-color="#ff3b4f" stop-opacity="0.7"/><stop offset="1" stop-color="#ff3b4f" stop-opacity="0"/></radialGradient>
  <radialGradient id="blue"><stop offset="0" stop-color="#3d7bff" stop-opacity="0.75"/><stop offset="1" stop-color="#3d7bff" stop-opacity="0"/></radialGradient>
  <radialGradient id="warm"><stop offset="0" stop-color="#ffc777" stop-opacity="0.45"/><stop offset="1" stop-color="#ffc777" stop-opacity="0"/></radialGradient>
  <radialGradient id="crt"><stop offset="0" stop-color="#4d8bff" stop-opacity="0.35"/><stop offset="1" stop-color="#4d8bff" stop-opacity="0"/></radialGradient>
  <pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="1" fill="#000" opacity="0.08"/></pattern>
</defs>
<style>
  .rain {{ animation: rain 0.8s linear infinite; }}
  .rain2 {{ animation-delay: -0.4s; opacity: 0.55; }}
  @keyframes rain {{ from {{ transform: translate(12px,-40px); }} to {{ transform: translate(-12px,60px); }} }}
  .sr {{ animation: flash 0.9s steps(1) infinite; }}
  .sb {{ animation: flash 0.9s steps(1) infinite; animation-delay: -0.45s; }}
  @keyframes flash {{ 0% {{ visibility: visible; }} 50% {{ visibility: hidden; }} }}
  .code {{ animation: code 4.5s steps(1) infinite; }}
  @keyframes code {{ 0% {{ visibility: hidden; }} 8% {{ visibility: visible; }} 92% {{ visibility: hidden; }} }}
  .crt {{ animation: crt 3.2s infinite; }}
  @keyframes crt {{ 0%, 100% {{ opacity: 1; }} 48% {{ opacity: 0.65; }} 50% {{ opacity: 1; }} }}
  /* lámpara que "tose" cada 9 s: luz que falla, sacudida y polvito */
  .lamp {{ animation: lamp 9s linear infinite; }}
  @keyframes lamp {{ 0%, 70%, 74%, 79%, 100% {{ opacity: 1; }} 72% {{ opacity: 0.15; }} 76% {{ opacity: 0.05; }} 85% {{ opacity: 0.85; }} }}
  .dim {{ animation: dim 9s linear infinite; opacity: 0; }}
  @keyframes dim {{ 0%, 70%, 74%, 79%, 100% {{ opacity: 0; }} 72%, 76% {{ opacity: 0.6; }} }}
  .cough {{ animation: cough 9s steps(1) infinite; }}
  @keyframes cough {{ 0%, 79%, 100% {{ transform: translate(0,0); }} 71% {{ transform: translate(-2px,2px); }} 73% {{ transform: translate(2px,-1px); }} 75% {{ transform: translate(-2px,3px); }} 77% {{ transform: translate(1px,0); }} }}
  .dust {{ animation: dust 9s ease-out infinite; opacity: 0; }}
  @keyframes dust {{ 0%, 71% {{ opacity: 0; transform: translate(0,0); }} 73% {{ opacity: 0.9; }} 88% {{ opacity: 0; transform: translate(var(--dx),var(--dy)); }} 100% {{ opacity: 0; }} }}
  .steam {{ animation: steam 2.4s linear infinite; opacity: 0; }}
  @keyframes steam {{ 0% {{ opacity: 0; transform: translate(0,0); }} 30% {{ opacity: 0.8; }} 100% {{ opacity: 0; transform: translate(3px,-22px); }} }}
  .blink {{ animation: flash 1.2s steps(1) infinite; }}
  .float {{ animation: float 6s steps(4) infinite; }}
  .float2 {{ animation: float 6s steps(4) infinite; animation-delay: -2s; }}
  @keyframes float {{ 50% {{ transform: translateY(-{PX}px); }} }}
  @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
</style>
<g clip-path="url(#frame)">
  <image id="bg" width="{W}" height="{H}" preserveAspectRatio="none" style="image-rendering:pixelated" href="data:image/png;base64,{b64}" xlink:href="data:image/png;base64,{b64}"/>
  <g clip-path="url(#win)">
    {sirens}
    <g stroke="#9fb4e8" stroke-width="1.5" stroke-opacity="0.5">
      <g class="rain">{rain}</g>
      <g class="rain rain2">{rain}</g>
    </g>
  </g>
  <circle class="crt" cx="{sx + sw/2}" cy="{sy + sh/2}" r="80" fill="url(#crt)"/>
  {code}
  <rect class="blink" x="{sx + 2}" y="{sy + 4 + 6*10}" width="5" height="4" fill="{CODE}"/>
  {pouf_svg}
  <g class="cough"><use href="#bg" xlink:href="#bg" clip-path="url(#lamphead)"/></g>
  <ellipse class="dim" cx="{LAMP[0]}" cy="{LAMP[1]}" rx="17" ry="6" transform="rotate(18 {LAMP[0]} {LAMP[1]})" fill="#2a1a0c"/>
  <circle class="lamp" cx="{LAMP[0]}" cy="{LAMP[1]}" r="80" fill="url(#warm)"/>
  {dust}
  {steam}
  <rect class="blink" x="{PC_LED[0]-2}" y="{PC_LED[1]-2}" width="4" height="4" fill="#4dff8f"/>
  <rect width="{W}" height="{H}" fill="url(#scan)"/>
  <g class="float">{name_svg}</g>
  <g class="float2">{pills_svg}</g>
</g>
<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="24" fill="none" stroke="#3b4261" stroke-width="2"/>
</svg>
'''

out = ROOT / "assets" / "banner.svg"
out.write_text(svg, encoding="utf-8")
print("OK ->", out, f"({len(svg)//1024} KB)")
