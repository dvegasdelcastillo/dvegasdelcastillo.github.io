# PP434 — Portafolio: especificación de CC1–CC10 (tareas 2025/26)

Versión v1.0 · 9 dic 2026 · Preparado con Claude (Anthropic) para el proyecto de David.
Destino sugerido en el repo: `docs/portafolio_CC_2025.md`, y la tabla resumen de §1 reemplaza a `AGENTS.md` §2.2.

**Fuente que manda:** `portfolioTasks2025_allTasks.pdf` (Richard Davies, Autumn 2025), dentro del marco RDAP 2025/26.
Las tareas 2026 (`portfolioTasks2026_SevenTasks.pdf`, CC8 de precios de menús, láminas 2026) **no aplican**.
Entrega: martes 19 ene 2027, 12:00 UK.

---

## 0. Reglas comunes a todos los CC

### 0.1 Lo que dice el documento para todo el portafolio
- 10 retos, cada uno vale 2%: **2 = completo, 1 = semicompleto o bien intentado, 0 = falta o muy incompleto.**
- El portafolio va en su propia página (`portfolio.html`).
- Cada reto lleva un encabezado claro (`<h2>CCn: …</h2>`).

### 0.2 Regla de IA (conservadora hasta que el departamento responda)
- Las IA hacen código, datos, specs y QA. **Todo texto visible para el evaluador lo escribe David**: temas de ≤25 palabras, comentarios de ≤25 o ≤50 palabras, hipótesis, títulos interpretativos.
- Donde haga falta texto, la IA deja `<!-- TEXTO DE DAVID: [qué va, máx. N palabras] -->` y un título neutro marcado con `[TÍTULO DAVID]`.
- Cada script o notebook hecho con ayuda de IA lleva en su encabezado: propósito, fuente, URL, fecha de acceso, salida y `# AI-assisted: <herramienta>, <fecha>, <qué parte>`.
- La declaración de uso de IA (F0-06, la escribe David) va en el pie de `portfolio.html`.

### 0.3 Convenciones de archivos para el portafolio
```
/specs/portfolio/ccN_<nombre>.vl.json   # una spec por gráfico (salvo que el CC pida otra cosa)
/data/portfolio/ccN/                    # datos de cada CC (CSV o JSON tidy)
/notebooks/portfolio/ccN_<nombre>.ipynb # copia versionada del Colab público
/assets/images/                         # imágenes (CC4)
/js/portfolio-charts.js                 # embeds del portafolio
```
- Los gráficos leen datos por URL (raw o relativa), salvo CC4, donde la tarea permite trazar datos a mano.
- Ancho responsivo: `"width": "container"` + `"autosize": {"type": "fit", "contains": "padding"}`. Hoy las specs usan anchos fijos (440–460 px) que se desbordan en un celular.
- Cada gráfico lleva la fuente y la fecha de acceso en el subtítulo o el pie.
- Todo enlace a Colab se prueba en una ventana de incógnito sin sesión iniciada ("cualquiera con el enlace: lector").

### 0.4 Inconsistencia dentro del PDF 2025 (reportada, no resuelta)
El índice de la página 1 dice "CC9. Interactive charts. Analytics charts", "CC10 – Part 1. Interactive Visualisations" y "CC10 – Part 2. Machine Learning (Error! Bookmark not defined)". El cuerpo del documento (páginas 10 y 11) dice otra cosa: **CC9 = dos gráficos interactivos; CC10 = un gráfico de analítica avanzada + machine learning.** Seguimos el cuerpo, porque el índice tiene un marcador roto y parece de una versión anterior. Si David puede, conviene confirmarlo con el docente.

---

## 1. Resumen y prioridades

