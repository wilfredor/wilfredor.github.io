#!/usr/bin/env python3
"""Build the static pages of wilfredor.github.io in Spanish, English and French.

Data:
  data/fp_votes.tsv   every featured photo, ranked by index (support votes divided
                      by the median support votes of the featured pictures of its year)
  data/photos.json    yearly medians, Picture of the Year finalists and the captions
                      of the photos shown in the gallery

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
    "blog": "https://wilfredor.blogspot.com/",
    "wmf2017": "https://wikimediafoundation.org/news/2017/06/22/wilfredo-rodriguez/",
    "wp20": "https://wikimediafoundation.org/wikipedia20/",
    "story": "https://wikimediafoundation.org/story/wilfredo-rodriguez/",
    "estimulo": "https://elestimulo.com/tecnologia/2021-01-18/wikipedia-datos-20-anos-enciclopedia-virtual/",
    "kiwix": "https://www.kiwix.org/",
    "toolbox": "https://github.com/wilfredor/commons-toolbox",
    "v2c": "https://github.com/toolforge/video2commons",
    "fpcbot": "https://github.com/Zitrax/FPCBot",
    "translator": "https://github.com/wilfredor/wiki-script-translator",
    "familybook": "https://github.com/wilfredor/familybook",
    "retro": "https://github.com/wilfredor/retro-explorer",
    "m1": "https://github.com/wilfredor/m1-kernel",
    "m1sleep": "https://github.com/wilfredor/apple-m1-deep-sleep-blocked",
}
PORTRAIT = filepath("User Wilfredor at Sao Paulo Zoo.tif", 500)
OG_IMAGE = filepath("Parc publique du Bois-de-Coulonge, Quebec ville, Canada.jpg", 1280)
SAME_AS = [L["wikidata"], L["user"], L["creator"], L["flickr"], L["500px"], L["youtube"],
           L["instagram"], L["facebook"], L["github"], L["blog"]]


def a(key, text):
    return f'<a href="{esc(L[key])}">{text}</a>'


# ---------------------------------------------------------------- texts
T = {
    "es": {
        "title": "Wilfredo Rodríguez (Wilfredor) · fotógrafo y desarrollador de software",
        "desc": "Fotos destacadas de Wilfredo Rodríguez (Wilfredor) en Wikimedia Commons, ordenadas por votos según su época, con su trayectoria, exposiciones, prensa y proyectos de software.",
        "sub": "Wilfredor · fotógrafo y desarrollador de software · Quebec, Canadá",
        "portrait_alt": "Wilfredo Rodríguez en el Zoológico de São Paulo",
        "skip": "Saltar a las fotos",
        "nav_label": "Secciones",
        "nav": ["Fotos", "Trayectoria", "Exposiciones y prensa", "Software", "Enlaces"],
        "bio": [
            "Soy fotógrafo aficionado y desarrollador de software. Nací en Guatire, Venezuela, viví en Maracaibo y en São Paulo, y desde 2017 vivo en la ciudad de Quebec.",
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
        "timeline_h": "Trayectoria",
        "timeline": [
            ("1982", "Nací en Guatire, Venezuela."),
            ("2005", "Me gradué en Informática en la Universidad de Oriente, núcleo Nueva Esparta, con el segundo mejor promedio de mi promoción. Ese año empecé a colaborar con Wikipedia."),
            ("2006", "Abrí mi cuenta en Wikimedia Commons, Wilfredor."),
            ("2007", "Colaboré con " + a("kiwix", "Kiwix") + ", el lector de Wikipedia sin conexión: traduje la interfaz, programé parte del instalador y, con Emmanuel Engelhart, lo instalamos en cientos de centros de información de Venezuela."),
            ("2008", "La primera de mis cinco imágenes finalistas de la Imagen del Año de Commons: una " + a("p2008", "ilustración anatómica de la muñeca y la mano") + "."),
            ("2009", "Asistí a Wikimania en Buenos Aires."),
            ("hasta 2013", "Trabajé en desarrollo de software en ENELVEN, que luego pasó a ser CORPOELEC, en Maracaibo. Expuse fotos en la ciudad, entre otros lugares en el Museo Lía Bermúdez y en la Velada de Santa Lucía."),
            ("2013", "Asistí a Wikimania en Hong Kong. Me mudé a São Paulo y trabajé para Ford do Brasil hasta 2017."),
            ("2014", "Finalista de la Imagen del Año con un " + a("p2014", "detalle del cuadro Mulher do chale verde") + ", de Cyprien Eugène Boulet."),
            ("2015", "Mi cuenta pasó a llamarse The Photographer; en 2019 volvió a ser Wilfredor."),
            ("2017", "Me instalé en la ciudad de Quebec. La Fundación Wikimedia publicó " + a("wmf2017", "un artículo sobre mi trabajo") + "."),
            ("2018", "Finalista de la Imagen del Año con el " + a("p2018", "Château Frontenac de noche") + "."),
            ("2020", "Finalista de la Imagen del Año con " + a("p2020", "otra vista del Château Frontenac") + "."),
            ("2021", "La Fundación Wikimedia me incluyó entre los voluntarios que presentó por " + a("wp20", "los 20 años de Wikipedia") + "."),
            ("2023", "Finalista de la Imagen del Año con " + a("p2023", "La Terre Mère") + ", una mosaicultura del parque del Bois-de-Coulonge."),
            ("2024", "Participé en la WikiConvention francophone en Quebec y " + a("wcf", "tomé fotos del encuentro") + "."),
            ("2026", f"{num(N_FP, 'es')} imágenes destacadas, {num(N_QI, 'es')} imágenes de calidad y {num(N_VI, 'es')} imágenes valiosas en Commons."),
        ],
        "press_h": "Exposiciones y prensa",
        "exhibits": "Mis fotos se han expuesto en el Muséum national d'Histoire naturelle de París y en Maracaibo, en el Museo Lía Bermúdez y en la Velada de Santa Lucía. También las han usado la Encyclopaedia Britannica, libros y museos.",
        "press": [
            a("wmf2017", "Why does Venezuelan photographer Wilfredo Rodríguez donate his work to the world?") + ", de Samir Elsharbaty. Fundación Wikimedia, 22 de junio de 2017 (en inglés).",
            a("wp20", "Celebrating 20 years of Wikipedia") + " y " + a("story", "mi perfil") + ". Fundación Wikimedia, 2021 (en inglés).",
            a("estimulo", "Wikipedia cumple 20 años: 7 datos que la definen y un venezolano destacado") + ", de Giuliana Chiappe. El Estímulo, 18 de enero de 2021.",
            a("mop", "Meet our photographers") + ", perfil en Wikimedia Commons (en inglés).",
        ],
        "software_h": "Software",
        "software_lead": "También programo. Algunos proyectos:",
        "software": [
            a("kiwix", "Kiwix") + ", el lector de Wikipedia sin conexión (2007): traduje la interfaz, programé parte del instalador y ayudé a instalarlo en centros de información de Venezuela.",
            "Herramientas para Commons: " + a("toolbox", "commons-toolbox") + ", para tareas de mantenimiento desde la línea de comandos, y aportes a " + a("v2c", "video2commons") + ", que convierte y sube videos, y a " + a("fpcbot", "FPCBot") + ", el bot que cuenta los votos de las candidaturas a imagen destacada.",
            a("translator", "wiki-script-translator") + ": script de usuario para traducir referencias del inglés al portugués en Wikipedia.",
            a("familybook", "FamilyBook") + ": aplicación de escritorio en Rust para armar y explorar el árbol genealógico, todo en tu propia computadora.",
            a("retro", "Retro Explorer") + ": un explorador de archivos al estilo de Windows 95, hecho desde cero en C#.",
            a("m1", "m1-kernel") + ": kernel de Linux ajustado para Apple M1 con Fedora Asahi Remix, y una " + a("m1sleep", "investigación") + " sobre la suspensión profunda del M1.",
        ],
        "software_more": a("github", "Todo mi código está en GitHub") + ".",
        "links_h": "Enlaces",
        "links": [
            a("user", "Wikimedia Commons") + ", mis fotos",
            a("fp", "Imágenes destacadas"),
            a("qi", "Imágenes de calidad"),
            a("vi", "Imágenes valiosas"),
            a("creator", "Página de autor en Commons"),
            a("wikidata", "Wikidata"),
            a("flickr", "Flickr"),
            a("500px", "500px"),
            a("youtube", "YouTube"),
            a("instagram", "Instagram"),
            a("facebook", "Facebook"),
            a("github", "GitHub") + ", mi código",
            a("blog", "Blog") + ", De serrer les dents (2009 a 2013)",
        ],
        "contact": "Para escribirme, deja un mensaje en " + a("talk", "mi página de discusión de Commons") + ".",
        "footer": "Fotos de Wilfredo Rodríguez (Wilfredor), alojadas en Wikimedia Commons. La mayoría están en dominio público (CC0) y algunas tienen licencia CC BY-SA 4.0; cada foto enlaza a su página en Commons, donde figura su licencia. Datos de votación del 2 de diciembre de 2026.",
        "lb": {"label": "Foto ampliada", "prev": "Anterior", "next": "Siguiente", "close": "Cerrar", "go": "Ver en Commons", "lic": "Licencia"},
    },
    "en": {
        "title": "Wilfredo Rodríguez (Wilfredor) · photographer and software developer",
        "desc": "Featured pictures by Wilfredo Rodríguez (Wilfredor) on Wikimedia Commons, ranked by votes relative to their time, with timeline, exhibitions, press and software projects.",
        "sub": "Wilfredor · photographer and software developer · Quebec City, Canada",
        "portrait_alt": "Wilfredo Rodríguez at the São Paulo Zoo",
        "skip": "Skip to the photos",
        "nav_label": "Sections",
        "nav": ["Photos", "Timeline", "Exhibitions and press", "Software", "Links"],
        "bio": [
            "I am an amateur photographer and software developer. I was born in Guatire, Venezuela, lived in Maracaibo and São Paulo, and have lived in Quebec City since 2017.",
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
        "timeline_h": "Timeline",
        "timeline": [
            ("1982", "Born in Guatire, Venezuela."),
            ("2005", "Graduated in computer science (Licenciatura en Informática) from the Universidad de Oriente, Nueva Esparta campus, second in my class. That year I started contributing to Wikipedia."),
            ("2006", "Opened my Wikimedia Commons account, Wilfredor."),
            ("2007", "Worked with " + a("kiwix", "Kiwix") + ", the offline Wikipedia reader: I translated the interface, wrote part of the installer and, with Emmanuel Engelhart, installed it in hundreds of information centres in Venezuela."),
            ("2008", "The first of my five Picture of the Year finalists on Commons: an " + a("p2008", "anatomical illustration of the wrist and hand") + "."),
            ("2009", "Attended Wikimania in Buenos Aires."),
            ("until 2013", "Software development at ENELVEN, later CORPOELEC, in Maracaibo. Exhibited photos in the city, among other places at the Museo Lía Bermúdez and the Velada de Santa Lucía."),
            ("2013", "Attended Wikimania in Hong Kong. Moved to São Paulo and worked for Ford do Brasil until 2017."),
            ("2014", "Picture of the Year finalist with a " + a("p2014", "detail of the painting Mulher do chale verde") + " by Cyprien Eugène Boulet."),
            ("2015", "My account was renamed The Photographer; in 2019 it became Wilfredor again."),
            ("2017", "Settled in Quebec City. The Wikimedia Foundation published " + a("wmf2017", "an article about my work") + "."),
            ("2018", "Picture of the Year finalist with the " + a("p2018", "Château Frontenac at night") + "."),
            ("2020", "Picture of the Year finalist with " + a("p2020", "another view of the Château Frontenac") + "."),
            ("2021", "The Wikimedia Foundation featured me among the volunteers it presented for " + a("wp20", "Wikipedia's 20th birthday") + "."),
            ("2023", "Picture of the Year finalist with " + a("p2023", "La Terre Mère") + ", a plant sculpture in Bois-de-Coulonge Park."),
            ("2024", "Took part in the WikiConvention francophone in Quebec City and " + a("wcf", "photographed the event") + "."),
            ("2026", f"{num(N_FP, 'en')} featured pictures, {num(N_QI, 'en')} quality images and {num(N_VI, 'en')} valued images on Commons."),
        ],
        "press_h": "Exhibitions and press",
        "exhibits": "My photos have been exhibited at the Muséum national d'Histoire naturelle in Paris and in Maracaibo, at the Museo Lía Bermúdez and the Velada de Santa Lucía. They have also been used by the Encyclopaedia Britannica, in books and by museums.",
        "press": [
            a("wmf2017", "Why does Venezuelan photographer Wilfredo Rodríguez donate his work to the world?") + ", by Samir Elsharbaty. Wikimedia Foundation, 22 June 2017.",
            a("wp20", "Celebrating 20 years of Wikipedia") + " and " + a("story", "my profile") + ". Wikimedia Foundation, 2021.",
            a("estimulo", "Wikipedia cumple 20 años: 7 datos que la definen y un venezolano destacado") + ", by Giuliana Chiappe. El Estímulo, 18 January 2021 (in Spanish).",
            a("mop", "Meet our photographers") + ", profile on Wikimedia Commons.",
        ],
        "software_h": "Software",
        "software_lead": "I also write code. Some projects:",
        "software": [
            a("kiwix", "Kiwix") + ", the offline Wikipedia reader (2007): I translated the interface, wrote part of the installer and helped install it in information centres in Venezuela.",
            "Tools for Commons: " + a("toolbox", "commons-toolbox") + ", for maintenance tasks from the command line, and contributions to " + a("v2c", "video2commons") + ", which converts and uploads videos, and to " + a("fpcbot", "FPCBot") + ", the bot that counts the votes of featured picture nominations.",
            a("translator", "wiki-script-translator") + ": a user script to translate references from English to Portuguese on Wikipedia.",
            a("familybook", "FamilyBook") + ": a desktop app in Rust to build and explore your family tree, all on your own computer.",
            a("retro", "Retro Explorer") + ": a Windows 95 style file explorer, built from scratch in C#.",
            a("m1", "m1-kernel") + ": a Linux kernel tuned for Apple M1 on Fedora Asahi Remix, and " + a("m1sleep", "research") + " on M1 deep sleep.",
        ],
        "software_more": a("github", "All my code is on GitHub") + ".",
        "links_h": "Links",
        "links": [
            a("user", "Wikimedia Commons") + ", my photos",
            a("fp", "Featured pictures"),
            a("qi", "Quality images"),
            a("vi", "Valued images"),
            a("creator", "Creator page on Commons"),
            a("wikidata", "Wikidata"),
            a("flickr", "Flickr"),
            a("500px", "500px"),
            a("youtube", "YouTube"),
            a("instagram", "Instagram"),
            a("facebook", "Facebook"),
            a("github", "GitHub") + ", my code",
            a("blog", "Blog") + ", De serrer les dents (2009 to 2013)",
        ],
        "contact": "To write to me, leave a message on " + a("talk", "my Commons talk page") + ".",
        "footer": "Photos by Wilfredo Rodríguez (Wilfredor), hosted on Wikimedia Commons. Most are in the public domain (CC0) and some are licensed CC BY-SA 4.0; each photo links to its Commons page, which shows its license. Vote data from 2 December 2026.",
        "lb": {"label": "Enlarged photo", "prev": "Previous", "next": "Next", "close": "Close", "go": "View on Commons", "lic": "License"},
    },
    "fr": {
        "title": "Wilfredo Rodríguez (Wilfredor) · photographe et développeur de logiciels",
        "desc": "Images remarquables de Wilfredo Rodríguez (Wilfredor) sur Wikimedia Commons, classées selon les votes de leur époque, avec son parcours, ses expositions, la presse et ses projets de logiciels.",
        "sub": "Wilfredor · photographe et développeur de logiciels · Québec, Canada",
        "portrait_alt": "Wilfredo Rodríguez au zoo de São Paulo",
        "skip": "Aller aux photos",
        "nav_label": "Sections",
        "nav": ["Photos", "Parcours", "Expositions et presse", "Logiciels", "Liens"],
        "bio": [
            "Je suis photographe amateur et développeur de logiciels. Originaire de Guatire, au Venezuela, j'ai vécu à Maracaibo et à São Paulo, et j'habite à Québec depuis 2017.",
            f"Depuis 2006, je partage mes photos sur Wikimedia Commons sous le nom Wilfredor (de 2015 à 2019, le compte s'appelait The Photographer). La plupart sont dans le domaine public, pour que tout le monde puisse les utiliser sans demander la permission. Je photographie des villes, des églises et des musées, des animaux et des plantes, et la vie quotidienne au Venezuela, au Brésil, au Canada, en Europe et ailleurs.",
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
        "timeline_h": "Parcours",
        "timeline": [
            ("1982", "Naissance à Guatire, au Venezuela."),
            ("2005", "Diplôme en informatique (Licenciatura en Informática) de l'Universidad de Oriente, campus de Nueva Esparta, deuxième de ma promotion. Début de mes contributions à Wikipédia."),
            ("2006", "Création de mon compte Wikimedia Commons, Wilfredor."),
            ("2007", "Collaboration avec " + a("kiwix", "Kiwix") + f", le lecteur de Wikipédia hors ligne{NB}: traduction de l'interface, une partie du programme d'installation et, avec Emmanuel Engelhart, son installation dans des centaines de centres d'information au Venezuela."),
            ("2008", f"La première de mes cinq images finalistes de l'Image de l'année de Commons{NB}: une " + a("p2008", "illustration anatomique du poignet et de la main") + "."),
            ("2009", "Wikimania à Buenos Aires."),
            ("jusqu'en 2013", "Développement de logiciels chez ENELVEN, devenue CORPOELEC, à Maracaibo. Expositions de photos dans la ville, entre autres au Museo Lía Bermúdez et à la Velada de Santa Lucía."),
            ("2013", "Wikimania à Hong Kong. Installation à São Paulo et travail chez Ford do Brasil jusqu'en 2017."),
            ("2014", "Finaliste de l'Image de l'année avec un " + a("p2014", "détail du tableau Mulher do chale verde") + " de Cyprien Eugène Boulet."),
            ("2015", f"Mon compte est renommé The Photographer{NB}; il redevient Wilfredor en 2019."),
            ("2017", "Installation à Québec. La Fondation Wikimedia publie " + a("wmf2017", "un article sur mon travail") + "."),
            ("2018", "Finaliste de l'Image de l'année avec le " + a("p2018", "Château Frontenac la nuit") + "."),
            ("2020", "Finaliste de l'Image de l'année avec " + a("p2020", "une autre vue du Château Frontenac") + "."),
            ("2021", "La Fondation Wikimedia me présente parmi les bénévoles mis en avant pour " + a("wp20", "les 20 ans de Wikipédia") + "."),
            ("2023", "Finaliste de l'Image de l'année avec " + a("p2023", "La Terre Mère") + ", une mosaïculture du parc du Bois-de-Coulonge."),
            ("2024", "Participation à la WikiConvention francophone à Québec, dont j'ai " + a("wcf", "pris des photos") + "."),
            ("2026", f"{num(N_FP, 'fr')} images remarquables, {num(N_QI, 'fr')} images de qualité et {num(N_VI, 'fr')} images de valeur sur Commons."),
        ],
        "press_h": "Expositions et presse",
        "exhibits": "Mes photos ont été exposées au Muséum national d'Histoire naturelle à Paris et à Maracaibo, au Museo Lía Bermúdez et à la Velada de Santa Lucía. L'Encyclopaedia Britannica, des livres et des musées les ont aussi utilisées.",
        "press": [
            a("wmf2017", "Why does Venezuelan photographer Wilfredo Rodríguez donate his work to the world?") + ", de Samir Elsharbaty. Fondation Wikimedia, 22 juin 2017 (en anglais).",
            a("wp20", "Celebrating 20 years of Wikipedia") + " et " + a("story", "mon profil") + ". Fondation Wikimedia, 2021 (en anglais).",
            a("estimulo", "Wikipedia cumple 20 años: 7 datos que la definen y un venezolano destacado") + ", de Giuliana Chiappe. El Estímulo, 18 janvier 2021 (en espagnol).",
            a("mop", "Meet our photographers") + ", profil sur Wikimedia Commons (en anglais).",
        ],
        "software_h": "Logiciels",
        "software_lead": f"Je programme aussi. Quelques projets{NB}:",
        "software": [
            a("kiwix", "Kiwix") + f", le lecteur de Wikipédia hors ligne (2007){NB}: j'ai traduit l'interface, écrit une partie du programme d'installation et aidé à l'installer dans des centres d'information au Venezuela.",
            f"Outils pour Commons{NB}: " + a("toolbox", "commons-toolbox") + ", pour des tâches de maintenance en ligne de commande, et des contributions à " + a("v2c", "video2commons") + ", qui convertit et téléverse des vidéos, et à " + a("fpcbot", "FPCBot") + ", le robot qui compte les votes des candidatures aux images remarquables.",
            a("translator", "wiki-script-translator") + f"{NB}: un script utilisateur pour traduire des références de l'anglais au portugais sur Wikipédia.",
            a("familybook", "FamilyBook") + f"{NB}: une application de bureau en Rust pour construire et explorer son arbre généalogique, entièrement sur son ordinateur.",
            a("retro", "Retro Explorer") + f"{NB}: un explorateur de fichiers dans le style de Windows 95, écrit de zéro en C#.",
            a("m1", "m1-kernel") + f"{NB}: un noyau Linux optimisé pour Apple M1 sous Fedora Asahi Remix, et une " + a("m1sleep", "recherche") + " sur la veille profonde du M1.",
        ],
        "software_more": a("github", "Tout mon code est sur GitHub") + ".",
        "links_h": "Liens",
        "links": [
            a("user", "Wikimedia Commons") + ", mes photos",
            a("fp", "Images remarquables"),
            a("qi", "Images de qualité"),
            a("vi", "Images de valeur"),
            a("creator", "Page Creator sur Commons"),
            a("wikidata", "Wikidata"),
            a("flickr", "Flickr"),
            a("500px", "500px"),
            a("youtube", "YouTube"),
            a("instagram", "Instagram"),
            a("facebook", "Facebook"),
            a("github", "GitHub") + ", mon code",
            a("blog", "Blogue") + ", De serrer les dents (2009 à 2013)",
        ],
        "contact": "Pour m'écrire, laissez un message sur " + a("talk", "ma page de discussion sur Commons") + ".",
        "footer": f"Photos de Wilfredo Rodríguez (Wilfredor), hébergées sur Wikimedia Commons. La plupart sont dans le domaine public (CC0) et certaines sont sous licence CC BY-SA 4.0{NB}; chaque photo renvoie à sa page sur Commons, qui indique sa licence. Données de vote du 2 décembre 2026.",
        "lb": {"label": "Photo agrandie", "prev": "Précédente", "next": "Suivante", "close": "Fermer", "go": "Voir sur Commons", "lic": "Licence"},
    },
}
SECTION_IDS = ["photos", "timeline", "press", "software", "links"]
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


def jsonld(lang):
    data = {
        "@context": "https://schema.org",
        "@type": "Person",
        "name": "Wilfredo Rodríguez",
        "alternateName": ["Wilfredor", "Wilfredo Rafael Rodríguez Hernández", "The Photographer"],
        "url": SITE,
        "image": PORTRAIT,
        "description": T[lang]["desc"],
        "jobTitle": ["Photographer", "Software developer"],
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
    stats = []
    for key, big, small in t["stats"]:
        inner = f"<b>{esc(big)}</b><span>{esc(small)}</span>"
        stats.append(f'<li><a href="{esc(L[key])}">{inner}</a></li>' if key else f"<li><div>{inner}</div></li>")
    cards = "\n".join(card(i, r, lang) for i, r in enumerate(TOP, 1))
    meds = "".join(f"<li>{y}: {MED[y]} ({SAMPLE[y]})</li>" for y in sorted(MED))
    timeline = "\n".join(f'<li><span class="y">{esc(y)}</span><span>{h}</span></li>' for y, h in t["timeline"])
    bio = "\n".join(f"<p>{esc(p)}</p>" for p in t["bio"])
    press = "\n".join(f"<li>{p}</li>" for p in t["press"])
    software = "\n".join(f"<li>{s}</li>" for s in t["software"])
    links = "\n".join(f"<li>{x}</li>" for x in t["links"])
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
<meta name="theme-color" content="#faf9f7">
<link rel="icon" href="{FAVICON}">
{rel_me}
<link rel="stylesheet" href="/assets/site.css">
<script type="application/ld+json">
{jsonld(lang)}
</script>
</head>
<body>
<a class="skip" href="#photos">{esc(t["skip"])}</a>
<div class="top"><div class="wrap">
<a class="brand" href="/{PAGES[lang]}">Wilfredor</a>
<nav aria-label="{esc(t["nav_label"])}">{nav}</nav>
<div class="lang">{langs}</div>
</div></div>
<main class="wrap">
<header class="hero">
<img src="{esc(PORTRAIT)}" width="136" height="136" alt="{esc(t["portrait_alt"])}">
<div><h1>Wilfredo Rodríguez</h1><p class="sub">{esc(t["sub"])}</p></div>
</header>
<div class="bio">
{bio}
</div>
<ul class="stats">{"".join(stats)}</ul>

<section id="photos">
<h2>{esc(t["photos_h"])}</h2>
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
</section>

<section id="timeline">
<h2>{esc(t["timeline_h"])}</h2>
<ol class="tl">
{timeline}
</ol>
</section>

<section id="press">
<h2>{esc(t["press_h"])}</h2>
<p>{esc(t["exhibits"])}</p>
<ul class="press">
{press}
</ul>
</section>

<section id="software">
<h2>{esc(t["software_h"])}</h2>
<p>{esc(t["software_lead"])}</p>
<ul class="sw">
{software}
</ul>
<p>{t["software_more"]}</p>
</section>

<section id="links">
<h2>{esc(t["links_h"])}</h2>
<ul class="links">
{links}
</ul>
<p>{t["contact"]}</p>
</section>
</main>
<footer class="wrap foot"><p>{esc(t["footer"])}</p></footer>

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
    """Visible text rules: no em or en dashes, no e-mail address."""
    body = re.sub(r"<[^>]+>", " ", text)
    for bad in ("—", "–"):
        if bad in body:
            raise SystemExit(f"{where}: dash {bad!r} in visible text")
    if re.search(r"[\w.+-]+@[\w-]+\.[\w.]+", re.sub(r"https?://\S+", "", body)):
        raise SystemExit(f"{where}: looks like an e-mail address")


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
