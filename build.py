#!/usr/bin/env python3
"""Genera el sitio estático de Libros Pálidos (castellano en /, inglés en /en/).

Uso:  python3 build.py
Escribe los HTML en ./docs, la carpeta que publica GitHub Pages.
Todo el contenido vive en este archivo: para añadir un libro, añade una entrada a LIBROS
(y sus imágenes en assets/img/libros/) y vuelve a ejecutar el script.
"""
import hashlib, html, json, os, re, shutil

BASE = os.path.dirname(os.path.abspath(__file__))
SALIDA = os.path.join(BASE, "docs")

# ---------- Configuración ----------
# Dominio propio: vacío mientras no se contrate en Cdmon. Con dominio, se escribe docs/CNAME.
DOMINIO = ""
USUARIO, REPO = "pedrognrd", "libros-palidos"
SITE = f"https://{DOMINIO}/" if DOMINIO else f"https://{USUARIO}.github.io/{REPO}/"
RAIZ = "/" if DOMINIO else f"/{REPO}/"       # ruta absoluta de la web
# Google Tag Manager (GA4 se configura dentro de GTM). Vacío = sin GTM ni aviso de cookies.
GTM_ID = "GTM-5Z9KZ7BQ"
GSC_TOKEN = "Ptw7OMmU1OMQtzarFhotY63INkeUQmDeStClrcgHAAQ"
ACTUALIZADO = "2026-12-21"
INSTAGRAM = "https://www.instagram.com/librospalidos/"
FACEBOOK = "https://www.facebook.com/librospalidos"
TIENDA = {"es": "https://www.amazon.es/stores/author/B0HW7N8WYZ", "en": "https://www.amazon.com/stores/author/B0HW7N8WYZ"}
# Datos del titular para el aviso legal y la privacidad.
TITULAR = {"nombre": "Pedro González Rodríguez", "nif": "50978215A",
           "direccion": {"es": "Modlińska 129, 03-186 Varsovia (Polonia)", "en": "Modlińska 129, 03-186 Warsaw, Poland"},
           "email": "pedro.gnrd@gmail.com"}

ASSETS = ["estilos.css", "app.js", "cookies.js"]
VERSION = hashlib.md5(b"".join(open(os.path.join(BASE, "assets", f), "rb").read() for f in ASSETS)).hexdigest()[:8]

# ---------- Rutas por idioma ----------
# clave de página -> (ruta ES, ruta EN). Sirve para el menú, el selector de idioma y hreflang.
RUTAS = {
    "inicio": ("", "en/"),
    "libros": ("libros/", "en/books/"),
    "peques": ("libros/peques-de-todo-el-mundo-unios/", "en/books/little-ones-of-the-world-unite/"),
    "bu": ("libros/bu-leyendas-para-colorear/", "en/books/boo-legends-to-color/"),
    "personajes": ("personajes/", "en/characters/"),
    "regalos": ("regalos/", "en/free-coloring-pages/"),
    "sobre": ("sobre-el-sello/", "en/about/"),
    "contacto": ("contacto/", "en/contact/"),
    "aviso": ("aviso-legal/", "en/legal-notice/"),
    "privacidad": ("privacidad/", "en/privacy/"),
    "cookies": ("cookies/", "en/cookies/"),
}
IDX = {"es": 0, "en": 1}
def ruta(clave, lang): return RAIZ + RUTAS[clave][IDX[lang]]
def absoluta(clave, lang): return SITE + RUTAS[clave][IDX[lang]]

MENU = ["libros", "personajes", "regalos", "sobre", "contacto"]

# ---------- Textos de interfaz ----------
T = {
    "es": {
        "html_lang": "es", "otro": "en", "otro_nombre": "English", "otro_corto": "EN",
        "menu": {"libros": "Libros", "personajes": "Personajes", "regalos": "Regalos", "sobre": "Sobre el sello", "contacto": "Contacto"},
        "lema": "Los clásicos, contados para colorear, a la altura de los peques.",
        "comprar": "Comprar en Amazon", "ver_ficha": "Ver el libro", "descargar": "Descargar lámina gratis",
        "edad": "De 2 a 6 años", "paginas": "56 páginas · 21,6 × 21,6 cm", "serie": "Clásicos para colorear",
        "vol": "Vol.", "precio": "9,99 €", "tambien": "Also in English",
        "saltar": "Saltar al contenido", "menu_btn": "Menú", "idioma": "Idioma",
        "pie_legal": ["aviso", "privacidad", "cookies"], "pie_cookies": "Preferencias de cookies",
        "legal_nombres": {"aviso": "Aviso legal", "privacidad": "Privacidad", "cookies": "Cookies"},
        "tienda": "Tienda de autor en Amazon", "siguenos": "Síguenos",
        "cookies_txt": "Usamos cookies de analítica (Google Analytics) para saber qué páginas se visitan. Solo se activan si aceptas.",
        "aceptar": "Aceptar", "rechazar": "Rechazar", "mas_info": "Más información",
    },
    "en": {
        "html_lang": "en", "otro": "es", "otro_nombre": "Español", "otro_corto": "ES",
        "menu": {"libros": "Books", "personajes": "Characters", "regalos": "Free pages", "sobre": "About us", "contacto": "Contact"},
        "lema": "Classic stories, told for coloring, at little ones' height.",
        "comprar": "Buy on Amazon", "ver_ficha": "See the book", "descargar": "Download free coloring page",
        "edad": "Ages 2 to 6", "paginas": "56 pages · 8.5 × 8.5 in", "serie": "Classics to Color",
        "vol": "Vol.", "precio": "$9.99", "tambien": "También en castellano",
        "saltar": "Skip to content", "menu_btn": "Menu", "idioma": "Language",
        "pie_legal": ["aviso", "privacidad", "cookies"], "pie_cookies": "Cookie preferences",
        "legal_nombres": {"aviso": "Legal notice", "privacidad": "Privacy", "cookies": "Cookies"},
        "tienda": "Author store on Amazon", "siguenos": "Follow us",
        "cookies_txt": "We use analytics cookies (Google Analytics) to learn which pages people visit. They only run if you accept.",
        "aceptar": "Accept", "rechazar": "Reject", "mas_info": "More information",
    },
}