> **Actualización 10 dic 2026 (sitio reconstruido, commit posterior a `dc8e1e9`).** Se restauraron desde la rama `archivo-intento-anterior`: CC1 (2 gráficos), CC2 (2), CC3 (2 + textos), CC4 (imagen + réplica + mejora + texto) y la parte scraper de CC5 (gráfico + Colab + texto). Cambios técnicos: specs como archivos en `specs/portfolio/`, datos en `data/portfolio/ccN/`, ancho responsivo, títulos y subtítulos partidos en líneas para móvil; CC3 gráfico 2 rehecho como una sola spec facetada; CC4 mejorado lee el CSV (sin datos escritos a mano) y vive en `js/cc4-improved.js`; CC4 con la atribución corregida (ONS); CC5 scraper con barras lado a lado (antes se apilaban por error: `xOffset` en barras horizontales) y sin los campos mal scrapeados en el tooltip. **No se restauró** la parte API de CC5. Los textos restaurados llevan el comentario `TEXTO RESTAURADO`: David confirma autoría o los reescribe.
> Pendientes nuevos: PF-CC5-04 (corregir en el notebook las columnas `unit` y `reference`, que contienen máximos y mínimos históricos, y volver a exportar); PF-CC4-03 (la paleta de la versión mejorada usa rojo y verde, que no distinguen personas con daltonismo rojo-verde, aunque el texto dice "accessible colours").

Auditoría del repo público al 9 dic 2026 (commit `1045886`). La nota "hoy" es una **estimación propia** según la escala 2/1/0, no una nota oficial.

| CC | Requisito clave (2025) | Estado en el repo | Nota estimada hoy | Esfuerzo | Prioridad | Semana |
|---|---|---|---|---|---|---|
| CC1 Hosting | 2 gráficos encontrados, vía `vegaEmbed`; sin ejemplos de clase | 2 gráficos; uno podría ser ejemplo de clase; etiqueta y título no coinciden | 1–2 | Bajo | Media | S1 |
| CC2 Building | 2 gráficos del Data Hub de EO; JSON guardado en el repo | 2 gráficos con la API de EO; specs dentro de un JS, no como archivos JSON | 1–2 | Bajo | Media | S1 |
| CC3 Debate | Tema ≤25 palabras + 2 gráficos + comentario ≤25 palabras | Completo en estructura | 2 | Mínimo | Baja (solo confirmar autoría) | S1 |
| CC4 Replication | Imagen original + réplica + mejora + ≤25 palabras | Completo, pero la imagen está mal atribuida | 2 (en riesgo) | Mínimo | Alta (arreglo de 15 min) | S1 |
| CC5 Scraper + API | API **en vivo** + descripción + URL completa; scraper en Colab → tidy → gráfico + ≤25 palabras | Scraper OK; el gráfico "API" lee un JSON estático, sus datos llegan a 2010 aunque el título dice 2024 y el comentario no corresponde a los datos | 1 | Bajo | **Alta** | S1 |
| CC6 Loops | Loop que baja 6 series en JSON → GitHub (raw) → 6 gráficos pequeños en grilla + Colab; punto 2: embed con un loop en JS | "In progress" | 0 | Medio | **Alta** | S2 |
| CC7 Maps | Mapa de Escocia + mapa de Gales; uno de coordenadas y una coropleta | "In progress"; no hay GeoJSON/TopoJSON en el repo | 0 | Medio | **Alta** | S3 |
| CC8 Big Data | 2 gráficos con LRPD o AutoCPI + ≤50 palabras; datos reducidos | "In progress" | 0 | Medio | Alta | S3–S4 |
| CC9 Interactive | 2 gráficos interactivos; tooltip y selección simple de color **no cuentan** | "In progress" | 0 | Bajo si sale del proyecto | Media | S5 |
| CC10 Advanced + ML | (a) 1 gráfico de analítica avanzada; (b) ML con `sklearn` en Colab, X estandarizada, hipótesis ≤25, ≥1 gráfico, comentario ≤25 | "In progress" | 0 | Medio | Media | S4–S5 |

Estimación total hoy: **8–9 de 20 puntos**. Lo pendiente equivale a unos 11 puntos del 20% del portafolio, sin depender del proyecto salvo CC9 y CC10.

Orden de trabajo: CC4 y CC5 (arreglos rápidos que protegen 2–3 puntos) → CC1 y CC2 (verificaciones) → CC6 → CC7 → CC8 → CC10 → CC9.

