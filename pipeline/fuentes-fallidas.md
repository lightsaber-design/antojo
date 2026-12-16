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

## Resueltas 3 dic 2026

- **osm-n366363185 One Pico** — `set-menu`: solo menus cerrados de Navidad con precio fijo (cena 4 platos €105, lunch 4 platos €89). Insertadas 2 filas de menu cerrado; platos sin precio individual.
- **osm-n434153497 Forno 500** — `set-menu`: 3 Course Set Dinner €45.95 y 3 Course Christmas Lunch €38.95 (paginas HTML oficiales). Rib-eye lleva suplemento (+€9 cena / +€11 lunch) dentro del menu. 2 filas.
- **osm-n279363879 Thunder Road Cafe** — `set-menu`: PDF de Navidad, 2 platos €55 / 3 platos €60. 2 filas.
- **osm-n446782461 La Maison** — `vacio`: las cartas actuales (Navidad, imagenes webp revisadas visualmente) no imprimen NINGUN precio. No cosechar hasta que publique precios.
- **osm-n434153460 Leo Burdock's** — `vacio`: la carta web lista platos sin precios; solo pide pedir online (app). No cosechar.
- **bunsen.ie** — auditoria pendiente: bunsen.ie/menu es app JS sin precios estaticos; los precios viven en toasttab (JS). Requiere navegador, espaciar.

## Pendientes clasificados (no reintentar en seco)

- **takara.ie** — `rate-limit`: Error 1015 tras pocas cargas (1 dic); el 2 dic una sola visita bastó para auditar 6 precios. Espaciar verificaciones; una visita basta para auditar varios platos.
- Resto de los ~1.190 venues con `menu_url` sin platos: mayoría `vacio` (carta sin precios extraíbles), `error` (URL caída) o `pdf` a clasificar en próximas pasadas.

## Lecciones de extracción

