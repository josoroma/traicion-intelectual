#!/usr/bin/env python3
"""Portada y láminas del libro en SVG isométrico, con volumen y animación.

Uso:  python3 herramientas/figuras.py      (escribe en libro/img/)

Cada lámina es un SVG autónomo: geometría isométrica entintada, tres tonos
por material, sombra arrojada de color y animación CSS en bucle. Sin
dependencias ni scripts, de modo que se anima también dentro de un <img>.
Quien pida menos movimiento al sistema (prefers-reduced-motion) ve la
lámina quieta en su estado base.
"""
import math
import random
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "img"
OUT.mkdir(exist_ok=True)

C30, S30 = math.cos(math.radians(30)), 0.5
W, H = 1200, 750
TINTA, ROJO, GRIS, SOMBRA = "var(--tinta)", "var(--rojo)", "var(--gris)", "var(--sombra)"
MONO = "'Geist Mono', ui-monospace, 'SF Mono', SFMono-Regular, Menlo, Consolas, monospace"
SANS = "Geist, Inter, 'Helvetica Neue', Helvetica, Arial, sans-serif"
LUZ = (-0.18, 0.6)  # desplazamiento de la sombra por unidad de altura

# Paleta del tema Luma de shadcn: neutros, primario azul y rojo «destructive».
# Son los equivalentes en hexadecimal de los tokens oklch de la guía de diseño.
CLARO = {
    "papel0": "#FFFFFF", "papel1": "#F5F5F5", "tinta": "#0A0A0A", "rojo": "#E7000B", "gris": "#737373",
    "sombra": "#1447E6", "som-op": ".6", "primario": "#1447E6", "tarjeta": "#FFFFFF", "borde": "#E5E5E5",
    "linea": "#262626", "hueco": "#262626", "vidrio": "#E5E5E5",
    "hueso-t0": "#FFFFFF", "hueso-t1": "#F5F5F5", "hueso-d0": "#EDEDED", "hueso-d1": "#D4D4D4",
    "hueso-i0": "#D4D4D4", "hueso-i1": "#ADADAD", "hueso-pl": "#A1A1A1", "hueso-br": "#FFFFFF",
    "gris-t0": "#D4D4D4", "gris-t1": "#BFBFBF", "gris-d0": "#B0B0B0", "gris-d1": "#969696",
    "gris-i0": "#8F8F8F", "gris-i1": "#737373", "gris-pl": "#6B6B6B", "gris-br": "#EDEDED",
    "tinta-t0": "#5C5C5C", "tinta-t1": "#383838", "tinta-d0": "#303030", "tinta-d1": "#171717",
    "tinta-i0": "#171717", "tinta-i1": "#0A0A0A", "tinta-pl": "#5C5C5C", "tinta-br": "#A1A1A1",
    "rojo-t0": "#FF8A7A", "rojo-t1": "#F2473A", "rojo-d0": "#E7000B", "rojo-d1": "#B8000A",
    "rojo-i0": "#A50009", "rojo-i1": "#780006", "rojo-pl": "#780006", "rojo-br": "#FFC9C2",
    "ac0": "#08080A", "ac1": "#2E2E34", "ac2": "#6A6B75", "ac3": "#3A3A41", "ac4": "#1B1B1F",
    "ac5": "#121215", "ac6": "#2A2A30", "ac7": "#050506", "ac-borde": "#050506", "ac-graba": "#FFFFFF",
    "josoroma-primary": "#bd2458", "josoroma-accent": "#087fa9",
}
OSCURO = {
    "papel0": "#171717", "papel1": "#0A0A0A", "tinta": "#FAFAFA", "rojo": "#FF6467", "gris": "#A1A1A1",
    "sombra": "#155DFC", "som-op": ".55", "primario": "#2B7FFF", "tarjeta": "#171717", "borde": "#2E2E2E",
    "linea": "#E5E5E5", "hueco": "#050505", "vidrio": "#262626",
    "hueso-t0": "#3D3D3D", "hueso-t1": "#2F2F2F", "hueso-d0": "#2B2B2B", "hueso-d1": "#1F1F1F",
    "hueso-i0": "#1E1E1E", "hueso-i1": "#121212", "hueso-pl": "#525252", "hueso-br": "#737373",
    "gris-t0": "#5E5E5E", "gris-t1": "#4D4D4D", "gris-d0": "#474747", "gris-d1": "#363636",
    "gris-i0": "#323232", "gris-i1": "#232323", "gris-pl": "#737373", "gris-br": "#8F8F8F",
    "tinta-t0": "#FFFFFF", "tinta-t1": "#EDEDED", "tinta-d0": "#DBDBDB", "tinta-d1": "#B5B5B5",
    "tinta-i0": "#A8A8A8", "tinta-i1": "#7A7A7A", "tinta-pl": "#8F8F8F", "tinta-br": "#FFFFFF",
    "rojo-t0": "#FFA29A", "rojo-t1": "#FF6467", "rojo-d0": "#F2473A", "rojo-d1": "#C4161C",
    "rojo-i0": "#B01218", "rojo-i1": "#7A0A0F", "rojo-pl": "#7A0A0F", "rojo-br": "#FFD5D0",
    "ac0": "#34353B", "ac1": "#8E9099", "ac2": "#F1F2F6", "ac3": "#B4B7C0", "ac4": "#7B7E88",
    "ac5": "#56585F", "ac6": "#9799A2", "ac7": "#2C2D32", "ac-borde": "#D4D4D8", "ac-graba": "#17171A",
    "josoroma-primary": "#f36b99", "josoroma-accent": "#51c8e7",
}

MAT = {k: dict(top=(f"var(--{k}-t0)", f"var(--{k}-t1)"), der=(f"var(--{k}-d0)", f"var(--{k}-d1)"),
               izq=(f"var(--{k}-i0)", f"var(--{k}-i1)"), pliegue=f"var(--{k}-pl)", brillo=f"var(--{k}-br)")
       for k in ("hueso", "gris", "tinta", "rojo")}


def n(v):
    return f"{v:.1f}"


def pts(ps):
    return " ".join(f"{n(x)},{n(y)}" for x, y in ps)


def variables(d):
    return "".join(f"--{k}:{v};" for k, v in d.items())


def tema(modo="auto"):
    """Bloque de variables de color. «auto» sigue el modo claro u oscuro del sistema."""
    if modo == "light":
        css = f":root{{{variables(CLARO)}}}"
    elif modo == "dark":
        css = f":root{{{variables(OSCURO)}}}"
    else:
        css = f":root{{{variables(CLARO)}}}@media (prefers-color-scheme:dark){{:root{{{variables(OSCURO)}}}}}"
    return f"/*tema*/{css}/*fin-tema*/"


def parada(pos, color):
    return f'<stop offset="{pos}" style="stop-color:{color}"/>'


def defs():
    d = [
        f'<radialGradient id="papel" cx="50%" cy="42%" r="75%">{parada(0, "var(--papel0)")}{parada(1, "var(--papel1)")}</radialGradient>',
        '<filter id="suave" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="3.2"/></filter>',
        '<filter id="difusa" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation="9"/></filter>',
    ]
    for k, m in MAT.items():
        d.append(f'<linearGradient id="{k}-top" x1="1" y1="0" x2="0" y2="1">{parada(0, m["top"][0])}{parada(1, m["top"][1])}</linearGradient>')
        for c in ("der", "izq"):
            d.append(f'<linearGradient id="{k}-{c}" x1="0" y1="0" x2="0" y2="1">{parada(0, m[c][0])}{parada(1, m[c][1])}</linearGradient>')
        d.append(f'<linearGradient id="{k}-cil" x1="0" y1="0" x2="1" y2="0">{parada(0, m["izq"][1])}{parada(.34, m["izq"][0])}'
                 f'{parada(.66, m["der"][0])}{parada(.8, m["top"][1])}{parada(1, m["der"][1])}</linearGradient>')
        d.append(f'<radialGradient id="{k}-esf" cx=".64" cy=".3" r=".8">{parada(0, m["top"][0])}{parada(.42, m["der"][0])}'
                 f'{parada(1, m["izq"][1])}</radialGradient>')
    return "".join(d)


CSS = """
.a{animation-timing-function:ease-in-out;animation-iteration-count:infinite;animation-direction:alternate;
animation-duration:var(--t,3.4s);animation-delay:var(--d,0s)}
.flota{animation-name:flota}.sombra{animation-name:sombra}.pulso{animation-name:pulso}.marcha{animation-name:marcha}
@keyframes flota{to{transform:translate(var(--dx,0px),var(--dy,-9px))}}
@keyframes sombra{to{transform:translate(var(--sx,-5px),var(--sy,4px));opacity:var(--so,.42)}}
@keyframes pulso{to{opacity:var(--o,.2)}}
@keyframes marcha{to{stroke-dashoffset:-56}}
.ciclo{animation-direction:normal;animation-timing-function:cubic-bezier(0.32,0.72,0,1)}
@media (prefers-reduced-motion:reduce){.a{animation:none!important}}
"""