---

## 2. Detalle por reto

### CC1 — Hosting. Display charts in your own site
**Requisito (2025):** repo y sitio en GitHub Pages; `index.html` funcionando; **dos gráficos encontrados** (por ejemplo, en `https://www.richarddavies.io/library`) e incrustados con `vegaEmbed`. *"Remove any examples that were given to you in class."* Al terminar: 2 gráficos en el sitio.

**Estado actual:** "UK GDP Growth (1985–2024)" (CSV propio en `/data/`) y "Unemployment: Canada, UK & USA" (API de Economics Observatory).

**Brechas:**
- El `<h4>` dice "UK GDP Growth", pero la spec grafica el **nivel** del PIB en £ miles de millones. Uno de los dos está mal.
- NO VERIFICADO: si el gráfico de desempleo de tres países con la API de EO fue un ejemplo de clase. Si lo fue, hay que reemplazarlo; es exactamente lo que la tarea pide quitar.

**Hecho cuando:**
- [ ] David confirma que ninguno de los dos gráficos fue un ejemplo de clase (o se reemplaza el que sí lo fue por uno de la librería o de los ejemplos de Vega-Lite).
- [ ] El encabezado y el título de la spec dicen lo mismo.
- [ ] Ambos cargan sin errores en la consola y se ven a 375 px.

**Tareas:** `PF-CC1-01` (David: confirmar origen) · `PF-CC1-02` (IA: corregir etiqueta, ancho responsivo).

---

### CC2 — Building. Create your own visualisations
**Requisito (2025):** cuenta en el **Economics Observatory Data Hub**; dos gráficos hechos con la herramienta **"create"**; copiar el JSON a VS Code; **guardar esos archivos en el repo**; incrustarlos con `vegaEmbed`. Al terminar: 4 gráficos en el sitio.

**Estado actual:** "UK Inflation (CPI)" y "Egypt Inflation (CPI)", con datos de la API de EO. Las specs están escritas dentro de `js/portfolio-charts.js`.

**Brechas:**
- La tarea dice textualmente que los JSON se guardan como archivos en el repo. Hoy no hay archivos JSON separados. Es probable que el evaluador lo acepte, pero cuesta poco cumplirlo al pie de la letra.
- NO VERIFICADO: si las specs salieron de la herramienta "create" del Data Hub.

**Hecho cuando:**
- [ ] `specs/portfolio/cc2_1.vl.json` y `cc2_2.vl.json` existen y `vegaEmbed` los carga por ruta (`vegaEmbed('#viz-cc2-1', 'specs/portfolio/cc2_1.vl.json')`).
- [ ] David confirma que se crearon en el Data Hub (si no, rehacerlos ahí: son 20 minutos).

**Tareas:** `PF-CC2-01` (IA: extraer las specs a archivos JSON y cambiar el embed) · `PF-CC2-02` (David: confirmar o rehacer en el Data Hub).

---

### CC3 — Debate. Use a visualisation in policy commentary
**Requisito (2025):** tema de política en **≤25 palabras** (en un `<p>`); **dos gráficos** que apoyen, refuten o se relacionen con el tema; **comentario ≤25 palabras** junto al gráfico. Al terminar: 6 gráficos.

**Estado actual:** tema de 18 palabras sobre gasto en educación y crecimiento; 2 gráficos (dispersión y matriz por país), cada uno con un comentario de unas 20 palabras. Datos desde CSV en `/data/`.

**Brechas:** ninguna estructural. Dos verificaciones:
- Que los tres textos sean de David (regla de IA). Si no lo son, David los reescribe.
- La matriz por país: comprobar legibilidad a 375 px.

**Hecho cuando:**
- [ ] David confirma la autoría de los textos.
- [ ] Ambos gráficos se ven bien en el celular.

**Tareas:** `PF-CC3-01` (David) · `PF-CC3-02` (IA: ancho responsivo).

---

