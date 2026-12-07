# Briefing Cardiovascular N26 (30 nov - 6 dic 2026) — REDACCIÓN DE FICHAS

Trabajas en ESPAÑOL (y en inglés para la versión `en`). Audiencia: cardiólogos clínicos generales.
NO uses la palabra «newsletter». RIGOR ABSOLUTO: fidelidad estricta al abstract. **NUNCA inventes
cifras, clases de recomendación, niveles de evidencia, valores p ni intervalos de confianza.** Si un
dato no está en el abstract, se omite. No editorialices en «conclusiones».

## Entrada / salida
Lees `n26_w<B>.json` (lista de artículos con key, journal, doi, seccion, ptype, acr, prio, title,
abstract) y escribes `n26_data<B>.json`: un DICCIONARIO {key: ficha}. Una entrada por artículo, con
la key EXACTA. Valida con python3 que el JSON carga y que tiene tantas claves como artículos.

## Estructura de cada ficha
```
{"title_en": "...", "title_es": "...",
 "es": {"resumen": "...", "why": "...", "deque": "...", "resultados": "...", "conclusiones": "..."},
 "en": {"resumen": "...", "why": "...", "deque": "...", "resultados": "...", "conclusiones": "..."}}
```

### Títulos
- `title_en` = el título ORIGINAL en inglés, TAL CUAL lo da PubMed, **sin punto final**. Si el campo
  `acr` no está vacío y el acrónimo NO aparece ya en el título, añádelo al final entre paréntesis:
  `... after myocardial infarction (TARGET-D)`.
- `title_es` = traducción al español del mismo título, sin punto final, con el mismo acrónimo entre
  paréntesis si procede. Traducción profesional, terminología cardiológica española.
- ⚠️ Si el `title` de entrada viene entre comillas dobles o con comillas sobrantes (ocurre con
  algunos registros de PubMed), LIMPIALAS: el título va sin comillas que lo envuelvan.

### Campos de texto (español en `es`, inglés en `en`; el contenido debe ser el MISMO)
- `resumen`: directo, SIN etiquetas tipo «En 2 líneas:» ni «Publicado en». De qué va + el RESULTADO
  PRINCIPAL con su cifra y dirección del efecto. Ideal 2 líneas, máximo 3.
- `why`: el «Por qué importa». **Empieza en MINÚSCULA** (la plantilla ya antepone «Por qué importa:»).
  Qué aporta de NUEVO o DIFERENTE frente a lo que se sabía; matiza las limitaciones reales (objetivo
  secundario, multiplicidad, observacional, etc.). 3-6 frases.
- `deque`: el párrafo «De qué va.» del pop-up = contexto + objetivo + método (el porqué del estudio).
- `resultados`: TODOS los resultados numéricos del abstract, traducidos y TRIMADOS de paja: n, %,
  HR/OR/RR con IC95% y p, objetivo primario y secundarios. Lo más conciso posible **sin omitir
  ninguna cifra**. En español usa coma decimal (0,85) y «IC95%»; en inglés punto decimal y «95% CI».
- `conclusiones`: traducción FIEL de la sección Conclusions del abstract. No añadas matices propios.

### ⚠️ Documentos de sociedad (`ptype` = "Guía de práctica clínica", "Scientific Statement" o
"Documento de consenso")
Cambian la estructura del pop-up:
- `deque` = alcance del documento, a quién va dirigido y a quién sustituye (versión previa y año, si
  consta).
- `resultados` = **UNA LISTA DE CADENAS** (no un párrafo), con las NOVEDADES / recomendaciones nuevas
  o modificadas / mensajes clave. Orientativo 6-9 puntos, cada uno una idea autosuficiente. Incluye
  clase de recomendación y nivel de evidencia entre paréntesis SOLO si constan verificados en la
  fuente. ⛔ PROHIBIDO remitir a tablas o figuras del documento original («ver Tabla 1», «según la
  Figura 2»): el lector no las tiene delante.
- `conclusiones` = «Qué cambia en la práctica» para el cardiólogo clínico general.
En `en`, `resultados` es también una lista, con los mismos puntos traducidos.
- Si la entrada trae el campo `fuente_verificada`, ESE es el contenido autorizado: úsalo tal cual y
  no añadas nada que no esté ahí. Si trae `publicacion_simultanea`, menciónala en el `deque`.

### Reglas de formato
- Escribe los símbolos TAL CUAL: `<50%`, `≥50%`, `≤`, `×`. **NUNCA** entidades HTML (`&lt;`, `&ge;`).
- Nada de negritas ni HTML dentro de los textos (la plantilla ya pone los rótulos en negrita).
- Comillas tipográficas normales; evita saltos de línea dentro de los campos.

## Fuentes
El abstract que te doy es la fuente principal y suficiente. **Ninguna cifra puede salir de otro
sitio**: las cifras, SOLO del abstract (o del campo `fuente_verificada` cuando exista).

No toques ningún otro fichero. No hagas commit. No lances subagentes.

## ⚠️ NOTA ESPECÍFICA DE ESTA EJECUCIÓN (nube, 7-dic-2026)
La red de este entorno **solo** alcanza api.crossref.org, eutils.ncbi.nlm.nih.gov y
domingomarzal.github.io. doi.org, nejm.org, jacc.org, sciencedirect.com, ahajournals.org,
jamanetwork.com, professional.heart.org y escardio.org NO responden, y `WebFetch` sobre ellas falla
con error de DNS. **No pierdas tiempo intentándolo: no uses WebFetch.** `WebSearch` sí funciona,
pero úsalo como mucho una vez por artículo y SOLO para contexto del «por qué importa»; **ninguna
cifra puede salir de ahí**.

Semana NORMAL y de VOLUMEN BAJO: la cuarta posterior al congreso AHA Scientific Sessions 2026
(6-9 nov, Chicago, fuera de esta ventana). NO hay congreso en la ventana y predominan los estudios
observacionales, los registros, los metaanálisis y los análisis secundarios. Por tanto:
 · NO infles el «por qué importa» ni insinúes un cambio de práctica que el abstract no sostenga.
 · Si un resultado es NEUTRO o solo genera hipótesis, dilo con claridad.
 · Cuando el diseño sea observacional o un análisis post hoc, señálalo como limitación REAL
   (confusión residual, multiplicidad, causalidad no establecida) en el `why`.
 · En las REVISIONES NARRATIVAS el abstract es breve y a veces NO trae cifras: el `resumen` describe
   el alcance y el mensaje principal, y `resultados` recoge lo que el abstract afirma, sin añadir
   cifras de ninguna otra fuente. NO inventes datos para rellenar.

DOS artículos del número son documentos de sociedad y cambian la estructura del pop-up (ver arriba):
 · **a1** — «Virtual, Remote, and Hybrid Cardiac Rehabilitation: A Scientific Statement From the
   American Heart Association» (Circulation). SÍ tiene abstract: las novedades salen de ahí.
 · **a11** — «2026 ACC/AHA/HFSA/SCAI Advanced Training Statement on Critical Care Cardiology»
   (J Am Coll Cardiol, simultáneo en Circulation). NO tiene abstract en PubMed ni en Crossref: su
   contenido autorizado está en el campo `fuente_verificada` de la entrada. Úsalo literalmente y no
   añadas nada. No escribas clases de recomendación ni niveles de evidencia: no constan.
En los dos, `resultados` es una LISTA de cadenas, también en `en`.
