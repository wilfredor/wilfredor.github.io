#!/usr/bin/env python3
"""Build the static pages of wilfredor.github.io in Spanish, English, French and Portuguese.

Each language has the main page, about my work as a developer, the photography page,
with the galleries, the Picture of the Year finalists and my biography, and one page
for each gallery.

Data:
  data/photos.json    the Picture of the Year finalists, the galleries (their photos in
                      order and the photo on each gallery's card), and the size, license,
                      year and captions of each photo shown
  The development part lives in this file: JOB_TECH, SCRIPTS, PROJECTS and OLD hold
  what is the same in every language, T holds the texts.

Run:  python3 build.py
Writes index.html, fotografia/index.html and fotografia/<gallery>/index.html, the same
under en/ (photography/), fr/ (photographie/) and pt/ (fotografia/), and sitemap.xml.
"""
import hashlib
import html
import json
import re
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent
SITE = "https://wilfredor.github.io/"
C = "https://commons.wikimedia.org/wiki/"
UP = "https://upload.wikimedia.org/wikipedia/commons/"
GH = "https://github.com/wilfredor/"
NB = " "    # no-break space
NNB = " "   # narrow no-break space (thousands)

PAGES = {
    "es": {"home": "", "photo": "fotografia/"},
    "en": {"home": "en/", "photo": "en/photography/"},
    "fr": {"home": "fr/", "photo": "fr/photographie/"},
    "pt": {"home": "pt/", "photo": "pt/fotografia/"},
}
# Address of each gallery page, under the photography page of each language.
GAL_SLUG = {
    "es": {"cities": "ciudades", "night": "noche", "interiors": "interiores", "people": "personas", "nature": "naturaleza",
           "landscapes": "paisajes", "sculpture": "esculturas", "paintings": "pinturas", "objects": "objetos"},
    "en": {"cities": "cities", "night": "night", "interiors": "interiors", "people": "people", "nature": "nature",
           "landscapes": "landscapes", "sculpture": "sculpture", "paintings": "paintings", "objects": "objects"},
    "fr": {"cities": "villes", "night": "nuit", "interiors": "interieurs", "people": "personnes", "nature": "nature",
           "landscapes": "paysages", "sculpture": "sculptures", "paintings": "peintures", "objects": "objets"},
    "pt": {"cities": "cidades", "night": "noite", "interiors": "interiores", "people": "pessoas", "nature": "natureza",
           "landscapes": "paisagens", "sculpture": "esculturas", "paintings": "pinturas", "objects": "objetos"},
}
LOCALE = {"es": "es_ES", "en": "en_US", "fr": "fr_CA", "pt": "pt_BR"}
TAG = {"es": "es", "en": "en", "fr": "fr", "pt": "pt-BR"}   # html lang and hreflang


def esc(s):
    return html.escape(s, quote=True)


def wiki(title):
    return C + quote(title.replace(" ", "_"), safe="/:,()'!*~._-")


def filepath(name, width=None):
    url = C + "Special:FilePath/" + quote(name.replace(" ", "_"), safe=",()'!*~._-")
    return url + (f"?width={width}" if width else "")


def media(name):
    """URL of the original file and of its thumbnails ({w} stands for the width), as MediaWiki builds them."""
    n = name.replace(" ", "_")
    h = hashlib.md5(n.encode("utf-8")).hexdigest()
    enc = quote(n, safe="")
    base = f"{h[0]}/{h[:2]}/{enc}"
    png = ".png" if n.lower().endswith(".svg") else ""
    return UP + base, UP + "thumb/" + base + "/{w}px-" + enc + png


def rich(s):
    """Escape a caption and turn *text* into italics."""
    return re.sub(r"\*(.+?)\*", r"<i>\1</i>", esc(s))


def plain(s):
    return s.replace("*", "")


def num(n, lang):
    if lang == "en":
        return f"{n:,}"
    if lang == "pt":
        return f"{n:,}".replace(",", ".")
    if lang == "es" and n < 10000:
        return str(n)
    return f"{n:,}".replace(",", NNB)


def dec(x, lang, digits=2):
    s = f"{x:.{digits}f}"
    return s if lang == "en" else s.replace(".", ",")


def size_text(b, lang):
    mb, kb = ("Mo", "Ko") if lang == "fr" else ("MB", "KB")
    m = b / 1048576
    if m >= 10:
        return f"{round(m)}{NB}{mb}"
    if m >= 1:
        return f"{dec(m, lang, 1)}{NB}{mb}"
    return f"{round(b / 1024)}{NB}{kb}"


def asset(name):
    """Address of a file in assets/ with a short hash of its content, so a browser that
    kept an older copy fetches the new one as soon as the file changes."""
    digest = hashlib.md5((ROOT / "assets" / name).read_bytes()).hexdigest()[:8]
    return f"/assets/{name}?v={digest}"


# ---------------------------------------------------------------- data
DATA = json.loads((ROOT / "data/photos.json").read_text(encoding="utf-8"))
POTY = DATA["poty"]
CAP = DATA["captions"]
# The galleries hold my featured pictures by subject, the strongest first. A photo is in
# one gallery only; a finalist is also shown on the photography page. Each photo needs its
# captions and the year it was taken (null when a year would be read as the date of the
# work shown, as for the paintings).
GALLERIES = DATA["galleries"]
IN_GALLERIES = [f for g in GALLERIES for f in g["files"]]
missing = [f for f in list(POTY) + IN_GALLERIES if f not in CAP or "year" not in CAP[f]]
if missing:
    raise SystemExit("missing captions or year: " + "; ".join(missing))
if len(IN_GALLERIES) != len(set(IN_GALLERIES)) or set(POTY) | set(IN_GALLERIES) != set(CAP):
    raise SystemExit("each photo with captions must be a finalist or in exactly one gallery")
if any(g["cover"] not in g["files"] for g in GALLERIES) or [g["key"] for g in GALLERIES] != list(GAL_SLUG["es"]):
    raise SystemExit("each gallery needs a cover from its own photos and an address in GAL_SLUG")

N_FP, N_QI, N_VI = 246, 1823, 102
# QICvote on Special:GadgetUsage (cache of 1 December 2026): 2,178 accounts have it on, 438 of them active.
N_QICVOTE = 2000

# ---------------------------------------------------------------- links
L = {
    "user": wiki("User:Wilfredor"),
    "talk": wiki("User talk:Wilfredor"),
    "fp": wiki("Category:Featured pictures by User:Wilfredor"),
    "qi": wiki("Category:Quality images by Wilfredor"),
    "vi": wiki("Category:Valued images by Wilfredor"),
    "poty": wiki("Category:Pictures of the Year (finalist) by Wilfredor"),
    "creator": wiki("Creator:Wilfredo Rafael Rodriguez Hernandez"),
    "mop": wiki("Commons:Meet our photographers"),
    "wcf": wiki("Category:Photos par Wilfredor - WikiConvention francophone 2024"),
    "wikidata": "https://www.wikidata.org/wiki/Q115464159",
    "flickr": "https://www.flickr.com/people/71178535@N00/",
    "500px": "https://500px.com/p/wilfredor",
    "youtube": "https://www.youtube.com/@wilfredor",
    "instagram": "https://www.instagram.com/wilfredor2/",
    "facebook": "https://www.facebook.com/wilfredo.rrh",
    "github": "https://github.com/wilfredor",
    "gitlab": "https://gitlab.wikimedia.org/wilfredor2/commons-scripts",
    "gitlab_user": "https://gitlab.wikimedia.org/wilfredor2",
    "linkedin": "https://www.linkedin.com/in/wilfredorr/",
    "blog": "https://wilfredor.blogspot.com/",
    "wmf2017": "https://wikimediafoundation.org/news/2017/06/22/wilfredo-rodriguez/",
    "wp20": "https://wikimediafoundation.org/wikipedia20/",
    "story": "https://wikimediafoundation.org/story/wilfredo-rodriguez/",
    "estimulo": "https://elestimulo.com/tecnologia/2021-01-18/wikipedia-datos-20-anos-enciclopedia-virtual/",
    "kiwix": "https://www.kiwix.org/",
    "v2c": "https://github.com/toolforge/video2commons",
    "v2c_pr": "https://github.com/toolforge/video2commons/pull/466",
    "fpcbot": "https://github.com/Zitrax/FPCBot",
    "fpcbot_pr": "https://github.com/Zitrax/FPCBot/pull/48",
    "toolbox": GH + "commons-toolbox",
    "translator": GH + "wiki-script-translator",
    "familybook": GH + "familybook",
    "familybook_cli": GH + "familybook-cli",
    "m1": GH + "m1-kernel",
    "m1sleep": GH + "apple-m1-deep-sleep-blocked",
    "testvoc": SITE + "testvocacion/",
    "testvoc_code": GH + "testvocacion",
    "site_code": GH + "wilfredor.github.io",
    "barron": "https://github.com/jonbarron/jonbarron_website",
    "ramq": "https://www.ramq.gouv.qc.ca/",
    "qic_es": wiki("Help:Gadget-QICvote/es"),
    "qic_en": wiki("Help:Gadget-QICvote"),
    "qic_fr": wiki("Help:Gadget-QICvote/fr"),
}
PORTRAIT = filepath("User Wilfredor at Sao Paulo Zoo.tif", 500)
OG_IMAGE = filepath("Parc publique du Bois-de-Coulonge, Quebec ville, Canada.jpg", 1280)
SAME_AS = [L["wikidata"], L["user"], L["creator"], L["github"], L["gitlab_user"], L["linkedin"],
           L["flickr"], L["500px"], L["youtube"], L["instagram"], L["facebook"], L["blog"]]
LICENSES = {"Public domain": {"es": "dominio público", "en": "public domain", "fr": "domaine public", "pt": "domínio público"}}


def a(key, text):
    return f'<a href="{esc(L[key])}">{text}</a>'


def to_page(lang, kind, text):
    return f'<a href="/{PAGES[lang][kind]}">{text}</a>'


# ---------------------------------------------------------------- development data
# Technologies of each job, in the order of T[lang]["home"]["jobs"]; empty when not known.
JOB_TECH = ["C#, .NET, TypeScript, REST, Docker, Azure DevOps", ".NET, C#", "", "C#, JavaScript, PHP, SQL"]
# The Commons user scripts, most used first; each has a documentation page User:Wilfredor/<name>.
SCRIPTS = [
    "commons-batch-uploader", "fpc-voter", "fpc-archiver", "commons-nominator",
    "commons-listfiles-editor", "commons-promotion-filer", "commons-licence-conflicts",
    "commons-sdc-coords", "commons-subcat-overlap", "commons-social", "webamp",
]
# key, name (None: from T[lang]["home"]["pname"]), link key, years, technologies
PROJECTS = [
    ("familybook", "FamilyBook", "familybook", (2026,), "Rust, GPUI, SQLite"),
    ("m1", "m1-kernel", "m1", (2026,), "Linux, ARM64, Shell, Python"),
    ("toolbox", "commons-toolbox", "toolbox", (2020, 2025), "Python, MediaWiki, EXIF"),
    ("translator", "wiki-script-translator", "translator", (2025,), "JavaScript, MediaWiki"),
    ("testvoc", None, "testvoc", (2016, 2025), "HTML, CSS, JavaScript"),
]
# Earlier projects: key, year, repository, technologies.
OLD = [
    ("medical", 2005, "medical_records", "PHP, MySQL"),
    ("mimedico", 2005, "mimedico", "PHP, MySQL"),
    ("invaders", 2013, "spaceinvaders", "TypeScript, canvas"),
    ("checkin", 2015, "checkinadmin", "C++, Qt, MySQL"),
    ("usb", 2015, "USB_blacklist", "C#"),
    ("multilogin", 2016, "multilogin", "Java, Spring"),
    ("base64", 2016, "bytesToBase64", "C#"),
    ("mame", 2025, "mame_thumb_downloader", "Python"),
    ("retro", 2026, "retro-explorer", "C#, WinForms"),
]

