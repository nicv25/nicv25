"""
logos.py — logos de tecnologías reinterpretados en pixel art (16×16).

Son versiones simplificadas dibujadas a mano, solo para identificar las
herramientas que usas (los logos originales son marcas de sus dueños).

LOGOS[nombre] = (función que dibuja en un Canvas de 16×16, color de marca)
El color de marca se usa para la sombra/brillo de cada casilla.
"""
import math

from pixel import Canvas, FONT3x5

W = "#ffffff"
K = "#1a1a1a"


def _shield(dark, light, digit):
    c = Canvas(16, 16)
    for y in range(1, 15):
        inset = 0 if y < 11 else (y - 10)
        c.hline(2 + inset, y, 6 - inset + 0, dark)
        c.hline(8, y, 6 - inset, light)
    glyph = FONT3x5[digit]
    for j, row in enumerate(glyph):
        for i, b in enumerate(row):
            if b == "#":
                c.rect(5 + i * 2, 3 + j * 2, 2, 2, W)
    return c


def _square(bg, fg, label):
    c = Canvas(16, 16)
    c.rect(1, 1, 14, 14, bg)
    x = 15 - (len(label) * 4) - 1
    c.text(label, x, 9, fg)
    return c


def _circle(bg, draw=None):
    c = Canvas(16, 16)
    c.disc(7.5, 7.5, 7.4, bg)
    if draw:
        draw(c)
    return c


def html(): return _shield("#e34c26", "#f06529", "5")
def css(): return _shield("#1572b6", "#33a9dc", "3")
def js(): return _square("#f7df1e", K, "JS")
def ts(): return _square("#3178c6", W, "TS")


def python():
    c = Canvas(16, 16)
    rows = [
        "....bbbbbb......",
        "...bwbbbbbb.....",
        "...bbbbbbbb.....",
        "........bbb.....",
        ".bbbbbbbbbb.yy..",
        "bbbbbbbbbbb.yyy.",
        "bbbbbbbbbbb.yyy.",
        "bbbb.yyyyyyyyyy.",
        "bbbb.yyyyyyyyyy.",
        ".bbb.yyyyyyyyy..",
        "...bb.yyy.......",
        ".....yyyyyyyy...",
        ".....yyyyyywy...",
        "......yyyyyy....",
    ]
    c.sprite(rows, {"b": "#3776ab", "y": "#ffd43b", "w": W}, 0, 1)
    return c


def sql():
    c = Canvas(16, 16)
    for y in range(3, 14):
        c.hline(3, y, 10, "#4fa3c7" if y % 4 else "#2f7fa3")
    c.hline(4, 2, 8, "#8fd3ef")
    c.hline(3, 3, 10, "#6cc0e3")
    c.hline(4, 14, 8, "#2f7fa3")
    return c


def react():
    c = Canvas(16, 16)
    col = "#61dafb"
    for ang in (0, 60, 120):
        a = math.radians(ang)
        for t in range(0, 360, 4):
            u = math.radians(t)
            x, y = 7 * math.cos(u), 2.6 * math.sin(u)
            c.set(round(7.5 + x * math.cos(a) - y * math.sin(a)),
                  round(7.5 + x * math.sin(a) + y * math.cos(a)), col)
    c.disc(7.5, 7.5, 1.5, col)
    return c


def flask():
    c = Canvas(16, 16)
    rows = [
        "....gggggg......",
        ".....g..g.......",
        ".....g..g.......",
        ".....g..g.......",
        "....g....g......",
        "...g......g.....",
        "..g........g....",
        "..gllllllllg....",
        ".glllwlllllg....",
        ".gllllllwlllg...",
        "gllllllllllllg..",
        "gllllwlllllllg..",
        "gggggggggggggg..",
    ]
    c.sprite(rows, {"g": "#d0d4e0", "l": "#73daca", "w": W}, 1, 2)
    return c


def fastapi():
    def bolt(c):
        c.sprite(["....ww", "...ww.", "..ww..", ".wwwww", "...ww.", "..ww..", ".ww...", "ww...."],
                 {"w": W}, 5, 4)
    return _circle("#009688", bolt)


def mysql():
    c = Canvas(16, 16)
    rows = [
        "..........bb....",
        "........bbbbb...",
        "......bbbbbbbb..",
        "....bbbbbbbbbbb.",
        "...bbbbbwbbbbbb.",
        "..bbbbbbbbbbbbbo",
        "..bbbbbb...bbb.o",
        ".bbbbb......bb..",
        ".bbbb...........",
        "bbbb............",
        "bbb.............",
        "obo.............",
        "o.o.............",
    ]
    c.sprite(rows, {"b": "#00758f", "o": "#f29111", "w": W}, 0, 2)
    return c


def git():
    c = Canvas(16, 16)
    col = "#f05032"
    for y in range(16):
        half = 7 - abs(y - 7.5) + 0.5
        c.hline(round(7.5 - half), y, round(2 * half), col)
    c.line(6, 4, 6, 11, W)
    c.line(6, 7, 9, 10, W)
    c.disc(6, 4, 1, W)
    c.disc(6, 11, 1, W)
    c.disc(9, 10, 1, W)
    return c


def github():
    def cat(c):
        c.sprite([
            "..k......k..",
            "..kk....kk..",
            "..kkkkkkkk..",
            ".kkkkkkkkkk.",
            ".kkkkkkkkkk.",
            ".kkkkkkkkkk.",
            "..kkkkkkkk..",
            "...kkkkkk...",
            "....k..k....",
            "k...k..k....",
            ".kkk...k....",
        ], {"k": "#1b1f24"}, 2, 2)
    return _circle("#e6edf3", cat)


def postman():
    def plane(c):
        c.sprite([
            "........ww",
            "......www.",
            "....wwwww.",
            "..wwwwww..",
            "wwwwwwww..",
            "...www.w..",
            "...ww.....",
            "...w......",
        ], {"w": W}, 3, 4)
    return _circle("#ff6c37", plane)


def figma():
    c = Canvas(16, 16)
    for (x, y, col, round_right) in [(4, 1, "#f24e1e", False), (4, 6, "#a259ff", False),
                                     (4, 11, "#0acf83", False)]:
        c.rect(x + 1, y, 4, 4, col)
        c.rect(x, y + 1, 5, 2, col)
    c.rect(8, 1, 4, 4, "#ff7262")
    c.rect(8, 2, 5, 2, "#ff7262")
    c.disc(10, 7.5, 2.3, "#1abcfe")
    c.rect(4, 13, 2, 2, "#0acf83")
    return c


def canva():
    def letter(c):
        for y in range(16):
            for x in range(16):
                if c.get(x, y) and (x + y) > 18:
                    c.set(x, y, "#7d2ae8")
        c.sprite([".www.", "w...w", "w....", "w....", "w...w", ".www."], {"w": W}, 5, 5)
    return _circle("#00c4cc", letter)


LOGOS = {
    "HTML": (html, "#e34c26"), "CSS": (css, "#33a9dc"), "JavaScript": (js, "#f7df1e"),
    "TypeScript": (ts, "#3178c6"), "Python": (python, "#ffd43b"), "SQL": (sql, "#4fa3c7"),
    "React": (react, "#61dafb"), "Flask": (flask, "#73daca"), "FastAPI": (fastapi, "#009688"),
    "MySQL": (mysql, "#f29111"), "Git": (git, "#f05032"), "GitHub": (github, "#e6edf3"),
    "Postman": (postman, "#ff6c37"), "Figma": (figma, "#a259ff"), "Canva": (canva, "#00c4cc"),
}
