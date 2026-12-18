"""
build_cards.py — genera las tarjetas "bento" del perfil con estilo
clay/neumórfico (sombras suaves, bordes muy redondeados) + pixel art:

  assets/about.svg          Sobre mí (ES/EN) + casete que "suena" logos y frases
  assets/stack.svg          Tecnologías: inventario con logos pixel
  assets/project_api.svg    Proyecto Api_hoja_vida   (diorama voxel)
  assets/project_react.svg  Proyecto Hoja_de_vida_React (diorama voxel)

TODO el texto está en el diccionario DATA de abajo: cámbialo ahí y vuelve
a ejecutar  python scripts/build_cards.py
"""
from pathlib import Path

from logos import LOGOS
from pixel import Canvas
from voxel import VoxelModel

FONT = "'JetBrains Mono','Cascadia Code',Consolas,ui-monospace,monospace"
C = dict(bg1="#262a3f", bg2="#1c1f2e", line="#3b4261", text="#c0caf5",
         sub="#a9b1d6", muted="#9aa5ce", dim="#565f89", amber="#e0af68",
         cyan="#7dcfff", blue="#7aa2f7", purple="#bb9af7", green="#9ece6a",
         pink="#f7768e", teal="#73daca", orange="#ff9e64")

CARD_H = 350          # alto de "sobre mí" y "tecnologías" (misma fila)
PROJ_H = 300          # alto de las tarjetas de proyecto

DATA = {
    "about": {
        "title": "SYSTEM_LOG // ABOUT_ME",
        "hello": "Hola, soy Nicolás 👋",
        # tres bloques: (icono, etiqueta, color, [líneas ES], línea EN)
        "blocks": [
            ("♥", "ME APASIONA / PASSION", "pink",
             ["Crear apps web útiles,", "del backend a la interfaz."]),
            ("✓", "LO QUE SÉ / I KNOW", "green",
             ["Flask, FastAPI y MySQL;", "React y TypeScript."]),
            ("▸", "VISIÓN / NEXT", "cyan",
             ["Ser desarrollador full stack."]),
        ],
        "loc": "Bogotá, Colombia",
        # logos que "suenan" desde el casete y suben como notas musicales
        "tape_logos": ["Python", "React", "Flask", "Git"],
    },
    # grupo -> (color de la leyenda, [tecnologías])
    "stack": [
        ("lenguajes", C["cyan"], ["HTML", "CSS", "JavaScript", "TypeScript", "Python", "SQL"]),
        ("frameworks", C["purple"], ["React", "Flask", "FastAPI"]),
        ("datos", C["amber"], ["MySQL"]),
        ("herramientas", C["green"], ["Git", "GitHub", "Postman", "Figma", "Canva"]),
    ],
    # Datos tomados de los README de cada repo
    "projects": [
        {"file": "project_api.svg", "tag": "PROJECT_01 // BACKEND",
         "name": "Api_hoja_vida", "lang": ("Python", C["blue"]),
         # descripción: máximo 10 palabras (se parte en 2 líneas)
         "desc": ["API REST para hojas", "de vida con JWT y roles"],
         "chips": [("Flask", C["teal"]), ("MySQL", C["amber"]), ("JWT", C["purple"])],
         "art": "server"},
        {"file": "project_react.svg", "tag": "PROJECT_02 // FRONTEND",
         "name": "Hoja_de_vida_React", "lang": ("JavaScript", C["amber"]),
         "desc": ["Frontend en React + Vite", "para hojas de vida"],
         "chips": [("React", C["cyan"]), ("Vite", C["purple"]), ("CSS", C["blue"])],
         "art": "browser"},
    ],
}


