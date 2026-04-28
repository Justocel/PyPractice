# Guia principiante de PyPractice

Este documento explica el proyecto desde cero, como si fuera tu primera vez con scraping, Python y PostgreSQL.

## 1) Que hace este proyecto

Este proyecto toma productos de dos sitios web de ejemplo, guarda los datos en PostgreSQL y calcula KPIs de mercado.

En concreto:
- Hace scraping de una fuente estatica (`books.toscrape.com`).
- Hace scraping de una fuente dinamica (`webscraper.io`) usando navegador automatizado.
- Guarda productos, precios y stock en tablas SQL.
- Calcula indicadores (KPIs) comparando competidores.
- Exporta resultados a CSV en la carpeta `outputs/`.

## 2) Estructura del proyecto (lo importante)

- `run_pipeline.py` (raiz): punto de entrada corto para ejecutar todo.
- `src/market_scraper/run_pipeline.py`: orquestador principal del flujo.
- `src/market_scraper/pipeline.py`: junta datos de todas las fuentes.
- `src/market_scraper/scrapers/static_scraper.py`: scraper con `requests + BeautifulSoup`.
- `src/market_scraper/scrapers/dynamic_scraper.py`: scraper con `playwright`.
- `src/market_scraper/models.py`: modelo de tablas SQLAlchemy.
- `src/market_scraper/load.py`: insercion/upsert en la base.
- `src/market_scraper/kpis.py`: consultas SQL para KPIs y reportes.
- `.env`: configuracion de conexion y parametros.

## 3) Librerias y para que sirve cada una

- `requests`: baja HTML de paginas estaticas por HTTP.
- `beautifulsoup4` + `lxml`: parsea HTML y permite extraer nodos.
- `playwright`: abre/controla un navegador real para sitios con JavaScript.
- `SQLAlchemy`: mapea clases Python a tablas SQL y maneja sesiones.
- `psycopg` (psycopg3): driver que conecta Python con PostgreSQL.
- `pandas`: transforma resultados SQL y exporta CSV.
- `python-dotenv`: carga variables de `.env` al entorno.
- `tenacity`: retries automaticos con backoff en requests.
- `pytest`: tests.

## 4) Que pasa exactamente cuando corres `python run_pipeline.py`

### Paso A: entra por el wrapper de raiz

`run_pipeline.py` agrega `src/` al `sys.path` y llama a `market_scraper.run_pipeline.main()`.

## Paso B: prepara salida y logging

En `src/market_scraper/run_pipeline.py`:
- Lee argumentos (`--output-dir`, por defecto `outputs`).
- Crea la carpeta si no existe.
- Configura logs segun `LOG_LEVEL`.

## Paso C: intenta conectar a PostgreSQL y crear tablas

Ejecuta `Base.metadata.create_all(engine)`.
- Si conecta: crea tablas faltantes (`products`, `price_observations`, `stock_observations`, `source_runs`).
- Si falla: lanza `RuntimeError` amigable para revisar `DATABASE_URL`/credenciales.

## Paso D: recoge datos de scraping

`collect_all_sources()` hace:
1. `scrape_static_source()`
2. `scrape_dynamic_source()`

Devuelve una lista unificada de observaciones.

## Paso E: persiste datos

Agrupa por `(source_name, competitor)` y por cada grupo:
- Crea un `SourceRun` (metadatos de corrida).
- Hace upsert de `Product`.
- Inserta una fila en `PriceObservation`.
- Inserta una fila en `StockObservation`.
- Commit final.

## Paso F: calcula KPIs y exporta

Ejecuta:
- `build_kpi_report(engine)` -> `outputs/kpi_report.csv`
- `build_day_over_day_report(engine)` -> `outputs/kpi_day_over_day.csv`

Finalmente imprime rutas y dataframe en consola.

## 5) Como funciona cada scraper

### Scraper estatico (`static_scraper.py`)

