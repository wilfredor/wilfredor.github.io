# wilfredor.github.io

Página personal de Wilfredo Rodríguez (Wilfredor), fotógrafo y desarrollador de software.
Tres idiomas: español (`/`), inglés (`/en/`) y francés (`/fr/`).

## Cómo se genera

Las páginas son HTML estático generado con `python3 build.py` (sin dependencias).
No hay que editar a mano `index.html`, `en/index.html`, `fr/index.html` ni `sitemap.xml`:
se cambian los textos en `build.py` o los datos en `data/` y se vuelve a ejecutar el script.

- `data/fp_votes.tsv`: todas las fotos destacadas (sin las 5 ilustraciones SVG), en orden de índice,
  con votos a favor, votos en contra, año de la votación y la página de la candidatura cuando el
  archivo cambió de nombre o fue parte de un conjunto.
- `data/photos.json`: mediana de votos a favor por año (con el tamaño de la muestra), finalistas de la
  Imagen del Año y los pies de foto en los tres idiomas de las fotos de la galería.
- `assets/site.css` y `assets/site.js`: estilo y visor de fotos ampliadas.

Las fotos se cargan desde Wikimedia Commons con `Special:FilePath` en anchos estándar
(500, 960, 1280 y 1920 px). La mayoría están en dominio público (CC0) y algunas tienen
licencia CC BY-SA 4.0.

## Índice de votos

Para cada foto destacada se toma el resultado de su votación en
Commons:Featured picture candidates (votos a favor y en contra al cierre). El índice es
votos a favor ÷ mediana de votos a favor de las imágenes destacadas del mismo año.
La mediana sale de unas 300 candidaturas aprobadas por año (categoría
"<año> successful candidates for featured picture status"); para 2008 y de 2012 a 2014,
de todas las candidaturas aprobadas de febrero, junio y octubre en los registros mensuales.
A igual índice va primero la foto con mejor percentil dentro de su año.
Datos del 2 de diciembre de 2026.
