# Observatorio Económico y Social — Nariño / Pasto

Aplicación Streamlit con dashboard laboral y de privaciones para Pasto (2016–2025), laboratorio de escenarios, ficha metodológica y módulo RAG experimental.

## Ejecutar localmente
1. Python 3.10+.
2. `pip install -r requirements.txt`
3. `streamlit run app.py`

## Publicar en Streamlit Community Cloud
- Subir este folder a un repositorio GitHub.
- En Streamlit Community Cloud seleccionar `app.py` como entrypoint.
- Instalar dependencias desde `requirements.txt`.
- Para habilitar el RAG, agregar `OPENAI_API_KEY` en Secrets/environment variables. No exponer la clave en el código ni en el repositorio.

## RAG
El módulo RAG permite cargar TXT, MD, PDF y DOCX; realiza una recuperación léxica local sobre los documentos del corpus y los fragmentos recuperados. Si se configura `OPENAI_API_KEY`, puede solicitar una síntesis con `gpt-4.1-mini`. No utiliza embeddings en esta versión. La síntesis generativa requiere API key y conexión; la búsqueda local no.

Corpus sugerido: carpeta `corpus/` (artículo en español e inglés y ficha metodológica).

## Alcance y cautelas
- El dashboard usa datos consolidados del artículo, no microdatos GEIH en tiempo real.
- La medida AF es exploratoria y no es el IPM oficial.
- Informalidad está separada por marcos GEIH.
- Los escenarios son cambios aritméticos hipotéticos, no pronósticos ni efectos causales.
- La auditoría del paquete v5.1 reportó 175 comparaciones numéricas conciliadas; la ejecución integral final en Colab requiere verificación externa.


## Notebook de lanzamiento actualizado
El notebook detecta la ruta interna de `app.py`, instala dependencias, inicia Streamlit separado del túnel y comprueba el puerto antes de generar la URL pública. Use el ZIP actualizado para que incluya la versión corregida de `app.py`.


## Estado de la versión empaquetada

- Incluye la aplicación Streamlit y artículos ES/EN como corpus documental.
- El módulo Informalidad ya no depende de una imagen opcional: muestra un aviso si no está incluida.
- El Asistente documental ofrece recuperación léxica local de documentos y síntesis IA opcional mediante `OPENAI_API_KEY`.
- Los datos del tablero son resultados consolidados del artículo, no una descarga en vivo ni una reestimación de microdatos.
- Algunos módulos son exploratorios; interpretar resultados con las cautelas metodológicas del artículo.