Flujo:
1. `fetch_books_html()` descarga HTML con `requests`.
2. Tiene retry con `tenacity` si falla temporalmente.
3. `parse_books_html()` usa selectores CSS para cada card.
4. Convierte precio/rating/stock a tipos utiles.
5. Devuelve `ProductObservation`.

Cuando funciona, en logs aparece algo como:
- "Scraping static source..."
- "Static scrape collected 20 records"

### Scraper dinamico (`dynamic_scraper.py`)

Flujo:
1. Abre Chromium headless con Playwright.
2. Hace `goto(url)`.
3. Espera cards `.thumbnail`.
4. Lee titulo, precio, reviews, descripcion, rating, stock.
5. Devuelve `ProductObservation`.

Importante: si un selector cambia o no existe en el DOM, Playwright puede esperar hasta timeout y romper la corrida.

## 6) Base de datos: modelo mental simple

Piensa en 4 tablas:

- `products`: "catalogo base" (un producto por competitor+sku).
- `source_runs`: historial de cada corrida de scraping.
- `price_observations`: historico de precio/rating/posicion por producto y corrida.
- `stock_observations`: historico de stock por producto y corrida.

Relacion principal:
- Un `product` tiene muchas observaciones de precio y stock (a lo largo del tiempo).

## 7) Que te paso a ti durante la ejecucion (resumen didactico)

Durante la puesta en marcha aparecieron errores normales de primer setup:

1. **PowerShell policy bloqueando `Activate.ps1`**
   - Causa: politica de ejecucion de scripts.
   - Solucion: `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` o usar `activate.bat`.

2. **`requirements.txt` no encontrado**
   - Causa: terminal en carpeta incorrecta.
   - Solucion: ejecutar comandos desde `C:\Users\justo\PyPractice`.

3. **Fallo de conexion a PostgreSQL**
   - Causa: `DATABASE_URL` incorrecto o password invalida.
   - Detalle: si el password tiene caracteres especiales como `@`, hay que codificarlo (`%40`).

4. **Timeout en Playwright (`get_attribute`)**
   - Causa: selector no encontrado en tiempo.
   - Contexto: el HTML dinamico puede variar entre corridas/sitio.

Estos problemas no significan que el proyecto este mal; son parte normal del aprendizaje de pipelines reales.

## 8) Como leer los CSV que genera

- `outputs/kpi_report.csv`: foto actual por competidor (precios medios, stockout, rating, etc.).
- `outputs/kpi_day_over_day.csv`: variacion contra el dia anterior.

Si ves pocas filas, puede ser porque:
- se scrapeo poca data en esa corrida,
- hubo una fuente que fallo,
- o no hay dia anterior para comparar.

## 9) Comandos utiles de trabajo diario

Desde la raiz del proyecto:

```powershell
python -m venv .venv
.\.venv\Scripts\activate.bat
pip install -r requirements.txt
python -m playwright install chromium
python run_pipeline.py
pytest
```

## 10) Checklist de debugging rapido

Si algo falla:

1. Verifica que estas en la carpeta del proyecto (`pwd`).
2. Verifica que el entorno virtual esta activo.
3. Revisa `.env` (sobre todo `DATABASE_URL`).
4. Confirma que PostgreSQL esta levantado y credenciales correctas.
5. Re-ejecuta y lee el primer error real del traceback.
6. Si el error es de selector Playwright, revisa el HTML actual del sitio.

## 11) Que aprender primero para entender mejor el proyecto

Orden sugerido:
1. Flujo de `src/market_scraper/run_pipeline.py`.
2. `pipeline.py` (como se combinan fuentes).
3. `static_scraper.py` (mas simple para comenzar).
4. `models.py` y `load.py` (persistencia).
5. `kpis.py` (consultas SQL y metricas).
6. `dynamic_scraper.py` (parte mas sensible por cambios de front).

---

Si quieres, puedo hacerte una segunda guia: **"modo entrevista tecnica"**, con preguntas y respuestas tipo junior para que expliques este proyecto con confianza.