### CC4 — Replication. Re-create, then improve, someone else's chart
**Requisito (2025):** imagen del gráfico original (.jpg/.png) visible en la página; **réplica** en Vega-Lite que imite ejes, títulos y colores (se permite trazar los datos a mano); **versión mejorada**; explicación de **≤25 palabras**. Alternativa: el "worst graphic" de Tufte. Al terminar: 8 gráficos + 1 imagen.

**Estado actual:** imagen, réplica y versión mejorada (con botones para mostrar u ocultar sectores, línea en cero y anotaciones), más una explicación de unas 16 palabras.

**Brecha (error de atribución):** la imagen `assets/images/replication_original_chart.png` es un gráfico de **contribuciones al crecimiento del PIB del Reino Unido (servicios, producción, construcción), dic 2024–dic 2025, con el estilo de la ONS**, y la réplica usa `ons_gdp_contributions.csv`. Pero en la página:
- el encabezado dice "Original Chart (**The Economist**)";
- el `alt` dice "showing **UK unemployment rate**".

Un evaluador que compare la imagen con el rótulo lo nota. Además, falta enlazar la publicación original.

**Hecho cuando:**
- [ ] Encabezado y `alt` describen correctamente la fuente y el contenido (ONS, contribuciones al PIB), con enlace a la publicación de la ONS de donde salió (David indica cuál).
- [ ] La explicación de ≤25 palabras es de David.

**Tareas:** `PF-CC4-01` (David: confirmar la fuente exacta y el enlace) · `PF-CC4-02` (IA: corregir encabezado, `alt` y crédito).

---

### CC5 — Accessing data: Scraper and API
**Requisito (2025):**
- *API (1 punto):* un gráfico que use **un enlace en vivo a una API** (*"uses a live link to an API"*). Debajo, una descripción funcional: la **URL base**, los **elementos necesarios para pedir los datos** y la **URL final completa** usada en el gráfico (modelo: el ejemplo de FRED de la semana 4).
- *Scraper (1 punto):* scraping en un **Colab público**; limpiar y normalizar; exportar en **formato tidy (long)**; (1) enlace al Colab, (2) gráfico con esos datos, (3) comentario de **≤25 palabras** sobre la fuente y las dificultades.

**Estado actual:**
- Scraper: Trading Economics, Colab enlazado, gráfico y comentario. Cumple en estructura (falta confirmar que el Colab abre sin sesión).
- API: el gráfico lee `data/peru_pen_usd_fred.json` del propio repo, es decir, **no hay enlace en vivo**. El JSON tiene 11 observaciones (2000–2010), pero el título dice 2000–2024. El comentario habla de una depreciación sostenida y de COVID-19, cuando en los datos el sol se aprecia (3,49 → 2,83) y no llegan a 2020. La "Full URL" de la tabla enlaza a la página web de FRED, no a la URL de la API.

**Por qué no basta con apuntar a FRED:** FRED pide una API key y la página quedaría expuesta, además de que suele bloquear peticiones desde el navegador (CORS). Conviene usar una API abierta y con CORS habilitado.

**Implementación sugerida para la parte API:**
- Opción A (preferida, conecta con el proyecto): **API del Banco Mundial**, por ejemplo la participación laboral femenina de Perú (`SL.TLF.CACT.FE.ZS`). Patrón: `https://api.worldbank.org/v2/country/{ISO3}/indicator/{código}?format=json&per_page=…`. La respuesta es un arreglo `[metadatos, datos]`, así que la spec necesita `"format": {"type": "json", "property": …}` o un transform para leer el segundo elemento. **NO VERIFICADO desde este entorno** (el sandbox no tiene salida a ese dominio): probarlo primero en el editor de Vega-Lite.
- Opción B: la **API de Economics Observatory**, que ya funciona en vivo en CC1 y CC2 (por lo tanto, CORS está resuelto). Su desventaja es que la descripción de la URL base y los parámetros es más pobre.

