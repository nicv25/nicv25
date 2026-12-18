"""
build_city.py — genera assets/city.svg: tus contribuciones del último año
como una ciudad voxel cyberpunk. 1 edificio = 1 día; más alto = más
contribuciones ese día. Los datos son REALES (API GraphQL de GitHub).

De dónde saca los datos (en este orden):
  1. Variable de entorno GITHUB_TOKEN (así funciona dentro de GitHub Actions).
  2. El comando `gh` si está instalado y con sesión (para probar en tu PC).

Uso:  python scripts/build_city.py
"""
import json
import math
import os
import subprocess
import urllib.request
from pathlib import Path

from voxel import Scene, shade

USER = "nicv25"
QUERY = """query($login:String!){user(login:$login){contributionsCollection{
  contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}"""

FONT = "'JetBrains Mono','Cascadia Code',Consolas,ui-monospace,monospace"
# Colores por nivel de actividad (Tokyo Night): vacío → muy activo
TIERS = ["#232638", "#3d59a1", "#5f86e0", "#9d7fe0", "#f7768e"]
GLOW = "#7dcfff"
AMBER = "#e0af68"


def fetch_calendar():
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        req = urllib.request.Request(
            "https://api.github.com/graphql",
            data=json.dumps({"query": QUERY, "variables": {"login": USER}}).encode(),
            headers={"Authorization": f"bearer {token}", "User-Agent": "profile-city"})
        data = json.load(urllib.request.urlopen(req))
    else:
        out = subprocess.run(
            ["gh", "api", "graphql", "-f", f"query={QUERY}", "-F", f"login={USER}"],
            capture_output=True, text=True, check=True).stdout
        data = json.loads(out)
    return data["data"]["user"]["contributionsCollection"]["contributionCalendar"]


def build(cal):
    weeks = cal["weeks"]
    counts = [d["contributionCount"] for w in weeks for d in w["contributionDays"]]
    total = cal["totalContributions"]
    active = sum(1 for c in counts if c > 0)
    peak = max(counts) if counts else 0

    s = Scene(ox=223, oy=112, unit=9)
    # Plataforma/base de la ciudad
    s.box(-0.6, -0.6, -0.6, len(weeks) + 1.2, 8.2, 0.6, "#1a1b26", order=-10)

    for wx, week in enumerate(weeks):
        for day, d in enumerate(week["contributionDays"]):
            # GitHub empieza las semanas en domingo; la primera semana puede
            # estar incompleta, así que alineamos por el final.
            if wx == 0:
                day += 7 - len(week["contributionDays"])
            c = d["contributionCount"]
            delay = f"animation-delay:{wx * 0.035:.2f}s"
            if c == 0:
                s.box(wx + 0.08, day + 0.08, 0, 0.84, 0.84, 0.12, TIERS[0])
                continue
            # escala logarítmica: los días tranquilos también se notan
            level = math.log1p(c) / math.log1p(peak)
            tier = 1 + min(3, int(level * 4))
            h = 0.8 + level * 7.5
            color = TIERS[tier]
            s.box(wx + 0.1, day + 0.1, 0, 0.8, 0.8, h, color,
                  cls="b", style=delay, order=wx + day,
                  top=1.12, side=0.55, stroke_opacity=0.75)
            # Ventanas encendidas en edificios altos (en la cara izquierda)
            if h > 2.2:
                wins = "".join(
                    f'<rect class="w" style="animation-delay:{(wx*7+day+r)%9*0.37:.2f}s" '
                    f'x="{0.15 + (r % 2) * 0.35}" y="{0.5 + (r // 2) * 0.8}" '
                    f'width="0.15" height="0.25" fill="{AMBER}"/>'
                    for r in range(int((h - 1) / 0.8) * 2))
                s.face_y(wx + 0.1, day + 0.901, h, 0.8, h, "none", cls="b",
                         style=delay, order=wx + day + 0.5, inner=wins)
            # Antena con luz en los días top
            if tier == 4:
                s.box(wx + 0.45, day + 0.45, h, 0.1, 0.1, 0.9, "#565f89",
                      order=wx + day + 0.6)
                ax, ay = s.p(wx + 0.5, day + 0.5, h + 1.0)
                s.raw(f'<circle class="beacon" cx="{ax:.1f}" cy="{ay:.1f}" r="2.2" '
                      f'fill="#f7768e"/>', order=wx + day + 0.7)

    city = s.render()

    # Dron que cruza la ciudad (pequeño detalle sci-fi)
    drone = Scene(0, 0, 6)
    drone.box(0, 0, 0, 2, 1, 0.6, "#a9b1d6", order=1)
    drone.box(0.3, 0.2, 0.6, 1.2, 0.6, 0.3, "#565f89", order=2)
    drone_svg = drone.render()

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 860 420" width="860" height="420" role="img" aria-label="Ciudad de contribuciones de {USER}: {total} contribuciones en el último año">
<!-- Generado por scripts/build_city.py con datos reales de GitHub. No editar a mano. -->
<defs>
  <linearGradient id="cbg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#13141f"/><stop offset="1" stop-color="#1f1d36"/></linearGradient>
  <radialGradient id="fog" cx="0.5" cy="0.7" r="0.6"><stop offset="0" stop-color="#bb9af7" stop-opacity="0.22"/><stop offset="1" stop-color="#bb9af7" stop-opacity="0"/></radialGradient>
  <clipPath id="cframe"><rect x="14" y="14" width="832" height="392" rx="22"/></clipPath>
  <filter id="clay" x="-10%" y="-10%" width="120%" height="120%"><feDropShadow dx="5" dy="7" stdDeviation="6" flood-color="#000" flood-opacity="0.55"/><feDropShadow dx="-3" dy="-3" stdDeviation="4" flood-color="#3b4261" flood-opacity="0.35"/></filter>
  <pattern id="cscan" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="1" fill="#000" opacity="0.15"/></pattern>
