# wilfredor.github.io

Página personal de Wilfredo Rodríguez (Wilfredor), desarrollador de software y fotógrafo.
Tres idiomas: español (`/`), inglés (`/en/`) y francés (`/fr/`).

## Secciones

- **Desarrollo**: experiencia, tecnologías y formación.
- **Proyectos**: las herramientas para Wikimedia Commons, los proyectos personales, las
  contribuciones a otros proyectos y los proyectos anteriores.
- **Fotografía**: las fotos destacadas más votadas según su época, la lista completa,
  exposiciones y prensa.
- **Trayectoria** y **Contacto**.

Al imprimir la página (o guardarla en PDF) salen la presentación, la experiencia y los
proyectos, sin la galería ni los menús.

## Cómo se genera

Las páginas son HTML estático generado con `python3 build.py` (sin dependencias).
No hay que editar a mano `index.html`, `en/index.html`, `fr/index.html` ni `sitemap.xml`:
se cambian los textos en `build.py` o los datos en `data/` y se vuelve a ejecutar el script.
El script se niega a escribir las páginas si el texto visible tiene rayas (— o –), algo que
parezca una dirección de correo o un enlace interno sin destino.

- `build.py`, diccionario `T`: todos los textos en los tres idiomas.
- `build.py`, `JOB_TAGS`, `SCRIPTS`, `PROJECTS` y `OLD`: lo que no cambia entre idiomas en la parte
  de desarrollo (tecnologías de cada puesto, scripts de Commons, tarjetas de proyectos y proyectos
  anteriores).
- `data/fp_votes.tsv`: todas las fotos destacadas (sin las 5 ilustraciones SVG), en orden de índice,
  con votos a favor, votos en contra, año de la votación y la página de la candidatura cuando el
  archivo cambió de nombre o fue parte de un conjunto.
- `data/photos.json`: mediana de votos a favor por año (con el tamaño de la muestra), finalistas de la
  Imagen del Año y los pies de foto en los tres idiomas de las fotos de la galería.
- `assets/site.css` y `assets/site.js`: estilo, visor de fotos ampliadas y el menú que marca la
  sección que se está leyendo.

Las fotos se cargan desde Wikimedia Commons con `Special:FilePath` en anchos estándar
(500, 960, 1280 y 1920 px). La mayoría están en dominio público (CC0) y algunas tienen
licencia CC BY-SA 4.0.

## Cifras de desarrollo

Contadas el 2 de diciembre de 2026:

- 47 usuarios de Commons, además del autor, cargan al menos uno de los scripts: búsqueda
  `insource:"Wilfredor/<script>"` en las páginas `.js` del espacio Usuario, revisando que la línea
  no esté comentada. 28 de ellos cargan `commons-batch-uploader`.
- Unas 64 000 líneas en `src/` de commons-scripts y 1363 grupos de pruebas en sus 11 suites
  (`npm test`).

## Índice de votos

Para cada foto destacada se toma el resultado de su votación en
Commons:Featured picture candidates (votos a favor y en contra al cierre). El índice es
votos a favor ÷ mediana de votos a favor de las imágenes destacadas del mismo año.
La mediana sale de unas 300 candidaturas aprobadas por año (categoría
"<año> successful candidates for featured picture status"); para 2008 y de 2012 a 2014,
de todas las candidaturas aprobadas de febrero, junio y octubre en los registros mensuales.
A igual índice va primero la foto con mejor percentil dentro de su año.
Datos del 2 de diciembre de 2026.
