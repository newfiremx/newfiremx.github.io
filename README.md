# newfire.mx

Sitio estático en español (raíz) e inglés (`/en/`), publicado con GitHub Pages en newfire.mx. Pensado para lectores mayores: letra grande, alto contraste, botones grandes.

Todo se genera con `python3 build.py`:

- Agregar un video: ponlo en la lista `videos` del recurso al que pertenece en `RES` (es o en), o en `EXTRA_VIDEOS`.
- Agregar un recurso: añade un elemento a `RES`; se crea su propia página en `recursos/<slug>/` y `en/resources/<slug>/`.
- Formulario de contacto: pon la clave de Web3Forms en `WEB3FORMS_KEY` (vacía = abre la app de correo).