</defs>
<style>
  text {{ font-family: {FONT}; }}
  .b {{ transform-box: fill-box; transform-origin: 50% 100%; animation: rise 1.1s cubic-bezier(.2,.9,.3,1.2) both; }}
  @keyframes rise {{ from {{ transform: scaleY(0.05); }} to {{ transform: scaleY(1); }} }}
  .w {{ animation: win 4s ease-in-out infinite; }}
  @keyframes win {{ 0%, 100% {{ opacity: 0.25; }} 50% {{ opacity: 1; }} }}
  .beacon {{ animation: beacon 1.4s step-end infinite; }}
  @keyframes beacon {{ 50% {{ opacity: 0.15; }} }}
  .drone {{ animation: fly 14s linear infinite; }}
  @keyframes fly {{ from {{ transform: translate(60px, 120px); }} to {{ transform: translate(700px, 440px); }} }}
  .rain line {{ animation: crain 1.1s linear infinite; }}
  @keyframes crain {{ from {{ transform: translate(10px,-40px); }} to {{ transform: translate(-10px,420px); }} }}
  .caret {{ animation: blink 1s step-end infinite; }}
  @keyframes blink {{ 50% {{ opacity: 0; }} }}
  @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
</style>
<g filter="url(#clay)"><rect x="14" y="14" width="832" height="392" rx="22" fill="url(#cbg)"/></g>
<g clip-path="url(#cframe)">
  <ellipse cx="430" cy="290" rx="380" ry="150" fill="url(#fog)"/>
  <g class="rain" stroke="#7aa2f7" stroke-opacity="0.16">
    {"".join(f'<line x1="{x}" y1="0" x2="{x-5}" y2="22" style="animation-delay:-{(x*13)%11/10}s"/>' for x in range(30, 860, 41))}
  </g>
  {city}
  <g class="drone">{drone_svg}<circle cx="6" cy="10" r="1.6" fill="{GLOW}"/></g>
  <rect x="14" y="14" width="832" height="392" fill="url(#cscan)"/>
</g>
<rect x="15" y="15" width="830" height="390" rx="21" fill="none" stroke="#3b4261" stroke-width="1.5"/>
<circle cx="38" cy="38" r="5" fill="#f7768e"/><circle cx="56" cy="38" r="5" fill="#e0af68"/><circle cx="74" cy="38" r="5" fill="#9ece6a"/>
<text x="92" y="43" font-size="13" font-weight="700" fill="#7aa2f7">CONTRIBUTION_CITY // CIUDAD DE CONTRIBUCIONES<tspan class="caret" fill="#e0af68">_</tspan></text>
<g font-size="12" fill="#a9b1d6">
  <text x="830" y="72" text-anchor="end" fill="#565f89">1 edificio = 1 día · 1 building = 1 day</text>
  <text x="830" y="90" text-anchor="end" fill="#565f89">más alto = más contribuciones</text>
</g>
<g font-size="12.5">
  <text x="36" y="330" fill="{AMBER}" font-weight="700" font-size="22">{total}</text>
  <text x="36" y="348" fill="#a9b1d6">contribuciones · último año</text>
  <text x="36" y="368" fill="#9ece6a">{active} días activos · active days</text>
  <text x="36" y="386" fill="#7dcfff">récord: {peak} en un día · best day</text>
</g>
</svg>
'''


if __name__ == "__main__":
    svg = build(fetch_calendar())
    out = Path(__file__).resolve().parent.parent / "assets" / "city.svg"
    out.write_text(svg, encoding="utf-8")
    print("OK ->", out)