# ---------------------------------------------------------------- texts
T = {
    "es": {
        "nav": ("Desarrollo", "Fotografía"),
        "nav_label": "Páginas",
        "lang_label": "Idioma",
        "skip": "Saltar al contenido",
        "home": {
            "title": "Wilfredo Rodríguez (Wilfredor), desarrollador de software",
            "desc": "Desarrollador de software en la ciudad de Quebec. Trabajo con C#, .NET y TypeScript. Experiencia, proyectos y herramientas para Wikimedia Commons.",
            "sub": "Desarrollador de software en la ciudad de Quebec",
            "portrait_alt": "Wilfredo Rodríguez en el Zoológico de São Paulo",
            "intro": [
                "Soy desarrollador de software desde 2005 y trabajo desde 2021 en la Régie de l'assurance maladie du Québec (RAMQ), el seguro de salud público de Quebec. Ahí hago aplicaciones web con C#, .NET y TypeScript.",
                "Nací en Guatire, Venezuela. Viví en Maracaibo y en São Paulo, y desde 2017 vivo en la ciudad de Quebec. Tengo la triple nacionalidad venezolana, brasileña y canadiense. Hablo español, francés, inglés y portugués.",
                "Fuera del trabajo escribo herramientas para Wikimedia Commons y tomo fotos. Las fotos tienen " + to_page("es", "photo", "su propia página") + ".",
            ],
            "exp_h": "Experiencia",
            "jobs": [
                ("Desde 2021", "Desarrollador de software", "Régie de l'assurance maladie du Québec (RAMQ)",
                 "Trabajo en la plataforma del seguro de salud público, que cubre a 8,3 millones de personas. Me ocupo de funcionalidades completas, desde la primera conversación con el equipo de producto hasta la puesta en producción. Eso incluye el modelo de datos, la API REST en C# y .NET, la interfaz en TypeScript y las pruebas automatizadas. También integro servicios externos de la red de salud."),
                ("2017 a 2021", "Analista desarrollador, consultor", "Systematix",
                 f"Trabajé para la RAMQ y el Ministerio de Salud de Quebec. Hice evolucionar y modernicé sistemas web administrativos en .NET, con pruebas unitarias y documentación técnica. También trabajé en RSIPA, la plataforma clínica del ministerio, que usan día y noche más de {num(20000, 'es')} profesionales de la salud."),
                ("2016 a 2017", "Desarrollador web sénior, consultor", "Ford Motor Company",
                 f"Trabajé en la modernización del sistema de gestión de flotas, que usan más de {num(8000, 'es')} clientes. Hice la interfaz web, los servicios y la mensajería asíncrona entre los componentes. Los datos llegaban de equipos instalados en los vehículos."),
                ("2005 a 2016", "Puestos anteriores", "Fenyx do Brasil, Home Doctor, ENELVEN (hoy CORPOELEC), Musipan, Carritel y Sigo",
                 f"Trabajé, entre otros proyectos, en un sistema de análisis de riesgo financiero para {num(10000, 'es')} clientes, una plataforma de atención médica a domicilio, el sistema nacional de licitaciones y la facturación de la empresa eléctrica de Venezuela, que tiene 10 millones de clientes. También hice portales web y sistemas internos."),
            ],
            "skills_h": "Tecnologías",
            "skills": [
                ("Lenguajes", "C#, TypeScript, JavaScript, SQL, Python, Rust, PHP, Java, C++"),
                ("Web y servicios", ".NET, API REST, Angular, React, Node.js"),
                ("Bases de datos", "SQL Server, Oracle, PostgreSQL, MySQL, SQLite, MongoDB, Redis"),
                ("Entrega", "Docker, Kubernetes, Azure, Azure DevOps, Git, Linux"),
                ("Métodos", "pruebas automatizadas, revisión de código, Agile, Kanban"),
            ],
            "edu_h": "Formación",
            "edu": "Licenciatura en Informática en la Universidad de Oriente, Venezuela, en 2005. Me gradué con el segundo mejor promedio de mi promoción.",
            "proj_h": "Proyectos",
            "tools_h": "Herramientas para Wikimedia Commons",
            "tools": [
                "En 2018 escribí " + a("qic_es", "QICvote") + f", el gadget de Commons para revisar las candidaturas a imagen de calidad. Hoy lo tienen activado más de {num(N_QICVOTE, 'es')} cuentas.",
                "Más recientemente escribí estos scripts de usuario para Commons. Funcionan en el navegador, solo se comunican con la API de Wikimedia y no tienen dependencias. El código y la documentación están en " + a("gitlab", "el GitLab de Wikimedia") + ".",
            ],
            "scripts": {
                "commons-batch-uploader": "Describe un lote de fotos y lo sube en segundo plano, con una cola que sobrevive si recargas la página.",
                "fpc-voter": "Muestra los datos de la cámara y de calidad mientras lees una candidatura a imagen destacada.",
                "fpc-archiver": "Cierra y archiva las candidaturas a imagen destacada, que a mano son once ediciones en siete páginas.",
                "commons-nominator": "Propone una foto como imagen destacada, de calidad o valiosa desde su propia página.",
                "commons-listfiles-editor": "Renombra, describe y categoriza archivos desde la lista de tus subidas.",
                "commons-promotion-filer": "Pone tus fotos premiadas en tus propias categorías, a partir de los avisos de los bots.",
                "commons-licence-conflicts": "Avisa cuando algo en la página de un archivo contradice su licencia.",
                "commons-sdc-coords": "Compara las coordenadas del texto de la página con las de los datos estructurados.",
                "commons-subcat-overlap": "Muestra qué archivos de una categoría ya están en alguna de sus subcategorías.",
                "commons-social": "Presenta las discusiones y los avisos de la comunidad como una red social.",
                "webamp": "El reproductor Webamp dentro de Commons, para escuchar archivos y categorías de audio.",
            },
            "other_h": "Otros proyectos",
            "proj": {
                "familybook": "Aplicación de escritorio para genealogía, para macOS, Windows y Linux. Funciona sin conexión y guarda todo en un solo archivo. Tiene un árbol con varios diseños, sincronización opcional con FamilySearch, análisis de coincidencias de ADN, un mapa de lugares y exportación a PDF. Antes había escrito " + a("familybook_cli", "familybook-cli") + ", que arma un libro de la familia en PDF a partir de FamilySearch.",
                "m1": "Un kernel de Linux más liviano para el Apple M1 con Fedora Asahi Remix, publicado como paquete RPM. Lo acompaña " + a("m1sleep", "una investigación sobre la suspensión profunda del M1") + ", que concluye que no se puede lograr desde m1n1 porque un cortafuegos del hardware, programado antes del arranque, rechaza las escrituras necesarias.",
                "toolbox": "Herramientas de línea de comandos para mantener archivos en Commons. Añaden o quitan la geolocalización en el EXIF y en la página, traducen descripciones con Argos Translate y restauran versiones anteriores.",
                "translator": "Script de usuario para Wikipedia que traduce del inglés al portugués las plantillas de referencias y las fichas, dentro del editor.",
                "testvoc": "Test vocacional en línea basado en el modelo RIASEC, con 48 preguntas y en 12 idiomas. El " + a("testvoc_code", "código") + " está en GitHub.",
            },
            "pname": {"testvoc": "Test vocacional"},
            "range": "{a} a {b}",
            "contrib_h": "Contribuciones a otros proyectos",
            "contrib": [
                a("kiwix", "Kiwix") + ", el lector de Wikipedia sin conexión. Traduje la interfaz, programé parte del instalador y con Emmanuel Engelhart lo instalamos en cientos de centros de información de Venezuela.",
                a("fpcbot", "FPCBot") + ", el bot que cuenta los votos de las candidaturas a imagen destacada. " + a("fpcbot_pr", "Corregí un error") + " que lo detenía cuando una candidatura redirigía a una sección.",
                a("v2c", "video2commons") + ", que convierte y sube videos a Commons. " + a("v2c_pr", "Propuse una API") + " para que otras herramientas, como mi script de subida por lotes, le puedan enviar videos. La propuesta está en revisión.",
            ],
            "old_h": "Proyectos anteriores",
            "old": {
                "medical": ("Historias clínicas de ortodoncia", "Sistema de historias clínicas con un formulario de 21 secciones y fotos de cada paciente."),
                "mimedico": ("MiMedico", "Directorio de clínicas, médicos y farmacias de Maracaibo."),
                "invaders": ("Space Invaders", "El juego de arcade de 1978, en el navegador."),
                "checkin": ("checkinadmin", "Registro de entrada y salida de equipos, con una versión de consola en C."),
                "usb": ("USB_blacklist", "Servicio de Windows que solo acepta memorias USB conocidas, para frenar los virus que se propagan por USB."),
                "multilogin": ("MultiLogin", "Inicio de sesión contra varias bases de datos SQL Server, una por ciudad."),
                "base64": ("bytesToBase64", "Codificador Base64 escrito a mano, bit a bit."),
                "mame": ("mame_thumb_downloader", "Descarga y nombra las miniaturas de RetroArch para ROMs de MAME."),
                "retro": ("Retro Explorer", "Explorador de archivos con el aspecto de Windows 95."),
            },
            "old_more": "Todo mi código está en " + a("github", "GitHub") + " y en " + a("gitlab_user", "el GitLab de Wikimedia") + ".",
            "contact_h": "Contacto",
            "contact": "Para propuestas de trabajo, escríbeme por " + a("linkedin", "LinkedIn") + ". Para lo demás, déjame un mensaje en " + a("talk", "mi página de discusión de Commons") + ".",
            "contact_links": [("linkedin", "LinkedIn"), ("github", "GitHub"), ("gitlab_user", "GitLab de Wikimedia"), ("user", "Wikimedia Commons")],
            "footer": "Página actualizada en diciembre de 2026. " + a("site_code", "El código de este sitio está en GitHub") + ".",
        },
        "photo": {
            "title": "Fotografía de Wilfredo Rodríguez (Wilfredor)",
            "desc": "Fotos de Wilfredo Rodríguez (Wilfredor) en Wikimedia Commons, en nueve galerías por tema, con sus cinco finalistas de la Imagen del Año.",
            "h1": "Fotografía",
            "intro": [
                "Tomo fotos para Wikimedia Commons desde 2006 con el usuario Wilfredor. Entre 2015 y 2019 la cuenta se llamó The Photographer. La mayoría de mis fotos están en dominio público, así que cualquiera puede usarlas sin pedirme permiso.",
                "Fotografío ciudades, iglesias, museos, animales, plantas y escenas de la vida diaria, sobre todo en Venezuela, Brasil y Canadá. En Commons tengo " + a("fp", f"{num(N_FP, 'es')} imágenes destacadas") + ", " + a("qi", f"{num(N_QI, 'es')} imágenes de calidad") + " y " + a("vi", f"{num(N_VI, 'es')} imágenes valiosas") + ". Soy miembro de Wikimedia Venezuela y del Commons Photographers User Group.",
            ],
            "fin_h": "Finalistas de la Imagen del Año",
            "fin_p": a("poty", "Cinco de mis imágenes") + " llegaron a la final del concurso Imagen del Año de Wikimedia Commons.",
            "view": "Al hacer clic en una foto se ve en grande, con enlaces para descargarla en varios tamaños o en su resolución original.",
            "gal_p": "Las galerías muestran, por tema, fotos que la comunidad de Commons eligió como imágenes destacadas.",
            "gal_label": "Galerías",
            "gal_title": "{g}, fotografía de Wilfredo Rodríguez (Wilfredor)",
            "about_h": "Sobre mí",
            "galleries": {
                "cities": ("Ciudades", "Calles, edificios y vistas de Quebec, Montreal, São Paulo, Río de Janeiro, Recife, Maracaibo y Caracas, y el castillo de Neuschwanstein en Baviera."),
                "night": ("De noche", "La hora azul y la noche en Quebec, São Paulo, Maracaibo, Hong Kong, Budapest, París e Innsbruck."),
                "interiors": ("Interiores", "Iglesias de Quebec, Montreal, Río de Janeiro, Recife, São Paulo, Maracaibo, Roma y el Vaticano, palacios de Múnich e Innsbruck, y casas, restaurantes y museos."),
                "people": ("Personas", "Vendedores, pescadores, músicos y bailarines de Maracaibo, Caracas, la isla de Margarita, São Paulo, Recife y Quebec."),
                "nature": ("Naturaleza", "Animales y plantas de Venezuela, Brasil, Quebec y Austria."),
                "landscapes": ("Paisajes", "Costas de la isla de Margarita y del estado de Río de Janeiro, y ríos, cascadas, campos e inviernos de Quebec."),
                "sculpture": ("Esculturas", "Esculturas de Roma, el Vaticano y el Louvre, y de calles, parques, iglesias y un cementerio de Quebec, Montreal, São Paulo y Maracaibo."),
                "paintings": ("Pinturas", "Pinturas, grabados y murales de museos y calles de São Paulo, Caracas, Quebec y París. Varios son escenas del Brasil del siglo XIX de Jean-Baptiste Debret y Johann Moritz Rugendas."),
                "objects": ("Objetos y comida", "Puestos de los mercados de São Paulo, máscaras y piezas de museo, y objetos de todos los días."),
            },
            "poty": "Finalista de la Imagen del Año {y}",
            "all_fp": "Todas mis imágenes destacadas en Wikimedia Commons",
            "press_h": "Exposiciones y prensa",
            "exhibits": "Mis fotos se han expuesto en el Muséum national d'Histoire naturelle de París y en Maracaibo, en el Museo Lía Bermúdez y en la Velada de Santa Lucía. También las han usado la Encyclopaedia Britannica, libros y museos.",
            "press": [
                a("wmf2017", "Why does Venezuelan photographer Wilfredo Rodríguez donate his work to the world?") + ", de Samir Elsharbaty. Fundación Wikimedia, 22 de junio de 2017, en inglés.",
                a("wp20", "Celebrating 20 years of Wikipedia") + " y " + a("story", "mi perfil") + ". Fundación Wikimedia, 2021, en inglés.",
                a("estimulo", "Wikipedia cumple 20 años: 7 datos que la definen y un venezolano destacado") + ", de Giuliana Chiappe. El Estímulo, 18 de enero de 2021.",
                a("mop", "Meet our photographers") + ", perfil en Wikimedia Commons, en inglés.",
            ],
            "tl_h": "Trayectoria",
            "timeline": [
                ("2005", "Empecé a colaborar con Wikipedia."),
                ("2006", "Abrí mi cuenta en Wikimedia Commons, Wilfredor."),
                ("2009", "Fui a Wikimania en Buenos Aires."),
                ("hasta 2013", "Expuse fotos en Maracaibo, entre otros lugares en el Museo Lía Bermúdez y en la Velada de Santa Lucía."),
                ("2013", "Fui a Wikimania en Hong Kong y me mudé a São Paulo."),
                ("2015", "Mi cuenta pasó a llamarse The Photographer. En 2019 volvió a ser Wilfredor."),
                ("2017", "Me mudé a la ciudad de Quebec. La Fundación Wikimedia publicó " + a("wmf2017", "un artículo sobre mi trabajo") + "."),
                ("2021", "La Fundación Wikimedia me incluyó entre los voluntarios que presentó por " + a("wp20", "los 20 años de Wikipedia") + "."),
                ("2024", "Participé en la WikiConvention francophone en Quebec y " + a("wcf", "tomé fotos del encuentro") + "."),
            ],
            "links_p": "Si quieres hablar de fotos, déjame un mensaje en " + a("talk", "mi página de discusión de Commons") + ".",
            "links": [("user", "Wikimedia Commons"), ("creator", "Página de autor en Commons"), ("wikidata", "Wikidata"),
                      ("flickr", "Flickr"), ("500px", "500px"), ("youtube", "YouTube"), ("instagram", "Instagram"),
                      ("facebook", "Facebook"), ("blog", "Blog De serrer les dents (2009 a 2013)")],
            "footer": "Las fotos están alojadas en Wikimedia Commons. La mayoría están en dominio público y las demás tienen una licencia CC BY-SA. Cada foto enlaza a su página en Commons, donde figura su licencia. " + a("site_code", "El código de este sitio está en GitHub") + ".",
            "lb": {"label": "Foto ampliada", "prev": "Anterior", "next": "Siguiente", "close": "Cerrar",
                   "go": "Ver en Commons", "lic": "Licencia", "dl": "Descargar",
                   "orig": "Original ({dims}, {size})", "svg": "SVG original ({size})"},
        },
    },
    "en": {
        "nav": ("Development", "Photography"),
        "nav_label": "Pages",
        "lang_label": "Language",
        "skip": "Skip to content",
        "home": {
            "title": "Wilfredo Rodríguez (Wilfredor), software developer",
            "desc": "Software developer in Quebec City. I work with C#, .NET and TypeScript. Experience, projects and tools for Wikimedia Commons.",
            "sub": "Software developer in Quebec City",
            "portrait_alt": "Wilfredo Rodríguez at the São Paulo Zoo",
            "intro": [
                "I have been a software developer since 2005, and since 2021 I have worked at the Régie de l'assurance maladie du Québec (RAMQ), Quebec's public health insurer. There I build web applications with C#, .NET and TypeScript.",
                "I was born in Guatire, Venezuela. I lived in Maracaibo and São Paulo, and I have lived in Quebec City since 2017. I am a citizen of Venezuela, Brazil and Canada. I speak Spanish, French, English and Portuguese.",
                "Outside work I write tools for Wikimedia Commons and take photos. The photos have " + to_page("en", "photo", "their own page") + ".",
            ],
            "exp_h": "Experience",
            "jobs": [
                ("Since 2021", "Software developer", "Régie de l'assurance maladie du Québec (RAMQ)",
                 "I work on the platform of Quebec's public health insurer, which covers 8.3 million people. I handle complete features, from the first conversation with the product team to production. That includes the data model, the REST API in C# and .NET, the TypeScript interface and the automated tests. I also integrate external services from the health network."),
                ("2017 to 2021", "Programmer analyst, consultant", "Systematix",
                 f"I worked for the RAMQ and Quebec's Ministry of Health. I maintained and modernized administrative web systems in .NET, with unit tests and technical documentation. I also worked on RSIPA, the ministry's clinical platform, which more than {num(20000, 'en')} health professionals use day and night."),
                ("2016 to 2017", "Senior web developer, consultant", "Ford Motor Company",
                 f"I worked on the modernization of the fleet management system used by more than {num(8000, 'en')} customers. I built the web interface, the services and the asynchronous messaging between components. The data came from devices installed in the vehicles."),
                ("2005 to 2016", "Earlier roles", "Fenyx do Brasil, Home Doctor, ENELVEN (now CORPOELEC), Musipan, Carritel and Sigo",
                 f"Among other projects, I worked on a financial risk analysis system for {num(10000, 'en')} clients, a home care platform, the national tendering system and the billing of Venezuela's electric utility, which has 10 million customers. I also built web portals and internal systems."),
            ],
            "skills_h": "Technologies",
            "skills": [
                ("Languages", "C#, TypeScript, JavaScript, SQL, Python, Rust, PHP, Java, C++"),
                ("Web and services", ".NET, REST APIs, Angular, React, Node.js"),
                ("Databases", "SQL Server, Oracle, PostgreSQL, MySQL, SQLite, MongoDB, Redis"),
                ("Delivery", "Docker, Kubernetes, Azure, Azure DevOps, Git, Linux"),
                ("Practices", "automated testing, code review, Agile, Kanban"),
            ],
            "edu_h": "Education",
            "edu": "Licenciatura en Informática (computer science degree) from the Universidad de Oriente, Venezuela, in 2005. I graduated second in my class.",
            "proj_h": "Projects",
            "tools_h": "Tools for Wikimedia Commons",
            "tools": [
                "In 2018 I wrote " + a("qic_en", "QICvote") + f", the Commons gadget for reviewing quality image candidates. More than {num(N_QICVOTE, 'en')} accounts have it turned on today.",
                "More recently I wrote these user scripts for Commons. They run in the browser, talk only to the Wikimedia API and have no dependencies. The code and documentation are on " + a("gitlab", "Wikimedia's GitLab") + ".",
            ],
            "scripts": {
                "commons-batch-uploader": "Describe a batch of photos and upload it in the background, with a queue that survives a page reload.",
                "fpc-voter": "Shows the camera and quality facts while you read a featured picture nomination.",
                "fpc-archiver": "Closes and archives featured picture nominations, which takes eleven edits on seven pages by hand.",
                "commons-nominator": "Nominates a photo as a featured, quality or valued image from its own page.",
                "commons-listfiles-editor": "Renames, describes and categorizes files from the list of your uploads.",
                "commons-promotion-filer": "Files your promoted pictures into your own categories, from the bots' notices.",
                "commons-licence-conflicts": "Warns when something on a file page disagrees with its license.",
                "commons-sdc-coords": "Compares the coordinates in the page text with those in the structured data.",
                "commons-subcat-overlap": "Shows which files in a category are already in one of its subcategories.",
                "commons-social": "Shows the community's discussions and notifications like a social network.",
                "webamp": "The Webamp player inside Commons, to listen to audio files and categories.",
            },
            "other_h": "Other projects",
            "proj": {
                "familybook": "A desktop genealogy app for macOS, Windows and Linux. It works offline and keeps everything in one file. It has a family tree with several layouts, optional FamilySearch sync, DNA match analysis, a map of places and PDF export. Before it I wrote " + a("familybook_cli", "familybook-cli") + ", which makes a family book in PDF from FamilySearch.",
                "m1": "A lighter Linux kernel for the Apple M1 on Fedora Asahi Remix, published as an RPM package. It comes with " + a("m1sleep", "research on M1 deep sleep") + ", which concludes that it cannot be done from m1n1, because a hardware firewall set up before boot rejects the writes it needs.",
                "toolbox": "Command line tools to maintain files on Commons. They add or remove geolocation in the EXIF and on the page, translate descriptions with Argos Translate and restore earlier versions.",
                "translator": "A Wikipedia user script that translates reference and infobox templates from English to Portuguese, inside the editor.",
                "testvoc": "An online career interest test based on the RIASEC model, with 48 questions in 12 languages. The " + a("testvoc_code", "code") + " is on GitHub.",
            },
            "pname": {"testvoc": "Career test"},
            "range": "{a} to {b}",
            "contrib_h": "Contributions to other projects",
            "contrib": [
                a("kiwix", "Kiwix") + ", the offline Wikipedia reader. I translated the interface, wrote part of the installer and, with Emmanuel Engelhart, installed it in hundreds of information centres in Venezuela.",
                a("fpcbot", "FPCBot") + ", the bot that counts the votes on featured picture nominations. " + a("fpcbot_pr", "I fixed a bug") + " that stopped it when a nomination redirected to a section.",
                a("v2c", "video2commons") + ", which converts and uploads videos to Commons. " + a("v2c_pr", "I proposed an API") + " so that other tools, like my batch uploader, can send it videos. The proposal is under review.",
            ],
            "old_h": "Earlier projects",
            "old": {
                "medical": ("Orthodontic records", "Patient records system with a 21 section clinical form and photos of each patient."),
                "mimedico": ("MiMedico", "Directory of clinics, doctors and pharmacies in Maracaibo."),
                "invaders": ("Space Invaders", "The 1978 arcade game, in the browser."),
                "checkin": ("checkinadmin", "Check-in and check-out log for equipment, with a console version in C."),
                "usb": ("USB_blacklist", "Windows service that only accepts known USB drives, to stop viruses that spread through USB."),
                "multilogin": ("MultiLogin", "Login against several SQL Server databases, one per city."),
                "base64": ("bytesToBase64", "A Base64 encoder written by hand, bit by bit."),
                "mame": ("mame_thumb_downloader", "Downloads and names RetroArch thumbnails for MAME ROMs."),
                "retro": ("Retro Explorer", "A file explorer that looks like Windows 95."),
            },
            "old_more": "All my code is on " + a("github", "GitHub") + " and on " + a("gitlab_user", "Wikimedia's GitLab") + ".",
            "contact_h": "Contact",
            "contact": "For job offers, write to me on " + a("linkedin", "LinkedIn") + ". For anything else, leave me a message on " + a("talk", "my Commons talk page") + ".",
            "contact_links": [("linkedin", "LinkedIn"), ("github", "GitHub"), ("gitlab_user", "Wikimedia GitLab"), ("user", "Wikimedia Commons")],
            "footer": "Page updated in December 2026. " + a("site_code", "The code of this site is on GitHub") + ".",
        },
        "photo": {
            "title": "Photography by Wilfredo Rodríguez (Wilfredor)",
            "desc": "Photos by Wilfredo Rodríguez (Wilfredor) on Wikimedia Commons, in nine galleries by subject, with five Picture of the Year finalists.",
            "h1": "Photography",
            "intro": [
                "I have taken photos for Wikimedia Commons since 2006 as Wilfredor. From 2015 to 2019 the account was called The Photographer. Most of my photos are in the public domain, so anyone can use them without asking me.",
                "I photograph cities, churches, museums, animals, plants and everyday life, mostly in Venezuela, Brazil and Canada. On Commons I have " + a("fp", f"{num(N_FP, 'en')} featured pictures") + ", " + a("qi", f"{num(N_QI, 'en')} quality images") + " and " + a("vi", f"{num(N_VI, 'en')} valued images") + ". I am a member of Wikimedia Venezuela and of the Commons Photographers User Group.",
            ],
            "fin_h": "Picture of the Year finalists",
            "fin_p": a("poty", "Five of my images") + " reached the final of the Wikimedia Commons Picture of the Year contest.",
            "view": "Click a photo to see it larger, with links to download it in several sizes or at full resolution.",
            "gal_p": "The galleries show, by subject, photos that the Commons community chose as featured pictures.",
            "gal_label": "Galleries",
            "gal_title": "{g}, photography by Wilfredo Rodríguez (Wilfredor)",
            "about_h": "About me",
            "galleries": {
                "cities": ("Cities", "Streets, buildings and views of Quebec City, Montreal, São Paulo, Rio de Janeiro, Recife, Maracaibo and Caracas, and Neuschwanstein Castle in Bavaria."),
                "night": ("Night", "Blue hour and night in Quebec City, São Paulo, Maracaibo, Hong Kong, Budapest, Paris and Innsbruck."),
                "interiors": ("Interiors", "Churches in Quebec, Montreal, Rio de Janeiro, Recife, São Paulo, Maracaibo, Rome and the Vatican, palaces in Munich and Innsbruck, and houses, restaurants and museums."),
                "people": ("People", "Vendors, fishermen, musicians and dancers in Maracaibo, Caracas, Margarita Island, São Paulo, Recife and Quebec City."),
                "nature": ("Nature", "Animals and plants in Venezuela, Brazil, Quebec and Austria."),
                "landscapes": ("Landscapes", "Coasts of Margarita Island and Rio de Janeiro State, and rivers, waterfalls, fields and winters in Quebec."),
                "sculpture": ("Sculpture", "Sculptures in Rome, the Vatican and the Louvre, and in streets, parks, churches and a cemetery in Quebec City, Montreal, São Paulo and Maracaibo."),
                "paintings": ("Paintings", "Paintings, prints and murals from museums and streets of São Paulo, Caracas, Quebec City and Paris. Several are scenes of 19th-century Brazil by Jean-Baptiste Debret and Johann Moritz Rugendas."),
                "objects": ("Objects and food", "Market stalls in São Paulo, masks and museum pieces, and everyday objects."),
            },
            "poty": "Picture of the Year finalist {y}",
            "all_fp": "All my featured pictures on Wikimedia Commons",
            "press_h": "Exhibitions and press",
            "exhibits": "My photos have been exhibited at the Muséum national d'Histoire naturelle in Paris and in Maracaibo, at the Museo Lía Bermúdez and the Velada de Santa Lucía. They have also been used by the Encyclopaedia Britannica, in books and by museums.",
            "press": [
                a("wmf2017", "Why does Venezuelan photographer Wilfredo Rodríguez donate his work to the world?") + ", by Samir Elsharbaty. Wikimedia Foundation, 22 June 2017.",
                a("wp20", "Celebrating 20 years of Wikipedia") + " and " + a("story", "my profile") + ". Wikimedia Foundation, 2021.",
                a("estimulo", "Wikipedia cumple 20 años: 7 datos que la definen y un venezolano destacado") + ", by Giuliana Chiappe. El Estímulo, 18 January 2021, in Spanish.",
                a("mop", "Meet our photographers") + ", profile on Wikimedia Commons.",
            ],
            "tl_h": "Timeline",
            "timeline": [
                ("2005", "Started contributing to Wikipedia."),
                ("2006", "Opened my Wikimedia Commons account, Wilfredor."),
                ("2009", "Went to Wikimania in Buenos Aires."),
                ("until 2013", "Exhibited photos in Maracaibo, among other places at the Museo Lía Bermúdez and the Velada de Santa Lucía."),
                ("2013", "Went to Wikimania in Hong Kong and moved to São Paulo."),
                ("2015", "My account was renamed The Photographer. In 2019 it became Wilfredor again."),
                ("2017", "Moved to Quebec City. The Wikimedia Foundation published " + a("wmf2017", "an article about my work") + "."),
                ("2021", "The Wikimedia Foundation featured me among the volunteers it presented for " + a("wp20", "Wikipedia's 20th birthday") + "."),
                ("2024", "Took part in the WikiConvention francophone in Quebec City and " + a("wcf", "photographed the event") + "."),
            ],
            "links_p": "To talk about photos, leave me a message on " + a("talk", "my Commons talk page") + ".",
            "links": [("user", "Wikimedia Commons"), ("creator", "Creator page on Commons"), ("wikidata", "Wikidata"),
                      ("flickr", "Flickr"), ("500px", "500px"), ("youtube", "YouTube"), ("instagram", "Instagram"),
                      ("facebook", "Facebook"), ("blog", "Blog De serrer les dents (2009 to 2013)")],
            "footer": "The photos are hosted on Wikimedia Commons. Most are in the public domain and the rest have a CC BY-SA license. Each photo links to its Commons page, which shows its license. " + a("site_code", "The code of this site is on GitHub") + ".",
            "lb": {"label": "Enlarged photo", "prev": "Previous", "next": "Next", "close": "Close",
                   "go": "View on Commons", "lic": "License", "dl": "Download",
                   "orig": "Original ({dims}, {size})", "svg": "Original SVG ({size})"},
        },
    },
    "fr": {
        "nav": ("Développement", "Photographie"),
        "nav_label": "Pages",
        "lang_label": "Langue",
        "skip": "Aller au contenu",
        "home": {
            "title": "Wilfredo Rodríguez (Wilfredor), développeur logiciel",
            "desc": "Développeur logiciel à Québec. Je travaille en C#, .NET et TypeScript. Expérience, projets et outils pour Wikimedia Commons.",
            "sub": "Développeur logiciel à Québec",
            "portrait_alt": "Wilfredo Rodríguez au zoo de São Paulo",
            "intro": [
                "Je suis développeur logiciel depuis 2005 et je travaille depuis 2021 à la Régie de l'assurance maladie du Québec (RAMQ), où je réalise des applications Web en C#, .NET et TypeScript.",
                "Originaire de Guatire, au Venezuela, j'ai vécu à Maracaibo et à São Paulo, et j'habite à Québec depuis 2017. J'ai la triple nationalité vénézuélienne, brésilienne et canadienne. Je parle espagnol, français, anglais et portugais.",
                "En dehors du travail, j'écris des outils pour Wikimedia Commons et je prends des photos. Les photos ont " + to_page("fr", "photo", "leur propre page") + ".",
            ],
            "exp_h": "Expérience",
            "jobs": [
                ("Depuis 2021", "Développeur logiciel", "Régie de l'assurance maladie du Québec (RAMQ)",
                 "Je travaille sur la plateforme de l'assureur public du Québec, qui couvre 8,3 millions de personnes. Je m'occupe de fonctionnalités complètes, de la première discussion avec l'équipe produit jusqu'à la mise en production. Cela comprend le modèle de données, l'API REST en C# et .NET, l'interface en TypeScript et les tests automatisés. J'intègre aussi des services externes du réseau de la santé."),
                ("2017 à 2021", "Analyste développeur, consultant", "Systematix",
                 f"J'ai travaillé pour la RAMQ et le ministère de la Santé. J'ai fait évoluer et modernisé des systèmes Web administratifs en .NET, avec tests unitaires et documentation technique. J'ai aussi travaillé sur RSIPA, la plateforme clinique du ministère, que plus de {num(20000, 'fr')} intervenants utilisent jour et nuit."),
                ("2016 à 2017", "Développeur Web sénior, consultant", "Ford Motor Company",
                 f"J'ai participé à la modernisation du système de gestion de flotte utilisé par plus de {num(8000, 'fr')} clients. J'ai construit l'interface Web, les services et la messagerie asynchrone entre les composants. Les données venaient d'équipements installés dans les véhicules."),
                ("2005 à 2016", "Postes antérieurs", "Fenyx do Brasil, Home Doctor, ENELVEN (aujourd'hui CORPOELEC), Musipan, Carritel et Sigo",
                 f"J'ai travaillé, entre autres, sur un système d'analyse de risque financier pour {num(10000, 'fr')} clients, une plateforme de soins à domicile, le système national d'appels d'offres et la facturation du distributeur d'électricité vénézuélien, qui compte 10 millions de clients. J'ai aussi réalisé des portails Web et des systèmes internes."),
            ],
            "skills_h": "Technologies",
            "skills": [
                ("Langages", "C#, TypeScript, JavaScript, SQL, Python, Rust, PHP, Java, C++"),
                ("Web et services", ".NET, API REST, Angular, React, Node.js"),
                ("Bases de données", "SQL Server, Oracle, PostgreSQL, MySQL, SQLite, MongoDB, Redis"),
                ("Livraison", "Docker, Kubernetes, Azure, Azure DevOps, Git, Linux"),
                ("Pratiques", "tests automatisés, revue de code, Agile, Kanban"),
            ],
            "edu_h": "Formation",
            "edu": "Licenciatura en Informática (diplôme en informatique) de l'Universidad de Oriente, au Venezuela, en 2005, deuxième de ma promotion.",
            "proj_h": "Projets",
            "tools_h": "Outils pour Wikimedia Commons",
            "tools": [
                "En 2018, j'ai écrit " + a("qic_fr", "QICvote") + f", le gadget de Commons qui sert à évaluer les candidatures aux images de qualité. Aujourd'hui, plus de {num(N_QICVOTE, 'fr')} comptes l'ont activé.",
                "Plus récemment, j'ai écrit ces scripts utilisateur pour Commons. Ils fonctionnent dans le navigateur, ne communiquent qu'avec l'API de Wikimedia et n'ont aucune dépendance. Le code et la documentation sont sur " + a("gitlab", "le GitLab de Wikimedia") + ".",
            ],
            "scripts": {
                "commons-batch-uploader": "Décrit un lot de photos et le téléverse en arrière-plan, avec une file d'attente qui survit au rechargement de la page.",
                "fpc-voter": "Affiche les données de l'appareil et de qualité pendant la lecture d'une candidature aux images remarquables.",
                "fpc-archiver": "Clôt et archive les candidatures aux images remarquables, soit onze modifications sur sept pages à la main.",
                "commons-nominator": "Propose une photo comme image remarquable, de qualité ou de valeur depuis sa propre page.",
                "commons-listfiles-editor": "Renomme, décrit et catégorise des fichiers depuis la liste de ses téléversements.",
                "commons-promotion-filer": "Range ses images promues dans ses propres catégories, à partir des avis des robots.",
                "commons-licence-conflicts": "Signale quand quelque chose sur la page d'un fichier contredit sa licence.",
                "commons-sdc-coords": "Compare les coordonnées du texte de la page avec celles des données structurées.",
                "commons-subcat-overlap": "Montre quels fichiers d'une catégorie sont déjà dans une de ses sous-catégories.",
                "commons-social": "Présente les discussions et les notifications de la communauté comme un réseau social.",
                "webamp": "Le lecteur Webamp dans Commons, pour écouter des fichiers et des catégories audio.",
            },
            "other_h": "Autres projets",
            "proj": {
                "familybook": "Une application de bureau de généalogie pour macOS, Windows et Linux. Elle fonctionne hors ligne et garde tout dans un seul fichier. Elle offre un arbre avec plusieurs mises en page, la synchronisation facultative avec FamilySearch, l'analyse des correspondances ADN, une carte des lieux et l'export en PDF. Avant, j'avais écrit " + a("familybook_cli", "familybook-cli") + ", qui produit un livre de famille en PDF à partir de FamilySearch.",
                "m1": "Un noyau Linux allégé pour l'Apple M1 sous Fedora Asahi Remix, publié en paquet RPM. Il s'accompagne d'" + a("m1sleep", "une recherche sur la veille profonde du M1") + ", qui conclut qu'elle est impossible depuis m1n1, parce qu'un pare-feu matériel configuré avant le démarrage rejette les écritures nécessaires.",
                "toolbox": "Des outils en ligne de commande pour l'entretien des fichiers sur Commons. Ils ajoutent ou retirent la géolocalisation dans l'EXIF et sur la page, traduisent des descriptions avec Argos Translate et restaurent des versions antérieures.",
                "translator": "Un script utilisateur pour Wikipédia qui traduit de l'anglais au portugais les modèles de références et les infobox, dans l'éditeur.",
                "testvoc": "Un test d'orientation en ligne basé sur le modèle RIASEC, avec 48 questions en 12 langues. Le " + a("testvoc_code", "code") + " est sur GitHub.",
            },
            "pname": {"testvoc": "Test d'orientation"},
            "range": "{a} à {b}",
            "contrib_h": "Contributions à d'autres projets",
            "contrib": [
                a("kiwix", "Kiwix") + ", le lecteur de Wikipédia hors ligne. J'ai traduit l'interface, écrit une partie du programme d'installation et, avec Emmanuel Engelhart, nous l'avons installé dans des centaines de centres d'information au Venezuela.",
                a("fpcbot", "FPCBot") + ", le robot qui compte les votes des candidatures aux images remarquables. " + a("fpcbot_pr", "J'ai corrigé une erreur") + " qui l'arrêtait quand une candidature redirigeait vers une section.",
                a("v2c", "video2commons") + ", qui convertit et téléverse des vidéos sur Commons. " + a("v2c_pr", "J'ai proposé une API") + " pour que d'autres outils, comme mon téléverseur par lots, puissent lui envoyer des vidéos. La proposition est à l'étude.",
            ],
            "old_h": "Projets antérieurs",
            "old": {
                "medical": ("Dossiers d'orthodontie", "Système de dossiers patients avec un formulaire clinique de 21 sections et des photos de chaque patient."),
                "mimedico": ("MiMedico", "Répertoire des cliniques, des médecins et des pharmacies de Maracaibo."),
                "invaders": ("Space Invaders", "Le jeu d'arcade de 1978, dans le navigateur."),
                "checkin": ("checkinadmin", "Registre des entrées et sorties d'équipement, avec une version console en C."),
                "usb": ("USB_blacklist", "Service Windows qui n'accepte que les clés USB connues, contre les virus qui se propagent par USB."),
                "multilogin": ("MultiLogin", "Connexion à plusieurs bases de données SQL Server, une par ville."),
                "base64": ("bytesToBase64", "Un encodeur Base64 écrit à la main, bit par bit."),
                "mame": ("mame_thumb_downloader", "Télécharge et nomme les vignettes RetroArch des ROM de MAME."),
                "retro": ("Retro Explorer", "Un explorateur de fichiers qui reprend l'apparence de Windows 95."),
            },
            "old_more": "Tout mon code est sur " + a("github", "GitHub") + " et sur " + a("gitlab_user", "le GitLab de Wikimedia") + ".",
            "contact_h": "Contact",
            "contact": "Pour une offre d'emploi, écrivez-moi sur " + a("linkedin", "LinkedIn") + ". Pour le reste, laissez-moi un message sur " + a("talk", "ma page de discussion sur Commons") + ".",
            "contact_links": [("linkedin", "LinkedIn"), ("github", "GitHub"), ("gitlab_user", "GitLab de Wikimedia"), ("user", "Wikimedia Commons")],
            "footer": "Page mise à jour en décembre 2026. " + a("site_code", "Le code de ce site est sur GitHub") + ".",
        },
        "photo": {
            "title": "Photographie de Wilfredo Rodríguez (Wilfredor)",
            "desc": "Photos de Wilfredo Rodríguez (Wilfredor) sur Wikimedia Commons, en neuf galeries par thème, avec ses cinq finalistes de l'Image de l'année.",
            "h1": "Photographie",
            "intro": [
                "Je prends des photos pour Wikimedia Commons depuis 2006 sous le nom Wilfredor. De 2015 à 2019, le compte s'appelait The Photographer. La plupart de mes photos sont dans le domaine public, donc tout le monde peut les utiliser sans me demander la permission.",
                "Je photographie des villes, des églises, des musées, des animaux, des plantes et la vie quotidienne, surtout au Venezuela, au Brésil et au Canada. Sur Commons, j'ai " + a("fp", f"{num(N_FP, 'fr')} images remarquables") + ", " + a("qi", f"{num(N_QI, 'fr')} images de qualité") + " et " + a("vi", f"{num(N_VI, 'fr')} images de valeur") + ". Je suis membre de Wikimedia Venezuela et du Commons Photographers User Group.",
            ],
            "fin_h": "Finalistes de l'Image de l'année",
            "fin_p": a("poty", "Cinq de mes images") + " ont été finalistes du concours Image de l'année de Wikimedia Commons.",
            "view": "Cliquez sur une photo pour l'agrandir. Des liens permettent de la télécharger en plusieurs tailles ou en pleine résolution.",
            "gal_p": "Les galeries présentent, par thème, des photos que la communauté de Commons a choisies comme images remarquables.",
            "gal_label": "Galeries",
            "gal_title": "{g}, photographie de Wilfredo Rodríguez (Wilfredor)",
            "about_h": "À propos",
            "galleries": {
                "cities": ("Villes", "Rues, immeubles et vues de Québec, Montréal, São Paulo, Rio de Janeiro, Recife, Maracaibo et Caracas, et le château de Neuschwanstein en Bavière."),
                "night": ("La nuit", "L'heure bleue et la nuit à Québec, São Paulo, Maracaibo, Hong Kong, Budapest, Paris et Innsbruck."),
                "interiors": ("Intérieurs", "Églises du Québec, de Montréal, de Rio de Janeiro, de Recife, de São Paulo, de Maracaibo, de Rome et du Vatican, palais de Munich et d'Innsbruck, et maisons, restaurants et musées."),
                "people": ("Personnes", "Vendeurs, pêcheurs, musiciens et danseurs de Maracaibo, de Caracas, de l'île de Margarita, de São Paulo, de Recife et de Québec."),
                "nature": ("Nature", "Animaux et plantes du Venezuela, du Brésil, du Québec et d'Autriche."),
                "landscapes": ("Paysages", "Côtes de l'île de Margarita et de l'État de Rio de Janeiro, et rivières, chutes, champs et hivers du Québec."),
                "sculpture": ("Sculptures", "Sculptures de Rome, du Vatican et du Louvre, et de rues, de parcs, d'églises et d'un cimetière de Québec, de Montréal, de São Paulo et de Maracaibo."),
                "paintings": ("Peintures", "Peintures, gravures et peintures murales de musées et de rues de São Paulo, de Caracas, de Québec et de Paris. Plusieurs sont des scènes du Brésil du XIXe siècle de Jean-Baptiste Debret et de Johann Moritz Rugendas."),
                "objects": ("Objets et nourriture", "Étals des marchés de São Paulo, masques et pièces de musée, et objets de tous les jours."),
            },
            "poty": "Finaliste de l'Image de l'année {y}",
            "all_fp": "Toutes mes images remarquables sur Wikimedia Commons",
            "press_h": "Expositions et presse",
            "exhibits": "Mes photos ont été exposées au Muséum national d'Histoire naturelle à Paris et à Maracaibo, au Museo Lía Bermúdez et à la Velada de Santa Lucía. L'Encyclopaedia Britannica, des livres et des musées les ont aussi utilisées.",
            "press": [
                a("wmf2017", "Why does Venezuelan photographer Wilfredo Rodríguez donate his work to the world?") + ", de Samir Elsharbaty. Fondation Wikimedia, 22 juin 2017, en anglais.",
                a("wp20", "Celebrating 20 years of Wikipedia") + " et " + a("story", "mon profil") + ". Fondation Wikimedia, 2021, en anglais.",
                a("estimulo", "Wikipedia cumple 20 años: 7 datos que la definen y un venezolano destacado") + ", de Giuliana Chiappe. El Estímulo, 18 janvier 2021, en espagnol.",
                a("mop", "Meet our photographers") + ", profil sur Wikimedia Commons, en anglais.",
            ],
            "tl_h": "Parcours",
            "timeline": [
                ("2005", "Début de mes contributions à Wikipédia."),
                ("2006", "Création de mon compte Wikimedia Commons, Wilfredor."),
                ("2009", "Wikimania à Buenos Aires."),
                ("jusqu'en 2013", "Expositions de photos à Maracaibo, entre autres au Museo Lía Bermúdez et à la Velada de Santa Lucía."),
                ("2013", "Wikimania à Hong Kong et installation à São Paulo."),
                ("2015", "Mon compte est renommé The Photographer. Il redevient Wilfredor en 2019."),
                ("2017", "Installation à Québec. La Fondation Wikimedia publie " + a("wmf2017", "un article sur mon travail") + "."),
                ("2021", "La Fondation Wikimedia me présente parmi les bénévoles mis en avant pour " + a("wp20", "les 20 ans de Wikipédia") + "."),
                ("2024", "Participation à la WikiConvention francophone à Québec, dont j'ai " + a("wcf", "pris des photos") + "."),
            ],
            "links_p": "Pour parler de photos, laissez-moi un message sur " + a("talk", "ma page de discussion sur Commons") + ".",
            "links": [("user", "Wikimedia Commons"), ("creator", "Page Creator sur Commons"), ("wikidata", "Wikidata"),
                      ("flickr", "Flickr"), ("500px", "500px"), ("youtube", "YouTube"), ("instagram", "Instagram"),
                      ("facebook", "Facebook"), ("blog", "Blogue De serrer les dents (2009 à 2013)")],
            "footer": "Les photos sont hébergées sur Wikimedia Commons. La plupart sont dans le domaine public et les autres sont sous une licence CC BY-SA. Chaque photo renvoie à sa page sur Commons, qui indique sa licence. " + a("site_code", "Le code de ce site est sur GitHub") + ".",
            "lb": {"label": "Photo agrandie", "prev": "Précédente", "next": "Suivante", "close": "Fermer",
                   "go": "Voir sur Commons", "lic": "Licence", "dl": "Télécharger",
                   "orig": "Original ({dims}, {size})", "svg": "SVG original ({size})"},
        },
    },
    "pt": {
        "nav": ("Desenvolvimento", "Fotografia"),
        "nav_label": "Páginas",
        "lang_label": "Idioma",
        "skip": "Ir para o conteúdo",
        "home": {
            "title": "Wilfredo Rodríguez (Wilfredor), desenvolvedor de software",
            "desc": "Desenvolvedor de software na cidade de Quebec. Trabalho com C#, .NET e TypeScript. Experiência, projetos e ferramentas para o Wikimedia Commons.",
            "sub": "Desenvolvedor de software na cidade de Quebec",
            "portrait_alt": "Wilfredo Rodríguez no Zoológico de São Paulo",
            "intro": [
                "Sou desenvolvedor de software desde 2005 e trabalho desde 2021 na Régie de l'assurance maladie du Québec (RAMQ), o seguro de saúde público de Quebec. Lá faço aplicações web com C#, .NET e TypeScript.",
                "Nasci em Guatire, na Venezuela. Morei em Maracaibo e em São Paulo, e desde 2017 moro na cidade de Quebec. Tenho a tripla nacionalidade venezuelana, brasileira e canadense. Falo espanhol, francês, inglês e português.",
                "Fora do trabalho escrevo ferramentas para o Wikimedia Commons e tiro fotos. As fotos têm " + to_page("pt", "photo", "uma página própria") + ".",
            ],
            "exp_h": "Experiência",
            "jobs": [
                ("Desde 2021", "Desenvolvedor de software", "Régie de l'assurance maladie du Québec (RAMQ)",
                 "Trabalho na plataforma do seguro de saúde público, que cobre 8,3 milhões de pessoas. Cuido de funcionalidades completas, desde a primeira conversa com a equipe de produto até a entrada em produção. Isso inclui o modelo de dados, a API REST em C# e .NET, a interface em TypeScript e os testes automatizados. Também integro serviços externos da rede de saúde."),
                ("2017 a 2021", "Analista desenvolvedor, consultor", "Systematix",
                 f"Trabalhei para a RAMQ e para o Ministério da Saúde de Quebec. Fiz evoluir e modernizei sistemas web administrativos em .NET, com testes unitários e documentação técnica. Também trabalhei no RSIPA, a plataforma clínica do ministério, que mais de {num(20000, 'pt')} profissionais de saúde usam dia e noite."),
                ("2016 a 2017", "Desenvolvedor web sênior, consultor", "Ford Motor Company",
                 f"Trabalhei na modernização do sistema de gestão de frotas usado por mais de {num(8000, 'pt')} clientes. Fiz a interface web, os serviços e a mensageria assíncrona entre os componentes. Os dados vinham de equipamentos instalados nos veículos."),
                ("2005 a 2016", "Cargos anteriores", "Fenyx do Brasil, Home Doctor, ENELVEN (hoje CORPOELEC), Musipan, Carritel e Sigo",
                 f"Trabalhei, entre outros projetos, em um sistema de análise de risco financeiro para {num(10000, 'pt')} clientes, uma plataforma de atendimento médico domiciliar, o sistema nacional de licitações e o faturamento da companhia elétrica da Venezuela, que tem 10 milhões de clientes. Também fiz portais web e sistemas internos."),
            ],
            "skills_h": "Tecnologias",
            "skills": [
                ("Linguagens", "C#, TypeScript, JavaScript, SQL, Python, Rust, PHP, Java, C++"),
                ("Web e serviços", ".NET, APIs REST, Angular, React, Node.js"),
                ("Bancos de dados", "SQL Server, Oracle, PostgreSQL, MySQL, SQLite, MongoDB, Redis"),
                ("Entrega", "Docker, Kubernetes, Azure, Azure DevOps, Git, Linux"),
                ("Práticas", "testes automatizados, revisão de código, Agile, Kanban"),
            ],
            "edu_h": "Formação",
            "edu": "Licenciatura en Informática (graduação em informática) pela Universidad de Oriente, na Venezuela, em 2005. Me formei com a segunda melhor média da minha turma.",
            "proj_h": "Projetos",
            "tools_h": "Ferramentas para o Wikimedia Commons",
            "tools": [
                "Em 2018 escrevi o " + a("qic_en", "QICvote") + f", o gadget do Commons para avaliar as candidaturas a imagem de qualidade. Hoje mais de {num(N_QICVOTE, 'pt')} contas o têm ativado.",
                "Mais recentemente escrevi estes scripts de usuário para o Commons. Eles funcionam no navegador, só se comunicam com a API da Wikimedia e não têm dependências. O código e a documentação estão no " + a("gitlab", "GitLab da Wikimedia") + ".",
            ],
            "scripts": {
                "commons-batch-uploader": "Descreve um lote de fotos e o envia em segundo plano, com uma fila que sobrevive se você recarregar a página.",
                "fpc-voter": "Mostra os dados da câmera e de qualidade enquanto você lê uma candidatura a imagem destacada.",
                "fpc-archiver": "Encerra e arquiva as candidaturas a imagem destacada, que à mão são onze edições em sete páginas.",
                "commons-nominator": "Indica uma foto como imagem destacada, de qualidade ou de valor a partir da própria página dela.",
                "commons-listfiles-editor": "Renomeia, descreve e categoriza arquivos a partir da lista dos seus envios.",
                "commons-promotion-filer": "Coloca as suas fotos premiadas nas suas próprias categorias, a partir dos avisos dos robôs.",
                "commons-licence-conflicts": "Avisa quando algo na página de um arquivo contradiz a licença dele.",
                "commons-sdc-coords": "Compara as coordenadas do texto da página com as dos dados estruturados.",
                "commons-subcat-overlap": "Mostra quais arquivos de uma categoria já estão em alguma das subcategorias dela.",
                "commons-social": "Apresenta as discussões e os avisos da comunidade como uma rede social.",
                "webamp": "O reprodutor Webamp dentro do Commons, para ouvir arquivos e categorias de áudio.",
            },
            "other_h": "Outros projetos",
            "proj": {
                "familybook": "Aplicativo de desktop de genealogia para macOS, Windows e Linux. Funciona sem conexão e guarda tudo em um único arquivo. Tem uma árvore com vários layouts, sincronização opcional com o FamilySearch, análise de correspondências de DNA, um mapa de lugares e exportação para PDF. Antes eu tinha escrito o " + a("familybook_cli", "familybook-cli") + ", que monta um livro da família em PDF a partir do FamilySearch.",
                "m1": "Um kernel Linux mais leve para o Apple M1 com Fedora Asahi Remix, publicado como pacote RPM. Vem acompanhado de " + a("m1sleep", "uma pesquisa sobre a suspensão profunda do M1") + ", que conclui que ela não pode ser feita a partir do m1n1, porque um firewall do hardware, configurado antes da inicialização, rejeita as escritas necessárias.",
                "toolbox": "Ferramentas de linha de comando para manter arquivos no Commons. Elas adicionam ou removem a geolocalização no EXIF e na página, traduzem descrições com o Argos Translate e restauram versões anteriores.",
                "translator": "Script de usuário para a Wikipédia que traduz do inglês para o português as predefinições de referências e as infocaixas, dentro do editor.",
                "testvoc": "Teste vocacional on-line baseado no modelo RIASEC, com 48 perguntas e em 12 idiomas. O " + a("testvoc_code", "código") + " está no GitHub.",
            },
            "pname": {"testvoc": "Teste vocacional"},
            "range": "{a} a {b}",
            "contrib_h": "Contribuições a outros projetos",
            "contrib": [
                a("kiwix", "Kiwix") + ", o leitor da Wikipédia sem conexão. Traduzi a interface, programei parte do instalador e, com Emmanuel Engelhart, o instalamos em centenas de centros de informação na Venezuela.",
                a("fpcbot", "FPCBot") + ", o robô que conta os votos das candidaturas a imagem destacada. " + a("fpcbot_pr", "Corrigi um erro") + " que o parava quando uma candidatura redirecionava para uma seção.",
                a("v2c", "video2commons") + ", que converte e envia vídeos para o Commons. " + a("v2c_pr", "Propus uma API") + " para que outras ferramentas, como o meu script de envio em lote, possam mandar vídeos para ele. A proposta está em revisão.",
            ],
            "old_h": "Projetos anteriores",
            "old": {
                "medical": ("Prontuários de ortodontia", "Sistema de prontuários com um formulário clínico de 21 seções e fotos de cada paciente."),
                "mimedico": ("MiMedico", "Diretório de clínicas, médicos e farmácias de Maracaibo."),
                "invaders": ("Space Invaders", "O jogo de fliperama de 1978, no navegador."),
                "checkin": ("checkinadmin", "Registro de entrada e saída de equipamentos, com uma versão de console em C."),
                "usb": ("USB_blacklist", "Serviço do Windows que só aceita pendrives conhecidos, para frear os vírus que se espalham por USB."),
                "multilogin": ("MultiLogin", "Login em vários bancos de dados SQL Server, um por cidade."),
                "base64": ("bytesToBase64", "Codificador Base64 escrito à mão, bit a bit."),
                "mame": ("mame_thumb_downloader", "Baixa e nomeia as miniaturas do RetroArch para ROMs de MAME."),
                "retro": ("Retro Explorer", "Explorador de arquivos com a aparência do Windows 95."),
            },
            "old_more": "Todo o meu código está no " + a("github", "GitHub") + " e no " + a("gitlab_user", "GitLab da Wikimedia") + ".",
            "contact_h": "Contato",
            "contact": "Para propostas de trabalho, me escreva pelo " + a("linkedin", "LinkedIn") + ". Para o resto, deixe uma mensagem na " + a("talk", "minha página de discussão do Commons") + ".",
            "contact_links": [("linkedin", "LinkedIn"), ("github", "GitHub"), ("gitlab_user", "GitLab da Wikimedia"), ("user", "Wikimedia Commons")],
            "footer": "Página atualizada em dezembro de 2026. " + a("site_code", "O código deste site está no GitHub") + ".",
        },
        "photo": {
            "title": "Fotografia de Wilfredo Rodríguez (Wilfredor)",
            "desc": "Fotos de Wilfredo Rodríguez (Wilfredor) no Wikimedia Commons, em nove galerias por tema, com as cinco finalistas da Imagem do Ano.",
            "h1": "Fotografia",
            "intro": [
                "Tiro fotos para o Wikimedia Commons desde 2006 com o usuário Wilfredor. Entre 2015 e 2019 a conta se chamou The Photographer. A maioria das minhas fotos está em domínio público, então qualquer pessoa pode usá-las sem me pedir permissão.",
                "Fotografo cidades, igrejas, museus, animais, plantas e cenas do dia a dia, sobretudo na Venezuela, no Brasil e no Canadá. No Commons tenho " + a("fp", f"{num(N_FP, 'pt')} imagens destacadas") + ", " + a("qi", f"{num(N_QI, 'pt')} imagens de qualidade") + " e " + a("vi", f"{num(N_VI, 'pt')} imagens de valor") + ". Sou membro da Wikimedia Venezuela e do Commons Photographers User Group.",
            ],
            "fin_h": "Finalistas da Imagem do Ano",
            "fin_p": a("poty", "Cinco das minhas imagens") + " chegaram à final do concurso Imagem do Ano do Wikimedia Commons.",
            "view": "Ao clicar em uma foto, ela abre em tamanho grande, com links para baixá-la em vários tamanhos ou na resolução original.",
            "gal_p": "As galerias mostram, por tema, fotos que a comunidade do Commons escolheu como imagens destacadas.",
            "gal_label": "Galerias",
            "gal_title": "{g}, fotografia de Wilfredo Rodríguez (Wilfredor)",
            "about_h": "Sobre mim",
            "galleries": {
                "cities": ("Cidades", "Ruas, prédios e vistas de Quebec, Montreal, São Paulo, Rio de Janeiro, Recife, Maracaibo e Caracas, e o castelo de Neuschwanstein na Baviera."),
                "night": ("À noite", "A hora azul e a noite em Quebec, São Paulo, Maracaibo, Hong Kong, Budapeste, Paris e Innsbruck."),
                "interiors": ("Interiores", "Igrejas do Quebec, de Montreal, do Rio de Janeiro, do Recife, de São Paulo, de Maracaibo, de Roma e do Vaticano, palácios de Munique e Innsbruck, e casas, restaurantes e museus."),
                "people": ("Pessoas", "Vendedores, pescadores, músicos e bailarinos de Maracaibo, de Caracas, da ilha de Margarita, de São Paulo, do Recife e de Quebec."),
                "nature": ("Natureza", "Animais e plantas da Venezuela, do Brasil, do Quebec e da Áustria."),
                "landscapes": ("Paisagens", "Costas da ilha de Margarita e do estado do Rio de Janeiro, e rios, cachoeiras, campos e invernos do Quebec."),
                "sculpture": ("Esculturas", "Esculturas de Roma, do Vaticano e do Louvre, e de ruas, parques, igrejas e um cemitério de Quebec, Montreal, São Paulo e Maracaibo."),
                "paintings": ("Pinturas", "Pinturas, gravuras e murais de museus e ruas de São Paulo, Caracas, Quebec e Paris. Vários são cenas do Brasil do século XIX de Jean-Baptiste Debret e Johann Moritz Rugendas."),
                "objects": ("Objetos e comida", "Bancas dos mercados de São Paulo, máscaras e peças de museu, e objetos do dia a dia."),
            },
            "poty": "Finalista da Imagem do Ano {y}",
            "all_fp": "Todas as minhas imagens destacadas no Wikimedia Commons",
            "press_h": "Exposições e imprensa",
            "exhibits": "Minhas fotos foram expostas no Muséum national d'Histoire naturelle de Paris e em Maracaibo, no Museo Lía Bermúdez e na Velada de Santa Lucía. Também foram usadas pela Encyclopaedia Britannica, em livros e por museus.",
            "press": [
                a("wmf2017", "Why does Venezuelan photographer Wilfredo Rodríguez donate his work to the world?") + ", de Samir Elsharbaty. Fundação Wikimedia, 22 de junho de 2017, em inglês.",
                a("wp20", "Celebrating 20 years of Wikipedia") + " e " + a("story", "meu perfil") + ". Fundação Wikimedia, 2021, em inglês.",
                a("estimulo", "Wikipedia cumple 20 años: 7 datos que la definen y un venezolano destacado") + ", de Giuliana Chiappe. El Estímulo, 18 de janeiro de 2021, em espanhol.",
                a("mop", "Meet our photographers") + ", perfil no Wikimedia Commons, em inglês.",
            ],
            "tl_h": "Trajetória",
            "timeline": [
                ("2005", "Comecei a colaborar com a Wikipédia."),
                ("2006", "Abri minha conta no Wikimedia Commons, Wilfredor."),
                ("2009", "Fui à Wikimania em Buenos Aires."),
                ("até 2013", "Expus fotos em Maracaibo, entre outros lugares no Museo Lía Bermúdez e na Velada de Santa Lucía."),
                ("2013", "Fui à Wikimania em Hong Kong e me mudei para São Paulo."),
                ("2015", "Minha conta passou a se chamar The Photographer. Em 2019 voltou a ser Wilfredor."),
                ("2017", "Me mudei para a cidade de Quebec. A Fundação Wikimedia publicou " + a("wmf2017", "um artigo sobre o meu trabalho") + "."),
                ("2021", "A Fundação Wikimedia me incluiu entre os voluntários que apresentou pelos " + a("wp20", "20 anos da Wikipédia") + "."),
                ("2024", "Participei da WikiConvention francophone em Quebec e " + a("wcf", "fotografei o encontro") + "."),
            ],
            "links_p": "Para falar de fotos, deixe uma mensagem na " + a("talk", "minha página de discussão do Commons") + ".",
            "links": [("user", "Wikimedia Commons"), ("creator", "Página de autor no Commons"), ("wikidata", "Wikidata"),
                      ("flickr", "Flickr"), ("500px", "500px"), ("youtube", "YouTube"), ("instagram", "Instagram"),
                      ("facebook", "Facebook"), ("blog", "Blog De serrer les dents (2009 a 2013)")],
            "footer": "As fotos estão hospedadas no Wikimedia Commons. A maioria está em domínio público e as demais têm uma licença CC BY-SA. Cada foto leva à sua página no Commons, onde aparece a licença. " + a("site_code", "O código deste site está no GitHub") + ".",
            "lb": {"label": "Foto ampliada", "prev": "Anterior", "next": "Próxima", "close": "Fechar",
                   "go": "Ver no Commons", "lic": "Licença", "dl": "Baixar",
                   "orig": "Original ({dims}, {size})", "svg": "SVG original ({size})"},
        },
    },
}

