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
# Personajes del Manifiesto (fichas V0)
P = L + "/0.Ilustraciones/1. Fichas de personajes /V0"
for slug, f in [("fantasmita", "Fantasmita"), ("ratoncita", "Ratoncita"), ("pato", "Pato"), ("osa", "Osa"), ("conejo", "Conejo"), ("don-gaton", "Don Gatón")]:
    im = Image.open(f"{P}/{f}.png").convert("RGBA")
    bb = im.getbbox(); im = im.crop(bb) if bb else im
    save(im, f"{OUT}/personajes/{slug}", 480, png=True)
# Personajes de Bécquer: recortes provisionales de la portada (zona 0..1 sobre la cara delantera)
front = Image.open("/tmp/c-bu.png").convert("RGB"); w, h = front.size; front = front.crop((w - h, 0, w, h)); s = front.size[0]
for slug, box in [("nutria", (.13, .44, .29, .62)), ("buho", (.31, .44, .46, .62)), ("erizo", (.12, .60, .30, .79)), ("tejon", (.30, .61, .47, .79))]:
    c = front.crop(tuple(int(v * s) for v in box)); save(c, f"{OUT}/personajes/{slug}", 480)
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
