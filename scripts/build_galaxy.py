"""
build_galaxy.py — genera assets/galaxy.svg: galaxia distópica en pixel art.

  - Centro: sol tecnológico blindado (tú, nicv25).
  - Planetas pixel art = tus 2 proyectos FIJADOS (los únicos con nombre).
    Cada planeta tiene LUNAS = sus tecnologías principales.
  - Cinturón de asteroides = el resto de tus repos públicos, sin nombre
    (su número se consulta a la API de GitHub al generar la imagen).
  - Naves pixel que cruzan disparando láseres, y explosiones pequeñas.

Animación: las órbitas usan SMIL (<animateMotion>) y el resto CSS; GitHub
reproduce ambas dentro de un SVG mostrado como imagen.

Uso:  python scripts/build_galaxy.py
"""
import json
import math
import os
import subprocess
import urllib.request
from pathlib import Path

from pixel import Canvas
from voxel import Scene

USER = "nicv25"
FONT = "'JetBrains Mono','Cascadia Code',Consolas,ui-monospace,monospace"
GW, GH = 860, 400
CX, CY = 430, 212  # centro de la galaxia

# Proyectos fijados: nombre, lenguaje, tonos del planeta (oscuro→claro),
# estilo ("bands" gigante gaseoso / "ice" helado con cráteres) y lunas.
PINNED = [
    {"name": "Api_hoja_vida", "lang": "Python", "style": "bands",
     "tones": ["#4a2414", "#8a4a22", "#c9733a", "#e0a060", "#f5c98a"],
     "ring": "#e0af68", "orbit": (180, 60, 26), "start": 0,
     "moons": [("Python", "#ffd43b"), ("Flask", "#73daca"), ("MySQL", "#f29111"), ("JWT", "#bb9af7")]},
    {"name": "Hoja_de_vida_React", "lang": "JavaScript", "style": "ice",
     "tones": ["#0f2f4a", "#1d5a80", "#3a8fbf", "#6cc4e8", "#c8f0ff"],
     "ring": "#7dcfff", "orbit": (300, 104, 40), "start": -17,
     "moons": [("React", "#61dafb"), ("Vite", "#bd8cff"), ("JS", "#f7df1e"), ("CSS", "#33a9dc")]},
]


def public_repo_count():
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        req = urllib.request.Request(f"https://api.github.com/users/{USER}",
                                     headers={"Authorization": f"bearer {token}",
                                              "User-Agent": "profile-galaxy"})
        return json.load(urllib.request.urlopen(req))["public_repos"]
    out = subprocess.run(["gh", "api", f"users/{USER}", "--jq", ".public_repos"],
                         capture_output=True, text=True, check=True).stdout
    return int(out.strip())


def ellipse_path(rx, ry, cx=CX, cy=CY):
    return f"M{cx - rx},{cy} a{rx},{ry} 0 1,0 {2*rx},0 a{rx},{ry} 0 1,0 {-2*rx},0"


# ---------------- Pixel art ----------------

def planet_canvas(p, r=11):
    """Esfera pixel con luz desde arriba a la izquierda y tramado entre tonos."""
    size = 2 * r + 1 + 12
    c = Canvas(size, size)
    cx = cy = size // 2
    tones = p["tones"]
    ring_back, ring_front = Canvas(size, size), Canvas(size, size)
    # anillo (mitad de atrás / mitad de adelante)
    for t in range(0, 360, 2):
        a = math.radians(t)
        x, y = round(cx + (r + 5) * math.cos(a)), round(cy + (r + 5) * 0.32 * math.sin(a) - 2 * math.cos(a) * 0.4)
        (ring_back if math.sin(a) < 0 else ring_front).set(x, y, p["ring"])
    for y in range(size):
        for x in range(size):
            dx, dy = x - cx, y - cy
            d2 = dx * dx + dy * dy
            if d2 > r * r:
                continue
            nz = math.sqrt(max(0.0, 1 - d2 / (r * r)))
            light = (-dx * 0.55 - dy * 0.65) / r * 0.8 + nz * 0.7
            if p["style"] == "bands":
                light += 0.18 * math.sin(dy * 0.9 + dx * 0.15)
            level = max(0.0, min(len(tones) - 1.001, light * (len(tones) - 1)))
            lo = int(level)
            frac = level - lo
            col = tones[lo + 1] if (frac > 0.5 and (x + y) % 2 == 0) or frac > 0.75 else tones[lo]
            c.set(x, y, col)
    if p["style"] == "ice":                       # cráteres
        for (ox, oy, rr) in [(-4, 2, 1.8), (3, -3, 1.3), (2, 5, 1.1), (-2, -6, 1.0)]:
            c.disc(cx + ox, cy + oy, rr, tones[1])
            c.set(cx + ox - 1, cy + oy - 1, tones[3])
    return ring_back, c, ring_front, size


