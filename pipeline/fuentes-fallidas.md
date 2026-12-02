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

## Resueltas 2 dic 2026

- **musashi-capel** — PDF texto limpio (pdftotext -layout + revisión visual pág. 1): 82 platos.
- **bobos-dame / bobos-abbey** — mismo PDF compartido (lo confirma la propia carta): 62 platos por local. Chicken Wings y Nachos llevan dos precios sin etiqueta de tamaño: insertados como dos filas con nombre explícito (1er/2º precio) y nota de ambigüedad.
- **ramen-bar** — `error`: TODOS los PDF de carta (dinner/lunch/set/temple-bar) dan 404 y la web solo muestra precios 'desde' de menús cerrados. `menu_url` corregida a https://theramenbar.ie/menu/ (antes apuntaba a un PDF de Kokoro, local equivocado). Sin fuente de precios por plato: no cosechar hasta que cambie la web.
- **osm-n310407193 Madame Pho (Exchequer St)** — `vacio`: la carta pública (página Exchequer Street, revisada con navegador) lista platos SIN precios; los precios solo existen en el flujo de pedido de la app foodbooking. Sin fuente verificable: no cosechar.

## Pendientes clasificados (no reintentar en seco)

- **takara.ie** — `rate-limit`: Error 1015 tras pocas cargas (1 dic); el 2 dic una sola visita bastó para auditar 6 precios. Espaciar verificaciones; una visita basta para auditar varios platos.
- Resto de los ~1.190 venues con `menu_url` sin platos: mayoría `vacio` (carta sin precios extraíbles), `error` (URL caída) o `pdf` a clasificar en próximas pasadas.

## Lecciones de extracción

- PDF imagen → `pdftoppm -r 200` + `tesseract -c preserve_interword_spaces=1` funciona, pero en cartas multi-columna los precios se despegan del nombre: verificar SIEMPRE contra la imagen renderizada antes de insertar.
- PDF texto con `-layout` en una columna es fiable (Elephant & Castle, L'Gueuleton).
- Menús de pedido online (takara.ie, order.musashi.ie) son apps JS: curl solo trae el shell; verificar con navegador.
