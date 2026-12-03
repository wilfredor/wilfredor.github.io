#!/usr/bin/env python3
"""Build the static pages of wilfredor.github.io in Spanish, English and French.

Data:
  data/fp_votes.tsv   every featured photo, ranked by index (support votes divided
                      by the median support votes of the featured pictures of its year)
  data/photos.json    yearly medians, Picture of the Year finalists and the captions
                      of the photos shown in the gallery
  The development part lives in this file: JOB_TAGS, SCRIPTS, PROJECTS and OLD hold
  what is the same in every language, T holds the texts.

Run:  python3 build.py
Writes index.html (es), en/index.html, fr/index.html and sitemap.xml.
"""
import csv
import html
import json
import re
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent
SITE = "https://wilfredor.github.io/"
C = "https://commons.wikimedia.org/wiki/"
GH = "https://github.com/wilfredor/"
NB = " "    # no-break space (French punctuation)
NNB = " "   # narrow no-break space (thousands)

PAGES = {"es": "", "en": "en/", "fr": "fr/"}
LOCALE = {"es": "es_ES", "en": "en_US", "fr": "fr_CA"}


def esc(s):
    return html.escape(s, quote=True)


def wiki(title):
    return C + quote(title.replace(" ", "_"), safe="/:,()'!*~._-")


def filepath(name, width=None):
    url = C + "Special:FilePath/" + quote(name.replace(" ", "_"), safe=",()'!*~._-")
    return url + (f"?width={width}" if width else "")


def rich(s):
    """Escape a caption and turn *text* into italics."""
    return re.sub(r"\*(.+?)\*", r"<i>\1</i>", esc(s))


def plain(s):
    return s.replace("*", "")


def num(n, lang):
    if lang == "en":
        return f"{n:,}"
    if lang == "es" and n < 10000:
        return str(n)
    return f"{n:,}".replace(",", NNB)


def dec(x, lang):
    s = f"{x:.2f}"
    return s if lang == "en" else s.replace(".", ",")


# ---------------------------------------------------------------- data
DATA = json.loads((ROOT / "data/photos.json").read_text(encoding="utf-8"))
MED = {int(y): v[0] for y, v in DATA["medians"].items()}
SAMPLE = {int(y): v[1] for y, v in DATA["medians"].items()}
POTY = DATA["poty"]
CAP = DATA["captions"]

with open(ROOT / "data/fp_votes.tsv", encoding="utf-8", newline="") as fh:
    ROWS = []
    for r in csv.DictReader(fh, delimiter="\t", quoting=csv.QUOTE_NONE):
        s, o, y = int(r["supports"]), int(r["opposes"]), int(r["year"])
        ROWS.append({
            "file": r["file"], "s": s, "o": o, "y": y, "idx": s / MED[y],
            "nom": "Commons:Featured picture candidates/" + (r["nomination"] or "File:" + r["file"]),
        })

TOP = ROWS[:DATA["top"]]
missing = [r["file"] for r in TOP if r["file"] not in CAP]
if missing:
    raise SystemExit("missing captions: " + "; ".join(missing))

N_FP, N_QI, N_VI, N_POTY = 246, 1823, 102, 5

# Development figures, counted on 2 December 2026.
N_EDITORS = 47     # other Commons users whose common.js loads at least one of the scripts
N_UPLOADER = 28    # of them, the ones loading commons-batch-uploader
N_LINES = 64000    # "about": 64,605 lines in src/ of commons-scripts
N_TESTS = 1300     # "more than": 1,363 assertion groups in 11 suites
DEV_SINCE = 2005

# ---------------------------------------------------------------- links
L = {
    "user": wiki("User:Wilfredor"),
    "talk": wiki("User talk:Wilfredor"),
    "fp": wiki("Category:Featured pictures by User:Wilfredor"),
    "qi": wiki("Category:Quality images by Wilfredor"),
    "vi": wiki("Category:Valued images by Wilfredor"),
    "poty": wiki("Category:Pictures of the Year (finalist) by Wilfredor"),
    "creator": wiki("Creator:Wilfredo Rafael Rodriguez Hernandez"),
    "fpc": wiki("Commons:Featured picture candidates"),
    "mop": wiki("Commons:Meet our photographers"),
    "wcf": wiki("Category:Photos par Wilfredor - WikiConvention francophone 2024"),
    "p2008": wiki("File:Wrist and hand deeper palmar dissection-numbers.svg"),
    "p2014": wiki("File:Detail of Mulher do chale verde by Cyprien Eugene Boulet.jpg"),
    "p2018": wiki("File:Château Frontenac city at night.jpg"),
    "p2020": wiki("File:Château Frontenac, Quebec city, Canada.jpg"),
    "p2023": wiki("File:Parc publique du Bois-de-Coulonge, Quebec ville, Canada.jpg"),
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
    "ramq": "https://www.ramq.gouv.qc.ca/",
}
PORTRAIT = filepath("User Wilfredor at Sao Paulo Zoo.tif", 500)
OG_IMAGE = filepath("Parc publique du Bois-de-Coulonge, Quebec ville, Canada.jpg", 1280)
SAME_AS = [L["wikidata"], L["user"], L["creator"], L["github"], L["gitlab_user"], L["linkedin"],
           L["flickr"], L["500px"], L["youtube"], L["instagram"], L["facebook"], L["blog"]]


def a(key, text):
    return f'<a href="{esc(L[key])}">{text}</a>'


# ---------------------------------------------------------------- development data
# Tags of each job, in the order of T[lang]["jobs"]; empty when the stack is not known.
JOB_TAGS = [
    ["C#", ".NET", "TypeScript", "REST", "Docker", "Azure DevOps"],
    [".NET", "C#"],
    [],
    ["C#", "JavaScript", "PHP", "SQL"],
]
# The Commons user scripts, most used first; each has a documentation page User:Wilfredor/<name>.
SCRIPTS = [
    "commons-batch-uploader", "fpc-voter", "fpc-archiver", "commons-nominator",
    "commons-listfiles-editor", "commons-promotion-filer", "commons-licence-conflicts",
    "commons-sdc-coords", "commons-subcat-overlap", "commons-social", "webamp",
]
TOOL_TAGS = ["JavaScript", "MediaWiki", "IndexedDB", "Node.js"]
# name None: the name comes from T[lang]["pname"]; links are (label key, link key).
PROJECTS = [
    {"key": "familybook", "name": "FamilyBook", "url": L["familybook"], "years": (2026,), "lic": "MIT",
     "tags": ["Rust", "GPUI", "SQLite"], "links": [("code", "familybook"), ("cli", "familybook_cli")]},
    {"key": "m1", "name": "m1-kernel", "url": L["m1"], "years": (2026,),
     "tags": ["Linux", "ARM64", "Shell", "Python"], "links": [("code", "m1"), ("research", "m1sleep")]},
    {"key": "toolbox", "name": "commons-toolbox", "url": L["toolbox"], "years": (2020, 2025),
     "tags": ["Python", "MediaWiki", "EXIF"], "links": [("code", "toolbox")]},
    {"key": "translator", "name": "wiki-script-translator", "url": L["translator"], "years": (2025,),
     "tags": ["JavaScript", "MediaWiki"], "links": [("code", "translator")]},
    {"key": "testvoc", "name": None, "url": L["testvoc"], "years": (2016, 2025),
     "tags": ["HTML", "CSS", "JavaScript"], "links": [("demo", "testvoc"), ("code", "testvoc_code")]},
]
# Earlier projects: key, year, repository, stack.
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
TOOLS_LINK = '<a href="#tools">{}</a>'