# ---------- Libros ----------
LIBROS = [
    {"clave": "peques", "vol": 1, "personajes": ["fantasmita", "ratoncita", "pato", "osa", "conejo", "don-gaton"],
     "es": {"img": "peques", "titulo": "¡Peques de todo el mundo, uníos!",
            "subtitulo": "Libro para colorear y cuento infantil del Manifiesto Comunista, de 2 a 6 años",
            "obra": "Inspirado en el Manifiesto Comunista (Karl Marx y Friedrich Engels, 1848)",
            "isbn": "9798150461659", "amazon": "https://www.amazon.es/dp/B0HVXZGQJL",
            "gancho": "¿Y si un fantasma muy simpático te explicara por qué es mejor compartir las galletas?",
            "sinopsis": ["Ratoncita, Pato, Osa y Conejo trabajan mucho en la fábrica de Don Gatón, pero solo juntos consiguen cambiar las cosas. Un cuento para leer en voz alta, colorear y dar las buenas noches con una idea grande: ¡nadie se queda fuera!",
                         "Qué conserva la adaptación: la idea de compartir y de cooperar, contada con humor tierno. Sin muertes, sin castigos y sin política de mayores: una historia amable sobre trabajar juntos."],
            "mayores": "Al final, cada escena trae una frase original del Manifiesto Comunista para leer en familia.",
            "cita": "«Los proletarios no tienen nada que perder en ella más que sus cadenas.»",
            "alt": ["Fantasmita saluda sobre unas colinas con casitas", "Fantasmita viaja con su maleta entre montañas y un río",
                    "Un rey en su castillo y un campesino con su azada junto a una zanahoria", "Ratoncita, Pato, Osa y Conejo delante de la fábrica"]},
     "en": {"img": "little-ones", "titulo": "Little Ones of the World, Unite!",
            "subtitulo": "A Communist Manifesto Coloring Book for Ages 2-6",
            "obra": "Inspired by The Communist Manifesto (Karl Marx and Friedrich Engels, 1848)",
            "isbn": "9798150493407", "amazon": "https://www.amazon.com/dp/B0HVPXNS1N",
            "gancho": "What if a very friendly ghost explained why it's better to share the cookies?",
            "sinopsis": ["Little Mouse, Duck, Bear and Bunny work hard in Mr. Fat Cat's cookie factory, but only together can they change things. A story to read aloud, color and say good night to, with one big idea: nobody gets left out!",
                         "What the adaptation keeps: the idea of sharing and working together, told with gentle humor. No deaths, no punishments and no grown-up politics: a kind story about teamwork."],
            "mayores": "At the back, every scene has an original line from The Communist Manifesto to read together as a family.",
            "cita": "“The proletarians have nothing to lose but their chains.”",
            "alt": ["Little Ghost waves over hills with little houses", "Little Ghost travels with a suitcase among mountains and a river",
                    "A king in his castle and a farmer with a hoe next to a carrot", "Little Mouse, Duck, Bear and Bunny in front of the factory"]}},
    {"clave": "bu", "vol": 2, "personajes": ["fantasmita", "erizo", "nutria", "buho", "tejon"],
     "es": {"img": "bu", "titulo": "¡Bu! Leyendas para colorear",
            "subtitulo": "Tres leyendas de Gustavo Adolfo Bécquer para peques de 2 a 6 años",
            "obra": "Basado en tres leyendas de Gustavo Adolfo Bécquer (dominio público)",
            "isbn": "9798152343601", "amazon": "https://www.amazon.es/dp/B0HWD8T6WT",
            "gancho": "¿Quién anda por el bosque, por el lago y por la noche?",
            "sinopsis": ["Fantasmita te lleva de paseo por tres leyendas de Gustavo Adolfo Bécquer, contadas para peques. Hay caballeros fantasma que bailan alrededor de una capilla, un espíritu del lago con ojos verdes y una luz de luna que recorre el bosque.",
                         "Erizo, Nutria, Búho y su amigo Tejón descubren que el miedo se puede contar, que los animales merecen respeto y que a las buenas noches siempre se llega con calma. Historias amables: nadie se hace daño y nadie se queda solo."],
            "mayores": "Una frase para cada escena, sonidos para repetir y una página final «Para los mayores» con citas originales de Bécquer.",
            "cita": "«Quedarse una noche entera mirando a la luna.» (El rayo de luna)",
            "alt": ["Una capilla en lo alto de un monte, con la luna y Fantasmita", "Erizo se lleva la mano a la cabeza: ha perdido su bufanda azul",
                    "Caballeros fantasma montados en caballos de nube alrededor de la capilla", "Erizo y Tejón se esconden detrás de un árbol"]},
     "en": {"img": "boo", "titulo": "Boo! Legends to Color",
            "subtitulo": "Three Legends by Gustavo Adolfo Becquer for Ages 2-6",
            "obra": "Based on three legends by Gustavo Adolfo Bécquer (public domain)",
            "isbn": "9798152474220", "amazon": "https://www.amazon.com/dp/B0HWDYYZ4F",
            "gancho": "What if a friendly ghost told you a story about a hedgehog who was scared, an otter who helped the lake, and an owl who chased the moon?",
            "sinopsis": ["Three legends by Gustavo Adolfo Becquer, retold for little ones. Hedgehog, Otter, Owl and their friend Badger discover that fear can be talked about, that the water needs our care, and that the best way to meet the night is with a calm heart.",
                         "Nobody gets hurt, and nobody is left alone."],
            "mayores": "One simple sentence per page, sounds to repeat, and a final «For the grown-ups» section with lines from Becquer to read together.",
            "cita": "“…spending an entire night gazing at the moon.” (The Moonbeam)",
            "alt": ["A chapel on top of a hill, with the moon and Little Ghost", "Hedgehog holds his head: he has lost his blue scarf",
                    "Ghost knights riding cloud horses around the chapel", "Hedgehog and Badger hide behind a tree"]}},
]
LIBRO = {l["clave"]: l for l in LIBROS}

# ---------- Personajes ----------
# img: (archivo, extensión de respaldo). Fichas de personajes en PNG con transparencia.
PERSONAJES = [
    ("fantasmita", "png", {"es": ("Fantasmita", "Un fantasma muy simpático que no da miedo. Es quien cuenta todos los cuentos."),
                           "en": ("Little Ghost", "A very friendly ghost who isn't scary at all. Little Ghost tells every story.")}),
    ("ratoncita", "png", {"es": ("Ratoncita", "Pequeña, valiente y con su pañuelo rojo. Trabaja en la fábrica de galletas."),
                          "en": ("Little Mouse", "Small, brave and always in her red scarf. She works at the cookie factory.")}),
    ("pato", "png", {"es": ("Pato", "Amarillo mostaza y muy trabajador. Siempre a punto para echar una mano."),
                     "en": ("Duck", "Mustard yellow and very hard-working. Always ready to lend a hand.")}),
    ("osa", "png", {"es": ("Osa", "Grande y cariñosa. Sabe que juntos se llega más lejos."),
                    "en": ("Bear", "Big and kind. She knows that together we go further.")}),
    ("conejo", "png", {"es": ("Conejo", "Orejas largas y gafas redondas. Le encanta pensar en voz alta."),
                       "en": ("Bunny", "Long ears and round glasses. He loves thinking out loud.")}),
    ("don-gaton", "png", {"es": ("Don Gatón", "El dueño de la fábrica, con su chistera azul. ¿Aprenderá a compartir?"),
                          "en": ("Mr. Fat Cat", "The factory owner, in his blue top hat. Will he learn to share?")}),
    ("erizo", "png", {"es": ("Erizo", "Pierde su bufanda en el monte y tiene un poco de miedo. Y eso está bien."),
                      "en": ("Hedgehog", "Loses his scarf on the hill and feels a little scared. And that's okay.")}),
    ("tejon", "png", {"es": ("Tejón", "El amigo de Erizo. Nunca sale sin su linterna."),
                      "en": ("Badger", "Hedgehog's friend. He never goes out without his lantern.")}),
    ("nutria", "png", {"es": ("Nutria", "Vuelve al lago cada día para cuidar del agua."),
                       "en": ("Otter", "Goes back to the lake every day to take care of the water.")}),
    ("buho", "png", {"es": ("Búho", "Mira la luna desde su ventana y corre tras una luz blanca."),
                     "en": ("Owl", "Watches the moon from his window and chases a white light.")}),
]
EN_LIBRO = {"fantasmita": ["peques", "bu"], "ratoncita": ["peques"], "pato": ["peques"], "osa": ["peques"], "conejo": ["peques"],
            "don-gaton": ["peques"], "erizo": ["bu"], "tejon": ["bu"], "nutria": ["bu"], "buho": ["bu"]}