class Escena:
    """Proyección isométrica con origen en pantalla (ox, oy)."""

    def __init__(self, ox, oy, semilla=1, k=1.0):
        self.ox, self.oy, self.k = ox, oy, k
        self.r = random.Random(semilla)

    def p(self, x, y, z=0.0):
        return (self.ox + (x - y) * C30 * self.k, self.oy + (x + y) * S30 * self.k - z * self.k)


def pol(ps, fill, extra=""):
    return f'<polygon points="{pts(ps)}" fill="{fill}" {extra}/>'


def trazo(e, ps, cerrado=True, w=2.5, color=TINTA, extra=""):
    """Línea entintada con un pulso leve, como hecha a mano."""
    q = [(x + e.r.uniform(-0.5, 0.5), y + e.r.uniform(-0.5, 0.5)) for x, y in ps]
    seg = q + ([q[0]] if cerrado else [])
    d = f"M{n(seg[0][0])} {n(seg[0][1])}"
    for (x1, y1), (x2, y2) in zip(seg, seg[1:]):
        largo = math.hypot(x2 - x1, y2 - y1) or 1
        o = e.r.uniform(-1, 1) * min(1.5, largo * 0.012)
        cx, cy = (x1 + x2) / 2 - (y2 - y1) / largo * o, (y1 + y2) / 2 + (x2 - x1) / largo * o
        d += f" Q{n(cx)} {n(cy)} {n(x2)} {n(y2)}"
    return (f'<path d="{d}{"Z" if cerrado else ""}" fill="none" stroke="{color}" stroke-width="{w}" '
            f'stroke-linejoin="round" stroke-linecap="round" {extra}/>')


def rect(x, y, w, d):
    return [(x, y), (x + w, y), (x + w, y + d), (x, y + d)]


def circ(cx, cy, r, m=20):
    return [(cx + r * math.cos(2 * math.pi * i / m), cy + r * math.sin(2 * math.pi * i / m)) for i in range(m)]


def girado(cx, cy, w, d, grados):
    a = math.radians(grados)
    ca, sa = math.cos(a), math.sin(a)
    return [(cx + u * ca - v * sa, cy + u * sa + v * ca) for u, v in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2))]


def caja(e, x, y, z, w, d, h, mat, fino=False):
    m = MAT[mat]
    A, B, C, D = e.p(x, y, z + h), e.p(x + w, y, z + h), e.p(x + w, y + d, z + h), e.p(x, y + d, z + h)
    B0, C0, D0 = e.p(x + w, y, z), e.p(x + w, y + d, z), e.p(x, y + d, z)
    s = pol([A, B, C, D], f"url(#{mat}-top)") + pol([B, C, C0, B0], f"url(#{mat}-der)") + pol([D, C, C0, D0], f"url(#{mat}-izq)")
    s += trazo(e, [C, C0], False, 1.0, m["pliegue"])
    s += trazo(e, [D, C, B], False, 1.1 if fino else 1.3, m["brillo"])
    return s + trazo(e, [A, B, B0, C0, D0, D], w=1.7 if fino else 2.5)


def prisma(e, poly, z, h, mat, fino=False):
    """Polígono cualquiera del plano del suelo, levantado h."""
    area = sum(poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1] for i in range(len(poly)))
    if area < 0:
        poly = poly[::-1]
    caras = []
    for i in range(len(poly)):
        (x1, y1), (x2, y2) = poly[i], poly[(i + 1) % len(poly)]
        nx, ny = y2 - y1, -(x2 - x1)
        if nx + ny <= 1e-6:
            continue
        caras.append(((x1 + x2 + y1 + y2) / 2, (x1, y1), (x2, y2), "der" if nx >= ny else "izq"))
    caras.sort(key=lambda c: c[0])
    s = ""
    for _, p1, p2, tono in caras:
        q = [e.p(*p1, z + h), e.p(*p2, z + h), e.p(*p2, z), e.p(*p1, z)]
        s += pol(q, f"url(#{mat}-{tono})") + trazo(e, [q[1], q[2], q[3], q[0]], False, 1.2 if fino else 1.7)
    top = [e.p(px, py, z + h) for px, py in poly]
    return s + pol(top, f"url(#{mat}-top)") + trazo(e, top, w=1.6 if fino else 2.4)


def cilindro(e, cx, cy, z, r, h, mat, fino=False):
    bx, by = e.p(cx, cy, z)
    _, ty = e.p(cx, cy, z + h)
    rx, ry = r * C30 * math.sqrt(2) * e.k, r * S30 * math.sqrt(2) * e.k
    w = 1.6 if fino else 2.4
    lado = f"M{n(bx - rx)} {n(ty)} L{n(bx - rx)} {n(by)} A{n(rx)} {n(ry)} 0 0 0 {n(bx + rx)} {n(by)} L{n(bx + rx)} {n(ty)}"
    s = f'<path d="{lado} Z" fill="url(#{mat}-cil)"/>'
    s += f'<ellipse cx="{n(bx)}" cy="{n(ty)}" rx="{n(rx)}" ry="{n(ry)}" fill="url(#{mat}-top)"/>'
    s += f'<path d="{lado}" fill="none" stroke="{TINTA}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"/>'
    return s + f'<ellipse cx="{n(bx)}" cy="{n(ty)}" rx="{n(rx)}" ry="{n(ry)}" fill="none" stroke="{TINTA}" stroke-width="{w}"/>'


def esfera(e, cx, cy, z, r, mat, fino=False):
    """z es la altura del centro."""
    x, y = e.p(cx, cy, z)
    R = r * e.k
    s = f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(R)}" fill="url(#{mat}-esf)"/>'
    s += (f'<ellipse cx="{n(x + R * 0.34)}" cy="{n(y - R * 0.44)}" rx="{n(R * 0.2)}" ry="{n(R * 0.11)}" fill="#FFFFFF" '
          f'opacity="{0.75 if mat != "tinta" else 0.45}" transform="rotate(38 {n(x + R * 0.34)} {n(y - R * 0.44)})"/>')
    return s + f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(R)}" fill="none" stroke="{TINTA}" stroke-width="{1.6 if fino else 2.4}"/>'


def piramide(e, cx, cy, z, a, h, mat):
    m, u = MAT[mat], a / 2
    D0, C0, B0, Ap = e.p(cx - u, cy + u, z), e.p(cx + u, cy + u, z), e.p(cx + u, cy - u, z), e.p(cx, cy, z + h)
    s = pol([D0, C0, Ap], f"url(#{mat}-izq)") + pol([B0, C0, Ap], f"url(#{mat}-der)")
    return s + trazo(e, [C0, Ap], False, 1.1, m["brillo"]) + trazo(e, [D0, C0, B0, Ap])


