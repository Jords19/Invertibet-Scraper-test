# 1xbet Scraper - Prueba Técnica Invertibet

**Autor:** Jords Jeyson Yovera Palacios

## Descripción
Script en Python que extrae los primeros 10 partidos de La Liga Española desde 1xbet.pe interceptando su API interna (endpoint `Get1x2_VZip`). 
Se implementó un manejo de sesiones con `requests.Session()` para evadir bloqueos antibot (403 Forbidden) sin necesidad de utilizar Selenium.

## Validaciones implementadas (Fallback)
Se detectó que el endpoint de resumen omite líneas secundarias (como el Over/Under 2.5) si el partido tiene una proyección distinta. Para asegurar la integridad de los datos, el script detecta cuotas `null` y realiza una petición de respaldo al endpoint de detalle (`GetGameZip`) para extraer los mercados completos.

## Requisitos de ejecución
1. Clonar el repositorio.
2. Instalar dependencias: `pip install -r requirements.txt`
3. Ejecutar el script: `python scraper_1xbet.py`

El resultado se exportará automáticamente en el archivo local `la_liga_1xbet.json`.