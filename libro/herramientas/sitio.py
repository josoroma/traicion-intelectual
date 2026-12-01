#!/usr/bin/env python3
"""Construye la página del libro (index.html, en la raíz del repositorio).

Uso:  python3 libro/herramientas/sitio.py

Lee los capítulos de libro/capitulos y las láminas de libro/img, y escribe un
solo archivo HTML sin dependencias de compilación. El aspecto sigue el tema
Luma de shadcn (claro y oscuro). Las láminas van incrustadas para que tomen
los colores del tema de la página.
"""
import html
import re
import sys
import unicodedata
from pathlib import Path

AQUI = Path(__file__).resolve().parent
LIBRO = AQUI.parent
RAIZ = LIBRO.parent
sys.path.insert(0, str(AQUI))
import figuras  # noqa: E402

REPO = "https://github.com/josoroma/traicion-intelectual"
SITIO = "https://josoroma.github.io/traicion-intelectual/"

# Tokens del tema Luma, tal como los da la guía de diseño.
TOKENS_CLARO = """--background:oklch(1 0 0);--foreground:oklch(0.145 0 0);--card:oklch(1 0 0);--card-foreground:oklch(0.145 0 0);
--popover:oklch(1 0 0);--popover-foreground:oklch(0.145 0 0);--primary:oklch(0.488 0.243 264.376);--primary-foreground:oklch(0.97 0.014 254.604);
--secondary:oklch(0.967 0.001 286.375);--secondary-foreground:oklch(0.21 0.006 285.885);--muted:oklch(0.97 0 0);--muted-foreground:oklch(0.556 0 0);
--accent:oklch(0.97 0 0);--accent-foreground:oklch(0.205 0 0);--destructive:oklch(0.577 0.245 27.325);--border:oklch(0.922 0 0);--input:oklch(0.922 0 0);
--ring:oklch(0.708 0 0);--radius:0.625rem;--sidebar:oklch(0.985 0 0);--sidebar-foreground:oklch(0.145 0 0);--sidebar-primary:oklch(0.546 0.245 262.881);
--sidebar-primary-foreground:oklch(0.97 0.014 254.604);--sidebar-accent:oklch(0.97 0 0);--sidebar-accent-foreground:oklch(0.205 0 0);
--sidebar-border:oklch(0.922 0 0);--sidebar-ring:oklch(0.708 0 0);--enlace:oklch(0.488 0.243 264.376);"""
TOKENS_OSCURO = """--background:oklch(0.145 0 0);--foreground:oklch(0.985 0 0);--card:oklch(0.205 0 0);--card-foreground:oklch(0.985 0 0);
--popover:oklch(0.205 0 0);--popover-foreground:oklch(0.985 0 0);--primary:oklch(0.424 0.199 265.638);--primary-foreground:oklch(0.97 0.014 254.604);
--secondary:oklch(0.274 0.006 286.033);--secondary-foreground:oklch(0.985 0 0);--muted:oklch(0.269 0 0);--muted-foreground:oklch(0.708 0 0);
--accent:oklch(0.269 0 0);--accent-foreground:oklch(0.985 0 0);--destructive:oklch(0.704 0.191 22.216);--border:oklch(1 0 0 / 10%);--input:oklch(1 0 0 / 15%);
--ring:oklch(0.556 0 0);--sidebar:oklch(0.205 0 0);--sidebar-foreground:oklch(0.985 0 0);--sidebar-primary:oklch(0.623 0.214 259.815);
--sidebar-primary-foreground:oklch(0.97 0.014 254.604);--sidebar-accent:oklch(0.269 0 0);--sidebar-accent-foreground:oklch(0.985 0 0);
--sidebar-border:oklch(1 0 0 / 10%);--sidebar-ring:oklch(0.556 0 0);--enlace:oklch(0.623 0.214 259.815);"""