# Texts added with the layout based on Jon Barron's website.
EXTRA = {
    "es": {"credit": "Diseño basado en el " + a("barron", "sitio de Jon Barron") + ".",
           "home": {"scripts_t": "Scripts de usuario para Commons"}},
    "en": {"credit": "Layout based on " + a("barron", "Jon Barron's website") + ".",
           "home": {"scripts_t": "User scripts for Commons"}},
    "fr": {"credit": "Mise en page inspirée du " + a("barron", "site de Jon Barron") + ".",
           "home": {"scripts_t": "Scripts utilisateur pour Commons"}},
    "pt": {"credit": "Layout baseado no " + a("barron", "site de Jon Barron") + ".",
           "home": {"scripts_t": "Scripts de usuário para o Commons"}},
}
for _lang, _x in EXTRA.items():
    T[_lang]["credit"] = _x["credit"]
    T[_lang]["home"].update(_x["home"])

FAVICON = ("data:image/svg+xml," + quote(
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">'
    '<circle cx="32" cy="32" r="30" fill="#1f1f1f"/>'
    '<text x="32" y="43" font-family="Arial,sans-serif" font-size="30" font-weight="700" '
    'text-anchor="middle" fill="#fff">W</text></svg>', safe=""))


# ---------------------------------------------------------------- shared parts
# The layout follows Jon Barron's website (https://github.com/jonbarron/jonbarron_website),
# which its author offers for anyone to reuse: a centered column, the name and the
# presentation next to a round photo, links separated by slashes, and sections made of rows
# with a picture or the dates on the left and the text on the right.
def path(lang, kind, gal=None):
    """Address of a page from the root of the site; gal is the key of a gallery page."""
    return PAGES[lang][kind] + (GAL_SLUG[lang][gal] + "/" if gal else "")