# ---------- Regalos ----------
# La más nueva primero. pdf: archivo en assets/regalos/; img: miniatura en assets/img/libros/.
REGALOS = {
    "es": [{"titulo": "Todos de la mano", "fecha": "21 de diciembre de 2026", "pdf": "lamina-todos-de-la-mano.pdf",
            "img": "regalo-todos-de-la-mano", "libro": "peques"},
           {"titulo": "¡Nadie se queda fuera del corro!", "fecha": "21 de diciembre de 2026", "pdf": "lamina-en-corro.pdf",
            "img": "regalo-en-corro", "libro": "peques"},
           {"titulo": "Fantasmita saluda", "fecha": "21 de diciembre de 2026", "pdf": "lamina-fantasmita.pdf",
            "img": "interior-peques-1", "libro": "peques"}],
    "en": [{"titulo": "Little Ghost says hi", "fecha": "December 21, 2026", "pdf": "coloring-page-little-ghost.pdf",
            "img": "interior-little-ones-1", "libro": "peques"}],
}

# ---------- Utilidades ----------
e = html.escape
def img(base, alt, w, h, ext="jpg", cls="", lazy=True, sizes=None):
    """<picture> con WebP y respaldo JPG/PNG (nada de SVG, por decisión de Pedro)."""
    src = f"{RAIZ}assets/img/{base}"
    load = ' loading="lazy" decoding="async"' if lazy else ' fetchpriority="high"'
    c = f' class="{cls}"' if cls else ""
    return (f'<picture><source srcset="{src}.webp" type="image/webp">'
            f'<img src="{src}.{ext}" alt="{e(alt)}" width="{w}" height="{h}"{load}{c}></picture>')

def boton_amazon(lang, libro, evento_libro, cls="btn btn-comprar"):
    d = libro[lang]
    return (f'<a class="{cls}" href="{d["amazon"]}" rel="noopener" data-evento="click_amazon" '
            f'data-libro="{evento_libro}" data-idioma="{lang}">{T[lang]["comprar"]} <span aria-hidden="true">↗</span></a>')

def cabecera(lang, clave):
    t = T[lang]
    actual = ' aria-current="page"'
    items = "".join(f'<li><a href="{ruta(k, lang)}"{actual if k == clave or (k == "libros" and clave in LIBRO) else ""}>{t["menu"][k]}</a></li>' for k in MENU)
    otro = t["otro"]
    return f"""<a class="saltar" href="#contenido">{t["saltar"]}</a>
<header class="cabecera">
  <div class="envoltura cabecera-fila">
    <a class="logo" href="{ruta("inicio", lang)}"><img src="{RAIZ}assets/img/logo-rojo.png" alt="Libros Pálidos" width="160" height="73"></a>
    <button class="menu-btn" aria-expanded="false" aria-controls="menu">{t["menu_btn"]}</button>
    <nav id="menu" class="menu" aria-label="{t["menu_btn"]}"><ul>{items}</ul>
      <a class="idioma" href="{ruta(clave, otro)}" hreflang="{otro}" lang="{otro}" data-evento="cambio_idioma">{t["otro_corto"]}<span class="vh"> · {t["otro_nombre"]}</span></a>
    </nav>
  </div>
</header>"""

def pie(lang):
    t = T[lang]
    legal = " · ".join(f'<a href="{ruta(k, lang)}">{t["legal_nombres"][k]}</a>' for k in t["pie_legal"])
    pref = f' · <button type="button" class="enlace" data-cookies="abrir">{t["pie_cookies"]}</button>' if GTM_ID else ""
    return f"""<footer class="pie">
  <div class="envoltura pie-fila">
    <div><img src="{RAIZ}assets/img/logo-crema.png" alt="Libros Pálidos" width="140" height="64" loading="lazy">
      <p class="pie-lema">{t["lema"]}</p></div>
    <div><p class="pie-titulo">{t["siguenos"]}</p>
      <ul class="pie-redes">
        <li><a href="{INSTAGRAM}" rel="noopener" data-evento="click_social" data-red="instagram">Instagram</a></li>
        <li><a href="{FACEBOOK}" rel="noopener" data-evento="click_social" data-red="facebook">Facebook</a></li>
        <li><a href="{TIENDA[lang]}" rel="noopener" data-evento="click_amazon" data-libro="tienda" data-idioma="{lang}">{t["tienda"]}</a></li>
      </ul></div>
  </div>
  <div class="envoltura pie-legal"><p>© 2026 Libros Pálidos · {legal}{pref}</p></div>
</footer>"""

def aviso_cookies(lang):
    if not GTM_ID: return ""
    t = T[lang]
    return f"""<div id="aviso-cookies" class="aviso-cookies" role="dialog" aria-live="polite" aria-label="Cookies" hidden>
  <p>{t["cookies_txt"]} <a href="{ruta("cookies", lang)}">{t["mas_info"]}</a></p>
  <div class="aviso-botones"><button type="button" class="btn btn-secundario" data-cookies="rechazar">{t["rechazar"]}</button>
  <button type="button" class="btn btn-comprar" data-cookies="aceptar">{t["aceptar"]}</button></div>
</div>"""

def gsc_meta():
    return f'\n<meta name="google-site-verification" content="{GSC_TOKEN}">' if GSC_TOKEN else ""

def gtm_head():
    if not GTM_ID: return ""
    # Consent Mode v2: todo denegado por defecto. cookies.js actualiza el consentimiento si la persona acepta.
    return f"""<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}
gtag('consent','default',{{ad_storage:'denied',ad_user_data:'denied',ad_personalization:'denied',analytics_storage:'denied',wait_for_update:500}});
try{{if(localStorage.getItem('lp-cookies')==='si'){{gtag('consent','update',{{analytics_storage:'granted'}});}}}}catch(e){{}}</script>
<script>(function(w,d,s,l,i){{w[l]=w[l]||[];w[l].push({{'gtm.start':new Date().getTime(),event:'gtm.js'}});var f=d.getElementsByTagName(s)[0],j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;j.src='https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);}})(window,document,'script','dataLayer','{GTM_ID}');</script>"""