CSS_PAGINA = """
*,*::before,*::after{box-sizing:border-box}
html{scroll-behavior:smooth;scroll-padding-top:4.5rem;-webkit-text-size-adjust:100%}
body{margin:0;background:var(--background);color:var(--foreground);font-family:Geist,Inter,ui-sans-serif,system-ui,-apple-system,"Segoe UI",sans-serif;
font-size:16px;line-height:1.6;-webkit-font-smoothing:antialiased;text-rendering:optimizeLegibility}
a{color:inherit}
:focus-visible{outline:2px solid var(--ring);outline-offset:2px;border-radius:calc(var(--radius) - 4px)}
::selection{background:var(--primary);color:var(--primary-foreground)}
.mono{font-family:"Geist Mono",ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}
.oculto{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}

.progreso{position:fixed;inset:0 0 auto 0;height:2px;z-index:60;background:transparent}
.progreso i{display:block;height:100%;width:0;background:var(--enlace)}

.barra{position:sticky;top:0;z-index:50;display:flex;align-items:center;gap:.75rem;height:3.5rem;padding:0 1rem;
background:color-mix(in oklch,var(--background) 82%,transparent);backdrop-filter:blur(10px);-webkit-backdrop-filter:blur(10px);border-bottom:1px solid var(--border)}
.marca{display:flex;align-items:center;gap:.6rem;text-decoration:none;font-weight:600;letter-spacing:-.01em;font-size:.95rem;white-space:nowrap}
.marca svg{width:28px;height:28px;display:block}
.barra .hueco{flex:1}
.boton{display:inline-flex;align-items:center;justify-content:center;gap:.45rem;height:2.25rem;padding:0 .9rem;border-radius:calc(var(--radius) - 2px);
border:1px solid transparent;font:inherit;font-size:.875rem;font-weight:500;text-decoration:none;cursor:pointer;white-space:nowrap;
transition:background-color .26s cubic-bezier(.5,0,.1,1),border-color .26s cubic-bezier(.5,0,.1,1),color .26s cubic-bezier(.5,0,.1,1)}
.boton.primario{background:var(--primary);color:var(--primary-foreground)}
.boton.primario:hover{background:color-mix(in oklch,var(--primary) 88%,var(--foreground))}
.boton.contorno{background:var(--background);border-color:var(--border);color:var(--foreground)}
.dark .boton.contorno{border-color:var(--input);background:color-mix(in oklch,var(--input) 30%,transparent)}
.boton.contorno:hover,.boton.fantasma:hover{background:var(--accent);color:var(--accent-foreground)}
.boton.fantasma{background:transparent;color:var(--foreground)}
.boton.icono{width:2.25rem;padding:0}
.boton svg{width:1rem;height:1rem}
.sol{display:none}.dark .sol{display:block}.dark .luna{display:none}
#abre-indice{display:none}

.marco{display:grid;grid-template-columns:17.5rem minmax(0,1fr)}
.lateral{position:sticky;top:3.5rem;align-self:start;height:calc(100vh - 3.5rem);overflow-y:auto;padding:1.25rem .75rem 2rem;
background:var(--sidebar);color:var(--sidebar-foreground);border-right:1px solid var(--sidebar-border)}
.lateral .grupo{margin:1.1rem .6rem .35rem;font-size:.72rem;font-weight:500;letter-spacing:.04em;text-transform:uppercase;color:var(--muted-foreground)}
.lateral .grupo:first-child{margin-top:.2rem}
.lateral a{display:flex;gap:.6rem;align-items:baseline;padding:.42rem .6rem;border-radius:calc(var(--radius) - 2px);text-decoration:none;font-size:.875rem;line-height:1.35;
color:var(--sidebar-foreground);border-left:2px solid transparent;transition:background-color .26s cubic-bezier(.5,0,.1,1)}
.lateral a:hover{background:var(--sidebar-accent);color:var(--sidebar-accent-foreground)}
.lateral a.activo{background:var(--sidebar-accent);color:var(--sidebar-accent-foreground);font-weight:500;border-left-color:var(--sidebar-primary)}
.lateral a .n{font-family:"Geist Mono",ui-monospace,monospace;font-size:.72rem;color:var(--muted-foreground);min-width:1.2rem}

main{min-width:0}
.heroe{display:grid;grid-template-columns:minmax(0,22rem) minmax(0,1fr);gap:3rem;align-items:center;max-width:64rem;margin:0 auto;padding:3.5rem 1.5rem 3rem}
.tapa{border:1px solid var(--border);border-radius:calc(var(--radius) + 6px);overflow:hidden;background:var(--card);
box-shadow:0 1px 2px rgb(0 0 0 / .05),0 24px 48px -24px rgb(0 0 0 / .28)}
.tapa svg,.lamina svg{display:block;width:100%;height:auto}
.heroe h1{margin:.9rem 0 .4rem;font-size:clamp(2.4rem,5vw,3.6rem);line-height:1.02;letter-spacing:-.04em;font-weight:700}
.heroe .sub{margin:0 0 1.4rem;font-size:1.2rem;color:var(--muted-foreground);letter-spacing:-.01em}
.heroe p.entrada{max-width:34rem;margin:0 0 1.6rem;font-size:1.02rem;line-height:1.7}
.insignias{display:flex;flex-wrap:wrap;gap:.4rem;margin:0 0 1.6rem;padding:0;list-style:none}
.insignia{display:inline-flex;align-items:center;height:1.5rem;padding:0 .6rem;border:1px solid var(--border);border-radius:999px;
font-size:.75rem;font-weight:500;color:var(--muted-foreground);background:var(--background)}
.insignia.viva{border-color:transparent;background:var(--secondary);color:var(--secondary-foreground)}
.acciones{display:flex;flex-wrap:wrap;gap:.6rem;margin-bottom:2rem}
.firma{display:flex;align-items:center;gap:.7rem;font-size:.8rem;color:var(--muted-foreground)}
.firma svg{height:26px;width:auto;display:block}

.libro{max-width:44rem;margin:0 auto;padding:0 1.5rem 4rem}
.libro p{margin:0 0 1.15rem;font-size:1.0625rem;line-height:1.78}
.libro h2.parte{margin:5rem 0 0;padding-top:2.5rem;border-top:1px solid var(--border);font-size:2rem;line-height:1.1;letter-spacing:-.035em;font-weight:700}
.libro h2.parte span{display:block;margin-bottom:.5rem;font-family:"Geist Mono",ui-monospace,monospace;font-size:.75rem;font-weight:500;letter-spacing:.08em;
text-transform:uppercase;color:var(--enlace)}
.libro .capitulo{margin:3.5rem 0 1.4rem;font-size:1.7rem;line-height:1.15;letter-spacing:-.03em;font-weight:650}
.libro .capitulo .n{display:inline-flex;align-items:center;justify-content:center;min-width:2rem;height:2rem;margin-right:.7rem;padding:0 .5rem;vertical-align:.2em;
border-radius:calc(var(--radius) - 2px);background:var(--secondary);color:var(--secondary-foreground);font-family:"Geist Mono",ui-monospace,monospace;font-size:.85rem;font-weight:500;letter-spacing:0}
.libro h4{margin:2.4rem 0 .9rem;font-size:1.12rem;letter-spacing:-.015em;font-weight:600}
.libro em{font-style:italic}
.libro ol{margin:0 0 1.3rem;padding:0;list-style:none;counter-reset:paso;border:1px solid var(--border);border-radius:var(--radius);background:var(--card);overflow:hidden}
.libro ol li{counter-increment:paso;display:flex;gap:.9rem;padding:.75rem 1rem;font-size:1rem;line-height:1.6;border-top:1px solid var(--border)}
.libro ol li:first-child{border-top:0}
.libro ol li::before{content:counter(paso);flex:none;width:1.5rem;height:1.5rem;display:inline-flex;align-items:center;justify-content:center;border-radius:999px;
background:var(--secondary);color:var(--secondary-foreground);font-family:"Geist Mono",ui-monospace,monospace;font-size:.75rem;margin-top:.12rem}
.libro blockquote{margin:0 0 1.3rem;padding:1rem 1.15rem;border:1px solid var(--border);border-left:3px solid var(--enlace);border-radius:var(--radius);background:var(--muted)}
.libro blockquote p{margin:0;font-size:1rem;line-height:1.7}
.lamina{margin:2.2rem -1.5rem;border:1px solid var(--border);border-radius:calc(var(--radius) + 4px);overflow:hidden;background:var(--card);
box-shadow:0 1px 2px rgb(0 0 0 / .05)}
.tabla{margin:1.5rem 0 2rem;border:1px solid var(--border);border-radius:var(--radius);overflow:hidden;background:var(--card)}
table{width:100%;border-collapse:collapse;font-size:.95rem}
th{padding:.65rem 1rem;text-align:left;font-weight:500;color:var(--muted-foreground);border-bottom:1px solid var(--border);font-size:.85rem}
td{padding:.65rem 1rem;vertical-align:top;border-top:1px solid var(--border);line-height:1.5}
tbody tr:first-child td{border-top:0}
tbody tr:hover{background:color-mix(in oklch,var(--muted) 55%,transparent)}
td:first-child{font-weight:500;width:42%}
.nota-hechos p{font-size:.95rem;line-height:1.7;color:var(--muted-foreground)}
.nota-hechos p:first-of-type{color:var(--foreground);font-size:1.0625rem}

.pie{border-top:1px solid var(--border);padding:2rem 1.5rem 3rem;display:flex;flex-wrap:wrap;gap:1rem 1.5rem;align-items:center;justify-content:center;
font-size:.8rem;color:var(--muted-foreground)}
.pie svg{height:24px;width:auto;display:block}
.pie a{text-decoration:underline;text-underline-offset:3px}

.lamina.quieta .a,.tapa.quieta .a{animation-play-state:paused}
@media (max-width:1180px){.lamina{margin-left:0;margin-right:0}}
@media (max-width:960px){
.marco{grid-template-columns:minmax(0,1fr)}
.lateral{position:fixed;inset:3.5rem auto 0 0;width:min(20rem,86vw);z-index:40;transform:translateX(-102%);transition:transform .35s cubic-bezier(.32,.72,0,1);height:auto}
.lateral.abierto{transform:none;box-shadow:0 24px 48px -12px rgb(0 0 0 / .35)}
#abre-indice{display:inline-flex}
.heroe{grid-template-columns:minmax(0,1fr);gap:2rem;padding-top:2rem}
.tapa{max-width:20rem;margin:0 auto}
}
@media (max-width:480px){.barra .gh{display:none}}
@media (prefers-reduced-motion:reduce){html{scroll-behavior:auto}.lateral{transition:none}}
@media print{.barra,.lateral,.progreso,.acciones{display:none}.marco{display:block}.lamina{break-inside:avoid}}
"""