def head(lang, kind, gal=None, extra=""):
    t = T[lang][kind]
    title, desc = t["title"], t["desc"]
    image, card = (OG_IMAGE, "summary_large_image") if kind == "photo" else (PORTRAIT, "summary")
    if gal:
        name, desc = t["galleries"][gal]
        title = t["gal_title"].format(g=name)
        image = preview(gallery(gal)["cover"])
    url = SITE + path(lang, kind, gal)
    alt = "\n".join(f'<link rel="alternate" hreflang="{TAG[l]}" href="{SITE + path(l, kind, gal)}">' for l in PAGES)
    return f"""<!DOCTYPE html>
<html lang="{TAG[lang]}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light">
<title>{esc(title)}</title>
<meta name="author" content="Wilfredo Rodríguez">
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{url}">
{alt}
<link rel="alternate" hreflang="x-default" href="{SITE + path("es", kind, gal)}">
<meta property="og:type" content="{"profile" if kind == "home" else "website"}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{esc(image)}">
<meta property="og:locale" content="{LOCALE[lang]}">
<meta name="twitter:card" content="{card}">
<link rel="icon" href="{FAVICON}">
<link rel="preconnect" href="https://upload.wikimedia.org">
{extra}<link rel="stylesheet" href="{asset("photo.css" if kind == "photo" else "site.css")}">
</head>
<body>"""