# ---------------------------------------------------------------- texts
T = {
    "es": {
        "title": "Wilfredo Rodríguez (Wilfredor) · desarrollador de software y fotógrafo",
        "desc": "Wilfredo Rodríguez (Wilfredor), desarrollador de software en Quebec (C#, .NET y TypeScript) y fotógrafo en Wikimedia Commons: experiencia, proyectos de código abierto, herramientas para Commons y fotos destacadas.",
        "sub": "Desarrollador de software y fotógrafo · Quebec, Canadá",
        "portrait_alt": "Wilfredo Rodríguez en el Zoológico de São Paulo",
        "skip": "Saltar al contenido",
        "nav_label": "Secciones",
        "nav": ["Desarrollo", "Proyectos", "Fotografía", "Trayectoria", "Contacto"],
        "intro": [
            "Soy desarrollador de software. Desde 2021 trabajo en la Régie de l'assurance maladie du Québec (RAMQ), el seguro de salud público de Quebec, donde hago aplicaciones web completas con C#, .NET y TypeScript, desde el modelo de datos hasta la interfaz. Programo profesionalmente desde 2005.",
            "En mi tiempo libre fotografío para " + a("user", "Wikimedia Commons") + ", donde más de 240 de mis fotos son imágenes destacadas, y escribo " + TOOLS_LINK.format("herramientas") + f" que hoy usan {N_EDITORS} editores de Commons.",
            "Nací en Guatire, Venezuela, viví en Maracaibo y en São Paulo, y desde 2017 vivo en la ciudad de Quebec. Hablo español, francés, inglés y portugués.",
        ],
        "cta": ("Mi trabajo de desarrollo", "Mis fotos"),
        "kpi": [
            ("#dev", "+20 años", f"desarrollando software, desde {DEV_SINCE}"),
            ("#tools", str(N_EDITORS), "editores de Commons usan mis herramientas"),
            ("fp", num(N_FP, "es"), "imágenes destacadas en Commons"),
            ("poty", str(N_POTY), "imágenes finalistas de la Imagen del Año"),
        ],
        "dev_h": "Desarrollo de software",
        "dev_lead": "Trabajo en el servidor y en la interfaz, y respondo por lo que entrego también cuando ya está en producción. Escribo pruebas automatizadas como parte de mi forma de programar.",
        "exp_h": "Experiencia",
        "jobs": [
            ("Desarrollador de software", "Régie de l'assurance maladie du Québec (RAMQ)", "Desde 2021",
             "Plataforma distribuida del seguro de salud público de Quebec, que cubre a 8,3 millones de personas. Llevo cada funcionalidad desde la primera conversación con el equipo de producto hasta producción: modelo de datos, API REST segura en C# y .NET, interfaz en TypeScript, pruebas automatizadas y entrega con Docker y Azure DevOps. También integro servicios externos de la red de salud detrás de interfaces estables."),
            ("Analista desarrollador, consultor", "Systematix", "2017 a 2021",
             f"Para la RAMQ y el Ministerio de Salud de Quebec, hice evolucionar y modernicé sistemas web administrativos en .NET, con pruebas unitarias y documentación técnica. También trabajé en RSIPA, la plataforma clínica del ministerio, que más de {num(20000, 'es')} profesionales usan día y noche."),
            ("Desarrollador web sénior, consultor", "Ford Motor Company", "2016 a 2017",
             f"Trabajé en la modernización del sistema de gestión de flotas que usan más de {num(8000, 'es')} clientes: construí la interfaz web, los servicios y la mensajería asíncrona que une los componentes, con datos que envían equipos instalados en los vehículos."),
            ("Puestos anteriores", "Fenyx do Brasil, Home Doctor, ENELVEN (hoy CORPOELEC), Musipan, Carritel y Sigo", "2005 a 2016",
             f"Entre otros proyectos: un sistema de análisis de riesgo financiero para {num(10000, 'es')} clientes, una plataforma de atención médica a domicilio, el sistema nacional de licitaciones y la facturación de la empresa eléctrica de Venezuela, que tiene 10 millones de clientes, y varios portales web y sistemas internos."),
        ],
        "skills_h": "Tecnologías",
        "skills": [
            ("Lenguajes", ["C#", "TypeScript", "JavaScript", "SQL", "Python", "Rust", "PHP", "Java", "C++"]),
            ("Web y servicios", [".NET", "API REST", "Angular", "React", "Node.js", "HTML y CSS"]),
            ("Datos", ["SQL Server", "Oracle", "PostgreSQL", "MySQL", "SQLite", "MongoDB", "Redis"]),
            ("Entrega", ["Docker", "Kubernetes", "Azure", "Azure DevOps", "CI/CD", "Git", "Linux"]),
            ("Práctica", ["Pruebas automatizadas", "Revisión de código", "Seguridad de API", "Agile y Kanban"]),
            ("Idiomas", ["Español", "Francés", "Inglés", "Portugués"]),
        ],
        "edu_h": "Formación",
        "edu": "Licenciatura en Informática, Universidad de Oriente, Venezuela, 2005, con el segundo mejor promedio de mi promoción.",
        "proj_h": "Proyectos",
        "proj_lead": "Lo que programo fuera del trabajo. Casi todo es de código abierto.",
        "tools_h": "Herramientas para Wikimedia Commons",
        "tools": [
            f"Once scripts de usuario que funcionan en el navegador de cada editor y solo se comunican con la API de Wikimedia. Sirven para subir lotes de fotos en segundo plano, leer una candidatura antes de votar, cerrar y archivar votaciones, nominar fotos y revisar licencias, categorías y coordenadas. Son unas {num(N_LINES, 'es')} líneas de JavaScript, sin dependencias ni compilación, con más de {num(N_TESTS, 'es')} grupos de pruebas automáticas.",
            f"<b>{N_EDITORS} editores de Commons</b> cargan al menos uno; el de subida por lotes lo usan {N_UPLOADER}. Datos del 2 de diciembre de 2026.",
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
        "tools_code": "Código y documentación en GitLab",
        "proj": {
            "familybook": "Aplicación de escritorio para genealogía. Funciona sin conexión y guarda todo en un solo archivo: árbol con varios diseños, sincronización opcional con FamilySearch, análisis de coincidencias de ADN, mapa de lugares y exportación a PDF. Para macOS, Windows y Linux. Antes había escrito familybook-cli, que arma un libro de la familia en PDF a partir de FamilySearch.",
            "m1": "Un kernel de Linux más liviano para Apple M1 con Fedora Asahi Remix, publicado como paquete RPM. Lo acompaña una investigación sobre la suspensión profunda del M1, que concluye que no se puede lograr desde m1n1: un cortafuegos del hardware, programado antes del arranque, rechaza las escrituras que hacen falta.",
            "toolbox": "Herramientas de línea de comandos para mantener archivos en Commons: añadir o quitar la geolocalización en el EXIF y en la página, traducir descripciones con Argos Translate y restaurar versiones anteriores.",
            "translator": "Script de usuario para Wikipedia que traduce plantillas de referencias e infoboxes del inglés al portugués, dentro del editor.",
            "testvoc": "Test vocacional en línea basado en el modelo RIASEC, con 48 preguntas y en 12 idiomas.",
        },
        "pname": {"testvoc": "Test vocacional"},
        "lbl": {"code": "Código", "demo": "Probarlo", "research": "Investigación", "cli": "familybook-cli", "lic": "licencia"},
        "range": "{a} a {b}",
        "contrib_h": "Contribuciones a otros proyectos",
        "contrib": [
            a("kiwix", "Kiwix") + " (2007), el lector de Wikipedia sin conexión: traduje la interfaz, programé parte del instalador y, con Emmanuel Engelhart, lo instalamos en cientos de centros de información de Venezuela.",
            a("fpcbot", "FPCBot") + " (2026), el bot que cuenta los votos de las candidaturas a imagen destacada en Commons: " + a("fpcbot_pr", "corregí un error") + " que lo detenía cuando una candidatura redirige a una sección.",
            a("v2c", "video2commons") + " (2026), que convierte y sube videos a Commons: " + a("v2c_pr", "propuse una API") + " para que otras herramientas, como mi script de subida por lotes, le puedan enviar videos. Está en revisión.",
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
        "old_more": a("github", "Todo mi código está en GitHub") + " y en " + a("gitlab_user", "el GitLab de Wikimedia") + ".",
        "photo_h": "Fotografía",
        "photo_intro": [
            "Desde 2006 comparto mis fotos en Wikimedia Commons con el usuario Wilfredor (entre 2015 y 2019 la cuenta se llamó The Photographer). La mayoría están en dominio público, para que cualquiera pueda usarlas sin pedir permiso. Fotografío ciudades, iglesias y museos, animales y plantas, y la vida diaria en Venezuela, Brasil, Canadá, Europa y otros lugares.",
            "Más de 240 de mis fotos son imágenes destacadas de Commons, y cinco de mis imágenes fueron finalistas de la Imagen del Año. Soy miembro de Wikimedia Venezuela y del Commons Photographers User Group.",
        ],
        "stats": [
            ("fp", num(N_FP, "es"), "imágenes destacadas"),
            ("qi", num(N_QI, "es"), "imágenes de calidad"),
            ("vi", num(N_VI, "es"), "imágenes valiosas"),
            ("poty", str(N_POTY), "imágenes finalistas de la Imagen del Año"),
            ("user", "+" + num(300000, "es"), "ediciones en Commons"),
            (None, "20 años", "en Commons, desde 2006"),
        ],
        "photos_h": "Mis fotos destacadas más votadas",
        "photos_lead": "Estas son las {n} fotos destacadas que recibieron más apoyo en su votación en Commons. Como en los primeros años votaba menos gente, cada foto se compara con las demás imágenes destacadas de su mismo año: el índice es el número de votos a favor dividido entre la mediana de ese año. Haz clic en una foto para verla en grande.",
        "meta": "{s} a favor, {o} en contra · {y} · índice {i}",
        "vote_title": "Ver la votación",
        "poty": "Finalista de la Imagen del Año {y}",
        "rank": "Puesto",
        "method_sum": "Cómo se calculó el índice",
        "method": "<p>Para cada foto se tomó el resultado de su votación en " + a("fpc", "Commons:Featured picture candidates") + ", es decir, los votos a favor y en contra al cierre. Para cada año se calculó la mediana de votos a favor de las imágenes destacadas de ese año, con una muestra de unas 300 candidaturas por año; para 2008 y de 2012 a 2014 se usaron todas las candidaturas aprobadas de febrero, junio y octubre. El índice es votos a favor ÷ mediana del año. Si dos fotos tienen el mismo índice, va primero la que quedó más arriba dentro de su año. Un conjunto de fotos cuenta como una sola votación. Datos del 2 de diciembre de 2026.</p><p>Mediana de votos a favor por año, con el tamaño de la muestra entre paréntesis:</p>",
        "full_sum": "Lista completa: las {n} fotos destacadas ordenadas por índice",
        "full_note": "No incluye las 5 ilustraciones en SVG.",
        "cols": ["#", "Foto", "A favor", "En contra", "Año", "Índice"],
        "all_fp": "Ver todas mis imágenes destacadas en Wikimedia Commons",
        "press_h": "Exposiciones y prensa",
        "exhibits": "Mis fotos se han expuesto en el Muséum national d'Histoire naturelle de París y en Maracaibo, en el Museo Lía Bermúdez y en la Velada de Santa Lucía. También las han usado la Encyclopaedia Britannica, libros y museos.",
        "press": [
            a("wmf2017", "Why does Venezuelan photographer Wilfredo Rodríguez donate his work to the world?") + ", de Samir Elsharbaty. Fundación Wikimedia, 22 de junio de 2017 (en inglés).",
            a("wp20", "Celebrating 20 years of Wikipedia") + " y " + a("story", "mi perfil") + ". Fundación Wikimedia, 2021 (en inglés).",
            a("estimulo", "Wikipedia cumple 20 años: 7 datos que la definen y un venezolano destacado") + ", de Giuliana Chiappe. El Estímulo, 18 de enero de 2021.",
            a("mop", "Meet our photographers") + ", perfil en Wikimedia Commons (en inglés).",
        ],
        "timeline_h": "Trayectoria",
        "timeline": [
            ("1982", "Nací en Guatire, Venezuela."),
            ("2005", "Me gradué en Informática en la Universidad de Oriente, núcleo Nueva Esparta, con el segundo mejor promedio de mi promoción, y empecé a trabajar como desarrollador. Ese año también empecé a colaborar con Wikipedia."),
            ("2006", "Abrí mi cuenta en Wikimedia Commons, Wilfredor."),
            ("2007", "Colaboré con " + a("kiwix", "Kiwix") + ", el lector de Wikipedia sin conexión: traduje la interfaz, programé parte del instalador y, con Emmanuel Engelhart, lo instalamos en cientos de centros de información de Venezuela."),
            ("2008", "La primera de mis cinco imágenes finalistas de la Imagen del Año de Commons: una " + a("p2008", "ilustración anatómica de la muñeca y la mano") + "."),
            ("2009", "Asistí a Wikimania en Buenos Aires."),
            ("hasta 2013", "Trabajé como desarrollador en ENELVEN, que luego pasó a ser CORPOELEC, en Maracaibo. Expuse fotos en la ciudad, entre otros lugares en el Museo Lía Bermúdez y en la Velada de Santa Lucía."),
            ("2013", "Asistí a Wikimania en Hong Kong y me mudé a São Paulo."),
            ("2014", "Finalista de la Imagen del Año con un " + a("p2014", "detalle del cuadro Mulher do chale verde") + ", de Cyprien Eugène Boulet."),
            ("2015", "Mi cuenta pasó a llamarse The Photographer; en 2019 volvió a ser Wilfredor."),
            ("2016", "Empecé como desarrollador web sénior, consultor, en Ford Motor Company."),
            ("2017", "Me instalé en la ciudad de Quebec y empecé como consultor de Systematix para la RAMQ y el Ministerio de Salud. La Fundación Wikimedia publicó " + a("wmf2017", "un artículo sobre mi trabajo") + "."),
            ("2018", "Finalista de la Imagen del Año con el " + a("p2018", "Château Frontenac de noche") + "."),
            ("2020", "Finalista de la Imagen del Año con " + a("p2020", "otra vista del Château Frontenac") + "."),
            ("2021", "Entré a la RAMQ como desarrollador de software. La Fundación Wikimedia me incluyó entre los voluntarios que presentó por " + a("wp20", "los 20 años de Wikipedia") + "."),
            ("2023", "Finalista de la Imagen del Año con " + a("p2023", "La Terre Mère") + ", una mosaicultura del parque del Bois-de-Coulonge."),
            ("2024", "Participé en la WikiConvention francophone en Quebec y " + a("wcf", "tomé fotos del encuentro") + "."),
            ("2026", "Publiqué " + TOOLS_LINK.format("mis herramientas para Commons") + f" en el GitLab de Wikimedia; hoy las usan {N_EDITORS} editores. En Commons tengo {num(N_FP, 'es')} imágenes destacadas, {num(N_QI, 'es')} imágenes de calidad y {num(N_VI, 'es')} imágenes valiosas."),
        ],
        "contact_h": "Contacto",
        "contact": "Para propuestas de trabajo, escríbeme por " + a("linkedin", "LinkedIn") + ". Para todo lo demás, deja un mensaje en " + a("talk", "mi página de discusión de Commons") + ".",
        "groups": [
            ("Desarrollo", [a("github", "GitHub"), a("gitlab_user", "GitLab de Wikimedia"), a("linkedin", "LinkedIn")]),
            ("Wikimedia", [a("user", "Commons") + ", mis fotos", a("fp", "Imágenes destacadas"), a("qi", "Imágenes de calidad"),
                           a("vi", "Imágenes valiosas"), a("creator", "Página de autor en Commons"), a("wikidata", "Wikidata")]),
            ("Otras cuentas", [a("flickr", "Flickr"), a("500px", "500px"), a("youtube", "YouTube"), a("instagram", "Instagram"),
                               a("facebook", "Facebook"), a("blog", "Blog") + ", De serrer les dents (2009 a 2013)"]),
        ],
        "footer": "Fotos de Wilfredo Rodríguez (Wilfredor), alojadas en Wikimedia Commons. La mayoría están en dominio público (CC0) y algunas tienen licencia CC BY-SA 4.0; cada foto enlaza a su página en Commons, donde figura su licencia. Datos del 2 de diciembre de 2026. " + a("site_code", "El código de este sitio está en GitHub") + ".",
        "lb": {"label": "Foto ampliada", "prev": "Anterior", "next": "Siguiente", "close": "Cerrar", "go": "Ver en Commons", "lic": "Licencia"},
    },
    "en": {
        "title": "Wilfredo Rodríguez (Wilfredor) · software developer and photographer",
        "desc": "Wilfredo Rodríguez (Wilfredor), software developer in Quebec City (C#, .NET and TypeScript) and photographer on Wikimedia Commons: experience, open source projects, tools for Commons and featured pictures.",
        "sub": "Software developer and photographer · Quebec City, Canada",
        "portrait_alt": "Wilfredo Rodríguez at the São Paulo Zoo",
        "skip": "Skip to content",
        "nav_label": "Sections",
        "nav": ["Development", "Projects", "Photography", "Timeline", "Contact"],
        "intro": [
            "I am a software developer. Since 2021 I have worked at the Régie de l'assurance maladie du Québec (RAMQ), Quebec's public health insurer, where I build complete web applications with C#, .NET and TypeScript, from the data model to the interface. I have been programming professionally since 2005.",
            "In my spare time I photograph for " + a("user", "Wikimedia Commons") + ", where more than 240 of my photos are featured pictures, and I write " + TOOLS_LINK.format("tools") + f" that {N_EDITORS} Commons editors now use.",
            "I was born in Guatire, Venezuela, lived in Maracaibo and São Paulo, and have lived in Quebec City since 2017. I speak Spanish, French, English and Portuguese.",
        ],
        "cta": ("My development work", "My photos"),
        "kpi": [
            ("#dev", "20+ years", f"building software, since {DEV_SINCE}"),
            ("#tools", str(N_EDITORS), "Commons editors use my tools"),
            ("fp", num(N_FP, "en"), "featured pictures on Commons"),
            ("poty", str(N_POTY), "Picture of the Year finalists"),
        ],
        "dev_h": "Software development",
        "dev_lead": "I work on the server and on the interface, and I answer for what I ship once it is in production too. Automated tests are part of how I write code.",
        "exp_h": "Experience",
        "jobs": [
            ("Software developer", "Régie de l'assurance maladie du Québec (RAMQ)", "Since 2021",
             "Distributed platform of Quebec's public health insurer, which covers 8.3 million people. I take each feature from the first conversation with the product team to production: data model, secure REST API in C# and .NET, TypeScript interface, automated tests and delivery with Docker and Azure DevOps. I also integrate external services of the health network behind stable interfaces."),
            ("Programmer analyst, consultant", "Systematix", "2017 to 2021",
             f"For the RAMQ and Quebec's Ministry of Health, I evolved and modernized administrative web systems in .NET, with unit tests and technical documentation. I also worked on RSIPA, the ministry's clinical platform, used day and night by more than {num(20000, 'en')} health professionals."),
            ("Senior web developer, consultant", "Ford Motor Company", "2016 to 2017",
             f"I worked on the modernization of the fleet management system used by more than {num(8000, 'en')} customers: I built the web interface, the services and the asynchronous messaging between components, with data sent by devices installed in the vehicles."),
            ("Earlier roles", "Fenyx do Brasil, Home Doctor, ENELVEN (now CORPOELEC), Musipan, Carritel and Sigo", "2005 to 2016",
             f"Among other projects: a financial risk analysis system for {num(10000, 'en')} clients, a home care platform, the national tendering system and the billing of Venezuela's electric utility, which has 10 million customers, and several web portals and internal systems."),
        ],
        "skills_h": "Technologies",
        "skills": [
            ("Languages", ["C#", "TypeScript", "JavaScript", "SQL", "Python", "Rust", "PHP", "Java", "C++"]),
            ("Web and services", [".NET", "REST APIs", "Angular", "React", "Node.js", "HTML and CSS"]),
            ("Data", ["SQL Server", "Oracle", "PostgreSQL", "MySQL", "SQLite", "MongoDB", "Redis"]),
            ("Delivery", ["Docker", "Kubernetes", "Azure", "Azure DevOps", "CI/CD", "Git", "Linux"]),
            ("Practice", ["Automated testing", "Code review", "API security", "Agile and Kanban"]),
            ("Spoken languages", ["Spanish", "French", "English", "Portuguese"]),
        ],
        "edu_h": "Education",
        "edu": "Licenciatura en Informática (computer science degree), Universidad de Oriente, Venezuela, 2005, second in my class.",
        "proj_h": "Projects",
        "proj_lead": "What I build outside work. Almost all of it is open source.",
        "tools_h": "Tools for Wikimedia Commons",
        "tools": [
            f"Eleven user scripts that run in each editor's browser and talk only to the Wikimedia API. They upload batches of photos in the background, help read a nomination before voting, close and archive votes, nominate photos, and check licenses, categories and coordinates. About {num(N_LINES, 'en')} lines of JavaScript with no dependencies and no build step, covered by more than {num(N_TESTS, 'en')} groups of automated tests.",
            f"<b>{N_EDITORS} Commons editors</b> load at least one of them; {N_UPLOADER} use the batch uploader. Figures from 2 December 2026.",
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
        "tools_code": "Code and documentation on GitLab",
        "proj": {
            "familybook": "Desktop genealogy app. It works offline and keeps everything in a single file: family tree with several layouts, optional FamilySearch sync, DNA match analysis, a map of places and PDF export. For macOS, Windows and Linux. Before it I wrote familybook-cli, which builds a family book in PDF from FamilySearch.",
            "m1": "A lighter Linux kernel for Apple M1 on Fedora Asahi Remix, published as an RPM package. It comes with research on M1 deep sleep, which concludes that it cannot be done from m1n1: a hardware firewall, set up before boot, rejects the writes it needs.",
            "toolbox": "Command line tools to maintain files on Commons: add or remove geolocation in the EXIF and on the page, translate descriptions with Argos Translate and restore earlier versions.",
            "translator": "A Wikipedia user script that translates reference and infobox templates from English to Portuguese, inside the editor.",
            "testvoc": "An online career interest test based on the RIASEC model, with 48 questions in 12 languages.",
        },
        "pname": {"testvoc": "Career test"},
        "lbl": {"code": "Code", "demo": "Try it", "research": "Research", "cli": "familybook-cli", "lic": "license"},
        "range": "{a} to {b}",
        "contrib_h": "Contributions to other projects",
        "contrib": [
            a("kiwix", "Kiwix") + " (2007), the offline Wikipedia reader: I translated the interface, wrote part of the installer and, with Emmanuel Engelhart, installed it in hundreds of information centres in Venezuela.",
            a("fpcbot", "FPCBot") + " (2026), the bot that counts the votes of featured picture nominations on Commons: " + a("fpcbot_pr", "I fixed an error") + " that stopped it when a nomination redirects to a section.",
            a("v2c", "video2commons") + " (2026), which converts and uploads videos to Commons: " + a("v2c_pr", "I proposed an API") + " so that other tools, like my batch uploader, can send it videos. It is under review.",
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
        "old_more": a("github", "All my code is on GitHub") + " and on " + a("gitlab_user", "Wikimedia's GitLab") + ".",
        "photo_h": "Photography",
        "photo_intro": [
            "Since 2006 I have shared my photos on Wikimedia Commons as Wilfredor (from 2015 to 2019 the account was called The Photographer). Most of them are in the public domain, so anyone can use them without asking. I photograph cities, churches and museums, animals and plants, and everyday life in Venezuela, Brazil, Canada, Europe and elsewhere.",
            "More than 240 of my photos are featured pictures on Commons, and five of my images were Picture of the Year finalists. I am a member of Wikimedia Venezuela and of the Commons Photographers User Group.",
        ],
        "stats": [
            ("fp", num(N_FP, "en"), "featured pictures"),
            ("qi", num(N_QI, "en"), "quality images"),
            ("vi", num(N_VI, "en"), "valued images"),
            ("poty", str(N_POTY), "Picture of the Year finalists"),
            ("user", num(300000, "en") + "+", "edits on Commons"),
            (None, "20 years", "on Commons, since 2006"),
        ],
        "photos_h": "My most voted featured pictures",
        "photos_lead": "These are the {n} featured pictures that got the most support in their Commons vote. Fewer people voted in the early years, so each photo is compared with the other featured pictures of the same year: the index is the number of support votes divided by that year's median. Click a photo to see it larger.",
        "meta": "{s} support, {o} oppose · {y} · index {i}",
        "vote_title": "See the vote",
        "poty": "Picture of the Year finalist {y}",
        "rank": "Rank",
        "method_sum": "How the index was calculated",
        "method": "<p>For each photo, the result of its vote on " + a("fpc", "Commons:Featured picture candidates") + " was taken: the support and oppose votes at closing. For each year, the median number of support votes of that year's featured pictures was calculated from a sample of about 300 nominations per year; for 2008 and for 2012 to 2014, all successful nominations from February, June and October were used. The index is support votes ÷ the median of the year. When two photos have the same index, the one that ranked higher within its year comes first. A set of photos counts as one vote. Data from 2 December 2026.</p><p>Median support votes per year, with the sample size in parentheses:</p>",
        "full_sum": "Full list: all {n} featured photos ranked by index",
        "full_note": "The 5 SVG illustrations are not included.",
        "cols": ["#", "Photo", "Support", "Oppose", "Year", "Index"],
        "all_fp": "See all my featured pictures on Wikimedia Commons",
        "press_h": "Exhibitions and press",
        "exhibits": "My photos have been exhibited at the Muséum national d'Histoire naturelle in Paris and in Maracaibo, at the Museo Lía Bermúdez and the Velada de Santa Lucía. They have also been used by the Encyclopaedia Britannica, in books and by museums.",
        "press": [
            a("wmf2017", "Why does Venezuelan photographer Wilfredo Rodríguez donate his work to the world?") + ", by Samir Elsharbaty. Wikimedia Foundation, 22 June 2017.",
            a("wp20", "Celebrating 20 years of Wikipedia") + " and " + a("story", "my profile") + ". Wikimedia Foundation, 2021.",
            a("estimulo", "Wikipedia cumple 20 años: 7 datos que la definen y un venezolano destacado") + ", by Giuliana Chiappe. El Estímulo, 18 January 2021 (in Spanish).",
            a("mop", "Meet our photographers") + ", profile on Wikimedia Commons.",
        ],
        "timeline_h": "Timeline",
        "timeline": [
            ("1982", "Born in Guatire, Venezuela."),
            ("2005", "Graduated in computer science (Licenciatura en Informática) from the Universidad de Oriente, Nueva Esparta campus, second in my class, and started working as a developer. That year I also started contributing to Wikipedia."),
            ("2006", "Opened my Wikimedia Commons account, Wilfredor."),
            ("2007", "Worked with " + a("kiwix", "Kiwix") + ", the offline Wikipedia reader: I translated the interface, wrote part of the installer and, with Emmanuel Engelhart, installed it in hundreds of information centres in Venezuela."),
            ("2008", "The first of my five Picture of the Year finalists on Commons: an " + a("p2008", "anatomical illustration of the wrist and hand") + "."),
            ("2009", "Attended Wikimania in Buenos Aires."),
            ("until 2013", "Worked as a developer at ENELVEN, later CORPOELEC, in Maracaibo. Exhibited photos in the city, among other places at the Museo Lía Bermúdez and the Velada de Santa Lucía."),
            ("2013", "Attended Wikimania in Hong Kong and moved to São Paulo."),
            ("2014", "Picture of the Year finalist with a " + a("p2014", "detail of the painting Mulher do chale verde") + " by Cyprien Eugène Boulet."),
            ("2015", "My account was renamed The Photographer; in 2019 it became Wilfredor again."),
            ("2016", "Started as a senior web developer, consultant, at Ford Motor Company."),
            ("2017", "Settled in Quebec City and started as a Systematix consultant for the RAMQ and the Ministry of Health. The Wikimedia Foundation published " + a("wmf2017", "an article about my work") + "."),
            ("2018", "Picture of the Year finalist with the " + a("p2018", "Château Frontenac at night") + "."),
            ("2020", "Picture of the Year finalist with " + a("p2020", "another view of the Château Frontenac") + "."),
            ("2021", "Joined the RAMQ as a software developer. The Wikimedia Foundation featured me among the volunteers it presented for " + a("wp20", "Wikipedia's 20th birthday") + "."),
            ("2023", "Picture of the Year finalist with " + a("p2023", "La Terre Mère") + ", a plant sculpture in Bois-de-Coulonge Park."),
            ("2024", "Took part in the WikiConvention francophone in Quebec City and " + a("wcf", "photographed the event") + "."),
            ("2026", "Published " + TOOLS_LINK.format("my tools for Commons") + f" on Wikimedia's GitLab; {N_EDITORS} editors use them today. On Commons I have {num(N_FP, 'en')} featured pictures, {num(N_QI, 'en')} quality images and {num(N_VI, 'en')} valued images."),
        ],
        "contact_h": "Contact",
        "contact": "For work, write to me on " + a("linkedin", "LinkedIn") + ". For anything else, leave a message on " + a("talk", "my Commons talk page") + ".",
        "groups": [
            ("Development", [a("github", "GitHub"), a("gitlab_user", "Wikimedia GitLab"), a("linkedin", "LinkedIn")]),
            ("Wikimedia", [a("user", "Commons") + ", my photos", a("fp", "Featured pictures"), a("qi", "Quality images"),
                           a("vi", "Valued images"), a("creator", "Creator page on Commons"), a("wikidata", "Wikidata")]),
            ("Other accounts", [a("flickr", "Flickr"), a("500px", "500px"), a("youtube", "YouTube"), a("instagram", "Instagram"),
                                a("facebook", "Facebook"), a("blog", "Blog") + ", De serrer les dents (2009 to 2013)"]),
        ],
        "footer": "Photos by Wilfredo Rodríguez (Wilfredor), hosted on Wikimedia Commons. Most are in the public domain (CC0) and some are licensed CC BY-SA 4.0; each photo links to its Commons page, which shows its license. Figures from 2 December 2026. " + a("site_code", "The code of this site is on GitHub") + ".",
        "lb": {"label": "Enlarged photo", "prev": "Previous", "next": "Next", "close": "Close", "go": "View on Commons", "lic": "License"},
    },
    "fr": {
        "title": "Wilfredo Rodríguez (Wilfredor) · développeur logiciel et photographe",
        "desc": f"Wilfredo Rodríguez (Wilfredor), développeur logiciel à Québec (C#, .NET et TypeScript) et photographe sur Wikimedia Commons{NB}: expérience, projets libres, outils pour Commons et images remarquables.",
        "sub": "Développeur logiciel et photographe · Québec, Canada",
        "portrait_alt": "Wilfredo Rodríguez au zoo de São Paulo",
        "skip": "Aller au contenu",
        "nav_label": "Sections",
        "nav": ["Développement", "Projets", "Photographie", "Parcours", "Contact"],
        "intro": [
            "Je suis développeur logiciel. Depuis 2021, je travaille à la Régie de l'assurance maladie du Québec (RAMQ), où je réalise des applications Web complètes en C#, .NET et TypeScript, du modèle de données jusqu'à l'interface. Je programme professionnellement depuis 2005.",
            "Dans mes temps libres, je photographie pour " + a("user", "Wikimedia Commons") + ", où plus de 240 de mes photos sont des images remarquables, et j'écris des " + TOOLS_LINK.format("outils") + f" qu'utilisent aujourd'hui {N_EDITORS} membres de la communauté de Commons.",
            "Originaire de Guatire, au Venezuela, j'ai vécu à Maracaibo et à São Paulo, et j'habite à Québec depuis 2017. Je parle espagnol, français, anglais et portugais.",
        ],
        "cta": ("Mon travail de développement", "Mes photos"),
        "kpi": [
            ("#dev", "+20 ans", f"de développement logiciel, depuis {DEV_SINCE}"),
            ("#tools", str(N_EDITORS), "membres de Commons utilisent mes outils"),
            ("fp", num(N_FP, "fr"), "images remarquables sur Commons"),
            ("poty", str(N_POTY), "images finalistes de l'Image de l'année"),
        ],
        "dev_h": "Développement logiciel",
        "dev_lead": "Je travaille côté serveur et côté interface, et je reste responsable de ce que je livre une fois en production. Les tests automatisés font partie de ma façon d'écrire du code.",
        "exp_h": "Expérience",
        "jobs": [
            ("Développeur logiciel", "Régie de l'assurance maladie du Québec (RAMQ)", "Depuis 2021",
             f"Plateforme répartie de l'assureur public du Québec, au service de 8,3 millions de personnes assurées. Je prends chaque fonctionnalité de la première discussion avec l'équipe produit jusqu'à la mise en production{NB}: modèle de données, API REST sécurisée en C# et .NET, interface TypeScript, tests automatisés et livraison avec Docker et Azure DevOps. J'intègre aussi des services externes du réseau de la santé derrière des interfaces stables."),
            ("Analyste développeur, consultant", "Systematix", "2017 à 2021",
             f"Pour la RAMQ et le ministère de la Santé, j'ai fait évoluer et modernisé des systèmes Web administratifs en .NET, avec tests unitaires et documentation technique. J'ai aussi contribué à RSIPA, la plateforme clinique du ministère, utilisée jour et nuit par plus de {num(20000, 'fr')} intervenants."),
            ("Développeur Web sénior, consultant", "Ford Motor Company", "2016 à 2017",
             f"J'ai participé à la modernisation du système de gestion de flotte utilisé par plus de {num(8000, 'fr')} clients{NB}: j'ai construit l'interface Web, les services et la messagerie asynchrone qui relie les composants, avec des données transmises par des équipements installés dans les véhicules."),
            ("Postes antérieurs", "Fenyx do Brasil, Home Doctor, ENELVEN (aujourd'hui CORPOELEC), Musipan, Carritel et Sigo", "2005 à 2016",
             f"Entre autres projets{NB}: un système d'analyse de risque financier pour {num(10000, 'fr')} clients, une plateforme de soins à domicile, le système national d'appels d'offres et la facturation du distributeur d'électricité vénézuélien, qui compte 10 millions de clients, ainsi que des portails Web et des systèmes internes."),
        ],
        "skills_h": "Technologies",
        "skills": [
            ("Langages", ["C#", "TypeScript", "JavaScript", "SQL", "Python", "Rust", "PHP", "Java", "C++"]),
            ("Web et services", [".NET", "API REST", "Angular", "React", "Node.js", "HTML et CSS"]),
            ("Données", ["SQL Server", "Oracle", "PostgreSQL", "MySQL", "SQLite", "MongoDB", "Redis"]),
            ("Livraison", ["Docker", "Kubernetes", "Azure", "Azure DevOps", "CI/CD", "Git", "Linux"]),
            ("Pratiques", ["Tests automatisés", "Revue de code", "Sécurité des API", "Agile et Kanban"]),
            ("Langues", ["Espagnol", "Français", "Anglais", "Portugais"]),
        ],
        "edu_h": "Formation",
        "edu": "Licenciatura en Informática (diplôme en informatique), Universidad de Oriente, Venezuela, 2005, deuxième de ma promotion.",
        "proj_h": "Projets",
        "proj_lead": "Ce que je programme en dehors du travail. Presque tout est en code source ouvert.",
        "tools_h": "Outils pour Wikimedia Commons",
        "tools": [
            f"Onze scripts utilisateur qui s'exécutent dans le navigateur de chaque personne et ne communiquent qu'avec l'API de Wikimedia. Ils servent à téléverser des lots de photos en arrière-plan, à lire une candidature avant de voter, à clore et archiver les votes, à proposer des photos et à vérifier licences, catégories et coordonnées. Environ {num(N_LINES, 'fr')} lignes de JavaScript, sans dépendances ni compilation, avec plus de {num(N_TESTS, 'fr')} groupes de tests automatisés.",
            f"<b>{N_EDITORS} membres de Commons</b> en chargent au moins un{NB}; {N_UPLOADER} utilisent le téléverseur par lots. Données du 2 décembre 2026.",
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
        "tools_code": "Code et documentation sur GitLab",
        "proj": {
            "familybook": f"Application de bureau de généalogie. Elle fonctionne hors ligne et garde tout dans un seul fichier{NB}: arbre avec plusieurs mises en page, synchronisation facultative avec FamilySearch, analyse des correspondances ADN, carte des lieux et export en PDF. Pour macOS, Windows et Linux. Avant, j'avais écrit familybook-cli, qui produit un livre de famille en PDF à partir de FamilySearch.",
            "m1": f"Un noyau Linux allégé pour Apple M1 sous Fedora Asahi Remix, publié en paquet RPM. Il s'accompagne d'une recherche sur la veille profonde du M1, qui conclut qu'elle est impossible depuis m1n1{NB}: un pare-feu matériel, configuré avant le démarrage, rejette les écritures nécessaires.",
            "toolbox": f"Outils en ligne de commande pour l'entretien des fichiers sur Commons{NB}: ajouter ou retirer la géolocalisation dans l'EXIF et sur la page, traduire des descriptions avec Argos Translate et restaurer des versions antérieures.",
            "translator": "Un script utilisateur pour Wikipédia qui traduit les modèles de références et d'infobox de l'anglais au portugais, dans l'éditeur.",
            "testvoc": "Un test d'orientation en ligne basé sur le modèle RIASEC, avec 48 questions en 12 langues.",
        },
        "pname": {"testvoc": "Test d'orientation"},
        "lbl": {"code": "Code", "demo": "L'essayer", "research": "Recherche", "cli": "familybook-cli", "lic": "licence"},
        "range": "{a} à {b}",
        "contrib_h": "Contributions à d'autres projets",
        "contrib": [
            a("kiwix", "Kiwix") + f" (2007), le lecteur de Wikipédia hors ligne{NB}: j'ai traduit l'interface, écrit une partie du programme d'installation et, avec Emmanuel Engelhart, nous l'avons installé dans des centaines de centres d'information au Venezuela.",
            a("fpcbot", "FPCBot") + f" (2026), le robot qui compte les votes des candidatures aux images remarquables sur Commons{NB}: " + a("fpcbot_pr", "j'ai corrigé une erreur") + " qui l'arrêtait quand une candidature redirige vers une section.",
            a("v2c", "video2commons") + f" (2026), qui convertit et téléverse des vidéos sur Commons{NB}: " + a("v2c_pr", "j'ai proposé une API") + " pour que d'autres outils, comme mon téléverseur par lots, puissent lui envoyer des vidéos. La proposition est à l'étude.",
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
        "old_more": a("github", "Tout mon code est sur GitHub") + " et sur " + a("gitlab_user", "le GitLab de Wikimedia") + ".",
        "photo_h": "Photographie",
        "photo_intro": [
            "Depuis 2006, je partage mes photos sur Wikimedia Commons sous le nom Wilfredor (de 2015 à 2019, le compte s'appelait The Photographer). La plupart sont dans le domaine public, pour que tout le monde puisse les utiliser sans demander la permission. Je photographie des villes, des églises et des musées, des animaux et des plantes, et la vie quotidienne au Venezuela, au Brésil, au Canada, en Europe et ailleurs.",
            "Plus de 240 de mes photos sont des images remarquables sur Commons, et cinq de mes images ont été finalistes de l'Image de l'année. Je suis membre de Wikimedia Venezuela et du Commons Photographers User Group.",
        ],
        "stats": [
            ("fp", num(N_FP, "fr"), "images remarquables"),
            ("qi", num(N_QI, "fr"), "images de qualité"),
            ("vi", num(N_VI, "fr"), "images de valeur"),
            ("poty", str(N_POTY), "images finalistes de l'Image de l'année"),
            ("user", "+" + num(300000, "fr"), "modifications sur Commons"),
            (None, "20 ans", "sur Commons, depuis 2006"),
        ],
        "photos_h": "Mes images remarquables les plus votées",
        "photos_lead": f"Voici les {{n}} images remarquables qui ont reçu le plus d'appuis lors de leur vote sur Commons. Comme il y avait moins de votants dans les premières années, chaque photo est comparée aux autres images remarquables de la même année{NB}: l'indice est le nombre de votes pour divisé par la médiane de cette année. Cliquez sur une photo pour l'agrandir.",
        "meta": "{s} pour, {o} contre · {y} · indice {i}",
        "vote_title": "Voir le vote",
        "poty": "Finaliste de l'Image de l'année {y}",
        "rank": "Rang",
        "method_sum": "Comment l'indice a été calculé",
        "method": "<p>Pour chaque photo, on a pris le résultat de son vote sur " + a("fpc", "Commons:Featured picture candidates") + f", c'est-à-dire les votes pour et contre à la clôture. Pour chaque année, on a calculé la médiane des votes pour des images remarquables de cette année, à partir d'un échantillon d'environ 300 candidatures par année{NB}; pour 2008 et de 2012 à 2014, on a utilisé toutes les candidatures retenues de février, juin et octobre. L'indice est votes pour ÷ médiane de l'année. À indice égal, la photo la mieux placée dans son année passe devant. Un ensemble de photos compte comme un seul vote. Données du 2 décembre 2026.</p><p>Médiane des votes pour par année, avec la taille de l'échantillon entre parenthèses{NB}:</p>",
        "full_sum": f"Liste complète{NB}: les {{n}} photos remarquables classées par indice",
        "full_note": "Les 5 illustrations SVG ne sont pas incluses.",
        "cols": ["#", "Photo", "Pour", "Contre", "Année", "Indice"],
        "all_fp": "Voir toutes mes images remarquables sur Wikimedia Commons",
        "press_h": "Expositions et presse",
        "exhibits": "Mes photos ont été exposées au Muséum national d'Histoire naturelle à Paris et à Maracaibo, au Museo Lía Bermúdez et à la Velada de Santa Lucía. L'Encyclopaedia Britannica, des livres et des musées les ont aussi utilisées.",
        "press": [
            a("wmf2017", "Why does Venezuelan photographer Wilfredo Rodríguez donate his work to the world?") + ", de Samir Elsharbaty. Fondation Wikimedia, 22 juin 2017 (en anglais).",
            a("wp20", "Celebrating 20 years of Wikipedia") + " et " + a("story", "mon profil") + ". Fondation Wikimedia, 2021 (en anglais).",
            a("estimulo", "Wikipedia cumple 20 años: 7 datos que la definen y un venezolano destacado") + ", de Giuliana Chiappe. El Estímulo, 18 janvier 2021 (en espagnol).",
            a("mop", "Meet our photographers") + ", profil sur Wikimedia Commons (en anglais).",
        ],
        "timeline_h": "Parcours",
        "timeline": [
            ("1982", "Naissance à Guatire, au Venezuela."),
            ("2005", "Diplôme en informatique (Licenciatura en Informática) de l'Universidad de Oriente, campus de Nueva Esparta, deuxième de ma promotion, et premier emploi en développement. Début de mes contributions à Wikipédia."),
            ("2006", "Création de mon compte Wikimedia Commons, Wilfredor."),
            ("2007", "Collaboration avec " + a("kiwix", "Kiwix") + f", le lecteur de Wikipédia hors ligne{NB}: traduction de l'interface, une partie du programme d'installation et, avec Emmanuel Engelhart, son installation dans des centaines de centres d'information au Venezuela."),
            ("2008", f"La première de mes cinq images finalistes de l'Image de l'année de Commons{NB}: une " + a("p2008", "illustration anatomique du poignet et de la main") + "."),
            ("2009", "Wikimania à Buenos Aires."),
            ("jusqu'en 2013", "Développement de logiciels chez ENELVEN, devenue CORPOELEC, à Maracaibo. Expositions de photos dans la ville, entre autres au Museo Lía Bermúdez et à la Velada de Santa Lucía."),
            ("2013", "Wikimania à Hong Kong et installation à São Paulo."),
            ("2014", "Finaliste de l'Image de l'année avec un " + a("p2014", "détail du tableau Mulher do chale verde") + " de Cyprien Eugène Boulet."),
            ("2015", f"Mon compte est renommé The Photographer{NB}; il redevient Wilfredor en 2019."),
            ("2016", "Poste de développeur Web sénior, consultant, chez Ford Motor Company."),
            ("2017", "Installation à Québec et début comme consultant de Systematix pour la RAMQ et le ministère de la Santé. La Fondation Wikimedia publie " + a("wmf2017", "un article sur mon travail") + "."),
            ("2018", "Finaliste de l'Image de l'année avec le " + a("p2018", "Château Frontenac la nuit") + "."),
            ("2020", "Finaliste de l'Image de l'année avec " + a("p2020", "une autre vue du Château Frontenac") + "."),
            ("2021", "Entrée à la RAMQ comme développeur logiciel. La Fondation Wikimedia me présente parmi les bénévoles mis en avant pour " + a("wp20", "les 20 ans de Wikipédia") + "."),
            ("2023", "Finaliste de l'Image de l'année avec " + a("p2023", "La Terre Mère") + ", une mosaïculture du parc du Bois-de-Coulonge."),
            ("2024", "Participation à la WikiConvention francophone à Québec, dont j'ai " + a("wcf", "pris des photos") + "."),
            ("2026", "Publication de " + TOOLS_LINK.format("mes outils pour Commons") + f" sur le GitLab de Wikimedia{NB}; {N_EDITORS} membres de Commons les utilisent aujourd'hui. Sur Commons, {num(N_FP, 'fr')} images remarquables, {num(N_QI, 'fr')} images de qualité et {num(N_VI, 'fr')} images de valeur."),
        ],
        "contact_h": "Contact",
        "contact": "Pour le travail, écrivez-moi sur " + a("linkedin", "LinkedIn") + ". Pour le reste, laissez un message sur " + a("talk", "ma page de discussion sur Commons") + ".",
        "groups": [
            ("Développement", [a("github", "GitHub"), a("gitlab_user", "GitLab de Wikimedia"), a("linkedin", "LinkedIn")]),
            ("Wikimedia", [a("user", "Commons") + ", mes photos", a("fp", "Images remarquables"), a("qi", "Images de qualité"),
                           a("vi", "Images de valeur"), a("creator", "Page Creator sur Commons"), a("wikidata", "Wikidata")]),
            ("Autres comptes", [a("flickr", "Flickr"), a("500px", "500px"), a("youtube", "YouTube"), a("instagram", "Instagram"),
                                a("facebook", "Facebook"), a("blog", "Blogue") + ", De serrer les dents (2009 à 2013)"]),
        ],
        "footer": f"Photos de Wilfredo Rodríguez (Wilfredor), hébergées sur Wikimedia Commons. La plupart sont dans le domaine public (CC0) et certaines sont sous licence CC BY-SA 4.0{NB}; chaque photo renvoie à sa page sur Commons, qui indique sa licence. Données du 2 décembre 2026. " + a("site_code", "Le code de ce site est sur GitHub") + ".",
        "lb": {"label": "Photo agrandie", "prev": "Précédente", "next": "Suivante", "close": "Fermer", "go": "Voir sur Commons", "lic": "Licence"},
    },
}
SECTION_IDS = ["dev", "projects", "photos", "timeline", "contact"]
FAVICON = ("data:image/svg+xml," + quote(
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">'
    '<circle cx="32" cy="32" r="30" fill="#1c1c1e"/>'
    '<text x="32" y="43" font-family="Arial,sans-serif" font-size="30" font-weight="700" '
    'text-anchor="middle" fill="#fff">W</text></svg>', safe=""))


# ---------------------------------------------------------------- page parts
def card(rank, r, lang):
    t = T[lang]
    c = CAP[r["file"]]
    ratio = c["w"] / c["h"]
    meta = t["meta"].format(s=r["s"], o=r["o"], y=r["y"], i=dec(r["idx"], lang))
    s_txt = str(r["s"])
    # link the support count to the nomination page
    meta = meta.replace(s_txt, f'<a href="{esc(wiki(r["nom"]))}" title="{esc(t["vote_title"])}">{s_txt}</a>', 1)
    poty = ""
    if r["file"] in POTY:
        poty = f'<span class="poty">{esc(t["poty"].format(y=POTY[r["file"]]))}</span>'
    vw = max(30, min(100, round(ratio * 40)))
    px = round(ratio * 290)
    src = lambda w: filepath(r["file"], w)
    srcset = ", ".join(f"{esc(src(w))} {w}w" for w in (500, 960, 1280))
    return (
        f'<figure class="ph" style="--r:{ratio:.4f}" data-lic="{esc(c["lic"])}">'
        f'<a class="img" href="{esc(wiki("File:" + r["file"]))}" data-full="{esc(filepath(r["file"]))}">'
        f'<img src="{esc(src(500))}" srcset="{srcset}" sizes="(max-width: 700px) {vw}vw, {px}px" '
        f'width="500" height="{round(500 / ratio)}" loading="lazy" decoding="async" alt="{esc(plain(c[lang]))}"></a>'
        f'<span class="rk"><span class="vh">{esc(t["rank"])} </span>{rank}</span>'
        f'<figcaption><span class="cap">{rich(c[lang])}</span>'
        f'<span class="meta">{meta}</span>{poty}</figcaption></figure>'
    )


def full_table(lang):
    t = T[lang]
    head = "".join(
        ('<th class="n" scope="col">' if i != 1 else '<th scope="col">') + esc(h) + "</th>"
        for i, h in enumerate(t["cols"]))
    rows = []
    for i, r in enumerate(ROWS, 1):
        name = r["file"]
        badge = ""
        if name in POTY:
            badge = f' <span class="poty">{esc(t["poty"].format(y=POTY[name]))}</span>'
        rows.append(
            f'<tr><td class="n">{i}</td>'
            f'<td><a href="{esc(wiki("File:" + name))}">{esc(re.sub(r"[.](jpe?g|png|tiff?)$", "", name, flags=re.I))}</a>{badge}</td>'
            f'<td class="n"><a href="{esc(wiki(r["nom"]))}" title="{esc(t["vote_title"])}">{r["s"]}</a></td>'
            f'<td class="n">{r["o"]}</td><td class="n">{r["y"]}</td><td class="n">{dec(r["idx"], lang)}</td></tr>')
    return f'<table><thead><tr>{head}</tr></thead><tbody>{"".join(rows)}</tbody></table>'


def tags(items):
    if not items:
        return ""
    return '<ul class="tags">' + "".join(f"<li>{esc(x)}</li>" for x in items) + "</ul>"


def years(ys, lang):
    return str(ys[0]) if len(ys) == 1 else T[lang]["range"].format(a=ys[0], b=ys[1])


def jobs(lang):
    out = []
    for (title, org, when, desc), tg in zip(T[lang]["jobs"], JOB_TAGS):
        out.append(f'<li class="job"><p class="when">{esc(when)}</p><h4>{esc(title)}</h4>'
                   f'<p class="org">{esc(org)}</p><p>{esc(desc)}</p>{tags(tg)}</li>')
    return '<ol class="jobs">\n' + "\n".join(out) + "\n</ol>"


def skills(lang):
    groups = "".join(f"<div><h4>{esc(label)}</h4>{tags(items)}</div>" for label, items in T[lang]["skills"])
    return f'<div class="skills">{groups}</div>'


def tools_card(lang):
    t = T[lang]
    paras = "".join(f"<p>{p}</p>" for p in t["tools"][:-1]) + f'<p class="note">{t["tools"][-1]}</p>'
    items = "".join(
        f'<li><a href="{esc(wiki("User:Wilfredor/" + n))}"><code>{esc(n)}</code></a>'
        f'<span>{esc(t["scripts"][n])}</span></li>' for n in SCRIPTS)
    return (f'<article class="card wide" id="tools"><h3>{esc(t["tools_h"])}</h3>{paras}'
            f'<ul class="scripts">{items}</ul>{tags(TOOL_TAGS)}'
            f'<p class="links"><a href="{esc(L["gitlab"])}">{esc(t["tools_code"])}</a></p></article>')


def project_cards(lang):
    t = T[lang]
    out = []
    for p in PROJECTS:
        name = p["name"] or t["pname"][p["key"]]
        meta = years(p["years"], lang)
        if p.get("lic"):
            meta += f' · {esc(t["lbl"]["lic"])} {esc(p["lic"])}'
        links = "".join(f'<a href="{esc(L[k])}">{esc(t["lbl"][lab])}</a>' for lab, k in p["links"])
        out.append(f'<article class="card"><h3><a href="{esc(p["url"])}">{esc(name)}</a></h3>'
                   f'<p>{esc(t["proj"][p["key"]])}</p>{tags(p["tags"])}'
                   f'<p class="cmeta">{meta}</p><p class="links">{links}</p></article>')
    return "\n".join(out)


def older(lang):
    t = T[lang]
    out = []
    for key, year, repo, tech in OLD:
        name, desc = t["old"][key]
        out.append(f'<li><span class="y">{year}</span><span><a href="{esc(GH + repo)}">{esc(name)}</a>'
                   f' <span class="tech">{esc(tech)}</span><br>{esc(desc)}</span></li>')
    return '<ul class="older">\n' + "\n".join(out) + "\n</ul>"


def stat_list(items, cls="stats"):
    out = []
    for key, big, small in items:
        inner = f"<b>{esc(big)}</b><span>{esc(small)}</span>"
        if key is None:
            out.append(f"<li><div>{inner}</div></li>")
        else:
            href = key if key.startswith("#") else L[key]
            out.append(f'<li><a href="{esc(href)}">{inner}</a></li>')
    return f'<ul class="{cls}">{"".join(out)}</ul>'


def jsonld(lang):
    data = {
        "@context": "https://schema.org",
        "@type": "Person",
        "name": "Wilfredo Rodríguez",
        "alternateName": ["Wilfredor", "Wilfredo Rafael Rodríguez Hernández", "The Photographer"],
        "url": SITE,
        "image": PORTRAIT,
        "description": T[lang]["desc"],
        "jobTitle": ["Software developer", "Photographer"],
        "worksFor": {"@type": "GovernmentOrganization", "name": "Régie de l'assurance maladie du Québec", "url": L["ramq"]},
        "knowsAbout": ["C#", ".NET", "TypeScript", "JavaScript", "SQL", "Python", "Rust", "Angular", "React",
                       "Docker", "Azure DevOps", "MediaWiki", "Photography"],
        "knowsLanguage": ["es", "fr", "en", "pt"],
        "nationality": {"@type": "Country", "name": "Venezuela"},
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


def page(lang):
    t = T[lang]
    url = SITE + PAGES[lang]
    alt = "\n".join(
        f'<link rel="alternate" hreflang="{l}" href="{SITE + p}">' for l, p in PAGES.items())
    rel_me = "\n".join(f'<link rel="me" href="{esc(u)}">' for u in SAME_AS[1:])
    nav = "".join(f'<a href="#{i}">{esc(n)}</a>' for i, n in zip(SECTION_IDS, t["nav"]))
    names = {"es": "Español", "en": "English", "fr": "Français"}
    langs = "".join(
        f'<a href="/{p}" hreflang="{l}" lang="{l}" title="{names[l]}"'
        + (' aria-current="page"' if l == lang else "") + f">{l.upper()}</a>"
        for l, p in PAGES.items())
    intro = "\n".join(f"<p>{p}</p>" for p in t["intro"])
    quick = "".join(f'<li><a href="{esc(L[k])}">{n}</a></li>'
                    for k, n in (("github", "GitHub"), ("linkedin", "LinkedIn"), ("gitlab_user", "GitLab"), ("user", "Commons")))
    cards = "\n".join(card(i, r, lang) for i, r in enumerate(TOP, 1))
    meds = "".join(f"<li>{y}: {MED[y]} ({SAMPLE[y]})</li>" for y in sorted(MED))
    timeline = "\n".join(f'<li><span class="y">{esc(y)}</span><span>{h}</span></li>' for y, h in t["timeline"])
    photo_intro = "\n".join(f"<p>{esc(p)}</p>" for p in t["photo_intro"])
    press = "\n".join(f"<li>{p}</li>" for p in t["press"])
    contrib = "\n".join(f"<li>{c}</li>" for c in t["contrib"])
    groups = "".join(
        f'<div><h3>{esc(h)}</h3><ul>{"".join("<li>" + x + "</li>" for x in items)}</ul></div>'
        for h, items in t["groups"])
    lb = t["lb"]
    return f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(t["title"])}</title>
<meta name="description" content="{esc(t["desc"])}">
<link rel="canonical" href="{url}">
{alt}
<link rel="alternate" hreflang="x-default" href="{SITE}">
<meta property="og:type" content="profile">
<meta property="og:title" content="Wilfredo Rodríguez (Wilfredor)">
<meta property="og:description" content="{esc(t["desc"])}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{esc(OG_IMAGE)}">
<meta property="og:locale" content="{LOCALE[lang]}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#faf9f7" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#121314" media="(prefers-color-scheme: dark)">
<link rel="icon" href="{FAVICON}">
<link rel="preconnect" href="https://commons.wikimedia.org">
<link rel="preconnect" href="https://upload.wikimedia.org">
{rel_me}
<link rel="stylesheet" href="/assets/site.css">
<script type="application/ld+json">
{jsonld(lang)}
</script>
</head>
<body>
<a class="skip" href="#main">{esc(t["skip"])}</a>
<div class="top"><div class="wrap">
<a class="brand" href="/{PAGES[lang]}">Wilfredor</a>
<nav aria-label="{esc(t["nav_label"])}">{nav}</nav>
<div class="lang">{langs}</div>
</div></div>
<main class="wrap" id="main">
<header class="hero">
<img src="{esc(PORTRAIT)}" width="136" height="136" alt="{esc(t["portrait_alt"])}">
<div><h1>Wilfredo Rodríguez</h1><p class="sub">{esc(t["sub"])}</p></div>
</header>
<div class="intro">
{intro}
</div>
<div class="cta"><a class="btn" href="#dev">{esc(t["cta"][0])}</a><a class="btn alt" href="#photos">{esc(t["cta"][1])}</a>
<ul class="quick">{quick}</ul></div>
{stat_list(t["kpi"], "stats kpi")}

<section id="dev">
<h2>{esc(t["dev_h"])}</h2>
<p class="lead">{esc(t["dev_lead"])}</p>
<h3>{esc(t["exp_h"])}</h3>
{jobs(lang)}
<h3>{esc(t["skills_h"])}</h3>
{skills(lang)}
<h3>{esc(t["edu_h"])}</h3>
<p>{esc(t["edu"])}</p>
</section>

<section id="projects">
<h2>{esc(t["proj_h"])}</h2>
<p class="lead">{esc(t["proj_lead"])}</p>
<div class="cards">
{tools_card(lang)}
{project_cards(lang)}
</div>
<h3>{esc(t["contrib_h"])}</h3>
<ul class="contrib">
{contrib}
</ul>
<h3>{esc(t["old_h"])}</h3>
{older(lang)}
<p>{t["old_more"]}</p>
</section>

<section id="photos">
<h2>{esc(t["photo_h"])}</h2>
<div class="bio">
{photo_intro}
</div>
{stat_list(t["stats"])}
<h3>{esc(t["photos_h"])}</h3>
<p class="lead">{esc(t["photos_lead"].format(n=len(TOP)))}</p>
<div class="jg">
{cards}
</div>
<details class="method"><summary>{esc(t["method_sum"])}</summary>
{t["method"]}
<ul class="med">{meds}</ul>
</details>
<details class="full"><summary>{esc(t["full_sum"].format(n=len(ROWS)))}</summary>
<p class="lead">{esc(t["full_note"])}</p>
<div class="tbl">{full_table(lang)}</div>
</details>
<p><a href="{esc(L["fp"])}">{esc(t["all_fp"])}</a></p>
<h3 id="press">{esc(t["press_h"])}</h3>
<p>{esc(t["exhibits"])}</p>
<ul class="press">
{press}
</ul>
</section>

<section id="timeline">
<h2>{esc(t["timeline_h"])}</h2>
<ol class="tl">
{timeline}
</ol>
</section>

<section id="contact">
<h2>{esc(t["contact_h"])}</h2>
<p>{t["contact"]}</p>
<div class="linkgroups">{groups}</div>
</section>
</main>
<footer class="wrap foot"><p>{t["footer"]}</p></footer>

<dialog id="lb" aria-label="{esc(lb["label"])}">
<div class="box">
<div class="bar"><button type="button" class="prev" aria-label="{esc(lb["prev"])}">&#8249;</button><button type="button" class="next" aria-label="{esc(lb["next"])}">&#8250;</button><button type="button" class="close" aria-label="{esc(lb["close"])}">&#10005;</button></div>
<div class="stage"><img alt=""></div>
<div class="cap"><div class="t"></div><div class="meta"></div><a class="go" href="{esc(L["fp"])}" data-lic="{esc(lb["lic"])}">{esc(lb["go"])}</a></div>
</div>
</dialog>
<script src="/assets/site.js" defer></script>
</body>
</html>
"""


def sitemap():
    urls = []
    for lang, p in PAGES.items():
        alts = "".join(
            f'<xhtml:link rel="alternate" hreflang="{l}" href="{SITE + q}"/>' for l, q in PAGES.items())
        urls.append(f"<url><loc>{SITE + p}</loc><lastmod>{DATA['computed']}</lastmod>{alts}</url>")
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
            'xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + "\n".join(urls) + "\n</urlset>\n")


def check(text, where):
    """Visible text rules: no em or en dashes, no e-mail address, every in-page link has a target."""
    body = re.sub(r"<[^>]+>", " ", text)
    for bad in ("—", "–"):
        if bad in body:
            raise SystemExit(f"{where}: dash {bad!r} in visible text")
    if re.search(r"[\w.+-]+@[\w-]+\.[\w.]+", re.sub(r"https?://\S+", "", body)):
        raise SystemExit(f"{where}: looks like an e-mail address")
    ids = set(re.findall(r'\bid="([^"]+)"', text))
    for target in re.findall(r'href="#([^"]+)"', text):
        if target not in ids:
            raise SystemExit(f"{where}: link to #{target}, which is not on the page")


def main():
    for lang, p in PAGES.items():
        out = ROOT / p / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        text = page(lang)
        check(text, out.name if not p else p + "index.html")
        out.write_text(text, encoding="utf-8")
        print(f"wrote {out.relative_to(ROOT)} ({len(text.encode()):,} bytes)")
    (ROOT / "sitemap.xml").write_text(sitemap(), encoding="utf-8")
    print(f"{len(TOP)} photos in the gallery, {len(ROWS)} in the full list")


if __name__ == "__main__":
    main()