**Hecho cuando:**
- [ ] El gráfico pide los datos directamente a la API al cargar la página (en la pestaña Network de DevTools se ve la petición a la API, no a `raw.githubusercontent.com`).
- [ ] La tabla describe la URL base, cada parámetro y la URL final completa, que es **exactamente** la que usa la spec.
- [ ] Título, ejes y periodo coinciden con lo que devuelve la API.
- [ ] El comentario del gráfico lo reescribe David.
- [ ] El Colab del scraper abre en incógnito.

**Tareas:** `PF-CC5-01` (IA: probar la API en el editor, spec en vivo, tabla de descripción) · `PF-CC5-02` (David: comentario) · `PF-CC5-03` (David: revisar el permiso del Colab).

---

### CC6 — Loops. Build a dashboard
**Requisito (2025):**
- *Punto 1:* **un loop que descarga seis series distintas como archivos JSON**; guardarlas en GitHub y usarlas **como archivos "raw"** para alimentar seis (o más) gráficos. Las series deben ser **de tiempo**; tema libre; los gráficos más pequeños que el tamaño normal de la página; **grilla 3×2 o 2×3**; **enlace al Colab público** donde se hizo el análisis. Se sugiere usar una de las APIs vistas en clase y aplicar el loop que se enseñó con FRED.
- *Punto 2:* además, incrustar los seis gráficos con **un loop en JavaScript** (una sola llamada a `vegaEmbed` dentro de un loop de seis iteraciones).

**Diferencia con 2026:** la tarea 2025 **no exige** una página `DevolutionDashboard.html` ni datos de regiones descentralizadas del Reino Unido. Va dentro de `portfolio.html`, bajo el encabezado CC6.

**Implementación sugerida (sinergia con el proyecto):**
- API del Banco Mundial (nativa en JSON, sin clave): la misma serie para seis países (por ejemplo, participación laboral femenina de Perú, Reino Unido, Chile, Colombia, México y la media de América Latina), o seis series para un mismo país. NO VERIFICADO.
- Alternativa: Nomis (APS) para seis regiones; devuelve CSV, así que el notebook lo convierte a JSON antes de guardar.
- Salida: `data/portfolio/cc6/series_01.json` … `series_06.json`, con nombres estables.
- JS: un arreglo con los seis nombres de archivo (o seis configuraciones) y un `forEach` que construye la spec con la URL raw de cada archivo y llama a `vegaEmbed` una vez por iteración. La grilla se resuelve con CSS grid (2 columnas en móvil o 1, 3 en escritorio).

**Hecho cuando:**
- [ ] El Colab contiene un loop (no seis celdas copiadas) que descarga las seis series y las guarda como JSON; enlace público en la página.
- [ ] Los seis JSON están en el repo y las specs los leen por `https://raw.githubusercontent.com/dvegasdelcastillo/dvegasdelcastillo.github.io/main/data/portfolio/cc6/…`.
- [ ] Seis gráficos de series de tiempo, pequeños, en grilla 3×2 o 2×3 en escritorio.
- [ ] En `portfolio-charts.js` hay **una** llamada a `vegaEmbed` dentro de un loop.
- [ ] Título neutro marcado para David; si David quiere, una línea de contexto propia.

**Tareas:** `PF-CC6-01` (IA: notebook con loop + JSON) · `PF-CC6-02` (IA: loop JS + grilla CSS) · `PF-CC6-03` (David: elegir el tema y revisar los títulos).

---

### CC7 — Maps. Base maps and choropleths
**Requisito (2025):** dos mapas en el portafolio. **Uno de Escocia y otro de Gales.** **Uno de coordenadas** (puntos con latitud y longitud) y **otro coroplético.** Datos a elección. Referencia: `https://github.com/RDeconomist/RDeconomist.github.io/tree/main/charts/maps`.

**Estado actual:** encabezado con la descripción "Base map (Scotland) and choropleth (Wales)"; sin gráficos y sin archivos geográficos en el repo.

