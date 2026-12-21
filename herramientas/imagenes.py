"""Prepara las imágenes de la web (raster: WebP + JPG/PNG)."""
import subprocess, os, sys
from PIL import Image
import numpy as np
SRC = "/mnt/user-data/uploads/Libros infantiles para colorear"
OUT = "/home/user/libros-palidos/assets/img"
L = SRC + "/Libros"
libros = {"peques": "1.1. Peques de todo el mundo, unios", "little-ones": "1.2. Little Ones of the World, Unite",
          "bu": "2.1. Leyendas - Bécquer", "boo": "2.2. Legends to Color - Bécquer"}
def save(im, base, size=None, png=False):
    if size: im = im.copy(); im.thumbnail((size, size), Image.LANCZOS)
    im.save(base + ".webp", quality=82, method=4)
    if png: im.save(base + ".png")
    else: im.convert("RGB").save(base + ".jpg", quality=84, progressive=True)
# Portadas (cara delantera = mitad derecha de la cubierta KDP)
for k, d in libros.items():
    subprocess.run(["pdftoppm", "-r", "150", "-png", "-singlefile", f"{L}/{d}/3. Arte final/cubierta-KDP.pdf", f"/tmp/c-{k}"], check=True)
    im = Image.open(f"/tmp/c-{k}.png").convert("RGB"); w, h = im.size
    cut = int(h * 0.0125 / 8.75 * 8.75)  # sin recorte fino: el sangrado es mínimo
    front = im.crop((w - h, 0, w, h))
    save(front, f"{OUT}/libros/portada-{k}", 900)
    if k in ("peques", "bu"): front.resize((1200, 1200)).crop((0, 285, 1200, 915)).convert("RGB").save(f"{OUT}/og-{k}.jpg", quality=85)
# Interiores: 4 escenas por libro (págs. impares)
inter = {"peques": [5, 7, 11, 15], "bu": [5, 9, 13, 15], "little-ones": [5, 7, 11, 15], "boo": [5, 9, 13, 15]}
for k, pages in inter.items():
    pdf = f"{L}/{libros[k]}/3. Arte final/interior-KDP.pdf"
    if not os.path.exists(pdf): continue
    for i, p in enumerate(pages, 1):
        subprocess.run(["pdftoppm", "-r", "110", "-png", "-f", str(p), "-l", str(p), "-singlefile", pdf, f"/tmp/i-{k}-{i}"], check=True)
        save(Image.open(f"/tmp/i-{k}-{i}.png").convert("RGB"), f"{OUT}/libros/interior-{k}-{i}", 900)
# Personajes: fichas en PNG con transparencia (los 10), recortadas y centradas en un cuadrado de 480 px
P = L + "/0.Ilustraciones/1. Fichas de personajes "
for slug, f in [("fantasmita", "Fantasmita"), ("ratoncita", "Ratoncita"), ("pato", "Pato"), ("osa", "Osa"), ("conejo", "Conejo"),
                ("don-gaton", "Don Gatón"), ("erizo", "Erizo"), ("tejon", "Tejon"), ("nutria", "Nutria"), ("buho", "Buho")]:
    im = Image.open(f"{P}/{f}.png").convert("RGBA"); im = im.crop(im.getbbox())
    s = max(im.size); pad = int(s * 0.04); c = Image.new("RGBA", (s + 2 * pad, s + 2 * pad), (0, 0, 0, 0))
    c.paste(im, ((c.width - im.width) // 2, (c.height - im.height) // 2))
    save(c.resize((480, 480), Image.LANCZOS), f"{OUT}/personajes/{slug}", png=True)
# Logo: letras crema sobre rojo -> PNG con transparencia (crema y rojo)
lg = Image.open(SRC + "/Branding/Logos/Logo_Libros-Palidos.jpg").convert("RGB"); lg.thumbnail((2000, 2000))
a = np.asarray(lg).astype(float); red = np.array([217, 85, 59]); crema = np.array([255, 243, 220])
t = np.clip(((a - red) @ (crema - red)) / ((crema - red) @ (crema - red)), 0, 1)
alpha = (t * 255).astype(np.uint8)
m = Image.fromarray(alpha); bb = m.getbbox(); m = m.crop(bb)
for name, col in [("logo-crema", (255, 243, 220)), ("logo-rojo", (217, 85, 59))]:
    im = Image.new("RGBA", m.size, col + (0,)); im.putalpha(m); im.thumbnail((640, 640), Image.LANCZOS)
    im.save(f"{OUT}/{name}.png", optimize=False)
# Favicon y apple-touch: logo sobre rojo
sq = Image.open(SRC + "/Branding/Logos/Logo_Libros-Palidos.jpg").convert("RGB")
for n, z in [("favicon-48", 48), ("favicon-192", 192), ("apple-touch-icon", 180)]:
    sq.resize((z, z), Image.LANCZOS).save(f"{OUT}/{n}.png")
print("ok")
