# Libros Pálidos · web

Web del sello Libros Pálidos: cuentos para colorear que adaptan clásicos de dominio público para peques de 2 a 6 años.
Castellano en `/` e inglés en `/en/`.

## Cómo se genera

Todo el contenido está en `build.py` (libros, personajes, regalos y textos legales). Para regenerar:

```bash
python3 build.py
```

La salida va a `docs/`, la carpeta que publica GitHub Pages (rama `main`, carpeta `/docs`).

- Añadir un libro: una entrada en `LIBROS`, su clave en `RUTAS` y sus imágenes en `assets/img/libros/`.
- Regalo de la semana: el PDF en `assets/regalos/` y una entrada al principio de `REGALOS` (ES y EN).
- Dominio propio: rellena `DOMINIO` y se escribe `docs/CNAME`.
- Medición: rellena `GTM_ID` (GA4 se configura dentro de GTM). Con GTM activo aparece el aviso de cookies (Consent Mode v2, todo denegado por defecto).

## Imágenes y fuentes

- Solo PNG, JPG y WebP (sin SVG). `herramientas/imagenes.py` las prepara desde las cubiertas e interiores de KDP.
- Fuentes autoalojadas (SIL OFL): Agbalumo (H1, H2), Nunito (texto) y Lora (citas). Licencias en `assets/fonts/`.