**Implementación sugerida:**
- Geografías: partir de los archivos del repo del profesor (enlace arriba); si no sirven, usar límites oficiales simplificados (consejos de Escocia: 32 *council areas*; autoridades locales de Gales: 22). Guardarlos en `/data/geo/` con su fuente y licencia, en lo posible por debajo de 2 MB.
- Coropleta de Gales: un indicador por autoridad local unido con un `lookup` por código (por ejemplo, empleo femenino de la APS desde Nomis, que conecta con el proyecto y con el código de CC6).
- Mapa de coordenadas de Escocia: puntos sobre el mapa base (por ejemplo, ubicaciones de servicios con latitud y longitud de una fuente abierta). Fuente NO VERIFICADA: la IA debe proponer una con URL probada.
- Proyección adecuada para el Reino Unido (por ejemplo, `mercator` con `fit` al área, o `transverseMercator`), escala de color secuencial apta para daltonismo y leyenda con unidades.

**Hecho cuando:**
- [ ] Mapa de Escocia y mapa de Gales visibles bajo el encabezado CC7.
- [ ] Uno es de puntos por coordenadas sobre un mapa base; el otro es coroplético con leyenda.
- [ ] La geografía y los datos se cargan por URL, con su fuente indicada en el gráfico.
- [ ] El encabezado de la página coincide con lo que se muestra (hoy dice "Base map (Scotland) and choropleth (Wales)"; si se invierte, se cambia).

**Tareas:** `PF-CC7-01` (IA: geografías) · `PF-CC7-02` (IA: coropleta de Gales) · `PF-CC7-03` (IA: mapa de coordenadas de Escocia) · `PF-CC7-04` (David: elegir los datos y revisar).

---

### CC8 — Big Data. Extracting a story from millions of prices
**Requisito (2025):** **dos gráficos** con cualquiera de las dos bases de precios del Reino Unido vistas en clase (pueden ser de la misma base o uno de cada una). Explicación de **≤50 palabras**.
- **LRPD (Long Run Prices Database):** Davies (2021), mensual desde 1988, supermercados y tiendas pequeñas, con marcador regional. Información en `https://richarddavies.io/prices`; el PDF dice que los CSV están "HERE", pero el enlace se perdió al convertir el PDF. **Hay que sacar el enlace exacto de esa página o del Moodle.**
- **AutoCPI:** Davies y McElvoy (2024), diario desde 2023, solo grandes supermercados; se accede con los notebooks de Colab de clase.
- Consejo del documento: **reducir** los datos (agrupar, colapsar) antes de graficar; no hacer un scatter con miles de puntos de un producto.

**Riesgo de acceso:** el inventario de la carpeta del curso lista materiales 2025 de las semanas 4, 5, 7, 9, 10 y 11, pero **no de la semana 8**. Si David no tiene los notebooks de AutoCPI, la opción segura es la LRPD.

**Implementación sugerida:**
- Notebook que descarga los CSV de la LRPD, agrega (por ejemplo, inflación anual por región, o la mediana y el rango intercuartílico de los precios de un grupo de productos por año) y exporta un CSV o JSON pequeño a `data/portfolio/cc8/`.
- Gráfico 1: serie de tiempo agregada (por ejemplo, por región).
- Gráfico 2: distribución o rango (no exigido en 2025, pero aporta y evita que el mensaje dependa solo de la mediana).
- Peso objetivo de cada archivo de datos: por debajo de 1 MB.

**Hecho cuando:**
- [ ] Dos gráficos con datos de LRPD o AutoCPI, reducidos, que cargan rápido.
- [ ] Notebook enlazado o versionado en `/notebooks/portfolio/`.
- [ ] Explicación de ≤50 palabras escrita por David.

**Tareas:** `PF-CC8-01` (David: conseguir el enlace de los CSV o los notebooks) · `PF-CC8-02` (IA: notebook de reducción) · `PF-CC8-03` (IA: dos specs) · `PF-CC8-04` (David: texto de ≤50 palabras).

---

### CC9 — Two interactive charts
**Requisito (2025):** **dos gráficos con interactividad.** El **tooltip y la selección simple de color no cuentan.** Valen un slider, un menú desplegable, una leyenda clicable u otra interactividad que ayude a entender los datos. Pueden estar relacionados con el proyecto y usarse en él.

