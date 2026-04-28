# Guion de entrevista (5-7 minutos)

## 1) Problema y objetivo
- "Construí un pipeline didáctico para monitorear mercado e-commerce."
- "Capturo precios, stock, rating y visibilidad para traducir datos crudos en KPIs accionables."

## 2) Arquitectura explicada en 45 segundos
- `requests + bs4` para fuentes estáticas rápidas.
- `playwright` para páginas con JavaScript.
- Capa de persistencia con `SQLAlchemy + psycopg3` en PostgreSQL.
- Esquema separado entre dimensión de producto y observaciones históricas.
- Cálculo de KPIs en SQL/Pandas y export a CSV.

## 3) Decisiones técnicas y trade-offs
- Comienzo con enfoque híbrido para costo/velocidad: no usar navegador donde no hace falta.
- Uso retries y timeouts para resiliencia de scraping.
- Mantengo sesiones DB cortas para evitar leaks y transacciones colgadas.
- Agrego constraints e índices para deduplicación y consultas rápidas.

## 4) KPIs que construí
- Price Index vs mercado.
- Price Gap % vs benchmark.
- Stockout Rate.
- Assortment Coverage.
- Rating ponderado por volumen de reseñas.
- Share of Shelf (presencia en top 10).

## 5) Riesgos y mitigación
- HTML cambiante: funciones de parseo testeadas y selectores robustos.
- Anti-bot: throttling y uso selectivo de browser automation.
- Calidad de datos: normalización de precio/currency y claves únicas por competidor+SKU.

## 6) Cierre para entrevista
- "Con este pipeline puedo correr capturas diarias y detectar oportunidades de pricing y surtido."
- "El siguiente paso sería orquestar jobs y versionar snapshots para tendencias semanales."