def moon_canvas(color):
    """Luna pixel: disco de color con sombra abajo a la derecha y brillo."""
    c = Canvas(9, 9)
    c.disc(4, 4, 4, "#1a1b26")              # contorno oscuro
    c.disc(4, 4, 3.3, color)
    for (x, y) in [(6, 5), (5, 6), (6, 6), (7, 4), (4, 7), (6, 3), (3, 6)]:
        c.set(x, y, "#00000055")
    c.rect(2, 2, 2, 1, "#ffffffcc")
    c.set(2, 3, "#ffffff88")
    return c


SHIP_A = [  # interceptor (mira a la derecha)
    "..cc........",
    "..ccc.......",
    "wwwcccbb....",
    "wcccccccbbo.",
    "wwwcccbb....",
    "..ccc.......",
    "..cc........",
]
SHIP_B = [  # nave pesada cálida
    "....aa......",
    "..aaaar.....",
    "oaaaaaaarr..",
    "oaaawaaaarrw",
    "oaaaaaaarr..",
    "..aaaar.....",
    "....aa......",
]


def ship_svg(rows, pal, scale=3):
    c = Canvas(len(rows[0]), len(rows))
    c.sprite(rows, pal, 0, 0)
    return c.to_svg(scale)


def explosion_svg(scale=3):
    c = Canvas(9, 9)
    c.sprite(["....y....", ".y..o..y.", "...ooo...", "..oorroo.", "yoorwroyy",
              "..oorroo.", "...ooo...", ".y..o..y.", "....y...."],
             {"y": "#ffd43b", "o": "#ff9e64", "r": "#f7768e", "w": "#ffffff"}, 0, 0)
    return c.to_svg(scale, ox=-13, oy=-13)


def _hash(x, y, k=0):
    """Ruido determinista 0..99 (para granulado y manchas sin usar random)."""
    return ((x * 73856093) ^ (y * 19349663) ^ (k * 83492791)) % 100