def pagina(lang, clave, titulo, descripcion, cuerpo, og_img="og-peques.jpg", jsonld=None, clase=""):
    t = T[lang]
    alternos = "".join(f'<link rel="alternate" hreflang="{l}" href="{absoluta(clave, l)}">' for l in ("es", "en"))
    alternos += f'<link rel="alternate" hreflang="x-default" href="{absoluta(clave, "es")}">'
    ld = "".join(f'<script type="application/ld+json">{json.dumps(j, ensure_ascii=False)}</script>' for j in (jsonld or []))
    return f"""<!doctype html>
<html lang="{t["html_lang"]}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">{gsc_meta()}
<title>{e(titulo)}</title>
<meta name="description" content="{e(descripcion)}">
<link rel="canonical" href="{absoluta(clave, lang)}">{alternos}
<meta property="og:type" content="website"><meta property="og:site_name" content="Libros Pálidos">
<meta property="og:title" content="{e(titulo)}"><meta property="og:description" content="{e(descripcion)}">
<meta property="og:url" content="{absoluta(clave, lang)}"><meta property="og:image" content="{SITE}assets/img/{og_img}">
<meta property="og:locale" content="{"es_ES" if lang == "es" else "en_US"}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#FFF3DC">
<link rel="icon" href="{RAIZ}assets/img/favicon-48.png" sizes="48x48"><link rel="icon" href="{RAIZ}assets/img/favicon-192.png" sizes="192x192">
<link rel="apple-touch-icon" href="{RAIZ}assets/img/apple-touch-icon.png">
<link rel="preload" href="{RAIZ}assets/fonts/agbalumo-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{RAIZ}assets/estilos.css?v={VERSION}">
{gtm_head()}{ld}
</head>
<body class="{clase}">
{cabecera(lang, clave)}
<main id="contenido">
{cuerpo}
</main>
{pie(lang)}
{aviso_cookies(lang)}
<script src="{RAIZ}assets/app.js?v={VERSION}" defer></script>
{f'<script src="{RAIZ}assets/cookies.js?v={VERSION}" defer></script>' if GTM_ID else ""}
</body>
</html>
"""

PROPIOS = tuple(x for x in (SITE, f"https://{USUARIO}.github.io/{REPO}/", f"https://{DOMINIO}/" if DOMINIO else "", f"https://www.{DOMINIO}/" if DOMINIO else "") if x)

def _enlace_externo(m):
    etiqueta = m.group(0)
    h = re.search(r'\shref="([^"]*)"', etiqueta)
    if not h or not re.match(r"https?://", h.group(1)) or h.group(1).startswith(PROPIOS):
        return etiqueta
    if not re.search(r"\starget=", etiqueta):
        etiqueta = etiqueta[:-1] + ' target="_blank">'
    r = re.search(r'\srel="([^"]*)"', etiqueta)
    if not r:
        etiqueta = etiqueta[:-1] + ' rel="noopener">'
    elif "noopener" not in r.group(1).split():
        etiqueta = etiqueta.replace(r.group(0), f' rel="{(r.group(1) + " noopener").strip()}"', 1)
    return etiqueta

def externos_pestana_nueva(contenido):
    """Enlaces salientes (http/https fuera del propio sitio) en pestaña nueva."""
    return re.sub(r"<a\s[^>]*>", _enlace_externo, contenido)