def defs(extra=""):
    return f'''<defs>
  <linearGradient id="card" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{C['bg1']}"/><stop offset="1" stop-color="{C['bg2']}"/></linearGradient>
  <linearGradient id="pill" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2f3450"/><stop offset="1" stop-color="#23273a"/></linearGradient>
  <linearGradient id="slot" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2c3049"/><stop offset="1" stop-color="#1f2233"/></linearGradient>
  <filter id="clay" x="-10%" y="-10%" width="125%" height="130%"><feDropShadow dx="5" dy="7" stdDeviation="6" flood-color="#000" flood-opacity="0.55"/><feDropShadow dx="-3" dy="-3" stdDeviation="4" flood-color="#3b4261" flood-opacity="0.35"/></filter>
  <filter id="soft" x="-20%" y="-40%" width="140%" height="190%"><feDropShadow dx="2" dy="3" stdDeviation="2" flood-color="#000" flood-opacity="0.5"/><feDropShadow dx="-1" dy="-1" stdDeviation="1.5" flood-color="#414868" flood-opacity="0.5"/></filter>
  <filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="2.5" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
  <radialGradient id="warmth" cx="1" cy="1" r="0.9"><stop offset="0" stop-color="#ff9e64" stop-opacity="0.10"/><stop offset="1" stop-color="#ff9e64" stop-opacity="0"/></radialGradient>
  {extra}
</defs>
<style>
  text {{ font-family: {FONT}; }}
  .blink {{ animation: blink 1s steps(1) infinite; }}
  @keyframes blink {{ 50% {{ visibility: hidden; }} }}
  /* carretes del casete */
  .reel {{ transform-box: fill-box; transform-origin: 50% 50%; animation: spin 5s linear infinite; }}
  @keyframes spin {{ to {{ transform: rotate(-360deg); }} }}
  /* "notas" que salen del casete: suben ondulando y se desvanecen */
  .note {{ opacity: 0; animation: rise 16s ease-in-out infinite; }}
  .note.b {{ animation-name: rise-b; }}
  @keyframes rise {{
    0% {{ opacity: 0; transform: translate(0px, 0px) scale(.55); }}
    4% {{ opacity: 1; transform: translate(4px, -14px) scale(1); }}
    15% {{ transform: translate(-9px, -62px) scale(1); }}
    27% {{ transform: translate(9px, -112px) scale(1); }}
    40% {{ opacity: .85; transform: translate(-8px, -165px) scale(1); }}
    50% {{ opacity: 0; transform: translate(4px, -205px) scale(.9); }}
    100% {{ opacity: 0; transform: translate(4px, -205px) scale(.9); }} }}
  @keyframes rise-b {{
    0% {{ opacity: 0; transform: translate(0px, 0px) scale(.55); }}
    4% {{ opacity: 1; transform: translate(-4px, -14px) scale(1); }}
    15% {{ transform: translate(9px, -62px) scale(1); }}
    27% {{ transform: translate(-9px, -112px) scale(1); }}
    40% {{ opacity: .85; transform: translate(8px, -165px) scale(1); }}
    50% {{ opacity: 0; transform: translate(-4px, -205px) scale(.9); }}
    100% {{ opacity: 0; transform: translate(-4px, -205px) scale(.9); }} }}
  /* LEDs y pantallas de los dioramas */
  .vled {{ animation: vled 1.3s steps(1) infinite; }}
  .vled2 {{ animation: vled 0.9s steps(1) infinite; animation-delay: -0.4s; }}
  @keyframes vled {{ 50% {{ filter: brightness(0.4); }} }}
  .vscr {{ animation: vscr 4s steps(1) infinite; }}
  @keyframes vscr {{ 0%, 100% {{ filter: none; }} 46% {{ filter: brightness(1.35); }} 50% {{ filter: none; }} 88% {{ filter: brightness(0.8); }} 90% {{ filter: none; }} }}
  .float {{ animation: float 3.6s ease-in-out infinite; }}
  @keyframes float {{ 50% {{ transform: translateY(-5px); }} }}
  .fshadow {{ transform-box: fill-box; transform-origin: 50% 50%; animation: fshadow 3.6s ease-in-out infinite; }}
  @keyframes fshadow {{ 50% {{ transform: scale(.8); opacity: .6; }} }}
  @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} .note {{ opacity: 0; }} }}
</style>'''