def tech_sun(r=20, sc=2):
    """Sol tecnológico (centro): núcleo estelar ámbar parcialmente blindado.

    Diseño propio: el hemisferio sur y un casquete polar llevan placas
    metálicas gris-azuladas con líneas de paneles y rendijas por donde se
    escapa la luz; en el ecuador corre un anillo de energía cian, y sobre
    el blindaje sur hay un puerto emisor circular (convexo, con 4 grapas)
    que pulsa. Arriba, una antena con baliza. Esfera de r celdas × sc px.
    """
    tilt = math.radians(24)                 # vemos el polo norte un poco
    st, ct = math.sin(tilt), math.cos(tilt)
    m = 5                                   # margen para la corona
    top = 9                                 # espacio extra para la antena
    W, H = 2 * r + 1 + 2 * m, 2 * r + 1 + 2 * m + top
    cx, cy = W // 2, H // 2 + top // 2
    ox, oy = CX - cx * sc - sc // 2, CY - cy * sc - sc // 2

    body = Canvas(W, H)                      # superficie fija
    spot_a, spot_b, flare = Canvas(W, H), Canvas(W, H), Canvas(W, H)
    rings = [Canvas(W, H) for _ in range(3)]  # tramos del anillo (efecto "corre")
    coro_a, coro_b = Canvas(W, H), Canvas(W, H)
    vents = Canvas(W, H)                     # luz por las rendijas del blindaje

    sun_t = ["#8a2f14", "#c9541f", "#ff9e64", "#ffc777", "#fff1c9"]
    metal_t = ["#1a1d2e", "#262b42", "#363d5c", "#4a5278", "#6b7499", "#a9b1d6"]

    def pick(tones, level, x, y):
        level = max(0.0, min(len(tones) - 1.001, level * (len(tones) - 1)))
        lo, frac = int(level), level - int(level)
        hi = (frac > 0.5 and (x + y) % 2 == 0) or frac > 0.78
        return tones[lo + 1] if hi else tones[lo]

    for y in range(H):
        for x in range(W):
            dx, dy = x - cx, y - cy
            d2 = dx * dx + dy * dy
            if d2 > r * r:
                # corona pixel: dos aros que se alternan y titilan
                d = math.sqrt(d2)
                if d <= r + 2.6 and _hash(x, y) < 55:
                    col = "#ffc777" if d < r + 1.4 else "#ff9e64"
                    (coro_a if _hash(x, y, 1) % 2 else coro_b).set(x, y, col)
                continue
            nx, ny = dx / r, dy / r
            nz = math.sqrt(max(0.0, 1 - nx * nx - ny * ny))
            lat = math.asin(max(-1.0, min(1.0, -ny * ct + nz * st)))
            lon = math.atan2(nx, ny * st + nz * ct)
            light = (-nx * 0.55 - ny * 0.6) * 0.75 + nz * 0.65

            if abs(lat) < 0.10:                               # anillo de energía
                k = int((lon + math.pi) * 9) % 3
                rings[k].set(x, y, "#c8f4ff" if abs(lat) < 0.045 else "#7dcfff")
                body.set(x, y, "#3d8fb8")
                continue

            plated = lat < 0 or lat > 0.84
            if plated:
                col = pick(metal_t, light, x, y)
                # líneas de paneles: paralelos y meridianos
                if lat < 0 and (abs((lat + 0.10) % 0.32) < 0.06 or abs((lon % 0.62)) < 0.07):
                    col = metal_t[0]
                if lat > 0.84 and abs(lon % 0.9) < 0.12:
                    col = metal_t[1]
                # rendijas que dejan ver el sol (solo en el blindaje sur)
                if -0.62 < lat < -0.16 and abs(((lon + 0.31) % 0.62) - 0.31) < 0.05 and lat % 0.32 > 0.12:
                    col = "#5a2a18"
                    vents.set(x, y, "#ff9e64" if _hash(x, y) % 2 else "#ffc777")
                # remaches y luces de servicio
                if _hash(x, y, 2) < 3 and light > 0.3:
                    col = metal_t[5]
                body.set(x, y, col)
                continue

            # superficie del sol: más brillante al centro + granulado
            g = (_hash(x, y, 3) - 50) / 400
            body.set(x, y, pick(sun_t, nz * 0.75 + light * 0.25 + g + 0.05, x, y))
            hsh = _hash(x // 2, y // 2, 4)
            if hsh < 6 and _hash(x, y, 6) < 70:
                spot_a.set(x, y, sun_t[1] if hsh < 3 else sun_t[0])
            elif hsh > 93:
                spot_b.set(x, y, sun_t[0])
            elif _hash(x, y, 5) < 5:
                flare.set(x, y, "#ffffff")

    # borde oscuro inferior-derecho del blindaje (sensación de volumen)
    for y in range(H):
        for x in range(W):
            dx, dy = x - cx, y - cy
            if (r - 1.2) ** 2 < dx * dx + dy * dy <= r * r and dx + dy > 4 and body.get(x, y) in metal_t:
                body.set(x, y, metal_t[0])

    # puerto de energía circular sobre el blindaje sur (abajo-derecha)
    plat, plon = -0.42, 0.62
    px_ = cx + r * math.cos(plat) * math.sin(plon)
    py_ = cy + r * (math.cos(plat) * math.cos(plon) * st - math.sin(plat) * ct)
    pcx, pcy = round(px_), round(py_)
    body.disc(pcx, pcy, 4.6, metal_t[0])
    body.disc(pcx, pcy, 3.6, metal_t[4])
    body.disc(pcx, pcy, 2.6, "#1f6f99")
    for (gx, gy) in [(0, -5), (0, 5), (-5, 0), (5, 0)]:      # grapas
        body.set(pcx + gx, pcy + gy, metal_t[3])
    port = Canvas(W, H)
    port.disc(pcx, pcy, 2.0, "#7dcfff")
    port.set(pcx, pcy, "#ffffff")
    port.set(pcx - 1, pcy - 1, "#e8fbff")

    # antena polar con baliza
    pole_y = round(cy - r * ct)
    for k in range(1, 8):
        body.set(cx, pole_y - k, metal_t[4] if k % 3 else metal_t[2])
    body.hline(cx - 2, pole_y - 3, 5, metal_t[3])
    beacon = Canvas(W, H)
    beacon.rect(cx, pole_y - 9, 1, 2, "#f7768e")

    pcx_px, pcy_px = ox + pcx * sc + sc / 2, oy + pcy * sc + sc / 2
    return (
        # corona / brillo cálido que respira
        f'<circle cx="{CX}" cy="{CY}" r="70" fill="url(#sunglow)">'
        f'<animate attributeName="r" values="64;78;64" dur="4s" repeatCount="indefinite"/>'
        f'<animate attributeName="opacity" values="0.8;1;0.8" dur="4s" repeatCount="indefinite"/></circle>'
        f'{coro_a.to_svg(sc, ox, oy, cls="coroA")}{coro_b.to_svg(sc, ox, oy, cls="coroB")}'
        f'<g filter="url(#clayp)">{body.to_svg(sc, ox, oy)}</g>'
        f'{spot_a.to_svg(sc, ox, oy, cls="spotA")}{spot_b.to_svg(sc, ox, oy, cls="spotB")}'
        f'{flare.to_svg(sc, ox, oy, cls="flare")}'
        f'{vents.to_svg(sc, ox, oy, cls="vent")}'
        f'<g filter="url(#glow)">'
        + "".join(rc.to_svg(sc, ox, oy, cls=f"ring{i}") for i, rc in enumerate(rings))
        + f'</g>'
        f'<circle cx="{pcx_px}" cy="{pcy_px}" r="9" fill="#7dcfff" opacity="0.25">'
        f'<animate attributeName="r" values="6;12;6" dur="1.6s" repeatCount="indefinite"/>'
        f'<animate attributeName="opacity" values="0.45;0.05;0.45" dur="1.6s" repeatCount="indefinite"/></circle>'
        f'{port.to_svg(sc, ox, oy, cls="port")}'
        f'{beacon.to_svg(sc, ox, oy, cls="led")}'
        f'<circle cx="{CX - 12}" cy="{CY - 14}" r="16" fill="url(#shine)" opacity="0.6"/>'
    )


def build(total):
    others = max(0, total - len(PINNED))
    body = []

    # Estrellas que titilan
    body.append("".join(
        f'<rect class="tw" style="animation-delay:{(i*0.37)%3:.2f}s" x="{(i*137)%840+10}" '
        f'y="{(i*59)%350+20}" width="{2 if i%5 else 3}" height="{2 if i%5 else 3}" '
        f'fill="{"#ffd9a0" if i % 9 == 0 else "#c0caf5"}"/>' for i in range(80)))

    # Órbitas
    for p in PINNED:
        rx, ry, _ = p["orbit"]
        body.append(f'<ellipse cx="{CX}" cy="{CY}" rx="{rx}" ry="{ry}" fill="none" '
                    f'stroke="{p["ring"]}" stroke-opacity="0.18" stroke-dasharray="4 6"/>')
    body.append(f'<ellipse cx="{CX}" cy="{CY}" rx="395" ry="140" fill="none" stroke="#7aa2f7" '
                f'stroke-opacity="0.12" stroke-dasharray="2 8"/>')

    # Sol tecnológico central
    body.append(tech_sun())

    # Cinturón de asteroides = otros repos públicos (sin nombre)
    for i in range(others):
        a = Canvas(5, 5)
        a.sprite([".gg..", "gggg.", "gGggg", ".ggg.", "..g.."],
                 {"g": "#565f89", "G": "#9ece6a" if i % 3 == 0 else "#737aa2"}, 0, 0)
        body.append(f'<g>{a.to_svg(3, ox=-7, oy=-7)}<animateMotion dur="70s" '
                    f'begin="{-i * 70 / max(1, others):.1f}s" repeatCount="indefinite" '
                    f'path="{ellipse_path(395, 140)}"/></g>')

    # Planetas con nombre + lunas (tecnologías)
    for p in PINNED:
        rx, ry, dur = p["orbit"]
        back, planet, front, size = planet_canvas(p)
        sc = 2
        off = -size * sc / 2
        moons = []
        for k, (mname, mcol) in enumerate(p["moons"]):
            mdur = 9 + k * 1.3
            moons.append(
                f'<g>{moon_canvas(mcol).to_svg(2, ox=-9, oy=-9)}'
                f'<text x="12" y="4" font-size="9.5" font-weight="700" fill="{mcol}" stroke="#0f0f1a" stroke-width="2.5" paint-order="stroke">{mname}</text>'
                f'<animateMotion dur="{mdur:.1f}s" begin="{-k * mdur / 4:.1f}s" repeatCount="indefinite" '
                f'path="{ellipse_path(54, 22, 0, 0)}"/></g>')
        body.append(
            f'<g>{back.to_svg(sc, ox=off, oy=off)}'
            f'<g filter="url(#clayp)">{planet.to_svg(sc, ox=off, oy=off)}</g>'
            f'<circle cx="-6" cy="-7" r="10" fill="url(#shine)"/>'
            f'{front.to_svg(sc, ox=off, oy=off)}'
            f'{"".join(moons)}'
            f'<g><rect x="-{len(p["name"])*3.6+8:.0f}" y="28" width="{len(p["name"])*7.2+16:.0f}" height="30" rx="8" fill="#0f0f1a" opacity="0.6"/>'
            f'<text y="41" text-anchor="middle" font-size="11" font-weight="700" fill="{p["ring"]}">{p["name"]}</text>'
            f'<text y="53" text-anchor="middle" font-size="9.5" fill="#9aa5ce">{p["lang"]}</text>'
            f'<animateTransform attributeName="transform" type="translate" dur="{dur}s" begin="{p["start"]}s" '
            f'repeatCount="indefinite" keyTimes="0;0.07;0.43;0.57;0.93;1" '
            f'values="0 -43;0 0;0 0;0 -86;0 -86;0 -43"/></g>'
            f'<animateMotion dur="{dur}s" begin="{p["start"]}s" repeatCount="indefinite" '
            f'path="{ellipse_path(rx, ry)}"/></g>')

    # Etiqueta del sol, encima de los planetas para que siempre se lea
    body.append(f'<text x="{CX}" y="{CY+58}" text-anchor="middle" font-size="11" '
                f'font-weight="700" fill="#ffc777" stroke="#0f0f1a" stroke-width="3" '
                f'paint-order="stroke">{USER}</text>')

    # Basura espacial / satélite roto (toque distópico)
    sat = Scene(0, 0, 5)
    sat.box(0, 0, 0, 1, 1, 1, "#414868")
    sat.box(1, 0.3, 0.3, 2.2, 0.4, 0.1, "#3d59a1")
    sat.box(-2.2, 0.3, 0.3, 2.2, 0.4, 0.1, "#3d59a1")
    body.append(f'<g class="drift">{sat.render()}</g>')

    # Naves disparando + explosiones
    pal_a = {"c": "#7dcfff", "w": "#c0caf5", "b": "#3d59a1", "o": "#ff9e64"}
    pal_b = {"a": "#c9733a", "o": "#ffc777", "r": "#f7768e", "w": "#ffffff"}
    bolts_a = "".join(f'<rect class="bolt" style="animation-delay:{i*0.2:.1f}s" x="40" y="9" width="14" height="3" fill="#7dcfff"/>' for i in range(3))
    bolts_b = "".join(f'<rect class="boltL" style="animation-delay:{i*0.25:.2f}s" x="-18" y="9" width="14" height="3" fill="#f7768e"/>' for i in range(3))
    body.append(f'<g class="shipA">{ship_svg(SHIP_A, pal_a)}{bolts_a}</g>')
    body.append(f'<g class="shipA2">{ship_svg(SHIP_A, pal_a)}{bolts_a}</g>')
    body.append(f'<g class="shipB"><g transform="scale(-1 1) translate(-36 0)">{ship_svg(SHIP_B, pal_b)}</g>{bolts_b}</g>')
    for i, (ex, ey, delay) in enumerate([(300, 92, 2.6), (610, 128, 5.1), (190, 300, 8.2)]):
        body.append(f'<g transform="translate({ex} {ey})"><g class="boom" style="animation-delay:{delay}s">{explosion_svg()}</g></g>')

    hud = f'''<g font-size="11.5">
  <text x="36" y="76" fill="#565f89">SECTOR: {USER}</text>
  <text x="36" y="94" fill="#a9b1d6"><tspan fill="#e0af68" font-weight="700">{total}</tspan> repos públicos · public repos</text>
  <text x="36" y="112" fill="#a9b1d6"><tspan fill="#7dcfff" font-weight="700">{len(PINNED)}</tspan> destacados · pinned</text>
  <text x="824" y="352" text-anchor="end" fill="#9aa5ce">planetas = proyectos fijados</text>
  <text x="824" y="368" text-anchor="end" fill="#9aa5ce">lunas = tecnologías · asteroides = otros repos</text>
</g>'''

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {GW} {GH}" width="{GW}" height="{GH}" role="img" aria-label="Galaxia de repositorios de {USER}: {total} repos públicos, {len(PINNED)} destacados con sus tecnologías como lunas">
<!-- Generado por scripts/build_galaxy.py -->
<defs>
  <linearGradient id="gbg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0f0f1a"/><stop offset="1" stop-color="#1c1630"/></linearGradient>
  <radialGradient id="neb1"><stop offset="0" stop-color="#bb9af7" stop-opacity="0.28"/><stop offset="1" stop-color="#bb9af7" stop-opacity="0"/></radialGradient>
  <radialGradient id="neb2"><stop offset="0" stop-color="#f7768e" stop-opacity="0.18"/><stop offset="1" stop-color="#f7768e" stop-opacity="0"/></radialGradient>
  <radialGradient id="neb3"><stop offset="0" stop-color="#ff9e64" stop-opacity="0.14"/><stop offset="1" stop-color="#ff9e64" stop-opacity="0"/></radialGradient>
  <radialGradient id="sunglow"><stop offset="0" stop-color="#ffc777" stop-opacity="0.55"/><stop offset="0.45" stop-color="#ff9e64" stop-opacity="0.22"/><stop offset="1" stop-color="#ff9e64" stop-opacity="0"/></radialGradient>
  <radialGradient id="shine"><stop offset="0" stop-color="#ffffff" stop-opacity="0.35"/><stop offset="1" stop-color="#ffffff" stop-opacity="0"/></radialGradient>
  <clipPath id="gframe"><rect x="14" y="14" width="{GW-28}" height="{GH-28}" rx="22"/></clipPath>
  <filter id="clay" x="-10%" y="-10%" width="120%" height="125%"><feDropShadow dx="5" dy="7" stdDeviation="6" flood-color="#000" flood-opacity="0.55"/><feDropShadow dx="-3" dy="-3" stdDeviation="4" flood-color="#3b4261" flood-opacity="0.35"/></filter>
  <filter id="clayp" x="-30%" y="-30%" width="160%" height="160%"><feDropShadow dx="3" dy="4" stdDeviation="3" flood-color="#000" flood-opacity="0.6"/></filter>
  <filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="3" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
  <pattern id="gscan" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="1" fill="#000" opacity="0.18"/></pattern>
  <pattern id="hazard" width="12" height="12" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="6" height="12" fill="#e0af68" opacity="0.5"/></pattern>
</defs>
<style>
  text {{ font-family: {FONT}; }}
  .tw {{ animation: tw 3s ease-in-out infinite; }}
  @keyframes tw {{ 0%, 100% {{ opacity: 0.15; }} 50% {{ opacity: 0.9; }} }}
  .led {{ animation: led 1.3s steps(1) infinite; }}
  @keyframes led {{ 50% {{ opacity: 0.2; }} }}
  .drift {{ animation: drift 26s linear infinite; }}
  @keyframes drift {{ from {{ transform: translate(900px, 60px) rotate(0deg); }} to {{ transform: translate(-60px, 150px) rotate(40deg); }} }}
  .shipA {{ animation: flyA 11s linear infinite; }}
  .shipA2 {{ animation: flyA 11s linear infinite; animation-delay: -0.9s; }}
  @keyframes flyA {{ from {{ transform: translate(-80px, 330px); }} to {{ transform: translate(940px, 40px); }} }}
  .shipB {{ animation: flyB 14s linear infinite; animation-delay: -5s; }}
  @keyframes flyB {{ from {{ transform: translate(920px, 300px); }} to {{ transform: translate(-80px, 150px); }} }}
  .bolt {{ animation: bolt 0.6s linear infinite; }}
  @keyframes bolt {{ from {{ transform: translateX(0); opacity: 1; }} to {{ transform: translateX(110px); opacity: 0; }} }}
  .boltL {{ animation: boltL 0.75s linear infinite; }}
  @keyframes boltL {{ from {{ transform: translateX(0); opacity: 1; }} to {{ transform: translateX(-110px); opacity: 0; }} }}
  .boom {{ opacity: 0; transform-box: fill-box; transform-origin: center; animation: boom 11s steps(1) infinite; }}
  @keyframes boom {{ 0% {{ opacity: 1; transform: scale(0.6); }} 2% {{ opacity: 1; transform: scale(1.1); }} 4% {{ opacity: 0.6; transform: scale(1.4); }} 6%, 100% {{ opacity: 0; }} }}
  .caret {{ animation: led 1s steps(1) infinite; }}
  .spotA {{ animation: spot 2.6s steps(1) infinite; }}
  .spotB {{ animation: spot 3.4s steps(1) infinite; animation-delay: -1.3s; }}
  @keyframes spot {{ 50% {{ opacity: 0; }} }}
  .flare {{ animation: flare 1.8s ease-in-out infinite; }}
  @keyframes flare {{ 0%, 100% {{ opacity: 0.1; }} 50% {{ opacity: 0.9; }} }}
  .vent {{ animation: flare 2.2s ease-in-out infinite; animation-delay: -0.7s; }}
  .coroA {{ animation: spot 0.9s steps(1) infinite; }}
  .coroB {{ animation: spot 0.9s steps(1) infinite; animation-delay: -0.45s; }}
  .ring0, .ring1, .ring2 {{ animation: chase 0.9s linear infinite; }}
  .ring1 {{ animation-delay: -0.3s; }}
  .ring2 {{ animation-delay: -0.6s; }}
  @keyframes chase {{ 0%, 30% {{ opacity: 1; }} 36%, 94% {{ opacity: 0.35; }} 100% {{ opacity: 1; }} }}
  .port {{ animation: flare 1.6s ease-in-out infinite; }}
  @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
</style>
<g filter="url(#clay)"><rect x="14" y="14" width="{GW-28}" height="{GH-28}" rx="22" fill="url(#gbg)"/></g>
<g clip-path="url(#gframe)">
  <circle cx="300" cy="160" r="230" fill="url(#neb1)"/>
  <circle cx="660" cy="280" r="210" fill="url(#neb2)"/>
  <circle cx="160" cy="320" r="180" fill="url(#neb3)"/>
  {"".join(body)}
  <rect x="14" y="14" width="{GW-28}" height="{GH-28}" fill="url(#gscan)"/>
  <rect x="700" y="22" width="140" height="8" fill="url(#hazard)"/>
</g>
<rect x="15" y="15" width="{GW-30}" height="{GH-30}" rx="21" fill="none" stroke="#3b4261" stroke-width="1.5"/>
<circle class="caret" cx="38" cy="42" r="5" fill="#f7768e"/><circle cx="56" cy="42" r="5" fill="#e0af68"/><circle cx="74" cy="42" r="5" fill="#9ece6a"/>
<text x="92" y="47" font-size="13" font-weight="700" fill="#7aa2f7">REPO_GALAXY // GALAXIA DE REPOSITORIOS<tspan class="caret" fill="#e0af68">_</tspan></text>
{hud}
</svg>
'''


if __name__ == "__main__":
    out = Path(__file__).resolve().parent.parent / "assets" / "galaxy.svg"
    svg = build(public_repo_count())
    out.write_text(svg, encoding="utf-8")
    print("OK ->", out, f"({len(svg)//1024} KB)")