**Implementación sugerida:** reutilizar dos gráficos del proyecto que ya tengan interactividad real (por ejemplo, la coropleta con slider de año y el gráfico con selector de país o de grupo), incrustados **también** en `portfolio.html` bajo el encabezado CC9. Si el proyecto se retrasa, hacer dos gráficos con los datos de CC6.

**Hecho cuando:**
- [ ] Dos gráficos bajo CC9, cada uno con al menos un control de los que cuentan (`bind` a `range` o `select`, o leyenda con `selection` y `bind: "legend"`).
- [ ] Los controles funcionan en el celular (los sliders muy angostos fallan con el dedo).

**Tareas:** `PF-CC9-01` (IA: specs o reutilización desde `/specs/project/`) · `PF-CC9-02` (David: títulos).

---

### CC10 — Advanced Analysis and Machine Learning
**Requisito (2025):**
- *Gráfico de analítica avanzada (1 punto):* algo más que una línea, barra o dispersión estándar. Opciones que lista la tarea: burbujas, histograma o distribución, serie sin tendencia (incluye regresión univariada), análisis de shocks, **diferencias en diferencias**, mapa de calor.
- *Machine learning (1 punto):* análisis aplicado con alguna técnica de la semana 10, supervisada (regresión o clasificación) o no supervisada (clustering o reducción de dimensionalidad). Requisitos:
  - X **estandarizada** (y también **y estandarizada** si es supervisado);
  - `sklearn` en Python (cualquier algoritmo de la librería);
  - **enlace a un Colab con acceso de lectura**, visible en la página;
  - **hipótesis de ≤25 palabras** (David);
  - al menos **un gráfico** (matplotlib o exportado a Vega-Lite);
  - **comentario de ≤25 palabras** sobre el resultado (David).

**Implementación sugerida:**
- Gráfico avanzado: el gráfico principal del proyecto (DiD o brecha tratados–control con IC), incrustado también aquí.
- ML: clustering (k-means) de departamentos o distritos según indicadores de cuidado y empleo, o una regresión supervisada (por ejemplo, Lasso) que prediga el empleo materno. `StandardScaler` explícito en el notebook, `random_state=434`, gráfico exportado a Vega-Lite para que se vea integrado en la página.

**Hecho cuando:**
- [ ] Gráfico de analítica avanzada bajo CC10, de un tipo de la lista.
- [ ] Colab público con `StandardScaler` aplicado a X (y a y si corresponde) y el modelo de `sklearn`.
- [ ] Al menos un gráfico del resultado del ML en la página.
- [ ] Hipótesis y comentario de ≤25 palabras, escritos por David.

**Tareas:** `PF-CC10-01` (IA: gráfico avanzado o reutilización) · `PF-CC10-02` (IA: notebook ML) · `PF-CC10-03` (IA: gráfico del ML) · `PF-CC10-04` (David: hipótesis y comentario).

---

## 3. Verificaciones transversales antes de la entrega
- [ ] Diez encabezados `CC1` … `CC10` presentes y en orden.
- [ ] Recuento de lo que pide cada "stock take" (2, 4, 6, 8 gráficos + 1 imagen hasta CC4) y lo demás según cada CC.
- [ ] Ningún bloque "In progress" queda en la página.
- [ ] `grep -rn "TEXTO DE DAVID\|TÍTULO DAVID" portfolio.html specs/ js/` no devuelve nada.
- [ ] Todos los Colab abren en incógnito.
- [ ] La consola del navegador no muestra errores en `portfolio.html`.
- [ ] La página se ve bien a 375 px y a 1280 px.
- [ ] Pie de página con la declaración de uso de IA (texto de David).

---

## 4. Bloques listos para pegar en `AGENTS.md`