def escribir(rel, contenido):
    p = os.path.join(SALIDA, rel, "index.html") if not rel.endswith(".html") else os.path.join(SALIDA, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf-8").write(externos_pestana_nueva(contenido))

def tarjeta_libro(lang, libro, nivel="h3"):
    d, t = libro[lang], T[lang]
    return f"""<article class="tarjeta-libro">
  <a href="{ruta(libro["clave"], lang)}" class="tarjeta-portada">{img("libros/portada-" + d["img"], d["titulo"], 900, 900)}</a>
  <p class="etiqueta">{t["serie"]} · {t["vol"]} {libro["vol"]}</p>
  <{nivel} class="tarjeta-titulo"><a href="{ruta(libro["clave"], lang)}">{e(d["titulo"])}</a></{nivel}>
  <p class="datos">{t["edad"]} · {t["precio"]}</p>
  <div class="botones">{boton_amazon(lang, libro, libro["clave"])}<a class="btn btn-secundario" href="{ruta(libro["clave"], lang)}">{t["ver_ficha"]}</a></div>
</article>"""

def tarjeta_personaje(lang, slug, ext, textos, corta=False):
    nombre, desc = textos[lang]
    libros = " · ".join(f'<a href="{ruta(k, lang)}">{e(LIBRO[k][lang]["titulo"])}</a>' for k in EN_LIBRO[slug])
    extra = "" if corta else f'<p class="personaje-libro">{"Sale en" if lang == "es" else "Appears in"}: {libros}</p>'
    return f"""<article class="personaje" id="{slug}">
  <div class="personaje-img">{img("personajes/" + slug, nombre, 480, 480, ext)}</div>
  <h3>{e(nombre)}</h3><p>{e(desc)}</p>{extra}
</article>"""

# ---------- Páginas ----------
def inicio(lang):
    es = lang == "es"
    t = T[lang]
    reg = REGALOS[lang][0]
    libros = "".join(tarjeta_libro(lang, l) for l in LIBROS)
    pandilla = "".join(tarjeta_personaje(lang, s, x, tx, corta=True) for s, x, tx in PERSONAJES[:6])
    cuerpo = f"""
<section class="hero">
  <div class="envoltura hero-fila">
    <div class="hero-texto">
      <p class="etiqueta">{t["serie"]} · {t["edad"]}</p>
      <h1>{"Los clásicos, contados para colorear" if es else "Classic stories, told for coloring"}</h1>
      <p class="entradilla">{"Cuentos para colorear que adaptan grandes obras de dominio público para peques de 2 a 6 años. Con personajes propios, humor tierno y una página «Para los mayores»." if es else "Coloring storybooks that retell great public-domain classics for kids aged 2 to 6. With our own characters, gentle humor and a page «For the grown-ups»."}</p>
      <div class="botones"><a class="btn btn-comprar" href="{ruta("libros", lang)}">{"Ver los libros" if es else "See the books"}</a>
        <a class="btn btn-secundario" href="{ruta("regalos", lang)}">{"Lámina gratis" if es else "Free coloring page"}</a></div>
    </div>
    <div class="hero-img">{img("personajes/fantasmita", "Fantasmita saluda" if es else "Little Ghost waves", 480, 480, "png", lazy=False)}</div>
  </div>
</section>
<section class="bloque"><div class="envoltura">
  <h2>{"La colección" if es else "The collection"}</h2>
  <div class="rejilla-libros">{libros}</div>
</div></section>
<section class="bloque bloque-blanco"><div class="envoltura">
  <h2>{"Cómo es un libro por dentro" if es else "What's inside each book"}</h2>
  <ul class="ventajas">
    <li><h3>{"Un cuento de verdad" if es else "A real story"}</h3><p>{"Cada libro cuenta un clásico con personajes propios y una frase por escena, para leer en voz alta." if es else "Each book retells a classic with our own characters and one sentence per scene, to read aloud."}</p></li>
    <li><h3>{"Páginas grandes para colorear" if es else "Big pages to color"}</h3><p>{"Escenas de trazo limpio en páginas impares, a una cara, para manos pequeñas." if es else "Clean-line scenes on single-sided pages, made for little hands."}</p></li>
    <li><h3>{"Para los mayores" if es else "For the grown-ups"}</h3><p>{"Al final, citas de la obra original para leer en familia." if es else "At the back, lines from the original work to read together."}</p></li>
  </ul>
</div></section>
<section class="bloque"><div class="envoltura regalo-fila">
  <div class="regalo-img">{img("libros/" + reg["img"], reg["titulo"], 900, 900)}</div>
  <div><p class="etiqueta">{"Regalo de la semana" if es else "Free page of the week"}</p>
    <h2>{e(reg["titulo"])}</h2>
    <p>{"Imprímela y a colorear. Cada semana, una lámina nueva de nuestros libros." if es else "Print it and start coloring. A new page from our books every week."}</p>
    <a class="btn btn-secundario" href="{RAIZ}assets/regalos/{reg["pdf"]}" download data-evento="download_lamina" data-lamina="{reg["pdf"]}">{t["descargar"]}</a></div>
</div></section>
<section class="bloque bloque-blanco"><div class="envoltura">
  <h2>{"Conoce a la pandilla" if es else "Meet the gang"}</h2>
  <div class="rejilla-personajes">{pandilla}</div>
  <p class="centrado"><a class="btn btn-secundario" href="{ruta("personajes", lang)}">{"Todos los personajes" if es else "All the characters"}</a></p>
</div></section>
<section class="bloque"><div class="envoltura">
  <h2>{"Por qué clásicos" if es else "Why classics"}</h2>
  <ul class="valores">
    <li><strong>{"Respeto" if es else "Respect"}</strong> {"Cuidamos la obra original y comprobamos sus derechos antes de escribir." if es else "We care for the original work and check its rights before we write."}</li>
    <li><strong>{"Cercanía" if es else "Warmth"}</strong> {"Hablamos a los peques con su mundo, sin condescendencia y con humor." if es else "We talk to little ones in their own world, never down to them, and with humor."}</li>
    <li><strong>{"Curiosidad" if es else "Curiosity"}</strong> {"Un clásico es la excusa para descubrir algo nuevo." if es else "A classic is the excuse to discover something new."}</li>
    <li><strong>{"Cuidado" if es else "Care"}</strong> {"Papel, color y maquetación pensados para manos pequeñas." if es else "Paper, color and layout made for little hands."}</li>
  </ul>
  <p><a href="{ruta("sobre", lang)}">{"Así hacemos los libros" if es else "How we make our books"}</a></p>
</div></section>"""
    org = {"@context": "https://schema.org", "@type": "Organization", "name": "Libros Pálidos", "url": SITE,
           "logo": SITE + "assets/img/favicon-192.png", "sameAs": [INSTAGRAM, FACEBOOK, TIENDA["es"]]}
    tit = "Libros Pálidos · Clásicos para colorear de 2 a 6 años" if es else "Libros Pálidos · Classic coloring storybooks for ages 2-6"
    desc = ("Libros para colorear que adaptan clásicos de dominio público en cuentos para peques de 2 a 6 años. Con personajes propios y láminas gratis."
            if es else "Coloring books that retell public-domain classics as stories for kids aged 2 to 6. With our own characters and free coloring pages.")
    return pagina(lang, "inicio", tit, desc, cuerpo, jsonld=[org], clase="p-inicio")

def coleccion(lang):
    es = lang == "es"
    libros = "".join(tarjeta_libro(lang, l, "h2") for l in LIBROS)
    cuerpo = f"""<section class="bloque"><div class="envoltura">
  <h1>{T[lang]["serie"]}</h1>
  <p class="entradilla">{"Una colección de cuentos para colorear para peques de 2 a 6 años. Cada volumen adapta un clásico de dominio público con los mismos personajes de siempre y una página «Para los mayores»." if es else "A collection of coloring storybooks for kids aged 2 to 6. Each volume retells a public-domain classic with our recurring characters and a page «For the grown-ups»."}</p>
  <div class="rejilla-libros">{libros}</div>
  <p class="nota">{"¿Qué clásico quieres que coloreemos después? Cuéntanoslo en" if es else "Which classic should we color next? Tell us on"} <a href="{INSTAGRAM}" rel="noopener" data-evento="click_social" data-red="instagram">Instagram</a>.</p>
</div></section>"""
    tit = "Libros para colorear · Clásicos para colorear | Libros Pálidos" if es else "Coloring books · Classics to Color | Libros Pálidos"
    desc = ("Todos los libros de la colección Clásicos para colorear, de 2 a 6 años: Manifiesto y leyendas de Bécquer. Cómpralos en Amazon."
            if es else "All the books in the Classics to Color series for ages 2-6: the Manifesto and Bécquer's legends. Buy them on Amazon.")
    return pagina(lang, "libros", tit, desc, cuerpo)

def ficha(lang, libro):
    es = lang == "es"
    t, d = T[lang], libro[lang]
    otro = t["otro"]
    interiores = "".join("<li>" + img(f"libros/interior-{d['img']}-{i}", d["alt"][i - 1], 900, 900) + "</li>" for i in range(1, 5))
    pers = "".join(tarjeta_personaje(lang, s, x, tx, corta=True) for s, x, tx in PERSONAJES if s in libro["personajes"])
    cita = f'<blockquote class="cita">{e(d["cita"])}</blockquote>' if d["cita"] else ""
    sinopsis = "".join(f"<p>{e(p)}</p>" for p in d["sinopsis"])
    otros = "".join(tarjeta_libro(lang, l) for l in LIBROS if l is not libro)
    reg = REGALOS[lang][0]
    cuerpo = f"""<nav class="migas envoltura" aria-label="{"Ruta" if es else "Breadcrumb"}"><a href="{ruta("inicio", lang)}">{"Inicio" if es else "Home"}</a> › <a href="{ruta("libros", lang)}">{t["menu"]["libros"]}</a> › <span>{e(d["titulo"])}</span></nav>
<section class="bloque compra"><div class="envoltura compra-fila">
  <div class="compra-portada">{img("libros/portada-" + d["img"], d["titulo"], 900, 900, lazy=False)}</div>
  <div class="compra-texto">
    <p class="etiqueta">{t["serie"]} · {t["vol"]} {libro["vol"]}</p>
    <h1>{e(d["titulo"])}</h1>
    <p class="subtitulo">{e(d["subtitulo"])}</p>
    <ul class="ficha-datos"><li>{t["edad"]}</li><li>{t["paginas"]}</li><li>{"Tapa blanda, blanco y negro" if es else "Paperback, black and white"}</li><li>{t["precio"]}</li></ul>
    <div class="botones">{boton_amazon(lang, libro, libro["clave"])}</div>
    <p class="otro-idioma"><a href="{ruta(libro["clave"], otro)}" hreflang="{otro}" lang="{otro}">{t["tambien"]}: {e(libro[otro]["titulo"])}</a></p>
  </div>
</div></section>
<section class="bloque bloque-blanco"><div class="envoltura estrecho">
  <h2>{"De qué va" if es else "What it's about"}</h2>
  <p class="gancho">{e(d["gancho"])}</p>{sinopsis}
</div></section>
<section class="bloque"><div class="envoltura">
  <h2>{"Así es por dentro" if es else "A look inside"}</h2>
  <ul class="interiores">{interiores}</ul>
</div></section>
<section class="bloque bloque-blanco"><div class="envoltura estrecho">
  <h2>{"Para los mayores" if es else "For the grown-ups"}</h2>
  <p>{e(d["mayores"])}</p>{cita}
</div></section>
<section class="bloque"><div class="envoltura">
  <h2>{"Personajes de este libro" if es else "Characters in this book"}</h2>
  <div class="rejilla-personajes">{pers}</div>
</div></section>
<section class="bloque bloque-blanco"><div class="envoltura estrecho">
  <h2>{"Pruébalo antes" if es else "Try it first"}</h2>
  <p>{"Descarga una lámina gratis, imprímela y colorea." if es else "Download a free page, print it and color."}</p>
  <a class="btn btn-secundario" href="{RAIZ}assets/regalos/{reg["pdf"]}" download data-evento="download_lamina" data-lamina="{reg["pdf"]}">{t["descargar"]}</a>
</div></section>
<section class="bloque"><div class="envoltura estrecho">
  <h2>{"Detalles editoriales" if es else "Book details"}</h2>
  <dl class="detalles">
    <dt>{"Obra" if es else "Work"}</dt><dd>{e(d["obra"])}</dd>
    <dt>{"Adaptación e ilustración" if es else "Adaptation and illustration"}</dt><dd>Libros Pálidos</dd>
    <dt>ISBN</dt><dd>{d["isbn"]}</dd>
    <dt>{"Uso de IA" if es else "Use of AI"}</dt><dd>{"Ilustraciones generadas con IA y retocadas a mano; textos escritos con ayuda de IA y revisados por el equipo." if es else "Illustrations generated with AI and retouched by hand; texts written with AI help and reviewed by the team."} <a href="{ruta("sobre", lang)}#como">{"Cómo trabajamos" if es else "How we work"}</a></dd>
  </dl>
  <div class="botones">{boton_amazon(lang, libro, libro["clave"])}</div>
</div></section>
<section class="bloque bloque-blanco"><div class="envoltura">
  <h2>{"Otros libros de la colección" if es else "More from the collection"}</h2>
  <div class="rejilla-libros">{otros}</div>
</div></section>"""
    libro_ld = {"@context": "https://schema.org", "@type": "Book", "name": d["titulo"], "alternativeHeadline": d["subtitulo"],
                "isbn": d["isbn"], "bookFormat": "https://schema.org/Paperback", "inLanguage": lang, "numberOfPages": 56,
                "typicalAgeRange": "2-6", "image": SITE + f"assets/img/libros/portada-{d['img']}.jpg",
                "publisher": {"@type": "Organization", "name": "Libros Pálidos"}, "illustrator": {"@type": "Organization", "name": "Libros Pálidos"},
                "isPartOf": {"@type": "BookSeries", "name": t["serie"]}, "position": libro["vol"],
                "offers": {"@type": "Offer", "url": d["amazon"], "availability": "https://schema.org/InStock"}}
    migas = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Inicio" if es else "Home", "item": absoluta("inicio", lang)},
        {"@type": "ListItem", "position": 2, "name": t["menu"]["libros"], "item": absoluta("libros", lang)},
        {"@type": "ListItem", "position": 3, "name": d["titulo"], "item": absoluta(libro["clave"], lang)}]}
    tit = f'{d["titulo"]} · {"Libro para colorear de 2 a 6 años" if es else "Coloring book for ages 2-6"}'
    return pagina(lang, libro["clave"], tit, d["gancho"][:155], cuerpo, og_img=f"og-{libro['clave']}.jpg", jsonld=[libro_ld, migas])