def slashes(items):
    return ' <span class="sep">/</span> '.join(items)


def topbar(lang, kind):
    t = T[lang]
    pages = slashes([
        f'<a href="/{PAGES[lang][k]}"' + (' aria-current="page"' if k == kind else "") + f">{esc(n)}</a>"
        for k, n in zip(("home", "photo"), t["nav"])])
    names = {"es": "Español", "en": "English", "fr": "Français", "pt": "Português"}
    langs = slashes([
        f'<a href="/{PAGES[l][kind]}" hreflang="{TAG[l]}" lang="{TAG[l]}" title="{names[l]}"'
        + (' aria-current="true"' if l == lang else "") + f">{l.upper()}</a>"
        for l in PAGES])
    return (f'<a class="skip" href="#main">{esc(t["skip"])}</a>\n'
            f'<div class="site-nav"><nav aria-label="{esc(t["nav_label"])}">{pages}</nav>'
            f'<nav aria-label="{esc(t["lang_label"])}">{langs}</nav></div>')


def bio(lang, paragraphs, links):
    t = T[lang]["home"]
    text = "\n".join(f"<p>{p}</p>" for p in paragraphs)
    links = slashes([a(k, esc(n)) for k, n in links])
    return f"""<header class="bio">
<div class="bio-text">
<h1 class="name">Wilfredo Rodríguez</h1>
{text}
<p class="bio-links">{links}</p>
</div>
<div class="bio-photo"><img src="{esc(PORTRAIT)}" width="400" height="400" alt="{esc(t["portrait_alt"])}"></div>
</header>"""