### 4.1 Reemplazo de §2.2
```
### 2.2 Portafolio — portfolio.html (fuente: portfolioTasks2025_allTasks.pdf; detalle en docs/portafolio_CC_2025.md)
| CC | Exigencia (2025) |
|---|---|
| CC1 Hosting | 2 gráficos encontrados vía vegaEmbed; quitar ejemplos de clase |
| CC2 Building | 2 gráficos del EO Data Hub ("create"); JSON guardado en el repo; embed |
| CC3 Debate | Tema ≤25 palabras + 2 gráficos + comentario ≤25 palabras |
| CC4 Replication | Imagen original + réplica Vega-Lite + mejora + ≤25 palabras |
| CC5 Scraper + API | API con enlace EN VIVO + URL base, elementos y URL completa; scraper en Colab público → tidy → gráfico + ≤25 palabras |
| CC6 Loops | Loop que baja 6 series JSON → GitHub raw → 6 gráficos pequeños en grilla 3×2/2×3 + Colab; punto 2: embed en loop JS. Dentro de portfolio.html (NO hace falta DevolutionDashboard.html) |
| CC7 Maps | Mapa de Escocia + mapa de Gales; uno de coordenadas, otro coroplético |
| CC8 Big Data | 2 gráficos con LRPD o AutoCPI (datos reducidos) + ≤50 palabras |
| CC9 Interactive | 2 gráficos interactivos; tooltip y selección simple de color no cuentan; pueden venir del proyecto |
| CC10 Advanced + ML | (a) 1 gráfico avanzado (bubble, distribución, detrended, shock, DiD, heat map); (b) ML sklearn en Colab público, X (e y) estandarizadas, hipótesis ≤25, ≥1 gráfico, comentario ≤25 |
Nota: el índice del PDF 2025 no coincide con el cuerpo en CC9/CC10; se sigue el cuerpo (ver docs §0.4).
```

### 4.2 Filas nuevas para §6
```
| PF-CC4-01/02 | Corregir atribución de la imagen de CC4 (ONS, no The Economist; contenido = contribuciones al PIB) | — | Encabezado, alt y enlace correctos | David + IA | TODO |
| PF-CC5-01/02/03 | CC5: API en vivo con CORS + tabla de descripción; comentario de David; permiso del Colab | — | Petición a la API visible en Network; URL completa = la de la spec | IA + David | TODO |
| PF-CC1-01/02 | CC1: confirmar que no son ejemplos de clase; etiqueta = título | — | Checklist CC1 | David + IA | TODO |
| PF-CC2-01/02 | CC2: specs como archivos JSON en el repo; confirmar origen en el Data Hub | — | Checklist CC2 | IA + David | TODO |
| PF-CC6-01/02/03 | CC6: notebook con loop → 6 JSON; loop JS; grilla | F0-02 | Checklist CC6 | IA + David | TODO |
| PF-CC7-01…04 | CC7: geografías Escocia/Gales; coropleta; mapa de coordenadas | F0-02 | Checklist CC7 | IA + David | TODO |
| PF-CC8-01…04 | CC8: acceso a LRPD/AutoCPI; reducción; 2 specs; ≤50 palabras | PF-CC8-01 | Checklist CC8 | David + IA | TODO |
| PF-CC9-01/02 | CC9: 2 interactivos (desde el proyecto o CC6) | F4 o PF-CC6 | Checklist CC9 | IA + David | TODO |
| PF-CC10-01…04 | CC10: gráfico avanzado + notebook ML + gráfico + textos | F3/F4 | Checklist CC10 | IA + David | TODO |
```
F0-07 (CC8 con precios de menús) queda **ANULADA** y la sustituye PF-CC8. F0-03 (auditoría) pasa a HECHO con este documento.

### 4.3 Línea para el registro §10
```
| 9 dic 2026 | Claude | F0-03 | docs/portafolio_CC_2025.md, AGENTS.md §2.2 y §6 | Especificación CC1–CC10 según tareas 2025. Hallazgos: CC4 mal atribuido (ONS, no The Economist); CC5 sin API en vivo y con datos/título/comentario inconsistentes; CC6–CC10 en 0. CC6 2025 no exige DevolutionDashboard.html. Pendiente: enlace de los CSV de LRPD; confirmar CC1 y CC2 con David. |
```
