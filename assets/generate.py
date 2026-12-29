"""Genera los SVG del perfil (tema claro y oscuro).

Uso: python assets/generate.py <carpeta src/assets/fonts de PortfolioDQCruz> <carpeta icons de tandpfun/skill-icons>
Requiere: pip install fonttools brotli
El texto se convierte en trazos porque GitHub no carga fuentes dentro de un SVG.
"""
import math, re, sys
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

FONTS, ICONS, OUT = Path(sys.argv[1]), Path(sys.argv[2]), Path(__file__).parent

def load(name, **axes):
    f = TTFont(FONTS / name)
    if "fvar" in f:
        have = {a.axisTag: a for a in f["fvar"].axes}
        loc = {t: max(a.minValue, min(a.maxValue, axes.get(t, a.defaultValue))) for t, a in have.items()}
        f = instancer.instantiateVariableFont(f, loc)
    return f

F = {
    "display": load("fraunces-latin-opsz-normal.woff2", opsz=100, wght=500),
    "title": load("fraunces-latin-opsz-normal.woff2", opsz=30, wght=600),
    "body": load("public-sans-latin-wght-normal.woff2", wght=430),
    "bold": load("public-sans-latin-wght-normal.woff2", wght=640),
    "mono": load("ibm-plex-mono-latin-500-normal.woff2"),
}

