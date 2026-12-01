<p align="center">
  <a href="https://josoroma.github.io/traicion-intelectual/">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="libro/img/portada-dark.svg">
      <img src="libro/img/portada-light.svg" alt="Portada de Traición Intelectual: una pluma de acero de la que cae una gota roja. Por Josoroma." width="340">
    </picture>
  </a>
</p>

<h1 align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="libro/img/logo-dark.svg">
    <img src="libro/img/logo-light.svg" alt="" width="44" align="center">
  </picture>
  Traición Intelectual
</h1>

<p align="center"><strong>El lenguaje como arma del poder.</strong></p>

<p align="center">
  <a href="https://josoroma.github.io/traicion-intelectual/"><strong>Leer el libro →</strong></a>
  ·
  <a href="libro/Traicion-Intelectual.md">Leerlo en Markdown</a>
</p>

<p align="center">
  por<br>
  <a href="https://github.com/josoroma">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="libro/img/josoroma-dark.svg">
      <img src="libro/img/josoroma-light.svg" alt="Josoroma" width="190">
    </picture>
  </a>
</p>

## De qué trata

En 1573 Felipe II prohibió por ordenanza la palabra «conquista» y puso en su lugar «pacificación». Las expediciones siguieron saliendo con soldados.

Este libro de bolsillo trata de ese gesto. Explica por qué quien manda necesita palabras, quién se las escribe y a cambio de qué, con qué técnicas se fabrican y cómo se traducen de vuelta a lenguaje llano. Lo que cuenta con fecha se puede comprobar: la nota final da el documento de cada hecho.

13 capítulos · unas 13.700 palabras · 13 láminas animadas

## Contenido

Prólogo: una palabra prohibida en 1573

Primera parte: el pacto

1. Por qué el poder necesita palabras
2. El trono y la pluma
3. La escuela, o el público cautivo

Segunda parte: el arsenal

4. El eufemismo
5. La palabra robada
6. El sujeto ausente
7. La etiqueta
8. La bata blanca
9. La emergencia permanente

Tercera parte: lo que cambió

10. Prohibir y ahogar
11. La máquina que escribe

Cuarta parte: la defensa

12. Traducir
13. El letrado que no se alquila

Al final, un pequeño diccionario de traducción y la nota sobre los hechos.

## Láminas

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="libro/img/fig-02-pedestal-dark.svg">
    <img src="libro/img/fig-02-pedestal-light.svg" alt="Un bloque, el mando, apoyado sobre una pila de hojas; una de ellas, roja, se desliza hacia fuera." width="32%">
  </picture>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="libro/img/fig-07-etiqueta-dark.svg">
    <img src="libro/img/fig-07-etiqueta-light.svg" alt="Una pila de hojas escritas, y la misma pila tapada por una banda roja en la que se lee «-ISTA»." width="32%">
  </picture>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="libro/img/fig-11-maquina-dark.svg">
    <img src="libro/img/fig-11-maquina-light.svg" alt="Una cinta lleva piezas distintas hasta una caja; por el otro lado salen barras rojas idénticas." width="32%">
  </picture>
</p>

La portada y las láminas son SVG isométricos con animación CSS, sin scripts. Siguen el tema claro u oscuro de quien las mira y se quedan quietas si el sistema pide menos movimiento.

## Diseño

La página del libro usa los tokens del tema Luma de shadcn, en claro y en oscuro: fondos neutros, primario azul, radio de 0,625 rem y barra lateral para el índice. Las láminas van incrustadas en la página y toman sus colores del mismo tema.

## Construir

Requiere Python 3 y nada más.

```sh
python3 libro/herramientas/figuras.py   # portada, logos y láminas, en libro/img/
sh libro/herramientas/armar.sh          # el libro en un solo Markdown
python3 libro/herramientas/sitio.py     # index.html, la página que publica GitHub Pages
```

## Estructura

```text
index.html                    página del libro
libro/Traicion-Intelectual.md libro completo en un archivo
libro/capitulos/              un archivo por capítulo
libro/img/                    portada, logos y láminas en SVG
libro/herramientas/           generadores
```