def personajes(lang):
    es = lang == "es"
    todos = "".join(tarjeta_personaje(lang, s, x, tx) for s, x, tx in PERSONAJES)
    cuerpo = f"""<section class="bloque"><div class="envoltura">
  <h1>{"La pandilla de Libros Pálidos" if es else "The Libros Pálidos gang"}</h1>
  <p class="entradilla">{"¡Hola! Soy Fantasmita y te presento a mis amigos. Salimos en todos los libros, cada uno con su color y su manera de ser." if es else "Hi! I'm Little Ghost, and these are my friends. We appear in every book, each with our own color and way of being."}</p>
  <div class="rejilla-personajes grande">{todos}</div>
</div></section>"""
    tit = "Personajes · Fantasmita y su pandilla | Libros Pálidos" if es else "Characters · Little Ghost and friends | Libros Pálidos"
    desc = ("Conoce a Fantasmita, Ratoncita, Pato, Osa, Conejo, Erizo, Tejón, Nutria, Búho y Don Gatón, los personajes de nuestros cuentos para colorear."
            if es else "Meet Little Ghost, Little Mouse, Duck, Bear, Bunny, Hedgehog, Badger, Otter, Owl and Mr. Fat Cat, the characters in our coloring storybooks.")
    return pagina(lang, "personajes", tit, desc, cuerpo)

def regalos(lang):
    es = lang == "es"
    t = T[lang]
    lista = REGALOS[lang]
    act, resto = lista[0], lista[1:]
    archivo = "".join(f"""<li><a href="{RAIZ}assets/regalos/{r["pdf"]}" download data-evento="download_lamina" data-lamina="{r["pdf"]}">
      {img("libros/" + r["img"], r["titulo"], 900, 900)}<span>{e(r["titulo"])} · {r["fecha"]}</span></a></li>""" for r in resto)
    archivo_html = f'<h2>{"Más láminas para descargar" if es else "More pages to download"}</h2><ul class="archivo">{archivo}</ul>' if resto else \
        f'<p class="nota">{"Cada semana añadimos una lámina nueva. Vuelve pronto o síguenos en Instagram para enterarte." if es else "We add a new page every week. Come back soon or follow us on Instagram to find out."}</p>'
    libro = LIBRO[act["libro"]]
    cuerpo = f"""<section class="bloque"><div class="envoltura">
  <h1>{"Láminas para colorear gratis" if es else "Free coloring pages"}</h1>
  <p class="entradilla">{"Cada semana, una lámina de nuestros libros en PDF. Imprímela en casa o en el aula." if es else "Every week, a page from our books as a PDF. Print it at home or in the classroom."}</p>
  <div class="regalo-fila">
    <div class="regalo-img">{img("libros/" + act["img"], act["titulo"], 900, 900, lazy=False)}</div>
    <div><p class="etiqueta">{"Lámina de la semana" if es else "Page of the week"} · {act["fecha"]}</p>
      <h2>{e(act["titulo"])}</h2>
      <a class="btn btn-comprar" href="{RAIZ}assets/regalos/{act["pdf"]}" download data-evento="download_lamina" data-lamina="{act["pdf"]}">{t["descargar"]} (PDF)</a>
      <p class="nota">{"Uso libre en casa y en el aula. No se permite su venta." if es else "Free to use at home and in the classroom. Not for resale."}</p>
      <p>{"Esta lámina sale de" if es else "This page comes from"} <a href="{ruta(libro["clave"], lang)}">{e(libro[lang]["titulo"])}</a>. {"¿Te ha gustado? El libro entero está en Amazon." if es else "Did you like it? The whole book is on Amazon."}</p>
      {boton_amazon(lang, libro, libro["clave"], "btn btn-secundario")}</div>
  </div>
  {archivo_html}
</div></section>"""
    tit = "Láminas para colorear gratis en PDF | Libros Pálidos" if es else "Free printable coloring pages for toddlers | Libros Pálidos"
    desc = ("Descarga gratis cada semana una lámina para colorear en PDF para peques de 2 a 6 años, con los personajes de Libros Pálidos."
            if es else "Download a free printable coloring page every week for kids aged 2 to 6, with the Libros Pálidos characters.")
    return pagina(lang, "regalos", tit, desc, cuerpo)