def section(title, body=""):
    return f'<section class="section-header">\n<h2>{esc(title)}</h2>\n{body}</section>'


def row(left, body):
    return f'<article class="row"><div class="when">{left}</div><div class="info">{body}</div></article>'


def rows(items, cls=""):
    return f'<section class="rows{" " + cls if cls else ""}">\n' + "\n".join(items) + "\n</section>"


def years(ys, lang):
    return str(ys[0]) if len(ys) == 1 else T[lang]["home"]["range"].format(a=ys[0], b=ys[1])


def footer(lang, kind):
    return f'<footer class="site-footer"><p>{T[lang][kind]["footer"]} {T[lang]["credit"]}</p></footer>'


# ---------------------------------------------------------------- main page
QIC_HELP = {"es": "qic_es", "en": "qic_en", "fr": "qic_fr", "pt": "qic_en"}   # no Portuguese help page
CONTRIB_YEARS = [2007, 2026, 2026]   # Kiwix, FPCBot, video2commons, in the order of T[lang]["home"]["contrib"]


def jobs(lang):
    out = []
    for (when, title, org, desc), tech in zip(T[lang]["home"]["jobs"], JOB_TECH):
        tech = f"<div><em>{esc(tech)}</em></div>" if tech else ""
        out.append(row(esc(when), f'<span class="papertitle">{esc(title)}</span><div>{esc(org)}</div>{tech}'
                                  f'<p class="desc">{esc(desc)}</p>'))
    return rows(out)