JS = """
(function(){
var raiz=document.documentElement;
document.getElementById('tema').addEventListener('click',function(){
  var oscuro=!raiz.classList.contains('dark');raiz.classList.toggle('dark',oscuro);
  try{localStorage.setItem('tema',oscuro?'dark':'light')}catch(e){}
});
var lateral=document.getElementById('indice');
document.getElementById('abre-indice').addEventListener('click',function(){lateral.classList.toggle('abierto')});
lateral.addEventListener('click',function(e){if(e.target.closest('a'))lateral.classList.remove('abierto')});
var barra=document.querySelector('.progreso i');
function avance(){var h=raiz.scrollHeight-innerHeight;barra.style.width=(h>0?scrollY/h*100:0)+'%'}
addEventListener('scroll',avance,{passive:true});avance();
if(!('IntersectionObserver' in window))return;
var enlaces={};lateral.querySelectorAll('a').forEach(function(a){enlaces[a.getAttribute('href').slice(1)]=a});
var visto=new IntersectionObserver(function(es){es.forEach(function(e){if(!e.isIntersecting)return;
  Object.keys(enlaces).forEach(function(k){enlaces[k].classList.remove('activo')});
  var a=enlaces[e.target.id];if(a){a.classList.add('activo');a.scrollIntoView({block:'nearest'})}})},{rootMargin:'-15% 0px -75% 0px'});
document.querySelectorAll('[data-indice]').forEach(function(h){visto.observe(h)});
var mov=new IntersectionObserver(function(es){es.forEach(function(e){e.target.classList.toggle('quieta',!e.isIntersecting)})},{rootMargin:'120px'});
document.querySelectorAll('.lamina,.tapa').forEach(function(f){f.classList.add('quieta');mov.observe(f)});
})();
"""