def sobre(lang):
    es = lang == "es"
    cuerpo = f"""<section class="bloque"><div class="envoltura estrecho">
  <h1>{"Sobre el sello" if es else "About us"}</h1>
  <p class="entradilla">{"Libros Pálidos es el sello que adapta clásicos de dominio público en cuentos para colorear de 2 a 6 años, con un guion que respeta el original y una maquetación pensada para peques." if es else "Libros Pálidos is the imprint that turns public-domain classics into coloring storybooks for ages 2 to 6, with a script that respects the original and a layout made for little ones."}</p>
  <p>{"Si Libros Pálidos fuera una persona, sería un cuentacuentos cariñoso de cuarenta años: ha leído mucho, cuenta despacio, se ríe de sus propias bromas y siempre tiene un lápiz a mano." if es else "If Libros Pálidos were a person, it would be a kind forty-year-old storyteller: well read, never in a hurry, laughing at their own jokes and always with a pencil at hand."}</p>
  <h2>{"Lo que nos importa" if es else "What we care about"}</h2>
  <ul class="valores">
    <li><strong>{"Respeto a la obra" if es else "Respect for the work"}</strong> {"Cada adaptación cuida el original y comprueba sus derechos antes de escribir." if es else "Every adaptation cares for the original and checks its rights before we write."}</li>
    <li><strong>{"Ilustración propia" if es else "Our own illustration"}</strong> {"Personajes con nombre que se repiten en cada libro de la colección." if es else "Named characters who come back in every book of the collection."}</li>
    <li><strong>{"Maquetación para peques" if es else "Layout for little ones"}</strong> {"Letra grande, páginas en blanco y una guía de tipografía y color." if es else "Big type, blank pages and a type and color guide."}</li>
  </ul>
  <h2 id="como">{"Cómo hacemos un libro" if es else "How we make a book"}</h2>
  <ol class="pasos">
    <li>{"Elegimos una obra de dominio público y verificamos sus derechos." if es else "We choose a public-domain work and verify its rights."}</li>
    <li>{"Escribimos un guion corto, con una frase por escena y sin nada que asuste de verdad." if es else "We write a short script, one sentence per scene, with nothing truly scary."}</li>
    <li>{"Dibujamos los personajes y componemos las escenas. Usamos IA para generar ilustraciones, que después retocamos a mano en Affinity Designer." if es else "We draw the characters and compose the scenes. We use AI to generate illustrations, which we then retouch by hand in Affinity Designer."}</li>
    <li>{"Los textos se escriben con ayuda de IA y los revisa el equipo. Las citas originales se cotejan con fuentes de dominio público." if es else "Texts are written with AI help and reviewed by the team. Original quotes are checked against public-domain sources."}</li>
    <li>{"Maquetamos e imprimimos bajo demanda en Amazon." if es else "We lay out the book and print it on demand through Amazon."}</li>
  </ol>
  <p><a class="btn btn-secundario" href="{INSTAGRAM}" rel="noopener" data-evento="click_social" data-red="instagram">{"Síguenos en Instagram" if es else "Follow us on Instagram"}</a></p>
</div></section>"""
    tit = "Sobre el sello · Cómo hacemos los libros | Libros Pálidos" if es else "About us · How we make our books | Libros Pálidos"
    desc = ("Quiénes somos y cómo adaptamos clásicos de dominio público en cuentos para colorear: derechos verificados, ilustración propia y uso declarado de IA."
            if es else "Who we are and how we turn public-domain classics into coloring storybooks: verified rights, our own illustration and declared use of AI.")
    return pagina(lang, "sobre", tit, desc, cuerpo)

def contacto(lang):
    es = lang == "es"
    cuerpo = f"""<section class="bloque"><div class="envoltura estrecho">
  <h1>{"Contacto" if es else "Contact"}</h1>
  <p class="entradilla">{"¿Tienes una pregunta, una idea o quieres los libros para tu biblioteca, escuela o librería? Escríbenos." if es else "Got a question, an idea, or want our books for your library, school or bookshop? Write to us."}</p>
  <ul class="contacto">
    <li><strong>{"Familias" if es else "Families"}</strong> {"Dudas sobre los libros, ideas para el próximo clásico." if es else "Questions about the books, ideas for the next classic."}</li>
    <li><strong>{"Bibliotecas y escuelas" if es else "Libraries and schools"}</strong> {"Pedidos para el aula y actividades." if es else "Classroom orders and activities."}</li>
    <li><strong>{"Librerías y prensa" if es else "Bookshops and press"}</strong> {"Información sobre la colección." if es else "Information about the collection."}</li>
  </ul>
  <p><a class="btn btn-comprar" href="https://ig.me/m/librospalidos" rel="noopener" data-evento="click_email">{"Escríbenos por Instagram" if es else "Message us on Instagram"}</a></p>
  <p class="nota">{"Para temas legales o de privacidad, escribe a" if es else "For legal or privacy matters, write to"} <a href="mailto:{TITULAR["email"]}">{TITULAR["email"]}</a>.</p>
</div></section>"""
    tit = "Contacto | Libros Pálidos" if es else "Contact | Libros Pálidos"
    desc = ("Escribe a Libros Pálidos: familias, bibliotecas, escuelas infantiles, librerías y prensa." if es
            else "Get in touch with Libros Pálidos: families, libraries, preschools, bookshops and press.")
    return pagina(lang, "contacto", tit, desc, cuerpo)

