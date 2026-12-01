# Clasificación de fuentes fallidas o especiales (antojo)

Regla acordada (30 nov 2026): no reintentar a diario la misma fuente fallida.
Solo se reintenta si cambia el `menu_url` o la página de la carta.

## Resueltas 1 dic 2026 (insertadas tras verificación individual)

| venue | tipo de fuente | método | platos |
|---|---|---|---|
| bank-college-green (The Bank on College Green) | PDF imagen (sin capa de texto) | OCR tesseract 200dpi + verificación visual de ambas páginas | 17 |
| elephant-castle (Elephant & Castle) | PDF texto limpio una columna | pdftotext -layout | 31 |
| osm-n310408465 (The Market Bar) | PDF imagen 1 página (tapas, multi-columna) | OCR + verificación visual (precios desalineados en OCR; la imagen manda) | 31 |
| osm-n446782704 (L'Gueuleton) | PDFs texto (carta Navidad + brunch) | pdftotext -layout; nota 'carta Navidad' en platos de temporada | 14 |

## Pendientes clasificados (no reintentar en seco)

- **osm-n310407193 Madame Pho** — `js-widget`: la carta carga vía widget foodbooking/foodserve; el HTML estático no contiene platos. Requiere navegador o API del widget.
- **ramen-bar (The Ramen Bar)** — `menu_url sospechoso`: apunta a `.../235815-Kokoro-Sushi-Dinner-Menu.pdf` (carta de Kokoro, no de The Ramen Bar). Verificar la URL correcta en theramenbar.ie antes de cosechar.
- **musashi-capel, bobos-dame, bobos-abbey** — `pdf`: PDFs pendientes de extracción (Bobos: PDF imagen probable, vía OCR + verificación visual).
- **takara.ie** — `rate-limit`: Error 1015 (rate limit Cloudflare) tras pocas cargas en la auditoría del 1 dic. Espaciar verificaciones; una visita basta para auditar varios platos.
- Resto de los ~1.190 venues con `menu_url` sin platos: mayoría `vacio` (carta sin precios extraíbles), `error` (URL caída) o `pdf` a clasificar en próximas pasadas.

## Lecciones de extracción

- PDF imagen → `pdftoppm -r 200` + `tesseract -c preserve_interword_spaces=1` funciona, pero en cartas multi-columna los precios se despegan del nombre: verificar SIEMPRE contra la imagen renderizada antes de insertar.
- PDF texto con `-layout` en una columna es fiable (Elephant & Castle, L'Gueuleton).
- Menús de pedido online (takara.ie, order.musashi.ie) son apps JS: curl solo trae el shell; verificar con navegador.