def casco(ps):
    ps = sorted(set((round(x, 1), round(y, 1)) for x, y in ps))
    if len(ps) < 3:
        return ps

    def cruz(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    inf, sup = [], []
    for p in ps:
        while len(inf) >= 2 and cruz(inf[-2], inf[-1], p) <= 0:
            inf.pop()
        inf.append(p)
    for p in reversed(ps):
        while len(sup) >= 2 and cruz(sup[-2], sup[-1], p) <= 0:
            sup.pop()
        sup.append(p)
    return inf[:-1] + sup[:-1]


def sombra(e, poly, z, h, zp=0.0, op=0.78, clase="", **v):
    """Sombra de un prisma (base poly, de z a z+h) sobre el plano zp."""
    q = []
    for dz in (max(z - zp, 0), z + h - zp):
        q += [e.p(x + LUZ[0] * dz, y + LUZ[1] * dz, zp) for x, y in poly]
    st = ";".join(f"--{k}:{val}" for k, val in v.items())
    return f'<polygon points="{pts(casco(q))}" opacity="{op}"' + (f' class="a {clase}"' if clase else "") + (f' style="{st}"' if st else "") + "/>"


_RECORTES = [0]


def sombras(items, filtro="suave", recorte=None):
    g = f'<g filter="url(#{filtro})" fill="{SOMBRA}" style="opacity:var(--som-op)">{"".join(items)}</g>'
    if recorte is None:
        return g
    _RECORTES[0] += 1
    cid = f"rec{_RECORTES[0]}"
    return f'<clipPath id="{cid}"><polygon points="{pts(recorte)}"/></clipPath><g clip-path="url(#{cid})">{g}</g>'


def cara_top(e, x, y, w, d, z):
    return [e.p(x, y, z), e.p(x + w, y, z), e.p(x + w, y + d, z), e.p(x, y + d, z)]


def anim(svg, clase, **v):
    st = ";".join(f"--{k}:{val}" for k, val in v.items())
    return f'<g class="a {clase}"' + (f' style="{st}"' if st else "") + f">{svg}</g>"


def texto(x, y, s, size=20, color=TINTA, peso=500, ancla="start", fuente=MONO, extra=""):
    return (f'<text x="{n(x)}" y="{n(y)}" font-family="{fuente}" font-size="{size}" font-weight="{peso}" '
            f'fill="{color}" text-anchor="{ancla}" {extra}>{s}</text>')


def texto_plano(e, x, y, z, s, size, color, cara="top", peso=700, ancla="middle"):
    px, py = e.p(x, y, z)
    m = {"top": (C30, S30, -C30, S30), "izq": (C30, S30, 0, 1), "der": (C30, -S30, 0, 1)}[cara]
    return (f'<text transform="matrix({m[0]:.3f} {m[1]:.3f} {m[2]:.3f} {m[3]:.3f} {n(px)} {n(py)})" font-family="{MONO}" '
            f'font-size="{size}" font-weight="{peso}" fill="{color}" text-anchor="{ancla}">{s}</text>')


def pastilla(x, y, s, size=19, color=TINTA, ancla="middle", relleno="var(--tarjeta)"):
    w, h = len(s) * size * 0.602 + 28, size + 17
    x0 = {"middle": x - w / 2, "start": x, "end": x - w}[ancla]
    return (f'<rect x="{n(x0)}" y="{n(y - h / 2)}" width="{n(w)}" height="{n(h)}" rx="{n(h / 2)}" fill="{relleno}" '
            f'stroke="{color}" stroke-width="1.6"/>' + texto(x0 + w / 2, y + size * 0.345, s, size, color, 500, "middle"))


def guia(x1, y1, x2, y2, color=GRIS):
    return (f'<line x1="{n(x1)}" y1="{n(y1)}" x2="{n(x2)}" y2="{n(y2)}" stroke="{color}" stroke-width="1.5" '
            f'stroke-dasharray="1 5" stroke-linecap="round"/>')


def flecha(x1, y, x2, color=TINTA):
    return (f'<line x1="{n(x1)}" y1="{n(y)}" x2="{n(x2 - 8)}" y2="{n(y)}" stroke="{color}" stroke-width="1.6" stroke-dasharray="1 5" '
            f'stroke-linecap="round"/><path d="M{n(x2 - 14)} {n(y - 8)} L{n(x2)} {n(y)} L{n(x2 - 14)} {n(y + 8)}" fill="none" '
            f'stroke="{color}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>')


VARIANTES = {"fig-02-pedestal.svg", "fig-07-etiqueta.svg", "fig-11-maquina.svg"}


def lamina(nombre, numero, pie, cuerpo, css=""):
    def doc(modo):
        return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{pie}">
<defs>{defs()}</defs>
<style>{tema(modo)}{CSS}{css}</style>
<rect width="{W}" height="{H}" fill="url(#papel)"/>
{cuerpo}
<line x1="80" y1="652" x2="1120" y2="652" stroke="var(--borde)" stroke-width="1.5"/>
{texto(80, 698, f"fig. {numero:02d}", 17, "var(--primario)", 600, extra='letter-spacing="1.5"')}
{texto(190, 698, pie, 21)}
</svg>
"""
    (OUT / nombre).write_text(doc("auto"), encoding="utf-8")
    if nombre in VARIANTES:
        for modo in ("light", "dark"):
            (OUT / nombre.replace(".svg", f"-{modo}.svg")).write_text(doc(modo), encoding="utf-8")


# ------------------------------------------------------------------ láminas
def fig01():
    e = Escena(600, 336, 1)
    c = []
    plat = {"L": (-185, 185, 18), "R": (185, -185, 86)}
    nombres = {"L": ["quitar", "falsificar", "matar"], "R": ["recaudar", "emitir", "pacificar"]}
    c.append(sombras([sombra(e, rect(cx - 115, cy - 115, 230, 230), 0, h) for cx, cy, h in plat.values()]))
    for lado, (cx, cy, h) in plat.items():
        c.append(caja(e, cx - 115, cy - 115, 0, 230, 230, h, "hueso"))
        pos = [(cx - 64, cy + 64), (cx, cy), (cx + 64, cy - 64)]
        c.append(sombras([
            sombra(e, rect(pos[0][0] - 22, pos[0][1] - 22, 44, 44), h, 44, h, 0.55, "sombra", d="0s", sx="-3px", sy="2px"),
            sombra(e, circ(pos[1][0], pos[1][1], 24), h, 44, h, 0.55, "sombra", d="-.5s", sx="-3px", sy="2px"),
            sombra(e, rect(pos[2][0] - 25, pos[2][1] - 25, 50, 50), h, 30, h, 0.55, "sombra", d="-1s", sx="-3px", sy="2px"),
        ], recorte=cara_top(e, cx - 115, cy - 115, 230, 230, h)))
        c.append(anim(caja(e, pos[0][0] - 22, pos[0][1] - 22, h, 44, 44, 44, "tinta"), "flota", dy="-7px", d="0s"))
        c.append(anim(cilindro(e, pos[1][0], pos[1][1], h, 24, 44, "tinta"), "flota", dy="-7px", d="-.5s"))
        c.append(anim(piramide(e, pos[2][0], pos[2][1], h, 50, 56, "tinta"), "flota", dy="-7px", d="-1s"))
        for (px, py), nombre in zip(pos, nombres[lado]):
            sx, sy = e.p(px, py, 0)
            c.append(guia(sx, sy + (64 if px == cx else 104), sx, 476))
            c.append(pastilla(sx, 494, nombre, 17))
    c.append(f'<rect x="578" y="322" width="44" height="9" rx="2" fill="{ROJO}"/><rect x="578" y="342" width="44" height="9" rx="2" fill="{ROJO}"/>')
    c.append(texto(280, 556, "si lo hace usted", 19, GRIS, 500, "middle"))
    c.append(texto(920, 556, "si lo hace el poder", 19, GRIS, 500, "middle"))
    lamina("fig-01-dos-nombres.svg", 1, "el mismo acto, dos nombres", "".join(c))


def fig02():
    e = Escena(520, 452, 2)
    rnd = random.Random(22)
    c = [sombras([sombra(e, rect(-118, -88, 236, 176), 0, 232)])]
    hojas = []
    for i in range(12):
        dx, dy = rnd.uniform(-5, 5), rnd.uniform(-5, 5)
        hojas.append(caja(e, -115 + dx, -85 + dy, i * 9, 230, 170, 9, "rojo" if i == 5 else "hueso", fino=True))
    bloque = caja(e, -85, -60, 108, 170, 120, 124, "tinta")
    c.append("".join(hojas[:5]))
    c.append(f'<g class="a ciclo tira">{hojas[5]}</g>')
    c.append(f'<g class="a ciclo cede">{"".join(hojas[6:])}{bloque}</g>')
    c.append(guia(735, 232, 668, 262) + pastilla(745, 232, "el mando", 19, ancla="start"))
    c.append(guia(735, 418, 690, 428) + pastilla(745, 418, "lo que la gente cree", 19, ancla="start"))
    css = """
.tira{animation-name:tira;animation-duration:5.6s}.cede{animation-name:cede;animation-duration:5.6s}
@keyframes tira{0%,18%{transform:translate(0,0)}42%,70%{transform:translate(36px,21px)}94%,100%{transform:translate(0,0)}}
@keyframes cede{0%,22%{transform:translate(0,0)}44%,70%{transform:translate(0,5px)}94%,100%{transform:translate(0,0)}}
"""
    lamina("fig-02-pedestal.svg", 2, "el poder descansa sobre frases", "".join(c), css)


def fig03():
    e = Escena(513, 118, 3)
    cols, filas, paso = 9, 5, 50
    fuera = (6, 2)
    c = [sombras([sombra(e, rect(0, 0, cols * paso + 20, filas * paso + 20), 0, 14)])]
    c.append(caja(e, 0, 0, 0, cols * paso + 20, filas * paso + 20, 14, "hueso"))
    som, obj = [], []
    for s_ in range(cols + filas - 1):
        for i in range(cols):
            j = s_ - i
            if not 0 <= j < filas:
                continue
            x, y = 35 + i * paso, 35 + j * paso
            d = f"-{(i + j) * 0.14:.2f}s"
            if (i, j) == fuera:
                hx, hy = e.p(x, y, 14)
                obj.append(f'<ellipse cx="{n(hx)}" cy="{n(hy)}" rx="17" ry="9.8" fill="var(--hueco)"/>')
                som.append(sombra(e, circ(x, y, 14), 62, 30, 14, 0.5, "sombra", t="2.6s", sx="-9px", sy="6px", so=".25"))
                obj.append(anim(cilindro(e, x, y, 62, 14, 30, "rojo"), "flota", dy="-16px", t="2.6s"))
            else:
                som.append(sombra(e, circ(x, y, 14), 14, 30, 14, 0.5))
                obj.append(anim(cilindro(e, x, y, 14, 14, 30, "tinta", fino=True), "flota", dy="-4px", t="1.9s", d=d))
    c.append(sombras(som, recorte=cara_top(e, 0, 0, cols * paso + 20, filas * paso + 20, 14)) + "".join(obj))
    lamina("fig-03-aula.svg", 3, "doce años, un vocabulario", "".join(c))


def estrella(cx, cy, r_ext, r_int, puntas, semilla, giro=0.3):
    rnd = random.Random(semilla)
    ps = []
    for i in range(puntas * 2):
        a = giro + math.pi * i / puntas
        r = (r_ext if i % 2 == 0 else r_int) * (0.88 + rnd.random() * 0.24)
        ps.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return ps


def fig04():
    e = Escena(600, 372, 4)
    est = estrella(-185, 185, 112, 50, 9, 3)
    c = [sombras([sombra(e, est, 18, 40, 0, 0.75, "sombra", sx="-6px", sy="4px"),
                  sombra(e, circ(185, -185, 78), 0, 150, 0, 0.75)])]
    c.append(anim(prisma(e, est, 18, 40, "rojo"), "flota", dy="-10px", t="3s"))
    cx, cy = e.p(185, -185, 104)
    dentro = [e.p(185 + (x + 185) * 0.62, -185 + (y - 185) * 0.62, 104) for x, y in est]
    c.append(f'<circle cx="{n(cx)}" cy="{n(cy)}" r="106" fill="url(#hueso-esf)"/>')
    c.append(f'<polygon points="{pts(dentro)}" fill="{ROJO}" opacity=".5" class="a pulso" style="--o:.06;--t:3s"/>')
    c.append(f'<circle cx="{n(cx)}" cy="{n(cy)}" r="106" fill="#FFFFFF" opacity=".28"/>')
    c.append(f'<path d="M{n(cx - 78)} {n(cy - 44)} A92 92 0 0 1 {n(cx - 14)} {n(cy - 90)}" fill="none" stroke="#FFFFFF" stroke-width="7" '
             f'stroke-linecap="round" opacity=".9"/>')
    c.append(f'<ellipse cx="{n(cx + 40)}" cy="{n(cy - 52)}" rx="20" ry="11" fill="#FFFFFF" opacity=".85" transform="rotate(38 {n(cx + 40)} {n(cy - 52)})"/>')
    c.append(f'<circle cx="{n(cx)}" cy="{n(cy)}" r="106" fill="none" stroke="{TINTA}" stroke-width="2.6"/>')
    c.append(flecha(470, 352, 740))
    c.append(pastilla(280, 560, "el hecho") + pastilla(920, 560, "el nombre"))
    lamina("fig-04-eufemismo.svg", 4, "el eufemismo redondea lo que corta", "".join(c))


def frasco(e, cx, cy, contenido, d):
    r, h = 74, 184
    bx, by = e.p(cx, cy, 0)
    _, ty = e.p(cx, cy, h)
    rx, ry = r * C30 * math.sqrt(2), r * S30 * math.sqrt(2)
    lado = f"M{n(bx - rx)} {n(ty)} L{n(bx - rx)} {n(by)} A{n(rx)} {n(ry)} 0 0 0 {n(bx + rx)} {n(by)} L{n(bx + rx)} {n(ty)}"
    s = f'<ellipse cx="{n(bx)}" cy="{n(by)}" rx="{n(rx)}" ry="{n(ry)}" fill="var(--vidrio)" stroke="{GRIS}" stroke-width="1.2"/>'
    s += f'<ellipse cx="{n(bx)}" cy="{n(ty)}" rx="{n(rx)}" ry="{n(ry)}" fill="var(--vidrio)" stroke="{GRIS}" stroke-width="1.2"/>'
    s += anim(contenido, "flota", dy="-7px", t="2.8s", d=d)
    s += f'<path d="{lado} A{n(rx)} {n(ry)} 0 0 1 {n(bx - rx)} {n(ty)} Z" fill="#FFFFFF" opacity=".34"/>'
    s += (f'<rect x="{n(bx - rx + 14)}" y="{n(ty + 34)}" width="11" height="{n(by - ty - 62)}" rx="5.5" fill="#FFFFFF" opacity=".85" '
          f'class="a flota" style="--dx:7px;--dy:0px;--t:4.2s;--d:{d}"/>')
    s += f'<rect x="{n(bx + rx - 22)}" y="{n(ty + 44)}" width="5" height="{n(by - ty - 90)}" rx="2.5" fill="#FFFFFF" opacity=".55"/>'
    s += f'<path d="{lado}" fill="none" stroke="{TINTA}" stroke-width="2.5" stroke-linejoin="round" stroke-linecap="round"/>'
    yt, yb, xl, xr = by - 78, by - 20, bx - rx * 0.86, bx + rx * 0.86
    s += (f'<path d="M{n(xl)} {n(yt)} A{n(rx)} {n(ry)} 0 0 0 {n(xr)} {n(yt)} L{n(xr)} {n(yb)} A{n(rx)} {n(ry)} 0 0 1 {n(xl)} {n(yb)} Z" '
          f'fill="var(--tarjeta)" stroke="{TINTA}" stroke-width="1.8" stroke-linejoin="round"/>')
    s += texto(bx, by - 10, "derecho", 25, TINTA, 700, "middle")
    return s + cilindro(e, cx, cy, h, 78, 20, "tinta")


def fig05():
    e = Escena(600, 448, 5)
    c = [sombras([sombra(e, circ(-152, 152, 76), 0, 204), sombra(e, circ(152, -152, 76), 0, 204)])]
    c.append(frasco(e, -152, 152, esfera(e, -152, 152, 118, 42, "tinta"), "0s"))
    c.append(frasco(e, 152, -152, piramide(e, 152, -152, 84, 74, 84, "rojo"), "-1.4s"))
    c.append(flecha(520, 330, 690))
    c.append(pastilla(337, 600, "antes") + pastilla(863, 600, "después"))
    lamina("fig-05-frasco.svg", 5, "la etiqueta se queda, el contenido cambia", "".join(c))


def fig06():
    e = Escena(600, 388, 6)
    L, R = (-190, 190), (190, -190)
    c = [sombras([sombra(e, rect(L[0] - 96, L[1] - 96, 192, 192), 0, 16), sombra(e, rect(R[0] - 96, R[1] - 96, 192, 192), 0, 16),
                  ])]
    c.append(caja(e, L[0] - 96, L[1] - 96, 0, 192, 192, 16, "hueso"))
    bx, by = e.p(L[0], L[1], 16)
    rx, ry = 30 * C30 * math.sqrt(2), 30 * S30 * math.sqrt(2)
    fantasma = (f'<ellipse cx="{n(bx)}" cy="{n(by)}" rx="{n(rx)}" ry="{n(ry)}"/>'
                f'<path d="M{n(bx - rx)} {n(by)} L{n(bx - rx * 0.62)} {n(by - 84)} M{n(bx + rx)} {n(by)} L{n(bx + rx * 0.62)} {n(by - 84)}"/>'
                f'<circle cx="{n(bx)}" cy="{n(by - 110)}" r="30"/>')
    c.append(f'<g fill="none" stroke="{ROJO}" stroke-width="2.4" stroke-dasharray="8 6" stroke-linecap="round" class="a marcha" '
             f'style="--t:1.6s;animation-direction:normal;animation-timing-function:linear">{fantasma}</g>')
    u, v = (0.7071, -0.7071), (0.7071, 0.7071)
    fl = [(-84, -9), (20, -9), (20, -26), (76, 0), (20, 26), (20, 9), (-84, 9)]
    fl = [(a * u[0] + b * v[0], a * u[1] + b * v[1]) for a, b in fl]
    c.append(sombras([sombra(e, fl, 10, 8, 0, 0.6, "sombra", sx="14px", sy="0px", so=".6", t="2.4s")]))
    c.append(anim(prisma(e, fl, 10, 8, "rojo", fino=True), "flota", dx="14px", dy="0px", t="2.4s"))
    c.append(caja(e, R[0] - 96, R[1] - 96, 0, 192, 192, 16, "hueso"))
    c.append(sombras([sombra(e, rect(R[0] - 44, R[1] - 44, 88, 88), 16, 88, 16, 0.6)], recorte=cara_top(e, R[0] - 96, R[1] - 96, 192, 192, 16)))
    c.append(caja(e, R[0] - 44, R[1] - 44, 16, 88, 88, 88, "tinta"))
    c.append(texto(600, 300, "«se decidió»", 22, GRIS, 500, "middle", extra='font-style="italic"'))
    c.append(pastilla(271, 574, "¿quién?", 19, ROJO) + pastilla(929, 574, "lo hecho"))
    lamina("fig-06-sujeto-ausente.svg", 6, "la frase sin sujeto", "".join(c))


def pila_argumento(e, cx, cy):
    rnd = random.Random(int(cx) + 99)
    s = ""
    for i in range(6):
        s += caja(e, cx - 100 + rnd.uniform(-4, 4), cy - 72 + rnd.uniform(-4, 4), i * 8, 200, 144, 8, "hueso", fino=True)
    for k, largo in enumerate([150, 170, 120, 165, 90]):
        y = cy - 50 + k * 24
        s += pol([e.p(cx - 80, y, 48.3), e.p(cx - 80 + largo, y, 48.3), e.p(cx - 80 + largo, y + 9, 48.3), e.p(cx - 80, y + 9, 48.3)], "var(--linea)")
    return s


def fig07():
    e = Escena(600, 372, 7)
    L, R = (-185, 185), (185, -185)
    c = [sombras([sombra(e, rect(L[0] - 100, L[1] - 72, 200, 144), 0, 48), sombra(e, rect(R[0] - 100, R[1] - 72, 200, 144), 0, 48)])]
    c.append(pila_argumento(e, *L) + pila_argumento(e, *R))
    banda = rect(R[0] - 118, R[1] - 34, 236, 68)
    c.append(sombras([sombra(e, banda, 62, 14, 48, 0.7, "ciclo sella-s")], recorte=cara_top(e, R[0] - 104, R[1] - 76, 208, 152, 48)))
    c.append(f'<g class="a ciclo sella">{caja(e, R[0] - 118, R[1] - 34, 62, 236, 68, 14, "rojo")}'
             f'{texto_plano(e, R[0], R[1] + 17, 76.2, "-ISTA", 46, "#FFF6F2")}</g>')
    c.append(flecha(500, 340, 706))
    c.append(pastilla(280, 560, "un argumento") + pastilla(920, 560, "un argumento etiquetado"))
    css = """
.sella{animation-name:sella;animation-duration:4.8s}.sella-s{animation-name:sellas;animation-duration:4.8s}
@keyframes sella{0%{transform:translateY(-58px)}22%,74%{transform:translateY(0)}100%{transform:translateY(-58px)}}
@keyframes sellas{0%{transform:translate(-22px,12px);opacity:.25}22%,74%{transform:translate(0,0);opacity:.7}100%{transform:translate(-22px,12px);opacity:.25}}
"""
    lamina("fig-07-etiqueta.svg", 7, "la etiqueta ahorra la respuesta", "".join(c), css)


def fig08():
    e = Escena(600, 408, 8)
    rnd = random.Random(8)
    T, S = (-173, 173), (140, -140)
    c = [sombras([sombra(e, rect(T[0] - 32, T[1] - 32, 64, 64), 0, 300), sombra(e, rect(S[0] - 180, S[1] - 125, 360, 250), 0, 12)])]
    c.append(caja(e, T[0] - 32, T[1] - 32, 0, 64, 64, 300, "tinta"))
    c.append(caja(e, S[0] - 180, S[1] - 125, 0, 360, 250, 12, "hueso"))
    pegs = []
    for i in range(8):
        for j in range(5):
            x = S[0] - 156 + i * 44.5 + rnd.uniform(-9, 9)
            y = S[1] - 100 + j * 50 + rnd.uniform(-9, 9)
            pegs.append((x + y, x, y, rnd.uniform(6, 34), rnd.uniform(6.5, 9.5), rnd.uniform(0, 2.4)))
    pegs.sort()
    rojo = len(pegs) // 2 + 3
    c.append(sombras([sombra(e, circ(x, y, r, 10), 12, h, 12, 0.45) for _, x, y, h, r, _ in pegs], recorte=cara_top(e, S[0] - 180, S[1] - 125, 360, 250, 12)))
    for k, (_, x, y, h, r, d) in enumerate(pegs):
        mat = "rojo" if k == rojo else "tinta"
        c.append(anim(cilindro(e, x, y, 12, r, h + (14 if k == rojo else 0), mat, fino=True), "flota", dy=f"-{rnd.uniform(3, 7):.0f}px",
                      t=f"{rnd.uniform(1.6, 2.6):.1f}s", d=f"-{d:.1f}s"))
    c.append(pastilla(300, 606, "lo que sabe uno") + pastilla(842, 606, "lo que saben todos, cada uno un poco"))
    lamina("fig-08-saber-disperso.svg", 8, "hondo y estrecho, ancho y repartido", "".join(c))


def fig09():
    e = Escena(318, 540, 9)
    N, paso, alto, ancho = 5, 88, 44, 150
    c = [sombras([sombra(e, rect(0, -(i + 1) * paso, ancho, paso), 0, (i + 1) * alto) for i in range(N)])]
    for i in reversed(range(N)):
        c.append(caja(e, 0, -(i + 1) * paso, 0, ancho, paso, (i + 1) * alto, "hueso"))
        if i >= 1:
            c.append(texto_plano(e, 75, -i * paso, i * alto + 14, "crisis", 17, ROJO, "izq"))
    for i in range(N - 1):
        a = e.p(ancho, -(i + 1) * paso, (i + 1) * alto)
        b = e.p(ancho, -(i + 1) * paso - 78, i * alto + 4)
        c.append(f'<path d="M{n(a[0])} {n(a[1])} C{n(a[0] + 40)} {n(a[1] - 20)} {n(b[0] - 30)} {n(b[1] + 4)} {n(b[0])} {n(b[1])}" '
                 f'fill="none" stroke="{GRIS}" stroke-width="1.8" stroke-dasharray="5 6" stroke-linecap="round"/>')
    dx, dy = paso * C30, -(paso * S30 + alto)
    cuadros, paso_pct = [], 18
    for i in range(N):
        t0 = i * paso_pct
        cuadros.append(f"{t0}%,{t0 + 8}%{{transform:translate({dx * i:.1f}px,{dy * i:.1f}px);opacity:1}}")
        if i < N - 1:
            cuadros.append(f"{t0 + 13}%{{transform:translate({dx * (i + 0.5):.1f}px,{dy * (i + 0.5) - 40:.1f}px);opacity:1}}")
    fin = (N - 1) * paso_pct + 8
    cuadros.append(f"{fin + 8}%{{transform:translate({dx * (N - 1):.1f}px,{dy * (N - 1):.1f}px);opacity:1}}")
    cuadros.append(f"{fin + 11}%{{transform:translate({dx * (N - 1):.1f}px,{dy * (N - 1):.1f}px);opacity:0}}")
    cuadros.append("97%{transform:translate(0,0);opacity:0}100%{transform:translate(0,0);opacity:1}")
    css = ".sube{animation-name:sube;animation-duration:8s;animation-direction:normal}@keyframes sube{" + "".join(cuadros) + "}"
    c.append(f'<g class="a sube">{esfera(e, 75, -paso / 2, alto + 16, 16, "rojo")}</g>')
    c.append(f'<line x1="760" y1="470" x2="810" y2="470" stroke="{TINTA}" stroke-width="4" stroke-linecap="round"/>'
             + texto(826, 477, "lo que ocurre", 19))
    c.append(f'<line x1="760" y1="510" x2="810" y2="510" stroke="{GRIS}" stroke-width="1.8" stroke-dasharray="5 6" stroke-linecap="round"/>'
             + texto(826, 517, "lo que se prometió", 19, GRIS))
    lamina("fig-09-trinquete.svg", 9, "cada emergencia deja un escalón", "".join(c), css)


def fig10():
    e = Escena(600, 352, 10)
    rnd = random.Random(10)
    L, R = (-185, 185), (185, -185)
    c = [sombras([sombra(e, rect(L[0] - 120, L[1] - 120, 240, 240), 0, 12), sombra(e, rect(R[0] - 120, R[1] - 120, 240, 240), 0, 12)])]
    c.append(caja(e, L[0] - 120, L[1] - 120, 0, 240, 240, 12, "hueso"))
    for k in range(7):
        y = L[1] - 96 + k * 30
        largo = [190, 170, 200, 150, 195, 180, 120][k]
        c.append(caja(e, L[0] - 100, y, 12, largo, 13, 4, "gris", fino=True))
    barra = rect(L[0] - 108, L[1] - 96 + 3 * 30 - 6, 216, 25)
    c.append(sombras([sombra(e, barra, 34, 10, 16, 0.65, "ciclo tapa-s")], recorte=cara_top(e, L[0] - 120, L[1] - 120, 240, 240, 12)))
    c.append(f'<g class="a ciclo tapa">{caja(e, barra[0][0], barra[0][1], 34, 216, 25, 10, "tinta")}</g>')
    c.append(caja(e, R[0] - 120, R[1] - 120, 0, 240, 240, 12, "hueso"))
    tiras = []
    for k in range(30):
        cx, cy = R[0] + rnd.uniform(-62, 62), R[1] + rnd.uniform(-62, 62)
        mat = "rojo" if k == 19 else ("hueso" if k % 3 else "gris")
        poly = girado(cx if k != 19 else R[0] + 46, cy if k != 19 else R[1] + 50, 150, 14, rnd.uniform(-80, 80) if k != 19 else 28)
        tiras.append(prisma(e, poly, 12 + k * 3.2, 4, mat, fino=True))
    c.append("".join(tiras[:24]))
    for k, t in enumerate(tiras[24:]):
        c.append(f'<g class="a ciclo cae" style="--d:-{k * 0.9:.1f}s">{t}</g>')
    c.append(pastilla(280, 566, "prohibir") + pastilla(920, 566, "ahogar"))
    css = """
.tapa{animation-name:tapa;animation-duration:4.8s}.tapa-s{animation-name:tapas;animation-duration:4.8s}
@keyframes tapa{0%{transform:translateY(-44px)}22%,74%{transform:translateY(0)}100%{transform:translateY(-44px)}}
@keyframes tapas{0%{transform:translate(-16px,9px);opacity:.25}22%,74%{transform:translate(0,0);opacity:.65}100%{transform:translate(-16px,9px);opacity:.25}}
.cae{animation-name:cae;animation-duration:5.4s}
@keyframes cae{0%{transform:translateY(-150px);opacity:0}8%{opacity:1}24%,90%{transform:translateY(0);opacity:1}100%{transform:translateY(0);opacity:0}}
"""
    lamina("fig-10-prohibir-ahogar.svg", 10, "dos maneras de acallar una frase", "".join(c), css)


def fig11():
    e = Escena(600, 292, 11)
    c = [sombras([sombra(e, rect(-430, -55, 345, 110), 0, 14), sombra(e, rect(-85, -85, 170, 170), 0, 150),
                  sombra(e, rect(85, -55, 345, 110), 0, 14)])]
    c.append(caja(e, -430, -55, 0, 345, 110, 14, "gris"))
    piezas = [
        prisma(e, girado(-400, 0, 62, 74, 14), 14, 6, "hueso", fino=True),
        caja(e, -420, -20, 14, 40, 40, 24, "gris", fino=True),
        prisma(e, girado(-400, 4, 78, 22, -24), 14, 9, "tinta", fino=True),
        cilindro(e, -400, 0, 14, 20, 12, "hueso", fino=True),
        prisma(e, girado(-400, -6, 50, 50, 40), 14, 5, "hueso", fino=True),
    ]
    for k, p in enumerate(piezas):
        c.append(f'<g class="a entra" style="--d:-{k * 1.6:.1f}s">{p}</g>')
    c.append(caja(e, -85, -85, 0, 170, 170, 150, "tinta"))
    c.append(pol([e.p(85, -42, 18), e.p(85, 42, 18), e.p(85, 42, 40), e.p(85, -42, 40)], "#050506"))
    c.append(trazo(e, [e.p(85, -42, 40), e.p(85, 42, 40)], False, 1.2, "#6A6C75"))
    lx, ly = e.p(40, -40, 150)
    c.append(f'<ellipse cx="{n(lx)}" cy="{n(ly)}" rx="13" ry="7.5" fill="{ROJO}" class="a pulso" style="--o:.25;--t:.8s"/>')
    c.append(caja(e, 85, -55, 0, 345, 110, 14, "gris"))
    for k in range(4):
        c.append(f'<g class="a sale" style="--d:-{k * 2:.1f}s">{caja(e, 92, -15, 14, 64, 30, 10, "rojo", fino=True)}</g>')
    c.append(pastilla(250, 300, "todo lo escrito") + pastilla(960, 300, "la frase más probable"))
    v = (C30, S30)
    css = f"""
.entra{{animation-name:entra;animation-duration:8s;animation-direction:normal;animation-timing-function:linear}}
.sale{{animation-name:sale;animation-duration:8s;animation-direction:normal;animation-timing-function:linear}}
@keyframes entra{{0%{{transform:translate(0,0);opacity:0}}7%{{opacity:1}}100%{{transform:translate({345 * v[0]:.1f}px,{345 * v[1]:.1f}px);opacity:1}}}}
@keyframes sale{{0%{{transform:translate(0,0);opacity:0}}9%{{opacity:1}}90%{{opacity:1}}100%{{transform:translate({270 * v[0]:.1f}px,{270 * v[1]:.1f}px);opacity:0}}}}
"""
    lamina("fig-11-maquina.svg", 11, "entra lo escrito, sale su promedio", "".join(c), css)


def fig12(palabras_oficial=64, palabras_llano=23):
    e = Escena(600, 430, 12)
    L, R = (-175, 175), (175, -175)
    c = [sombras([sombra(e, rect(L[0] - 115, L[1] - 42, 230, 84), 0, 150), sombra(e, rect(R[0] - 90, R[1] - 42, 180, 84), 0, 30)])]
    rnd = random.Random(12)
    for i in range(8):
        pieza = caja(e, L[0] - 115 + rnd.uniform(-3, 3), L[1] - 42 + rnd.uniform(-3, 3), i * 18, 230 if i < 7 else 130, 84, 11, "gris", fino=True)
        c.append(pieza if i < 2 else f'<g class="a quita" style="--dy:{-(i - 1) * 9}px;--d:-{(7 - i) * 0.12:.2f}s">{pieza}</g>')
    for i in range(2):
        c.append(caja(e, R[0] - 90, R[1] - 42, i * 18, 180 if i == 0 else 96, 84, 11, "tinta", fino=True))
    c.append(flecha(505, 388, 700))
    c.append(pastilla(297, 598, f"el comunicado: {palabras_oficial} palabras") + pastilla(903, 598, f"la traducción: {palabras_llano} palabras"))
    css = ".quita{animation-name:quita;animation-duration:3.6s}@keyframes quita{0%,20%{transform:translateY(0);opacity:1}80%,100%{transform:translateY(var(--dy));opacity:.16}}"
    lamina("fig-12-traducir.svg", 12, "traducir es quitar", "".join(c), css)


def peon(e, cx, cy, z, mat, r=21):
    return cilindro(e, cx, cy, z, r, 42, mat) + esfera(e, cx, cy, z + 42 + r * 0.72, r * 0.86, mat)


def fig13():
    e = Escena(600, 432, 13)
    L, R = (-150, 150), (185, -185)
    c = [sombras([sombra(e, rect(L[0] - 62, L[1] - 62, 124, 124), 196, 96, 0, 0.5)], "difusa")]
    c.append(sombras([sombra(e, circ(L[0], L[1], 21), 46, 60, 0, 0.6), sombra(e, circ(R[0], R[1], 22), 0, 78)]))
    ax, ay = e.p(L[0], L[1], 196)
    px, py = e.p(L[0], L[1], 122)
    colgado = (f'<line x1="{n(ax)}" y1="{n(ay)}" x2="{n(px)}" y2="{n(py)}" stroke="{TINTA}" stroke-width="1.6"/>'
               + peon(e, L[0], L[1], 46, "gris"))
    c.append(f'<g class="a pendulo" style="transform-origin:{n(ax)}px {n(ay)}px">{colgado}</g>')
    c.append(anim(caja(e, L[0] - 62, L[1] - 62, 196, 124, 124, 96, "tinta"), "flota", dy="-6px", t="4.4s"))
    cx0, cy0 = e.p(R[0], R[1], 0)
    lectores = sorted(((R[0] + 138 * math.cos(2 * math.pi * i / 16 + 0.2), R[1] + 138 * math.sin(2 * math.pi * i / 16 + 0.2), i) for i in range(16)),
                      key=lambda t: t[0] + t[1])
    for x, y, i in lectores:
        qx, qy = e.p(x, y, 0)
        c.append(f'<line x1="{n(cx0)}" y1="{n(cy0)}" x2="{n(qx)}" y2="{n(qy)}" stroke="{GRIS}" stroke-width="1.4" stroke-dasharray="1 5" '
                 f'stroke-linecap="round" class="a marcha" style="--t:2.2s;animation-direction:normal;animation-timing-function:linear"/>')
    c.append(sombras([sombra(e, circ(x, y, 10, 10), 0, 18, 0, 0.55) for x, y, _ in lectores]))
    centro_puesto = False
    for x, y, i in lectores:
        if not centro_puesto and x + y > R[0] + R[1]:
            c.append(peon(e, R[0], R[1], 0, "rojo", 22))
            centro_puesto = True
        c.append(anim(cilindro(e, x, y, 0, 10, 18, "tinta", fino=True), "flota", dy="-6px", t="1.5s", d=f"-{i * 0.19:.2f}s"))
    c.append(pastilla(340, 606, "un solo pagador") + pastilla(920, 606, "muchos lectores"))
    css = ".pendulo{animation-name:pendulo;animation-duration:2.6s}@keyframes pendulo{from{transform:rotate(-5deg)}to{transform:rotate(5deg)}}"
    lamina("fig-13-independencia.svg", 13, "de quién depende el que escribe", "".join(c), css)


# ------------------------------------------------------------------ portada y marcas
JOSOROMA_CUERPO = [
    "M26.8 5.8C26.8 5.3 26.4 5.1 25.9 5.3C22.3 6.5 20.8 9.1 20.8 12.8V21.2C20.8 26.3 17.8 29.1 12.8 29.1H9.1C6.2 29.1 4.3 31.0 4.1 33.7C4.1 34.0 4.3 34.2 4.7 34.2H12.9C21.6 34.2 26.8 29.2 26.8 21.1Z",
    "M40.4 12.5C33.9 12.5 29.3 17.2 29.3 23.5C29.3 29.8 33.9 34.5 40.4 34.5C46.9 34.5 51.5 29.8 51.5 23.5C51.5 17.2 46.9 12.5 40.4 12.5ZM40.4 18.0C43.6 18.0 45.9 20.3 45.9 23.5C45.9 26.7 43.6 29.0 40.4 29.0C37.2 29.0 34.9 26.7 34.9 23.5C34.9 20.3 37.2 18.0 40.4 18.0Z",
    "M68.0 14.4C65.8 13.1 63.6 12.5 61.0 12.5C55.9 12.5 52.4 15.2 52.4 19.3C52.4 23.2 55.3 24.7 59.4 25.7L61.4 26.2C63.1 26.6 63.8 27.1 63.8 27.9C63.8 28.9 62.8 29.5 61.1 29.5C58.5 29.5 56.0 28.5 53.8 26.9C53.5 26.7 53.2 26.8 53.0 27.1L51.1 30.4C50.9 30.7 51.0 31.0 51.3 31.2C54.0 33.4 57.5 34.5 61.0 34.5C66.3 34.5 69.7 31.8 69.7 27.5C69.7 23.7 67.0 22.1 62.8 21.1L60.6 20.6C58.9 20.2 58.2 19.7 58.2 18.9C58.2 18.0 59.2 17.5 60.8 17.5C62.7 17.5 64.4 18.0 66.2 19.0C66.5 19.2 66.8 19.1 67.0 18.8L68.2 15.1C68.4 14.8 68.3 14.6 68.0 14.4Z",
    "M81.8 12.5C75.3 12.5 70.7 17.2 70.7 23.5C70.7 29.8 75.3 34.5 81.8 34.5C88.3 34.5 92.9 29.8 92.9 23.5C92.9 17.2 88.3 12.5 81.8 12.5ZM81.8 18.0C85.0 18.0 87.3 20.3 87.3 23.5C87.3 26.7 85.0 29.0 81.8 29.0C78.6 29.0 76.3 26.7 76.3 23.5C76.3 20.3 78.6 18.0 81.8 18.0Z",
    "M100.2 33.4V23.5C100.2 20.3 102.1 18.4 105.4 18.4H107.4C107.7 18.4 107.9 18.2 107.9 17.9V13.4C107.9 13.1 107.7 12.9 107.4 12.9H105.1C98.5 12.9 94.5 16.9 94.5 23.4V33.4C94.5 33.8 94.7 34.0 95.1 34.0H99.6C100.0 34.0 100.2 33.8 100.2 33.4Z",
    "M119.4 12.5C112.9 12.5 108.3 17.2 108.3 23.5C108.3 29.8 112.9 34.5 119.4 34.5C125.9 34.5 130.5 29.8 130.5 23.5C130.5 17.2 125.9 12.5 119.4 12.5ZM119.4 18.0C122.6 18.0 124.9 20.3 124.9 23.5C124.9 26.7 122.6 29.0 119.4 29.0C116.2 29.0 113.9 26.7 113.9 23.5C113.9 20.3 116.2 18.0 119.4 18.0Z",
    "M133.0 33.4V22.9C133.0 16.7 137.0 12.5 142.8 12.5C146.1 12.5 148.6 13.8 150.4 15.9C152.2 13.8 154.7 12.5 158.0 12.5C163.8 12.5 167.8 16.7 167.8 22.9V33.4C167.8 33.8 167.6 34.0 167.2 34.0H162.7C162.3 34.0 162.1 33.8 162.1 33.4V23.0C162.1 19.8 160.6 18.0 158.0 18.0C155.4 18.0 153.3 19.8 153.3 23.0V33.4C153.3 33.8 153.1 34.0 152.7 34.0H148.2C147.8 34.0 147.6 33.8 147.6 33.4V23.0C147.6 19.8 145.4 18.0 142.8 18.0C140.2 18.0 138.7 19.8 138.7 23.0V33.4C138.7 33.8 138.5 34.0 138.1 34.0H133.6C133.2 34.0 133.0 33.8 133.0 33.4Z",
]
JOSOROMA_ACENTO = "M183.6 11.7C176.8 11.7 171.9 16.5 171.9 23.1C171.9 29.6 176.8 34.0 183.6 34.0H194.6C195.0 34.0 195.2 33.8 195.2 33.4V23.1C195.2 16.5 190.3 11.7 183.6 11.7ZM183.6 17.3C187.1 17.3 189.5 19.7 189.5 23.1V28.5H183.6C180.1 28.5 177.6 26.3 177.6 23.1C177.6 19.7 180.1 17.3 183.6 17.3Z"
PLUMA = "M430 0 L430 470 C430 560 520 820 600 1010 C680 820 770 560 770 470 L770 0 Z"
GOTA = "M600 1034 C620 1066 636 1084 636 1104 A36 36 0 1 1 564 1104 C564 1084 580 1066 600 1034 Z"


def logo_josoroma(x, y, escala):
    """Logotipo Josoroma (edición 2026), en un sistema de 200 x 40 unidades."""
    cuerpo = "".join(f'<path d="{d}"/>' for d in JOSOROMA_CUERPO)
    return (f'<g transform="translate({x} {y}) scale({escala})" fill-rule="evenodd">'
            f'<g fill="var(--josoroma-primary,#c92b60)">{cuerpo}</g>'
            f'<path fill="var(--josoroma-accent,#087fa9)" d="{JOSOROMA_ACENTO}"/></g>')


def defs_pluma(pre):
    acero = "".join(parada(o, f"var(--ac{i})") for i, o in enumerate((0, .14, .3, .4, .5, .72, .9, 1)))
    return f'''<radialGradient id="{pre}papel" cx="50%" cy="38%" r="80%">{parada(0, "var(--papel0)")}{parada(1, "var(--papel1)")}</radialGradient>
<linearGradient id="{pre}acero" x1="0" y1="0" x2="1" y2="0">{acero}</linearGradient>
<linearGradient id="{pre}punta" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#000" stop-opacity="0"/><stop offset=".55" stop-color="#000" stop-opacity="0"/>
<stop offset="1" stop-color="#000" stop-opacity=".5"/></linearGradient>
<linearGradient id="{pre}anillo" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#780006"/><stop offset=".3" stop-color="#FF8A7A"/>
<stop offset=".5" stop-color="#E7000B"/><stop offset="1" stop-color="#5E0005"/></linearGradient>
<radialGradient id="{pre}tintaroja" cx=".38" cy=".3" r=".8"><stop offset="0" stop-color="#FF8A7A"/><stop offset=".4" stop-color="#E7000B"/><stop offset="1" stop-color="#780006"/></radialGradient>
<radialGradient id="{pre}charco" cx=".45" cy=".35" r=".7"><stop offset="0" stop-color="#F2473A"/><stop offset=".6" stop-color="#C8000A"/><stop offset="1" stop-color="#8A0007"/></radialGradient>
<radialGradient id="{pre}hueco" cx=".62" cy=".66" r=".7">{parada(0, "var(--papel0)")}{parada(.7, "var(--papel1)")}{parada(1, "var(--ac7)")}</radialGradient>
<filter id="{pre}lejos" x="-40%" y="-20%" width="180%" height="140%"><feGaussianBlur stdDeviation="26"/></filter>
<filter id="{pre}cerca" x="-40%" y="-80%" width="180%" height="260%"><feGaussianBlur stdDeviation="7"/></filter>
<clipPath id="{pre}forma"><path d="{PLUMA}"/></clipPath>'''


def cuerpo_pluma(pre):
    return f'''<path d="{PLUMA}" fill="url(#{pre}acero)"/>
<g clip-path="url(#{pre}forma)">
<rect x="430" y="0" width="340" height="1010" fill="url(#{pre}punta)"/>
<rect x="430" y="150" width="340" height="30" fill="url(#{pre}anillo)"/>
<rect x="430" y="148" width="340" height="2.5" fill="#000" opacity=".5"/><rect x="430" y="180" width="340" height="2.5" fill="#000" opacity=".6"/>
<path d="M452 0 L452 468 C452 552 532 800 596 968" fill="none" stroke="#FFFFFF" stroke-width="5" opacity=".2"/>
<path d="M470 470 C480 560 540 700 592 800 M730 470 C720 560 660 700 608 800" fill="none" stroke="var(--ac-graba)" stroke-width="1.6" opacity=".24"/>
<path d="M500 470 C510 540 552 640 590 716 M700 470 C690 540 648 640 610 716" fill="none" stroke="var(--ac-graba)" stroke-width="1.2" opacity=".18"/>
</g>
<line x1="600" y1="590" x2="600" y2="1004" stroke="#000" stroke-width="4.5"/>
<line x1="604.5" y1="606" x2="604.5" y2="980" stroke="#FFFFFF" stroke-width="1.4" opacity=".3"/>
<circle cx="600" cy="570" r="36" fill="url(#{pre}hueco)" stroke="#000" stroke-width="3"/>
<path d="M572 556 A32 32 0 0 1 612 540" fill="none" stroke="#000" stroke-width="7" opacity=".35" stroke-linecap="round"/>
<path d="{PLUMA}" fill="none" stroke="var(--ac-borde)" stroke-width="3"/>'''


def gota_y_charco(pre):
    return f'''<ellipse cx="596" cy="1242" rx="118" ry="24" fill="{SOMBRA}" opacity=".35" filter="url(#{pre}cerca)"/>
<g class="a charco"><ellipse cx="600" cy="1232" rx="96" ry="21" fill="url(#{pre}charco)" stroke="#5E0005" stroke-width="2"/>
<ellipse cx="572" cy="1225" rx="30" ry="5" fill="#FFFFFF" opacity=".55"/></g>
<ellipse cx="600" cy="1232" rx="96" ry="21" fill="none" stroke="{ROJO}" stroke-width="3" opacity="0" class="a onda"/>'''


CSS_PORTADA = """
.a.pluma{animation:pluma 5.2s ease-in-out infinite alternate}
.a.psombra{animation:psombra 5.2s ease-in-out infinite alternate}
.a.gota{animation:gota 4.4s linear infinite;transform-origin:600px 1034px}
.a.onda{animation:onda 4.4s ease-out infinite;transform-origin:600px 1232px}
.a.charco{animation:charco 4.4s ease-out infinite;transform-origin:600px 1232px}
@keyframes pluma{to{transform:translateY(-10px)}}
@keyframes psombra{to{transform:translate(-68px,48px);opacity:.3}}
@keyframes gota{0%,20%{transform:translateY(0) scale(1);opacity:1;animation-timing-function:cubic-bezier(0.55,0,1,0.45)}
40%{transform:translateY(150px) scale(1);opacity:1}41%{transform:translateY(150px) scale(1);opacity:0}
52%{transform:translateY(-14px) scale(.15);opacity:0}54%{transform:translateY(-14px) scale(.15);opacity:1;animation-timing-function:cubic-bezier(0.32,0.72,0,1)}
100%{transform:translateY(0) scale(1);opacity:1}}
@keyframes onda{0%,39%{transform:scale(.35);opacity:0}42%{transform:scale(.45);opacity:.9}74%,100%{transform:scale(1.7);opacity:0}}
@keyframes charco{0%,39%{transform:scale(1)}45%{transform:scale(1.09)}62%,100%{transform:scale(1)}}
@media (prefers-reduced-motion:reduce){.a{animation:none!important}}
"""


def portada():
    w, h = 1200, 1800

    def doc(modo):
        return f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="Portada: Traición Intelectual, el lenguaje como arma del poder. Por Josoroma.">
<defs>{defs_pluma("p-")}</defs>
<style>{tema(modo)}{CSS_PORTADA}</style>
<rect width="{w}" height="{h}" fill="url(#p-papel)"/>
<g class="a psombra" style="transform:translate(-58px,40px)"><path d="{PLUMA}" fill="{SOMBRA}" opacity=".42" filter="url(#p-lejos)"/></g>
{gota_y_charco("p-")}
<g class="a pluma">
{cuerpo_pluma("p-")}
</g>
<g class="a gota"><path d="{GOTA}" fill="url(#p-tintaroja)" stroke="#5E0005" stroke-width="2"/>
<ellipse cx="586" cy="1092" rx="7" ry="13" fill="#FFFFFF" opacity=".7" transform="rotate(-18 586 1092)"/></g>
<text x="90" y="1432" font-family="{SANS}" font-size="124" font-weight="700" fill="{TINTA}" letter-spacing="-3">TRAICIÓN</text>
<text x="90" y="1548" font-family="{SANS}" font-size="124" font-weight="700" fill="{TINTA}" letter-spacing="-3">INTELECTUAL</text>
<text x="94" y="1620" font-family="{SANS}" font-size="42" fill="{GRIS}">el lenguaje como arma del poder</text>
<line x1="90" y1="1676" x2="1110" y2="1676" stroke="var(--borde)" stroke-width="2"/>
<text x="94" y="1744" font-family="{MONO}" font-size="24" fill="{GRIS}">por</text>
{logo_josoroma(152, 1694, 1.6)}
<text x="1022" y="1744" font-family="{MONO}" font-size="22" fill="{GRIS}" text-anchor="end">edición de bolsillo</text>
<text x="1110" y="1744" font-family="{MONO}" font-size="22" font-weight="700" fill="var(--primario)" text-anchor="end" letter-spacing="1">2027</text>
</svg>
'''
    for modo, nombre in (("auto", "portada.svg"), ("light", "portada-light.svg"), ("dark", "portada-dark.svg")):
        (OUT / nombre).write_text(doc(modo), encoding="utf-8")


def logo():
    """Marca del libro: la pluma y la gota dentro de un cuadrado redondeado."""
    def doc(modo):
        return f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" width="512" height="512" role="img" aria-label="Traición Intelectual">
<defs>{defs_pluma("m-")}<clipPath id="m-marco"><rect x="16" y="16" width="480" height="480" rx="112"/></clipPath></defs>
<style>{tema(modo)}</style>
<rect x="16" y="16" width="480" height="480" rx="112" fill="url(#m-papel)"/>
<g clip-path="url(#m-marco)"><g transform="translate(28 -52) scale(.38)">
<path d="{PLUMA}" fill="{SOMBRA}" opacity=".45" filter="url(#m-lejos)" transform="translate(-70 44)"/>
<ellipse cx="596" cy="1242" rx="118" ry="24" fill="{SOMBRA}" opacity=".35" filter="url(#m-cerca)"/>
<ellipse cx="600" cy="1232" rx="96" ry="21" fill="url(#m-charco)" stroke="#5E0005" stroke-width="3"/>
<ellipse cx="572" cy="1225" rx="30" ry="5" fill="#FFFFFF" opacity=".55"/>
{cuerpo_pluma("m-")}
<path d="{GOTA}" fill="url(#m-tintaroja)" stroke="#5E0005" stroke-width="3"/>
<ellipse cx="586" cy="1092" rx="7" ry="13" fill="#FFFFFF" opacity=".7" transform="rotate(-18 586 1092)"/>
</g></g>
<rect x="16" y="16" width="480" height="480" rx="112" fill="none" stroke="var(--borde)" stroke-width="4"/>
</svg>
'''
    for modo, nombre in (("auto", "logo.svg"), ("light", "logo-light.svg"), ("dark", "logo-dark.svg")):
        (OUT / nombre).write_text(doc(modo), encoding="utf-8")


def josoroma():
    """Logotipo Josoroma en archivo propio, con variante clara, oscura y automática."""
    colores = {"light": (CLARO["josoroma-primary"], CLARO["josoroma-accent"]), "dark": (OSCURO["josoroma-primary"], OSCURO["josoroma-accent"])}

    def doc(modo):
        if modo == "auto":
            css = (f":root{{--josoroma-primary:{colores['light'][0]};--josoroma-accent:{colores['light'][1]}}}"
                   f"@media (prefers-color-scheme:dark){{:root{{--josoroma-primary:{colores['dark'][0]};--josoroma-accent:{colores['dark'][1]}}}}}")
        else:
            css = f":root{{--josoroma-primary:{colores[modo][0]};--josoroma-accent:{colores[modo][1]}}}"
        return f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="200" viewBox="0 0 1000 200" class="josoroma-logo author-wordmark" role="img" aria-labelledby="author-logo-title author-logo-desc">
<title id="author-logo-title">Josoroma</title>
<desc id="author-logo-desc">Logotipo Josoroma, edición 2026. Letras redondeadas, una J ascendente y una a final distintiva. Fondo transparente.</desc>
<style>{css}</style>
{logo_josoroma(0, 0, 5)}
</svg>
'''
    for modo, nombre in (("auto", "josoroma.svg"), ("light", "josoroma-light.svg"), ("dark", "josoroma-dark.svg")):
        (OUT / nombre).write_text(doc(modo), encoding="utf-8")


if __name__ == "__main__":
    portada()
    logo()
    josoroma()
    for f in (fig01, fig02, fig03, fig04, fig05, fig06, fig07, fig08, fig09, fig10, fig11, fig12, fig13):
        f()
    print(f"{len(list(OUT.glob('*.svg')))} archivos SVG en {OUT}")