ICONO_SOL = '<svg class="sol" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>'
ICONO_LUNA = '<svg class="luna" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3a6 6 0 0 0 9 9 9 9 0 1 1-9-9Z"/></svg>'
ICONO_MENU = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M4 6h16M4 12h16M4 18h10"/></svg>'

estilos_figuras = []


def incrustar(nombre, alt=None):
    """Devuelve el SVG listo para ir dentro del HTML; sus estilos pasan a la hoja de la página."""
    svg = (LIBRO / "img" / nombre).read_text(encoding="utf-8")
    svg = re.sub(r"<\?xml[^>]*\?>\s*", "", svg)
    m = re.search(r"<style>(.*?)</style>", svg, re.S)
    if m:
        css = re.sub(r"/\*tema\*/.*?/\*fin-tema\*/", "", m.group(1), flags=re.S).replace(figuras.CSS, "")
        if css.strip() and css not in estilos_figuras:
            estilos_figuras.append(css)
        svg = svg.replace(m.group(0), "")
    svg = re.sub(r'(<svg[^>]*?) width="\d+" height="\d+"', r"\1", svg, count=1)
    if alt:
        svg = re.sub(r'aria-label="[^"]*"', f'aria-label="{html.escape(alt, quote=True)}"', svg, count=1)
    return svg.strip()


