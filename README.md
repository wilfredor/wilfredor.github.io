# wilfredor.github.io

Página personal de Wilfredo Rodríguez (Wilfredor), desarrollador de software y fotógrafo,
en español, inglés, francés y portugués.

## Páginas

| Página | Español | Inglés | Francés | Portugués |
| --- | --- | --- | --- | --- |
| Desarrollo (principal) | `/` | `/en/` | `/fr/` | `/pt/` |
| Fotografía | `/fotografia/` | `/en/photography/` | `/fr/photographie/` | `/pt/fotografia/` |
| Galerías | `/fotografia/ciudades/` | `/en/photography/cities/` | `/fr/photographie/villes/` | `/pt/fotografia/cidades/` |

Las nueve galerías están debajo de la página de fotografía de cada idioma:

| Galería | Español | Inglés | Francés | Portugués |
| --- | --- | --- | --- | --- |
| Ciudades | `ciudades` | `cities` | `villes` | `cidades` |
| De noche | `noche` | `night` | `nuit` | `noite` |
| Interiores | `interiores` | `interiors` | `interieurs` | `interiores` |
| Personas | `personas` | `people` | `personnes` | `pessoas` |
| Naturaleza | `naturaleza` | `nature` | `nature` | `natureza` |
| Paisajes | `paisajes` | `landscapes` | `paysages` | `paisagens` |
| Esculturas | `esculturas` | `sculpture` | `sculptures` | `esculturas` |
| Pinturas | `pinturas` | `paintings` | `peintures` | `pinturas` |
| Objetos y comida | `objetos` | `objects` | `objets` | `objetos` |

La página principal es la profesional: experiencia, tecnologías, formación, proyectos y
contacto. Al imprimirla, o guardarla en PDF, sale como un currículum sin el menú.

La página de fotografía empieza con las nueve galerías, cada una con una foto y su nombre, que
llevan a su propia página. Siguen las cinco finalistas de la Imagen del Año, la presentación,
las exposiciones, la prensa y la trayectoria. Las galerías tienen 251 de mis imágenes destacadas
de Commons, cada una en una sola galería y las más fuertes primero; quedan fuera los dibujos, los
mapas y la tabla periódica. Cada pie de foto dice qué es, dónde y en qué año se tomó; las
pinturas no llevan año, porque se leería como el de la obra. Cada foto se abre en grande al
hacer clic, con enlaces para descargarla en 1280, 1920 y 3840 px (solo los anchos menores que
el original, porque Commons no hace miniaturas más grandes) y el archivo original con su tamaño
y su peso. Las flechas del visor recorren las fotos de la misma galería.

## Diseño

- Página principal: sigue la del sitio de Jon Barron
  ([jonbarron_website](https://github.com/jonbarron/jonbarron_website)), que su autor ofrece para
  que cualquiera la reutilice: columna centrada, nombre y presentación junto a una foto redonda,
  enlaces separados por barras y secciones hechas de filas con las fechas a la izquierda. Usa los
  mismos tamaños de letra y colores, y no carga fuentes externas (Lato solo si está instalada).
  Estilo en `assets/site.css`.
- Página de fotografía: toma el aspecto de las páginas Selected Works del sitio de Steve McCurry
  (stevemccurry.com): el nombre a la izquierda y un menú pequeño en mayúsculas a la derecha, un
  título grande y fino junto a su texto, y las fotos grandes en dos columnas con un pie corto debajo.
  Cada foto va a la columna más corta, así las dos terminan casi a la misma altura; en el móvil se ve
  una sola columna en el orden original. Al hacer clic en una foto se abre en grande con los enlaces
  de descarga. Como en los sitios de Steve McCurry, Michael Kenna, Edward Burtynsky o Nadav Kander,
  la página de fotografía empieza con las galerías (una foto recortada a 3:2 con el nombre debajo,
  tres por fila) y cada galería tiene su propia página; cada pie dice el lugar y el año, y la
  biografía, las exposiciones y la prensa van al final. Estilo en `assets/photo.css`.

## Cómo se genera

Las páginas son HTML estático generado con `python3 build.py` (sin dependencias).
No hay que editar a mano los `index.html` ni `sitemap.xml`. Se cambian los textos en
`build.py` o los datos en `data/` y se vuelve a ejecutar el script. El script se niega a
escribir las páginas si el texto visible tiene rayas (— o –), puntos medios (·), algo que
parezca una dirección de correo o un enlace interno sin destino.

- `build.py`, diccionarios `T` y `EXTRA`: todos los textos en los cuatro idiomas, separados en `home` y `photo`.
- `build.py`, `JOB_TECH`, `SCRIPTS`, `PROJECTS` y `OLD`: lo que no cambia entre idiomas en la
  parte de desarrollo.
- `data/photos.json`: las cinco finalistas de la Imagen del Año, las galerías (su clave, la foto
  de su tarjeta y sus fotos en orden) y, para cada foto, su ancho, alto y peso en bytes, su
  licencia, el año en que se tomó (según la página del archivo en Commons o, si esa fecha es la de
  la obra fotografiada, según los datos EXIF) y los pies de foto en los cuatro idiomas. El script
  se niega a escribir las páginas si una foto no tiene pies o año, si está en dos galerías o si
  sobra o falta alguna. Las direcciones de las galerías están en `GAL_SLUG`, en `build.py`.
- `assets/site.css`, `assets/photo.css` y `assets/site.js`: estilos de la página principal y de
  las de fotografía, y visor de fotos con los enlaces de descarga.

Las fotos se cargan directamente desde `upload.wikimedia.org`. Las direcciones se calculan como
lo hace MediaWiki, con el MD5 del nombre del archivo (miniaturas de 500, 960, 1280, 1920 y
3840 px; las de un SVG son PNG). Los enlaces de descarga llevan `?download`, que hace que los
servidores de Wikimedia envíen el archivo como adjunto. Si el visor pide un ancho que el original
no alcanza, usa el original (`data-w`). La mayoría de las fotos están en dominio público (CC0, y
las reproducciones de pinturas antiguas) y las demás tienen licencia CC BY-SA (4.0, 3.0 o 2.0).

## Cifras

- QICvote: según `Special:GadgetUsage` de Commons (caché del 1 de diciembre de 2026), 2178
  cuentas lo tienen activado y 438 de ellas estuvieron activas en los últimos 30 días. La página
  dice "más de 2000". El gadget lo creó Wilfredor el 21 de abril de 2018.
- Imágenes destacadas (257): conteo del 3 de diciembre de 2026 en la categoría Featured pictures by
  User:Wilfredor, a la que enlaza la página. Ese día se añadieron a la categoría las diez que faltaban,
  así que están todas. De calidad (1823) y valiosas (102): conteo del 2 de diciembre de 2026.