- PDF imagen → `pdftoppm -r 200` + `tesseract -c preserve_interword_spaces=1` funciona, pero en cartas multi-columna los precios se despegan del nombre: verificar SIEMPRE contra la imagen renderizada antes de insertar.
- PDF texto con `-layout` en una columna es fiable (Elephant & Castle, L'Gueuleton).
- Menús de pedido online (takara.ie, order.musashi.ie) son apps JS: curl solo trae el shell; verificar con navegador.

## Resueltas 4 dic 2026

- **osm-n559854619 Acapulco** — `vacio`: el PDF de Navidad (imagen, OCR + revisión visual de la página renderizada) no imprime NINGÚN precio. No cosechar hasta que publique precios.
- **osm-n11110282291 Asahi Asian Street Food** — PDF imagen de 8 páginas. Página 2 (starters/sopas) verificada visualmente: 11 platos insertados. Páginas 3-8 (rolls multi-columna) `pdf-ocr-unreliable`: el OCR despega precios de nombres; pendiente verificación visual página a página antes de insertar más.
- **osm-n12093934887 Balfes** — PDF oficial All-Day Festive Menu 2026, texto limpio con -layout: 26 platos insertados (incl. 2 con tamaño explícito: gambas 4/8, oysters 3/6).
- **osm-n6052834502 BIG FAN** — `js-only`: /menu sin precios estáticos ni PDF enlazado. Requiere navegador, espaciar.

## Resueltas 5 dic 2026

- **osm-n479100377 Zaytoon (Parliament St)** — carta completa de zaytoon.ie (HTML estático, cadena): 26 platos. Tamaños con la etiqueta propia de la carta (Zb/Reg en shish; 1/2 piece; 3/6 falafel; 8/12 wings) y precio "meal" solo como nota.
- **osm-n480606969 Caffe Cagliostro** — PDF oficial (wallacewinebars.ie, jul 2023): 6 focacce con nombre propio. Cafés, bebidas y bollería ≤€3 descartados (poco valor).
- **osm-n446781985 Fallon & Byrne (Dining Room)** — `js-flipbook`: las cartas viven en publuu.com (flipbook JS, "Christmas Menus 2026", set-menus cerrados). No cosechar sin navegador; si se hace, solo precio fijo del menú.
- **osm-n480606968 Wallace's Taverna** — `js-only`: la página no expone carta (ni texto ni PDF; menús tras pestañas JS). Requiere navegador.
- **osm-n446782627 Smokin Bones** — `cf-challenge`: smokinbones.ie tras challenge gestionado de Cloudflare. Requiere navegador, espaciar.

## Auditoría 5 dic 2026

- **Elephant & Castle** — muestra de 8 filas contra el PDF vivo (EC_Main_Menu_MAY25.pdf): 8/8 precios coinciden (incluye precios en línea de continuación). Carta sin cambios desde el 1 dic.

## Resueltas 10 dic 2026

- **osm-n506840403 Mario's Wood Fired Pizza** — carta completa de marioswoodfiredpizza.ie (HTML estático, 4 páginas: pizzas/pasta/wings/dinner): 40 platos. Pizzas solo tamaño 12" (etiqueta de la propia carta, dos columnas ambas 12"); wings 8 ud.; toppings y bebidas descartados.

## Resueltas 14 dic 2026

- **osm-n559485126 Gallagher's Boxty House** — web Wix con el menú de Wix Restaurants embebido en el HTML (day-menu y á-la-carte-menu traen el mismo estado JSON completo): 35 platos insertados (sin bebidas). `Boxty of the Week` y `Turkey & Ham Boxty` van sin precio (0): omitidos. `Oyster Selection` con la porción de la propia carta (half dozen).
- **osm-n6354047067 Pablo's Tortas** — `error`: menu_url 404.
- **osm-n479092701 Romayo's (Donnybrook)** — `error`: página de carta 404.
- **osm-n291776562 The Bagel Bar (Liffey St)** — `vacio`: carta corporativa (thebagelbars.com/menu) sin precios.
- Demanda "tacos" sigue sin cobertura: Salsa solo publica carta en Deliveroo, Zambrero sin precios estáticos, Acapulco sigue `vacio`. Pendiente fuente verificable.

## Resueltas 15 dic 2026

- **osm-n386921698 The Boat Bar & Restaurant (MV Cill Airne)** — HTML estático (mvcillairne.com/a-la-carte-menu): 17 platos insertados. `Market Fish Of The Day` sin precio y `Dips` €2 (poco valor): omitidos.
- **osm-n479092767 Decemberfest** — `error`: el dominio no responde (dos intentos).
- **osm-n496300868 Three Story** — `error`: el dominio no responde (dos intentos en dos días).
- **osm-n507962122 The Cake Cafe** — `error`: el dominio no responde (dos intentos en dos días).
- **osm-n560079327 RongCheng** — `error`: 403 en curl.
- **osm-n6316878103 Pangs** — `cf-challenge`: 403 gestionado. Requiere navegador, espaciar.
- **osm-n506834729 Delhi Darbar** — `cf-challenge`: 403 gestionado.
- **osm-n564076277 Rasoi** — `error`: dominio en mantenimiento (página de error del hosting).
- **osm-n564118853 Emerald Court** — `error`: el dominio no responde.
- **osm-n479092665 Eddie Rocket's (Donnybrook)** — `error`: menu_url 404.
- **osm-n560635045 Tempura House** — `js-only`: carta solo en el flujo Flipdish (/order). Requiere navegador.
- **osm-n522638617 The Smokin' Goat** — `js-only`: solo enlaces order-online (app JS, sin precios estáticos).

## Resueltas 16 dic 2026

- **osm-n506824055 Ryan's Village Cafe (Lucan)** — WordPress estático con marcado por plato (menu-title/item-price): 55 platos insertados de 8 páginas de carta. Sin bebidas ni extras. "French Toast" duplicado con dos acompañamientos propios de la carta: dos filas etiquetadas. Menú infantil con sufijo (kids) por la sección propia de la carta.
- **osm-n263367701 Roma Takeaway** — `error`: menu_url apunta a una página de just-eat de OTRO local (pregos).
- **osm-n486684459 Indo Kitchen** — `error`: business.site 404.
- **osm-n492643805 Olive's Room** — `error`: el dominio no responde.
- **osm-n549665009 Eddie Rocket's (Dame St)** — `error`: menu_url 404.
- **osm-n506834779 Summer Inn Asian Food** — `js-only`: la web (goldensheepcelbridge.com) solo enlaza pedido online; además el nombre del local no coincide con el de la web (Golden Sheep).
- **osm-n559854621 Bear Markt Coffee (George's St)** — `vacio`: página de ubicación sin carta con precios.
- **McDonald's (Navan Rd / Rathmines)** — `agregador-corporativo`: página de ubicación corporativa sin carta local estática; no cosechar.