def shell(w, h, title, dot=C["amber"]):
    """Marco clay + barra de título con círculo intermitente."""
    return f'''<g filter="url(#clay)"><rect x="12" y="12" width="{w-24}" height="{h-24}" rx="24" fill="url(#card)"/></g>
<rect x="12" y="12" width="{w-24}" height="{h-24}" rx="24" fill="url(#warmth)"/>
<rect x="13" y="13" width="{w-26}" height="{h-26}" rx="23" fill="none" stroke="#ffffff" stroke-opacity="0.05"/>
<circle class="blink" cx="38" cy="42" r="4.5" fill="{dot}" filter="url(#glow)"/>
<text x="52" y="47" font-size="13" font-weight="700" fill="{C['sub']}" letter-spacing="0.5">{title}</text>'''


def chip(x, y, label, color, size=11.5):
    w = len(label) * size * 0.62 + 24
    return (f'<g filter="url(#soft)"><rect x="{x}" y="{y}" width="{w:.0f}" height="24" rx="12" fill="#1a1d2b"/></g>'
            f'<rect x="{x+0.5}" y="{y+0.5}" width="{w-1:.0f}" height="23" rx="11.5" fill="none" stroke="{color}" stroke-opacity="0.55"/>'
            f'<circle cx="{x+12}" cy="{y+12}" r="3" fill="{color}"/>'
            f'<text x="{x+20}" y="{y+16}" font-size="{size}" font-weight="700" fill="{color}">{label}</text>'), w


def svg_doc(w, h, label, body, extra_defs=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
            f'role="img" aria-label="{label}">\n<!-- Generado por scripts/build_cards.py -->\n'
            f'{defs(extra_defs)}\n{body}\n</svg>\n')


# ---------------- Sobre mí + casete ----------------

def reel(cx, cy, S, delay):
    """Carrete del casete (7×7 px) que gira despacio alrededor de su centro."""
    r = Canvas(7, 7)
    r.disc(3, 3, 3.2, "#e9e2cf")
    for x, y in ((3, 0), (0, 3), (6, 3), (3, 6), (3, 3)):   # muescas
        r.set(x, y, "#2a2238")
    r.set(3, 2, "#8a8296")
    return r.to_svg(S, ox=cx - 3.5 * S, oy=cy - 3.5 * S, cls="reel",
                    style=f"animation-delay:{delay}s")


def cassette_emitter(x, y):
    """Casete pixel/clay pequeño (37×23 px, escala 3 ≈ 111×69) quieto, con
    carretes girando. Devuelve (svg_casete, (x, y) de su ventanita)."""
    S = 3
    c = Canvas(37, 23)
    body, body_d, body_l = "#4a4466", "#3a3550", "#5d5680"
    c.rect(1, 0, 35, 23, body)
    c.rect(0, 1, 37, 21, body)
    c.hline(1, 1, 35, body_l)
    c.rect(1, 21, 35, 1, body_d)
    for sx, sy in ((2, 2), (34, 2), (2, 19), (34, 19)):      # tornillos
        c.set(sx, sy, "#2a2640")
    # etiqueta crema con franjas cálidas
    c.rect(4, 2, 29, 13, "#e9e2cf")
    c.hline(4, 3, 29, "#f7768e")
    c.hline(4, 4, 29, "#ff9e64")
    c.hline(6, 6, 25, "#b8ae98")                     # renglón para escribir
    # ventanita con la cinta
    c.rect(9, 7, 19, 7, "#1a1b26")
    c.rect(15, 9, 7, 3, "#5a3a2a")
    # parte de abajo (trapecio) con agujeros
    c.rect(8, 17, 21, 5, body_d)
    c.rect(9, 16, 19, 1, body_d)
    for hx in (11, 25):
        c.rect(hx, 19, 2, 2, "#1f1c2e")
    c.rect(17, 19, 3, 2, "#1f1c2e")
    svg = (f'<g filter="url(#soft)">{c.to_svg(S, ox=x, oy=y)}</g>'
           + reel(x + 12.5 * S, y + 10.5 * S, S, 0)
           + reel(x + 24.5 * S, y + 10.5 * S, S, -1.7))
    return svg, (x + 18.5 * S, y + 7 * S)