def josoroma_svg():
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 200" role="img" aria-label="Josoroma">'
            + figuras.logo_josoroma(0, 0, 5) + "</svg>")


def en_linea(s):
    s = html.escape(s, quote=False)
    s = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", s)
    return re.sub(r"`([^`]+)`", r"<code>\1</code>", s)


def ancla(s):
    s = unicodedata.normalize("NFD", s.lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def convertir(texto, indice, clase_seccion=""):
    """Markdown del libro (subconjunto: títulos, párrafos, citas, listas numeradas, tablas e imágenes) a HTML."""
    salida, parrafo, cita, lista, tabla = [], [], [], [], []

    def cerrar():
        if parrafo:
            salida.append("<p>" + en_linea(" ".join(parrafo)) + "</p>")
            parrafo.clear()
        if cita:
            salida.append("<blockquote><p>" + en_linea(" ".join(cita)) + "</p></blockquote>")
            cita.clear()
        if lista:
            salida.append("<ol>" + "".join(f"<li><span>{en_linea(x)}</span></li>" for x in lista) + "</ol>")
            lista.clear()
        if tabla:
            cab, filas = tabla[0], tabla[2:]
            th = "".join(f"<th>{en_linea(c)}</th>" for c in cab)
            tr = "".join("<tr>" + "".join(f"<td>{en_linea(c)}</td>" for c in f) + "</tr>" for f in filas)
            salida.append(f'<div class="tabla"><table><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table></div>')
            tabla.clear()

    for linea in texto.splitlines():
        if not linea.strip():
            cerrar()
            continue
        img = re.match(r"!\[([^\]]*)\]\(\.\./img/([^)]+)\)", linea)
        titulo = re.match(r"(#{2,4}) (.+)", linea)
        if img:
            cerrar()
            salida.append(f'<figure class="lamina">{incrustar(img.group(2), img.group(1))}</figure>')
        elif titulo:
            cerrar()
            nivel, t = len(titulo.group(1)), titulo.group(2)
            parte = re.match(r"(\w+ parte): (.+)", t)
            cap = re.match(r"(\d+)\. (.+)", t)
            if nivel == 2 and parte:
                i = f"parte-{sum(1 for e in indice if e[0] == 'grupo') + 1}"
                indice.append(("grupo", i, f"{parte.group(1)}: {parte.group(2)}", ""))
                salida.append(f'<h2 class="parte" id="{i}"><span>{en_linea(parte.group(1))}</span>{en_linea(parte.group(2).capitalize())}</h2>')
            elif nivel == 3 and cap:
                i = f"capitulo-{cap.group(1)}"
                indice.append(("enlace", i, cap.group(2), cap.group(1)))
                salida.append(f'<h3 class="capitulo" id="{i}" data-indice><span class="n">{cap.group(1)}</span>{en_linea(cap.group(2))}</h3>')
            elif nivel == 2:
                i = ancla(t.split(":")[0])
                indice.append(("suelto", i, t, ""))
                salida.append(f'<h3 class="capitulo" id="{i}" data-indice>{en_linea(t)}</h3>')
            else:
                salida.append(f"<h4>{en_linea(t)}</h4>")
        elif linea.startswith("> "):
            cita.append(linea[2:])
        elif re.match(r"\d+\. ", linea):
            lista.append(re.sub(r"^\d+\. ", "", linea))
        elif linea.startswith("|"):
            tabla.append([c.strip() for c in linea.strip().strip("|").split("|")])
        else:
            parrafo.append(linea.strip())
    cerrar()
    cuerpo = "\n".join(salida)
    return f'<section class="{clase_seccion}">{cuerpo}</section>' if clase_seccion else cuerpo


def construir():
    indice, cuerpo, palabras = [], [], 0
    for f in sorted((LIBRO / "capitulos").glob("*.md")):
        if f.name.startswith("00-"):
            continue
        t = f.read_text(encoding="utf-8")
        palabras += len(re.sub(r"!\[[^\]]*\]\([^)]*\)", "", t).split())
        cuerpo.append(convertir(t, indice, "nota-hechos" if "nota" in f.name else ""))
    tapa = incrustar("portada.svg")
    marca = incrustar("logo.svg")
    nav, grupo_abierto = [], False
    for tipo, i, titulo, num in indice:
        if tipo == "grupo":
            nav.append(f'<div class="grupo">{html.escape(titulo)}</div>')
        elif tipo == "suelto":
            nav.append(f'<a href="#{i}">{html.escape(titulo.split(":")[0])}</a>')
        else:
            nav.append(f'<a href="#{i}"><span class="n">{num}</span><span>{html.escape(titulo)}</span></a>')
    capitulos = sum(1 for e in indice if e[0] == "enlace")
    laminas = len(list((LIBRO / "capitulos").glob("*.md"))) and sum(c.count('class="lamina"') for c in cuerpo)
    minutos = round(palabras / 220 / 5) * 5
    variables = f":root{{{TOKENS_CLARO}{figuras.variables(figuras.CLARO)}}}.dark{{{TOKENS_OSCURO}{figuras.variables(figuras.OSCURO)}}}"
    css = variables + CSS_PAGINA + figuras.CSS + "".join(estilos_figuras)
    descripcion = "Un libro de bolsillo sobre cómo quien manda cambia el nombre de lo que hace, quién le escribe las palabras y cómo se traducen."
    pagina = f"""<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Traición Intelectual: el lenguaje como arma del poder</title>
<meta name="description" content="{descripcion}">
<meta name="author" content="Josoroma">
<meta name="color-scheme" content="light dark">
<meta property="og:type" content="book">
<meta property="og:title" content="Traición Intelectual">
<meta property="og:description" content="El lenguaje como arma del poder. Por Josoroma.">
<meta property="og:url" content="{SITIO}">
<link rel="canonical" href="{SITIO}">
<link rel="icon" href="libro/img/logo.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Geist:wght@400;500;600;700&amp;family=Geist+Mono:wght@400;500;700&amp;display=swap" rel="stylesheet">
<script>(function(){{try{{var t=localStorage.getItem('tema')}}catch(e){{}}var o=t?t==='dark':matchMedia('(prefers-color-scheme: dark)').matches;document.documentElement.classList.toggle('dark',o)}})()</script>
<style>{css}</style>
</head>
<body>
<div class="progreso" aria-hidden="true"><i></i></div>
<header class="barra">
<button class="boton fantasma icono" id="abre-indice" type="button" aria-label="Abrir el índice">{ICONO_MENU}</button>
<a class="marca" href="#inicio">{marca}<span>Traición Intelectual</span></a>
<span class="hueco"></span>
<a class="boton fantasma gh" href="{REPO}">GitHub</a>
<button class="boton contorno icono" id="tema" type="button" aria-label="Cambiar entre tema claro y oscuro">{ICONO_SOL}{ICONO_LUNA}</button>
</header>
<div class="marco">
<nav class="lateral" id="indice" aria-label="Índice">
{"".join(nav)}
</nav>
<main>
<section class="heroe" id="inicio">
<div class="tapa">{tapa}</div>
<div>
<ul class="insignias"><li class="insignia viva">Libro de bolsillo</li><li class="insignia">2027</li></ul>
<h1>Traición Intelectual</h1>
<p class="sub">El lenguaje como arma del poder</p>
<p class="entrada">En 1573 Felipe II prohibió por ordenanza la palabra «conquista» y puso en su lugar «pacificación». Este libro trata de ese gesto: quién redacta las palabras de quien manda, con qué técnicas, y cómo se traducen de vuelta.</p>
<ul class="insignias"><li class="insignia">{capitulos} capítulos</li><li class="insignia">{laminas} láminas animadas</li><li class="insignia">unos {minutos} minutos de lectura</li></ul>
<div class="acciones"><a class="boton primario" href="#prologo">Empezar a leer</a><a class="boton contorno" href="{REPO}">Ver el repositorio</a></div>
<div class="firma"><span class="mono">por</span>{josoroma_svg()}</div>
</div>
</section>
<article class="libro">
{chr(10).join(cuerpo)}
</article>
<footer class="pie"><span>Traición Intelectual · 2027</span><span class="firma"><span class="mono">por</span>{josoroma_svg()}</span><a href="{REPO}">Código y texto en GitHub</a></footer>
</main>
</div>
<script>{JS}</script>
</body>
</html>
"""
    (RAIZ / "index.html").write_text(pagina, encoding="utf-8")
    (RAIZ / ".nojekyll").write_text("", encoding="utf-8")
    print(f"index.html: {len(pagina) // 1024} KB, {capitulos} capítulos, {laminas} láminas, {palabras} palabras")


if __name__ == "__main__":
    construir()