def legal(lang, clave):
    es = lang == "es"
    tt = TITULAR
    if clave == "aviso":
        h1 = "Aviso legal" if es else "Legal notice"
        txt = f"""<p>{"Esta web es propiedad de" if es else "This website belongs to"} <strong>{tt["nombre"]}</strong>, NIF {tt["nif"]}, {tt["direccion"][lang]}. {"Contacto" if es else "Contact"}: <a href="mailto:{tt["email"]}">{tt["email"]}</a>.</p>
<p>{"Libros Pálidos es la marca bajo la que se publican los libros. Los textos, ilustraciones, personajes y el diseño de esta web son de Libros Pálidos, salvo las obras originales de dominio público en las que se basan." if es else "Libros Pálidos is the brand under which the books are published. The texts, illustrations, characters and design of this site belong to Libros Pálidos, except for the public-domain works they are based on."}</p>
<p>{"Los enlaces a Amazon llevan a la tienda donde se venden los libros, que es de un tercero y tiene sus propias condiciones. No son enlaces de afiliación." if es else "Links to Amazon lead to the store where the books are sold, run by a third party with its own terms. They are not affiliate links."}</p>"""
    elif clave == "privacidad":
        h1 = "Política de privacidad" if es else "Privacy policy"
        txt = f"""<h2>{"Responsable" if es else "Controller"}</h2><p>{tt["nombre"]}, NIF {tt["nif"]}, {tt["direccion"][lang]}. <a href="mailto:{tt["email"]}">{tt["email"]}</a>.</p>
<h2>{"Qué datos tratamos" if es else "What data we process"}</h2>
<p>{"Esta web no tiene formularios ni pide datos personales. Si aceptas las cookies de analítica, Google Analytics recoge datos de navegación de forma agregada (páginas vistas, dispositivo, país aproximado). Si nos escribes por Instagram o por correo, usamos tu mensaje solo para responderte." if es else "This site has no forms and asks for no personal data. If you accept analytics cookies, Google Analytics collects aggregated browsing data (pages viewed, device, approximate country). If you write to us on Instagram or by email, we use your message only to reply."}</p>
<h2>{"Base legal y plazos" if es else "Legal basis and retention"}</h2>
<p>{"La analítica se basa en tu consentimiento, que puedes retirar cuando quieras desde «Preferencias de cookies» en el pie. Los mensajes se basan en tu interés en contactarnos y se guardan mientras dure la conversación." if es else "Analytics is based on your consent, which you can withdraw at any time from «Cookie preferences» in the footer. Messages are based on your interest in contacting us and are kept for as long as the conversation lasts."}</p>
<h2>{"Encargados y transferencias" if es else "Processors and transfers"}</h2>
<p>{"La web se aloja en GitHub Pages (GitHub Inc.) y la analítica la presta Google Ireland Ltd. Ambos pueden tratar datos fuera del Espacio Económico Europeo con las garantías del Marco de Privacidad de Datos UE-EE. UU." if es else "The site is hosted on GitHub Pages (GitHub Inc.) and analytics is provided by Google Ireland Ltd. Both may process data outside the European Economic Area under the EU-US Data Privacy Framework."}</p>
<h2>{"Tus derechos" if es else "Your rights"}</h2>
<p>{"Puedes pedir acceso, rectificación, supresión, oposición, limitación y portabilidad escribiendo a" if es else "You can request access, rectification, erasure, objection, restriction and portability by writing to"} <a href="mailto:{tt["email"]}">{tt["email"]}</a>. {"También puedes reclamar ante la autoridad de protección de datos de tu país o ante la del responsable, la polaca UODO (uodo.gov.pl); en España es la AEPD (aepd.es)." if es else "You can also complain to the data protection authority in your country or to the controller's, Poland's UODO (uodo.gov.pl); in Spain it is the AEPD (aepd.es)."}</p>"""
    else:
        h1 = "Política de cookies" if es else "Cookie policy"
        txt = f"""<p>{"Usamos cookies solo si las aceptas en el aviso. Puedes cambiar tu elección cuando quieras desde «Preferencias de cookies», en el pie de cada página." if es else "We only use cookies if you accept them in the banner. You can change your choice at any time from «Cookie preferences» in the footer."}</p>
<table class="tabla"><thead><tr><th>Cookie</th><th>{"Proveedor" if es else "Provider"}</th><th>{"Finalidad" if es else "Purpose"}</th><th>{"Duración" if es else "Duration"}</th></tr></thead>
<tbody><tr><td>_ga</td><td>Google Analytics</td><td>{"Distinguir visitantes" if es else "Distinguish visitors"}</td><td>{"2 años" if es else "2 years"}</td></tr>
<tr><td>_ga_*</td><td>Google Analytics</td><td>{"Mantener el estado de la sesión" if es else "Keep session state"}</td><td>{"2 años" if es else "2 years"}</td></tr></tbody></table>
<p>{"Tu elección se guarda en el almacenamiento local de tu navegador (clave «lp-cookies»), no en una cookie." if es else "Your choice is stored in your browser's local storage (key «lp-cookies»), not in a cookie."}</p>"""
    cuerpo = f"""<section class="bloque"><div class="envoltura estrecho legal">
  <h1>{h1}</h1>{txt}
  <p class="nota">{"Última actualización" if es else "Last updated"}: {ACTUALIZADO}</p>
</div></section>"""
    return pagina(lang, clave, f"{h1} | Libros Pálidos", f"{h1} de Libros Pálidos." if es else f"Libros Pálidos {h1.lower()}.", cuerpo)

def pagina_404():
    cuerpo = f"""<section class="bloque"><div class="envoltura estrecho centrado">
  <div class="hero-img pequena">{img("personajes/fantasmita", "Fantasmita", 480, 480, "png", lazy=False)}</div>
  <h1>¡Bu! Esta página se ha perdido</h1>
  <p>Fantasmita la ha buscado por todas partes y no la encuentra.</p>
  <p><a class="btn btn-comprar" href="{RAIZ}">Volver al inicio</a> <a class="btn btn-secundario" href="{RAIZ}en/" lang="en">Go to the English home page</a></p>
</div></section>"""
    h = pagina("es", "inicio", "Página no encontrada | Libros Pálidos", "Esta página no existe.", cuerpo)
    return h.replace('<link rel="canonical"', '<meta name="robots" content="noindex"><link rel="canonical"', 1)

# ---------- Generación ----------
def main():
    if os.path.isdir(SALIDA): shutil.rmtree(SALIDA)
    os.makedirs(SALIDA)
    for lang in ("es", "en"):
        escribir(RUTAS["inicio"][IDX[lang]], inicio(lang))
        escribir(RUTAS["libros"][IDX[lang]], coleccion(lang))
        for l in LIBROS: escribir(RUTAS[l["clave"]][IDX[lang]], ficha(lang, l))
        escribir(RUTAS["personajes"][IDX[lang]], personajes(lang))
        escribir(RUTAS["regalos"][IDX[lang]], regalos(lang))
        escribir(RUTAS["sobre"][IDX[lang]], sobre(lang))
        escribir(RUTAS["contacto"][IDX[lang]], contacto(lang))
        for k in ("aviso", "privacidad", "cookies"): escribir(RUTAS[k][IDX[lang]], legal(lang, k))
    escribir("404.html", pagina_404())
    shutil.copytree(os.path.join(BASE, "assets"), os.path.join(SALIDA, "assets"))
    # sitemap con alternativas por idioma
    urls = []
    for k in RUTAS:
        for lang in ("es", "en"):
            alt = "".join(f'<xhtml:link rel="alternate" hreflang="{l}" href="{absoluta(k, l)}"/>' for l in ("es", "en"))
            urls.append(f"<url><loc>{absoluta(k, lang)}</loc><lastmod>{ACTUALIZADO}</lastmod>{alt}</url>")
    open(os.path.join(SALIDA, "sitemap.xml"), "w", encoding="utf-8").write(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
        'xmlns:xhtml="http://www.w3.org/1999/xhtml">' + "".join(urls) + "</urlset>\n")
    open(os.path.join(SALIDA, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\nSitemap: {SITE}sitemap.xml\n")
    open(os.path.join(SALIDA, ".nojekyll"), "w").write("")
    if DOMINIO: open(os.path.join(SALIDA, "CNAME"), "w").write(DOMINIO + "\n")
    print(f"Listo: {SALIDA} ({SITE})")

if __name__ == "__main__":
    main()