def tape_notes(wx, wy):
    """Logos y frases que salen en bucle de la ventanita del casete."""
    d = DATA["about"]
    seq = []
    for logo in d["tape_logos"]:          # solo logos: la tarjeta respira
        seq.append(("logo", logo))
    period = 16.0                     # cada nota sube durante 8 s (50 %)
    step = period / len(seq)
    cols = [C["amber"], C["cyan"], C["green"], C["pink"]]
    out = []
    for i, (kind, val) in enumerate(seq):
        if kind == "logo":
            draw, _ = LOGOS[val]
            inner = draw().to_svg(1.5, ox=-12, oy=-12)
        else:
            col = cols[(i // 2) % len(cols)]
            pw = len(val) * 5.5 + 16
            inner = (f'<rect x="{-pw/2:.1f}" y="-9" width="{pw:.1f}" height="18" rx="9" fill="#1a1d2b" '
                     f'stroke="{col}" stroke-opacity="0.6"/>'
                     f'<text x="0" y="3.5" font-size="9" font-weight="700" text-anchor="middle" fill="{col}">{val}</text>')
        dx = (-16, -6, 4, -4, -14, -8, 12, -4)[i % 8]   # textos casi centrados
        cls = "note b" if i % 2 else "note"
        out.append(f'<g transform="translate({wx + dx:.1f} {wy:.1f})"><g class="{cls}" '
                   f'style="animation-delay:{-i * step:.2f}s">{inner}</g></g>')
    return "".join(out)


def about():
    d = DATA["about"]
    w, h = 420, CARD_H
    t = [f'<text x="36" y="86" font-size="15" font-weight="700" fill="{C["amber"]}">{d["hello"]}</text>']
    y = 118
    for icon, label, col, lines in d["blocks"]:
        t.append(f'<text x="36" y="{y}" font-size="10.5" font-weight="700" letter-spacing="0.5" '
                 f'fill="{C[col]}">{icon} {label}</text>')
        for i, ln in enumerate(lines):
            t.append(f'<text x="50" y="{y + 19 + i*17}" font-size="12" fill="{C["text"]}">{ln}</text>')
        y += 30 + len(lines) * 17
    c, _ = chip(36, h - 62, d["loc"], C["pink"])
    tape, (wx, wy) = cassette_emitter(276, h - 104)
    # las notas van ANTES del casete: así nacen "detrás" de él
    body = shell(w, h, d["title"]) + "".join(t) + c + tape_notes(wx, wy) + tape
    return svg_doc(w, h, "Sobre mí / About me", body)


# ---------------- Tecnologías ----------------

def stack():
    w, h = 420, CARD_H
    items = [(n, g, col) for g, col, names in DATA["stack"] for n in names]
    extra = []
    body = [shell(w, h, "TECH_STACK // INVENTARIO", C["cyan"])]
    cols, sw, sh, gx, gy = 5, 64, 60, 11, 12
    x0 = (w - (cols * sw + (cols - 1) * gx)) / 2
    y0 = 72
    for i, (name, group, gcol) in enumerate(items):
        draw, brand = LOGOS[name]
        extra.append(
            f'<filter id="sh{i}" x="-30%" y="-30%" width="160%" height="170%">'
            f'<feDropShadow dx="0" dy="3" stdDeviation="4" flood-color="{brand}" flood-opacity="0.55"/>'
            f'<feDropShadow dx="2" dy="4" stdDeviation="2" flood-color="#000" flood-opacity="0.6"/></filter>')
        col, row = i % cols, i // cols
        x, y = x0 + col * (sw + gx), y0 + row * (sh + gy)
        fs = 9 if len(name) > 7 else 10
        body.append(
            f'<g filter="url(#sh{i})"><rect x="{x}" y="{y}" width="{sw}" height="{sh}" rx="14" fill="url(#slot)"/></g>'
            f'<rect x="{x+0.5}" y="{y+0.5}" width="{sw-1}" height="{sh-1}" rx="13.5" fill="none" stroke="{brand}" stroke-opacity="0.45"/>'
            f'{draw().to_svg(2, ox=x + sw/2 - 16, oy=y + 6)}'
            f'<text x="{x+sw/2}" y="{y+sh-8}" font-size="{fs}" font-weight="700" text-anchor="middle" fill="{C["text"]}">{name}</text>')
    rows = (len(items) + cols - 1) // cols
    last = y0 + rows * sh + (rows - 1) * gy
    ly = max(last + 18 + 4, h - 34)          # ≥ 18 px bajo la última fila
    lx = 32
    for group, color, _ in DATA["stack"]:
        body.append(f'<circle cx="{lx+4}" cy="{ly}" r="4" fill="{color}"/>'
                    f'<text x="{lx+13}" y="{ly+4}" font-size="10.5" fill="{C["muted"]}">{group}</text>')
        lx += len(group) * 6.6 + 28
    label = "Tecnologías / Tech stack: " + ", ".join(n for n, _, _ in items)
    return svg_doc(w, h, label, "".join(body), "\n  ".join(extra))


# ---------------- Proyectos: dioramas voxel ----------------

GRASS = ("#6fa443", "#78ad4a", "#669a3d", "#7fb552")
DIRT, DIRT_D, STONE = "#7a5236", "#5c3d29", "#7c7f93"


def _h(x, y, z=0):
    """Número pseudoaleatorio determinista 0..1 para variar colores."""
    return (((x * 92837111) ^ (y * 689287499) ^ (z * 283923481)) & 0xFFFF) / 0xFFFF


def base(m, n=14):
    """Base del diorama: tierra en capas + pasto que 'cuelga' por los bordes."""
    for x in range(n):
        for y in range(n):
            m.set(x, y, 0, STONE if _h(x, y) > 0.86 else DIRT_D)
            m.set(x, y, 1, DIRT if _h(x, y, 1) > 0.12 else "#8a6040")
            m.set(x, y, 2, GRASS[int(_h(x, y, 2) * 4)])
            # mechones de pasto que bajan por el borde frontal
            if (x == n - 1 or y == n - 1) and _h(x, y, 5) > 0.6:
                m.set(x, y, 1, GRASS[2])


def tree(m, x, y, h=3, r=1.8, leaves=("#4f8a3a", "#5c9a40", "#467d33")):
    m.fill_box(x, y, 3, 1, 1, h, "#6b4a32")
    m.sphere(x + .5, y + .5, 3 + h + r * .55, r, lambda a, b, c: leaves[int(_h(a, b, c) * 3)])


def cable(m, pts, color, order_bias=0.9):
    """Cable fino pegado al pasto (z = 3) como línea SVG libre."""
    order = max(x + y for x, y in pts) + 2 + order_bias

    def fn(p):
        s = " ".join("{:g},{:g}".format(*p(x, y, 3)) for x, y in pts)
        return (f'<polyline points="{s}" fill="none" stroke="{color}" stroke-width="2" '
                f'stroke-linecap="round" stroke-linejoin="round"/>')
    m.raw(order, fn)


def diorama_api():
    """Caseta-servidor con rack y LEDs, base de datos, cerca con candado (JWT)."""
    m = VoxelModel()
    base(m)
    # sendero de piedra desde la puerta hasta la cerca
    for x in range(8, 14):
        for y in (5, 6):
            m.set(x, y, 2, "#8e91a6" if (x + y) % 2 else "#7c7f93")
    # caseta: paredes, esquinas más oscuras
    wall = lambda x, y, z: "#3b4261" if (x in (1, 7) and y in (2, 8)) else ("#5a6290" if z % 2 else "#545b86")
    m.fill_box(1, 2, 3, 7, 7, 7, wall)
    # rack empotrado en la cara frontal izquierda (y = 8)
    for x in range(2, 7):
        for z in range(4, 9):
            m.remove(x, 8, z)
            m.set(x, 7, z, "#2a2e45" if z % 2 == 0 else "#3d4466")
    for z in (4, 6, 8):
        m.set(2, 7, z, "#9ece6a", "vled")
        m.set(3, 7, z, "#ff9e64" if z == 6 else "#7dcfff", "vled2")
        m.set(5, 7, z, "#9ece6a", "vled2" if z == 6 else "vled")
    # puerta y ventanita en la cara derecha (x = 7)
    for y in (5, 6):
        for z in range(3, 7):
            m.set(7, y, z, "#8c5a3c" if z < 6 else "#6e452d")
    m.set(7, 3, 6, "#7dcfff", "vscr")
    m.set(7, 3, 7, "#7dcfff", "vscr")
    # techo con alero + antena con luz
    m.fill_box(0, 1, 10, 9, 9, 1, "#24283b")
    m.fill_box(1, 2, 11, 7, 7, 1, "#2f334d")
    m.fill_box(4, 5, 12, 1, 1, 3, "#a9b1d6")
    m.set(4, 5, 15, "#f7768e", "vled")
    # base de datos (cilindro con anillos y luces)
    db = lambda x, y, z: "#0a5f74" if z % 2 == 0 else "#00758f"
    m.cylinder(10.5, 2.5, 3, 2.0, 6, db)
    for (x, y) in ((11, 4), (12, 3)):
        m.set(x, y, 5, "#73daca", "vled")
        m.set(x, y, 7, "#73daca", "vled2")
    m.set(10, 2, 9, "#2aa0bf")
    # cables entre caseta y base de datos
    m.set(8, 3, 5, "#e0af68")
    m.set(8, 2, 6, "#7dcfff")
    cable(m, [(4.5, 8.6), (4.5, 10.2), (9.5, 10.2), (9.5, 4.8)], "#e0af68")
    # cerca de madera en los bordes frontales, con portón y candado (JWT)
    wood = "#a9764f"
    for i in range(14):
        m.set(i, 13, 4, wood if i % 2 == 0 else "#c08a5c")
        if i % 2 == 0:
            m.set(i, 13, 3, wood)
        if 4 <= i <= 7:
            continue                                 # hueco del portón
        m.set(13, i, 4, wood if i % 2 == 0 else "#c08a5c")
        if i % 2 == 0:
            m.set(13, i, 3, wood)
    for y in (4, 7):                                  # postes del portón
        m.fill_box(13, y, 3, 1, 1, 3, "#565f89")
    for y in (5, 6):                                  # rejas
        m.set(13, y, 3, "#3b4261")
    m.fill_box(13, 5, 4, 1, 2, 1, "#e0af68")         # candado
    m.set(13, 5, 5, "#c0caf5")
    m.set(13, 6, 5, "#c0caf5")
    m.set(13, 5, 6, "#c0caf5")
    m.set(13, 6, 6, "#c0caf5")
    m.set(14, 5, 4, "#f5c98a")
    m.set(14, 6, 4, "#5a3e1b")                       # ojo de la cerradura
    # arbolitos
    tree(m, 2, 11, 2, 1.7)
    tree(m, 11, 11, 2, 1.6)
    m.set(6, 11, 3, "#f7768e")                       # flores
    m.set(12, 11, 3, "#e0af68")
    return m


def diorama_react():
    """Casita-monitor con formulario en pantalla, hoja de vida flotando,
    árbol y banca."""
    m = VoxelModel()
    base(m)
    # sendero de piedra frente a la casita
    for y in range(9, 14):
        for x in (4, 5):
            m.set(x, y, 2, "#8e91a6" if (x + y) % 2 else "#7c7f93")
    # cuerpo de la casita (paredes clay crema)
    m.fill_box(1, 2, 3, 7, 6, 9, lambda x, y, z: "#d9cfbd" if z % 3 else "#cfc4b0")
    # marco del monitor que sobresale (y = 8) y pantalla (y = 7)
    for x in range(1, 8):
        for z in range(3, 12):
            if x in (1, 7) or z in (3, 11):
                m.set(x, 8, z, "#2b2f45")
    screen = {  # filas de la pantalla, de arriba (z=10) a abajo (z=4)
        10: "ccccc", 9: "bwwwb", 8: "bbbbb", 7: "bwwwb",
        6: "bbbbb", 5: "aabrr", 4: "bbbbb",
    }
    pal = {"c": "#7aa2f7", "w": "#a9b1d6", "b": "#1a1b26", "a": "#e0af68", "r": "#61dafb"}
    for z, row in screen.items():
        for i, ch in enumerate(row):
            m.set(2 + i, 7, z, pal[ch], "vscr")
    # pie del monitor
    m.fill_box(3, 9, 3, 4, 1, 1, "#2b2f45")
    # techo a dos aguas
    for k in range(4):
        m.fill_box(0, 1 + k, 12 + k, 9, 8 - 2 * k, 1,
                   lambda x, y, z: "#c8553d" if (x + z) % 2 else "#b84a35")
    m.fill_box(6, 3, 13, 1, 1, 3, "#8a4b3a")         # chimenea
    # hoja de vida flotando (hoja blanca con foto y renglones)
    sheet = {
        15: "pwww", 14: "pwgg", 13: "wwww", 12: "wggg", 11: "wggw", 10: "wwww",
    }
    spal = {"w": "#ece8de", "p": "#7aa2f7", "g": "#9aa5ce"}
    for z, row in sheet.items():
        for i, ch in enumerate(row):
            m.set(13, 3 - i, z, spal[ch], "float")   # se lee de izquierda a derecha
    m.raw(13 + 3 + 2.95, lambda p: (
        '<ellipse class="fshadow" cx="{:g}" cy="{:g}" rx="15" ry="6" fill="#000" fill-opacity="0.22"/>'
        .format(*p(13.5, 2, 3))))
    # árbol y banca
    tree(m, 11, 10, 3, 2.0, ("#4f8a3a", "#5c9a40", "#6aa84f"))
    for x in range(6, 10):
        m.set(x, 11, 4, "#a9764f")                   # asiento
        m.set(x, 10, 5, "#8c5a3c")                   # espaldar
    for x in (6, 9):
        m.set(x, 11, 3, "#5c3d29")
        m.set(x, 10, 3, "#5c3d29")
        m.set(x, 10, 4, "#5c3d29")
    # flores
    for (x, y, col) in ((2, 10, "#f7768e"), (2, 12, "#e0af68"), (12, 7, "#bb9af7"), (8, 13, "#f7768e")):
        m.set(x, y, 3, col)
    return m


def place(m, cx, cy, a):
    """Calcula el origen para que el diorama quede centrado en (cx, cy)."""
    x0, y0, x1, y1 = m.bbox(a)
    return round(cx - (x0 + x1) / 2), round(cy - (y0 + y1) / 2)


def project(p):
    w, h = 420, PROJ_H
    body = [shell(w, h, p["tag"], p["lang"][1])]
    body.append(f'<text x="36" y="90" font-size="16" font-weight="700" fill="{C["amber"]}">{p["name"]}</text>')
    for i, ln in enumerate(p["desc"]):
        body.append(f'<text x="36" y="{118 + i*18}" font-size="12" fill="{C["text"]}">{ln}</text>')
    x = 36
    for label, color in p["chips"]:
        c, cw = chip(x, 172, label, color)
        body.append(c)
        x += cw + 8
    body.append(f'<circle cx="40" cy="{h-32}" r="4" fill="{p["lang"][1]}"/>'
                f'<text x="50" y="{h-28}" font-size="11" fill="{C["sub"]}">{p["lang"][0]}</text>'
                f'<text x="36" y="{h-56}" font-size="11" fill="{C["blue"]}">ver repo / view repo ▸</text>')
    m = diorama_api() if p["art"] == "server" else diorama_react()
    a = 6.6
    ox, oy = place(m, 311, (62 + h - 14) / 2, a)
    body.append(f'<g filter="url(#soft)">{m.render(ox, oy, a)}</g>')
    return svg_doc(w, h, f'Proyecto {p["name"]}: ' + " ".join(p["desc"]), "".join(body))


if __name__ == "__main__":
    out = Path(__file__).resolve().parent.parent / "assets"
    (out / "about.svg").write_text(about(), encoding="utf-8")
    (out / "stack.svg").write_text(stack(), encoding="utf-8")
    for p in DATA["projects"]:
        (out / p["file"]).write_text(project(p), encoding="utf-8")
    print("OK ->", out)