def skills(lang):
    return rows([row(esc(k), esc(v)) for k, v in T[lang]["home"]["skills"]], "tight")


def projects(lang):
    t = T[lang]["home"]
    # QICvote and the user scripts reuse the two sentences that present them, without their opening.
    qic = re.sub(r"^.*?</a>, ", "", t["tools"][0], count=1)
    scripts_desc = t["tools"][1].split(". ", 1)[1]
    script_list = "".join(
        f'<li><a href="{esc(wiki("User:Wilfredor/" + n))}"><code>{esc(n)}</code></a>'
        f'<span>{esc(t["scripts"][n])}</span></li>' for n in SCRIPTS)
    out = [
        row("2018", a(QIC_HELP[lang], '<span class="papertitle">QICvote</span>')
            + f'<div><em>JavaScript, MediaWiki</em></div><p class="desc">{qic[0].upper() + qic[1:]}</p>'),
        row("2026", a("gitlab", f'<span class="papertitle">{esc(t["scripts_t"])}</span>')
            + f'<div><em>JavaScript, MediaWiki</em></div><p class="desc">{scripts_desc}</p>'
            + f'<ul class="scripts">{script_list}</ul>'),
    ]
    for key, name, link, ys, tech in PROJECTS:
        name = name or t["pname"][key]
        out.append(row(years(ys, lang), a(link, f'<span class="papertitle">{esc(name)}</span>')
                       + f'<div><em>{esc(tech)}</em></div><p class="desc">{t["proj"][key]}</p>'))
    return rows(out)


def contributions(lang):
    return rows([row(str(y), f'<p class="desc first">{c}</p>')
                 for y, c in zip(CONTRIB_YEARS, T[lang]["home"]["contrib"])])


def older(lang):
    t = T[lang]["home"]
    out = []
    for key, year, repo, tech in OLD:
        name, desc = t["old"][key]
        out.append(row(str(year), f'<a href="{esc(GH + repo)}" class="papertitle">{esc(name)}</a> '
                                  f'<em>{esc(tech)}</em><p class="desc">{esc(desc)}</p>'))
    return rows(out, "compact")


def jsonld(lang):
    data = {
        "@context": "https://schema.org",
        "@type": "Person",
        "@id": SITE + "#person",
        "name": "Wilfredo Rodríguez",
        "alternateName": ["Wilfredor", "Wilfredo Rafael Rodríguez Hernández", "The Photographer"],
        "url": SITE,
        "image": PORTRAIT,
        "description": T[lang]["home"]["desc"],
        "jobTitle": ["Software developer", "Photographer"],
        "worksFor": {"@type": "GovernmentOrganization", "name": "Régie de l'assurance maladie du Québec", "url": L["ramq"]},
        "knowsAbout": ["C#", ".NET", "TypeScript", "JavaScript", "SQL", "Python", "Rust", "Angular", "React",
                       "Docker", "Azure DevOps", "MediaWiki", "Photography"],
        "knowsLanguage": ["es", "fr", "en", "pt"],
        "nationality": [{"@type": "Country", "name": n} for n in ("Venezuela", "Brazil", "Canada")],
        "birthPlace": {"@type": "Place", "name": "Guatire, Venezuela"},
        "homeLocation": {"@type": "Place", "name": "Quebec City, Canada"},
        "alumniOf": {"@type": "CollegeOrUniversity", "name": "Universidad de Oriente"},
        "memberOf": [
            {"@type": "Organization", "name": "Wikimedia Venezuela"},
            {"@type": "Organization", "name": "Commons Photographers User Group"},
        ],
        "award": "Wikimedia Commons Picture of the Year finalist (2008, 2014, 2018, 2020, 2023)",
        "sameAs": SAME_AS,
    }
    return json.dumps(data, ensure_ascii=False, indent=1).replace("</", "<\\/")


def home_page(lang):
    t = T[lang]["home"]
    rel_me = "".join(f'<link rel="me" href="{esc(u)}">\n' for u in SAME_AS[1:])
    extra = ('<link rel="preconnect" href="https://commons.wikimedia.org">\n' + rel_me
             + f'<script type="application/ld+json">\n{jsonld(lang)}\n</script>\n')
    return f"""{head(lang, "home", extra=extra)}
<main class="page" id="main">
{topbar(lang, "home")}
{bio(lang, t["intro"] + [t["contact"]], t["contact_links"])}

{section(t["exp_h"])}
{jobs(lang)}

{section(t["skills_h"])}
{skills(lang)}

{section(t["edu_h"], f"<p>{esc(t['edu'])}</p>")}

{section(t["proj_h"])}
{projects(lang)}

{section(t["contrib_h"])}
{contributions(lang)}

{section(t["old_h"])}
{older(lang)}
<p class="after">{t["old_more"]}</p>

{footer(lang, "home")}
</main>
</body>
</html>
"""