def text(s, x, y, size, color, font="body"):
    f = F[font]; gs, cmap = f.getGlyphSet(), f.getBestCmap()
    k = size / f["head"].unitsPerEm; pen = SVGPathPen(gs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
    for ch in s:
        g = cmap[ord(ch)]
        gs[g].draw(TransformPen(pen, (k, 0, 0, -k, x, y))); x += gs[g].width * k
    return f'<path fill="{color}" d="{pen.getCommands()}"/>', x

def T(*a, **k): return text(*a, **k)[0]

THEMES = {
    "light": dict(bg="#FFFFFF", sunk="#E7EAEC", grid="#E3E8EB", line="#B4BEC5", text="#10202C", sub="#48606F", muted="#5E7686",
                  blue="#14456E", blue2="#C9DCEB", amber="#C08A2E", amber2="#F3E4C6", onblue="#FFFFFF"),
    "dark": dict(bg="#121C25", sunk="#17232E", grid="#1B2934", line="#33475A", text="#E6EDF2", sub="#A3B6C4", muted="#8399A9",
                 blue="#62A6E8", blue2="#1D4262", amber="#D9A648", amber2="#4A3C1E", onblue="#0C141B"),
}

def svg(w, h, body, title, css=""):
    style = f"<style>{css}@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>" if css else ""
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img"><title>{title}</title>{style}{body}</svg>\n'

def frame(w, h, c): return f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="6" fill="{c["bg"]}" stroke="{c["line"]}"/>'

def header(c):
    w, h, base = 840, 300, 236
    b = frame(w, h, c) + f'<g stroke="{c["grid"]}">'
    b += "".join(f'<path d="M{x} 1V{h-1}"/>' for x in range(40, w, 40)) + "".join(f'<path d="M1 {y}H{w-1}"/>' for y in range(20, h, 40)) + "</g>"
    b += T("Daniel Quán", 38, 100, 82, c["text"], "display")
    b += T("Full Stack Software Engineer", 42, 144, 27, c["blue"], "bold")
    # Un pico por proyecto destacado, como el trazo del portafolio.
    d, seg = f"M1 {base}", (w - 2) / 6
    for i, amp in enumerate([44, 24, 58, 30, 46, 66]):
        a, m, z, p = 1 + i * seg, 1 + (i + .5) * seg, 1 + (i + 1) * seg, base - amp
        d += f" C{a+seg*.3:.1f} {base} {m-seg*.12:.1f} {p} {m:.1f} {p} C{m+seg*.12:.1f} {p} {z-seg*.3:.1f} {base} {z:.1f} {base}"
    b += f'<path d="{d}" fill="none" stroke="{c["amber"]}" stroke-width="3" opacity=".35"/>'
    b += f'<path class="t" d="{d}" pathLength="1000" fill="none" stroke="{c["amber"]}" stroke-width="3.5" stroke-linecap="round"/>'
    b += T("TypeScript, React, Node.js and AWS", 42, 276, 19, c["sub"])
    t, end = text("Guatemala", 0, 276, 19, c["sub"])
    b += T("Guatemala", w - 42 - end, 276, 19, c["sub"])
    css = ".t{stroke-dasharray:260 740;animation:s 7s linear infinite}@keyframes s{from{stroke-dashoffset:1000}to{stroke-dashoffset:0}}"
    return svg(w, h, b, "Daniel Quán, Full Stack Software Engineer", css)

def rumbo(c):
    b = f'<circle cx="78" cy="66" r="43" fill="none" stroke="{c["line"]}" stroke-width="2"/>'
    for i in range(24):
        a, r = math.radians(i * 15), 33 if i % 6 == 0 else 38
        b += f'<path stroke="{c["muted"]}" d="M{78+43*math.cos(a):.1f} {66+43*math.sin(a):.1f}L{78+r*math.cos(a):.1f} {66+r*math.sin(a):.1f}"/>'
    b += f'<g transform="rotate(52 78 66)"><path d="M78 34L86 66H70Z" fill="{c["amber"]}"/><path d="M78 98L86 66H70Z" fill="{c["blue2"]}"/></g>'
    hs = [22, 30, 26, 42, 50, 47, 64, 78]
    for i, v in enumerate(hs): b += f'<rect x="{156+i*28}" y="{108-v}" width="17" height="{v}" fill="{c["blue"] if i==7 else c["blue2"]}"/>'
    return b + f'<path d="M148 108H384" stroke="{c["line"]}" stroke-width="2"/>', ""

def toolkit(c):
    b = f'<path d="M26 108V32a6 6 0 0 1 6-6H378a6 6 0 0 1 6 6V108" fill="{c["sunk"]}" stroke="{c["line"]}" stroke-width="2"/>'
    p, x = text("$ ", 44, 58, 19, c["muted"], "mono"); q, x = text("engkit", x, 58, 19, c["text"], "mono")
    b += p + q + f'<rect class="k" x="{x+5:.0f}" y="42" width="10" height="20" fill="{c["amber"]}"/>'
    for y, ws in ((76, (64, 170)), (93, (46, 220))):
        b += f'<rect x="44" y="{y}" width="{ws[0]}" height="7" fill="{c["blue"]}"/><rect x="{124}" y="{y}" width="{ws[1]}" height="7" fill="{c["line"]}"/>'
    return b + f'<path d="M26 108H384" stroke="{c["line"]}" stroke-width="2"/>', ".k{animation:k 1.2s steps(1) infinite}@keyframes k{50%{opacity:0}}"

def aisetup(c):
    b = ""
    for i in range(5):
        y = 26 + i * 20
        b += f'<path d="M112 66C200 66 210 {y} 296 {y}" fill="none" stroke="{c["blue"] if i==0 else c["line"]}" stroke-width="2"/>'
        b += f'<rect x="296" y="{y-7}" width="{(88,58,66,74,50)[i]}" height="14" fill="{c["blue"] if i==0 else c["blue2"]}"/>'
    b += f'<rect x="46" y="33" width="66" height="66" fill="{c["amber"]}"/>'
    return b + "".join(f'<rect x="58" y="{y}" width="{v}" height="5" fill="{c["bg"]}"/>' for y, v in ((48, 42), (59, 30), (70, 42), (81, 22))), ""

def feria(c):
    full, b = {1, 2, 5, 8, 9, 10, 13, 16, 19, 20, 22}, ""
    for i in range(24):
        x, y = 26 + (i % 8) * 45.3, 24 + (i // 8) * 30
        col = c["amber"] if i == 12 else c["blue2"] if i in full else "none"
        b += f'<rect x="{x:.1f}" y="{y}" width="40" height="24" fill="{col}" stroke="{c["amber"] if i==12 else c["blue2"] if i in full else c["line"]}" stroke-width="1.5"/>'
    x, y = 26 + 4 * 45.3, 54
    return b + f'<path d="M{x+13:.1f} {y+12}l5 5 9-10" fill="none" stroke="{c["bg"]}" stroke-width="3"/>', ""

def tasks(c):
    b = ""
    for i, n in enumerate((3, 2, 3)):
        x = 26 + i * 122
        b += f'<path d="M{x} 24H{x+112}" stroke="{(c["line"],c["amber"],c["blue"])[i]}" stroke-width="4"/>'
        for j in range(n):
            y = 34 + j * 26
            b += f'<rect x="{x}" y="{y}" width="112" height="21" fill="{(c["sunk"],c["amber2"],c["blue2"])[i]}"/><rect x="{x+9}" y="{y+8}" width="{(62,44,74)[(i+j)%3]}" height="5" fill="{(c["muted"],c["amber"],c["blue"])[i]}"/>'
    return b, ""

def batak(c):
    order, b, css = [4, 9, 1, 7, 11, 2, 6, 0, 10, 5, 3, 8], "", ".l{opacity:0;animation:l 9.6s steps(1) infinite}#f{opacity:1}@keyframes l{0%{opacity:1}8.33%{opacity:0}}"
    for i in range(12):
        cx, cy = 50 + (i % 6) * 62, 42 + (i // 6) * 48
        b += f'<circle cx="{cx}" cy="{cy}" r="19" fill="{c["sunk"]}" stroke="{c["line"]}" stroke-width="2"/><circle cx="{cx}" cy="{cy}" r="11" fill="{c["blue2"]}"/>'
        k = order.index(i)
        b += f'<g class="l"{" id=" + chr(34) + "f" + chr(34) if k == 0 else ""} style="animation-delay:{k*.8:.1f}s"><circle cx="{cx}" cy="{cy}" r="19" fill="{c["amber2"]}" stroke="{c["amber"]}" stroke-width="2"/><circle cx="{cx}" cy="{cy}" r="11" fill="{c["amber"]}"/></g>'
    return b, css

CARDS = [
    ("rumbo", rumbo, "Rumbo", ("Personal finance for expenses, recurring", "payments and installments"), "NestJS, Next.js, MongoDB"),
    ("engkit", toolkit, "Engineering Toolkit", ("A CLI and browser utilities that automate", "everyday engineering work"), "TypeScript, Node.js, Preact"),
    ("ai-setup", aisetup, "AI-Setup", ("One set of agents, skills and hooks for", "five AI coding tools"), "Shell, JavaScript"),
    ("feria", feria, "Feria de Promociones", ("Fair RSVPs with time slots, discount rules", "and an admin panel"), "React, Express, PostgreSQL"),
    ("tasks", tasks, "Task Manager", ("Team tasks with department visibility", "and admin dashboards"), "Angular, Express, PostgreSQL"),
    ("batak", batak, "Batak Board", ("A reflex game with 12 physical LED buttons", "and a live dashboard"), "Python, Raspberry Pi"),
]

def card(c, draw, name, desc, tech):
    art, css = draw(c)
    b = frame(410, 256, c) + art + T(name, 25, 155, 27, c["text"], "title")
    b += "".join(T(d, 26, 183 + i * 21, 16.5, c["sub"]) for i, d in enumerate(desc))
    return svg(410, 268, b + T(tech, 26, 235, 15, c["blue"], "bold"), name, css)

# Iconos: https://github.com/tandpfun/skill-icons (licencia MIT, ver ICONS-LICENSE).
TOOLS = [
    ("languages", "Languages", "TypeScript JavaScript Python CS HTML CSS Sass Bash Powershell"),
    ("interface", "Interface", "React NextJS Angular VueJS Astro TailwindCSS Bootstrap Vite"),
    ("api", "API and services", "NodeJS ExpressJS NestJS DotNet FastAPI"),
    ("data", "Data", "PostgreSQL MongoDB SQLite Redis DynamoDB Prisma"),
    ("cloud", "Cloud and delivery", "AWS Docker GithubActions Vercel Firebase Cloudflare Nginx"),
    ("systems", "Testing and systems", "Vitest Jest Sentry Git RaspberryPi Ubuntu Windows"),
]

def icon(name, theme, n):
    f = next(p for p in (ICONS / f"{name}-{theme.title()}.svg", ICONS / f"{name}.svg") if p.exists())
    s = re.sub(r"<\?xml.*?\?>|<!--.*?-->|<title>.*?</title>", "", f.read_text(encoding="utf-8"), flags=re.S).strip()
    # Cada icono usa sus propios ids; con prefijo no chocan entre si.
    s = re.sub(r'\bid="([^"]+)"', rf'id="i{n}-\1"', s)
    s = re.sub(r"url\(#([^)]+)\)", rf"url(#i{n}-\1)", s)
    s = re.sub(r'href="#([^"]+)"', rf'href="#i{n}-\1"', s)
    attrs, body = re.match(r"<svg([^>]*)>(.*)</svg>", s, re.S).groups()
    vb = re.search(r'viewBox="([^"]+)"', attrs)
    keep = " ".join(re.findall(r'(?:xmlns:xlink|fill)="[^"]*"', attrs))
    return f'<svg x="{26 + n % 6 * 62}" y="{62 + n // 6 * 60}" width="48" height="48" viewBox="{vb[1] if vb else "0 0 256 256"}" {keep}>{body}</svg>'

def tools(c, theme, label, names):
    names = names.split(); h = 134 if len(names) <= 6 else 194
    b = frame(410, h, c) + T(label, 25, 41, 22, c["text"], "title")
    return svg(410, h + 12, b + "".join(icon(n, theme, i) for i, n in enumerate(names)), label)

def button(c, label, solid):
    p, end = text(label, 22, 29, 17, c["onblue"] if solid else c["blue"], "bold"); w = round(end + 22)
    return svg(w, 46, f'<rect x="1" y="1" width="{w-2}" height="44" rx="4" fill="{c["blue"] if solid else "none"}" stroke="{c["blue"]}" stroke-width="2"/>' + p, label)

for t, c in THEMES.items():
    files = {"header": header(c), "btn-portfolio": button(c, "Portfolio", True), "btn-linkedin": button(c, "LinkedIn", False)}
    files |= {s: card(c, *rest) for s, *rest in CARDS}
    files |= {f"tools-{s}": tools(c, t, label, names) for s, label, names in TOOLS}
    for n, s in files.items(): (OUT / f"{n}-{t}.svg").write_text(s, encoding="utf-8")