# ---------------------------------------------------------------- photography pages
# The photography pages take their look from the Selected Works pages of Steve McCurry's
# website (stevemccurry.com): the name on the left and a small upper-case menu on the right,
# a large light title beside its text, and the photos large in two columns with a short
# caption under each. As on the sites of other photographers (McCurry, Michael Kenna,
# Edward Burtynsky, Nadav Kander), the photography page opens with the galleries, each one a
# picture and a name that lead to its own page, and the biography, exhibitions and press
# come at the end. Each caption gives the subject, the place and the year.
# A click on a photo opens it larger, with the download links.
COL_W = 545    # width of one of the two photo columns on a wide screen, px
CARD_W = 354   # width of a gallery card on a wide screen, px
NAMES = {"es": "Español", "en": "English", "fr": "Français", "pt": "Português"}


def license_name(lic, lang):
    return LICENSES.get(lic, {}).get(lang, lic)


def ratio(name):
    return CAP[name]["w"] / CAP[name]["h"]


def gallery(key):
    return next(g for g in GALLERIES if g["key"] == key)


def sizes(name):
    """The original, a thumbnail maker, and a test of the widths Commons can make for this
    file: only smaller than the original, except an SVG, which can be drawn at any width."""
    orig, tpl = media(name)
    fits = lambda w: name.lower().endswith(".svg") or w < CAP[name]["w"]
    return orig, (lambda w: tpl.replace("{w}", str(w)) if fits(w) else orig), fits


def preview(name):
    """The picture shown when a gallery page is shared."""
    return sizes(name)[1](1280)


def photo_header(lang, gal=None):
    t = T[lang]
    here = ' aria-current="page"' if gal is None else ' aria-current="true"'
    pages = "".join(
        f'<a href="/{PAGES[lang][k]}"' + (here if k == "photo" else "") + f">{esc(n)}</a>"
        for k, n in zip(("home", "photo"), t["nav"]))
    langs = "".join(
        f'<a href="/{path(l, "photo", gal)}" hreflang="{TAG[l]}" lang="{TAG[l]}" title="{NAMES[l]}"'
        + (' aria-current="true"' if l == lang else "") + f">{l.upper()}</a>"
        for l in PAGES)
    return (f'<a class="skip" href="#main">{esc(t["skip"])}</a>\n'
            f'<header class="masthead"><a class="who" href="/{PAGES[lang]["photo"]}">Wilfredo Rodríguez</a>'
            f'<nav class="menu" aria-label="{esc(t["nav_label"])}">{pages}</nav>'
            f'<nav class="menu" aria-label="{esc(t["lang_label"])}">{langs}</nav></header>')


def lede(title, body, tag="h2", anchor=None):
    ident = f' id="{anchor}"' if anchor else ""
    return f'<section class="lede"{ident}><{tag}>{esc(title)}</{tag}><div class="txt">\n{body}\n</div></section>'


def fig(name, lang, metas, i):
    """One photo of a grid. The data-* attributes feed the lightbox and its download links."""
    c = CAP[name]
    lb = T[lang]["photo"]["lb"]
    r = ratio(name)
    orig, th, fits = sizes(name)
    svg = name.lower().endswith(".svg")
    widths = [w for w in (1280, 1920, 3840) if fits(w)]
    size = size_text(c["bytes"], lang)
    olabel = lb["svg"].format(size=size) if svg else lb["orig"].format(dims=f"{c['w']}{NB}×{NB}{c['h']}{NB}px", size=size)
    srcset = ", ".join(f"{esc(th(w))} {w}w" for w in (500, 960, 1280) if fits(w)) or f"{esc(orig)} {c['w']}w"
    meta = "".join(f'<span class="meta">{m}</span>' for m in metas)
    return (
        f'<figure class="ph" style="--i:{i}" data-i="{i}" data-lic="{esc(license_name(c["lic"], lang))}" '
        f'data-tpl="{esc(media(name)[1])}" data-orig="{esc(orig)}" data-dl="{" ".join(map(str, widths))}" '
        f'data-olabel="{esc(olabel)}"' + (' data-png=""' if svg else f' data-w="{c["w"]}"') + ">"
        f'<a class="img" href="{esc(wiki("File:" + name))}">'
        f'<img src="{esc(th(960))}" srcset="{srcset}" '
        f'sizes="(max-width: 760px) calc(100vw - 32px), (max-width: 1200px) calc(50vw - 55px), {COL_W}px" '
        f'width="960" height="{round(960 / r)}" loading="lazy" decoding="async" alt="{esc(plain(c[lang]))}"></a>'
        f'<figcaption><span class="cap">{rich(c[lang])}</span>{meta}</figcaption></figure>'
    )


def grid(items, lang):
    """Two columns of photos. Each photo goes to the shorter column, so the columns end at
    about the same height; narrow screens show one column in the original order (--i)."""
    cols, height = [[], []], [0.0, 0.0]
    for i, (name, metas) in enumerate(items):
        k = 0 if height[0] <= height[1] else 1
        cols[k].append(fig(name, lang, metas, i))
        lines = -(-len(plain(CAP[name][lang])) // int(COL_W / 7)) + len(metas)   # about 7 px a character
        height[k] += COL_W / ratio(name) + 10 + 19 * lines + 44
    return '<div class="mason jg">' + "".join(f'<div class="col">\n' + "\n".join(c) + "\n</div>" for c in cols) + "</div>"


def cards(lang):
    """The galleries, each one a picture cut to 3:2 with the name under it, three to a row."""
    p = T[lang]["photo"]
    out = []
    for g in GALLERIES:
        orig, th, fits = sizes(g["cover"])
        srcset = ", ".join(f"{esc(th(w))} {w}w" for w in (500, 960) if fits(w))
        out.append(
            f'<a class="card" href="/{path(lang, "photo", g["key"])}">'
            f'<span class="cimg"><img src="{esc(th(500))}" srcset="{srcset}" '
            f'sizes="(max-width: 560px) calc(100vw - 32px), (max-width: 900px) 50vw, {CARD_W}px" '
            f'width="960" height="640" loading="lazy" decoding="async" alt=""></span>'
            f'<span class="cname">{esc(p["galleries"][g["key"]][0])}</span></a>')
    return f'<nav class="cards" aria-label="{esc(p["gal_label"])}">\n' + "\n".join(out) + "\n</nav>"


def gallery_list(lang, current, end=False):
    """The names of all the galleries; the one shown is marked."""
    p = T[lang]["photo"]
    links = "".join(
        f'<a href="/{path(lang, "photo", g["key"])}"' + (' aria-current="page"' if g["key"] == current else "")
        + f'>{esc(p["galleries"][g["key"]][0])}</a>' for g in GALLERIES)
    if end:
        return f'<div class="series end">{links}</div>'
    return f'<nav class="series" aria-label="{esc(p["gal_label"])}">{links}</nav>'


def photo_end(lang):
    """Footer links, the lightbox and the script, shared by all the photography pages."""
    p = T[lang]["photo"]
    lb = p["lb"]
    links = "".join(f"<li>{a(k, esc(n))}</li>" for k, n in p["links"])
    return f"""<footer class="pfoot"><ul>{links}</ul><p>{p["footer"]}</p></footer>

<dialog id="lb" aria-label="{esc(lb["label"])}" data-lic="{esc(lb["lic"])}">
<div class="box">
<div class="bar"><button type="button" class="prev" aria-label="{esc(lb["prev"])}">&#8249;</button><button type="button" class="next" aria-label="{esc(lb["next"])}">&#8250;</button><button type="button" class="close" aria-label="{esc(lb["close"])}">&#10005;</button></div>
<div class="stage"><img alt=""></div>
<div class="cap"><div class="t"></div><div class="m"></div>
<p class="dl"><span class="lbl">{esc(lb["dl"])}</span> <span class="links"></span></p>
<p><a class="go" href="{esc(L["fp"])}">{esc(lb["go"])}</a></p></div>
</div>
</dialog>
<script src="{asset("site.js")}" defer></script>
</body>
</html>
"""


def photo_page(lang):
    p = T[lang]["photo"]
    intro = f'<p>{p["intro"][0]}</p>\n<p>{esc(p["gal_p"])}</p>'
    finalists = grid([(f, [esc(p["poty"].format(y=POTY[f]))]) for f in sorted(POTY, key=POTY.get)], lang)
    about = ("\n".join(f"<p>{x}</p>" for x in p["intro"][1:] + [p["links_p"]])
             + f'\n<p><a href="{esc(L["fp"])}">{esc(p["all_fp"])}</a></p>')
    press = f'<p>{esc(p["exhibits"])}</p>\n<ul class="press">' + "".join(f"<li>{x}</li>" for x in p["press"]) + "</ul>"
    timeline = '<ol class="tl">' + "".join(f'<li><span class="y">{esc(y)}</span><span>{x}</span></li>'
                                           for y, x in p["timeline"]) + "</ol>"
    return f"""{head(lang, "photo")}
{photo_header(lang)}
<main class="pp" id="main">
{lede(p["h1"], intro, "h1")}
{cards(lang)}

{lede(p["fin_h"], f"<p>{p['fin_p']}</p>" + chr(10) + f"<p>{esc(p['view'])}</p>", anchor="poty")}
{finalists}

{lede(p["about_h"], about, anchor="about")}

{lede(p["press_h"], press)}

{lede(p["tl_h"], timeline)}
</main>
{photo_end(lang)}"""


def gallery_page(lang, key):
    p = T[lang]["photo"]
    name, text = p["galleries"][key]
    # the year it was taken, and for a finalist the year of its Picture of the Year contest
    metas = lambda f: ([str(CAP[f]["year"])] if CAP[f]["year"] else []) + (
        [esc(p["poty"].format(y=POTY[f]))] if f in POTY else [])
    body = f"<p>{esc(text)}</p>\n<p>{esc(p['view'])}</p>\n{gallery_list(lang, key)}"
    return f"""{head(lang, "photo", key)}
{photo_header(lang, key)}
<main class="pp" id="main">
{lede(name, body, "h1")}
{grid([(f, metas(f)) for f in gallery(key)["files"]], lang)}
{gallery_list(lang, key, end=True)}
</main>
{photo_end(lang)}"""


# ---------------------------------------------------------------- output
PAGE_LIST = [("home", None), ("photo", None)] + [("photo", g["key"]) for g in GALLERIES]


def sitemap():
    urls = []
    for kind, gal in PAGE_LIST:
        for lang in PAGES:
            alts = "".join(
                f'<xhtml:link rel="alternate" hreflang="{TAG[l]}" href="{SITE + path(l, kind, gal)}"/>' for l in PAGES)
            urls.append(f"<url><loc>{SITE + path(lang, kind, gal)}</loc><lastmod>{DATA['computed']}</lastmod>{alts}</url>")
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
            'xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + "\n".join(urls) + "\n</urlset>\n")


def check(text, where):
    """Visible text rules: no dashes or middle dots, no e-mail address, every in-page link has a target."""
    body = re.sub(r"<script.*?</script>", " ", text, flags=re.S)
    body = html.unescape(re.sub(r"<[^>]+>", " ", body))
    for bad in ("—", "–", "·"):
        if bad in body:
            raise SystemExit(f"{where}: {bad!r} in visible text")
    if re.search(r"[\w.+-]+@[\w-]+\.[\w.]+", re.sub(r"https?://\S+", "", body)):
        raise SystemExit(f"{where}: looks like an e-mail address")
    ids = set(re.findall(r'\bid="([^"]+)"', text))
    for target in re.findall(r'href="#([^"]+)"', text):
        if target not in ids:
            raise SystemExit(f"{where}: link to #{target}, which is not on the page")


def main():
    make = {"home": home_page, "photo": photo_page}
    for lang in PAGES:
        for kind, gal in PAGE_LIST:
            rel = path(lang, kind, gal) + "index.html"
            text = gallery_page(lang, gal) if gal else make[kind](lang)
            check(text, rel)
            out = ROOT / rel
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(text, encoding="utf-8")
            print(f"wrote {rel} ({len(text.encode()):,} bytes)")
    (ROOT / "sitemap.xml").write_text(sitemap(), encoding="utf-8")
    print(f"{len(POTY)} finalists and {len(IN_GALLERIES)} photos in {len(GALLERIES)} galleries")


if __name__ == "__main__":
    main()
