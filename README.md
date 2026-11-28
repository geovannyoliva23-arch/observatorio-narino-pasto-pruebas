# Observatorio Económico y Social — Nariño / Pasto

Aplicación Streamlit con dashboard laboral y de privaciones para Pasto (2016–2025), contexto regional de Nariño, explorador de variables, laboratorio de escenarios, ficha metodológica y módulo RAG experimental. Versión candidata de pruebas (V11).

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
El asistente documental integra artículos del corpus, documentos que se carguen en la sesión y una ficha contextual de los indicadores del observatorio. La recuperación incluye coincidencias léxicas ponderadas (BM25-like), expansión de conceptos en español, coincidencia por año, deduplicación y fragmentos fuente. El cálculo de ranking fue optimizado con conteo de términos precalculado y promedio de longitud de fragmentos calculado una sola vez por consulta. Si se configura `OPENAI_API_KEY`, puede generar respuestas fundamentadas en el contexto recuperado mediante `gpt-4.1-mini`, con historial conversacional corto enviado como mensajes separados, contexto recuperado limitado para evitar prompts excesivos y advertencias metodológicas. No utiliza embeddings en esta versión. La síntesis generativa requiere API key y conexión; la recuperación local no.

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
- El Asistente documental ofrece recuperación local con expansión de conceptos, incorpora datos tabulares del observatorio como contexto y síntesis IA opcional mediante `OPENAI_API_KEY`.
- Los datos del tablero son resultados consolidados del artículo, no una descarga en vivo ni una reestimación de microdatos.
- Algunos módulos son exploratorios; interpretar resultados con las cautelas metodológicas del artículo.

## Ajustes de interfaz en la copia de pruebas
- Portada reforzada para comunicar el observatorio como plataforma regional de Nariño y separar explícitamente el componente de investigación municipal de Pasto.
- Se añadió el módulo **Contexto regional y estudio de Pasto** con una distinción transparente entre escala departamental y municipal.
- La sección contextual muestra indicadores consolidados de Pasto 2025 y explica que no se han incorporado cifras departamentales nuevas sin fuente documentada.
- Estos cambios son solo para la copia de pruebas; el repositorio y despliegue originales no se modifican.


## Mejoras recientes del asistente (versión de pruebas 1.2)
- Se agregaron ejemplos de consultas para orientar a los usuarios.
- Se reforzó el ranking léxico de fragmentos: cobertura de términos, coincidencias repetidas, expansión de conceptos, coincidencia de años y frase exacta.
- Se redujeron fragmentos duplicados en los resultados.
- Se actualizó la instrucción de respuesta para estructurar explicaciones en respuesta, evidencia y cautela metodológica, y para distinguir Pasto de Nariño.
- La recuperación continúa siendo léxica; no se incorporaron embeddings ni se presenta como búsqueda semántica.


## Mejoras del asistente — versión de pruebas 1.3
- Secretos de Streamlit Cloud: la IA ahora intenta leer `OPENAI_API_KEY` tanto del entorno como de `st.secrets`, evitando depender solo de variables de entorno locales.
- Ranking de recuperación ajustado: mayor peso para consultas con varios términos, años explícitos y párrafos concisos; ampliación adicional para tendencia, indicadores, brechas, hogar y términos AF.
- Se mantienen las cautelas metodológicas y el modelo generativo opcional.
- Validación realizada: compilación sintáctica de `app.py` y verificación de integridad del ZIP. No se declara prueba visual en Streamlit en este entorno.

## V5 — foco en RAG y variables
- Nuevo módulo **Variables e indicadores disponibles**: inventario filtrable de variables/series integradas, exploración gráfica y descargas CSV.
- Recuperación RAG mejorada: chunking con solapamiento, límites a bloques excesivos, ranking léxico inspirado en BM25, expansión conceptual, coincidencia de año y deduplicación.
- Prompt de IA reforzado para exigir contexto, distinguir municipio/departamento, no inventar cifras ni páginas y listar nombres de fuentes recuperadas.
- Pulido de interfaz: tarjetas de gráficas/tablas, botones y navegación lateral.
- No se agregaron cifras departamentales nuevas sin una fuente documentada.

Validación realizada: compilación de sintaxis Python. La prueba funcional completa requiere ejecutar Streamlit y configurar `OPENAI_API_KEY` en el despliegue.


## Versión de pruebas 1.4 (28/11/2026)

- Ampliado el catálogo de variables con definiciones, unidad, cobertura y cautelas metodológicas.
- El explorador ahora permite visualizar cuatro conjuntos: mercado laboral, informalidad por marcos GEIH, medida AF exploratoria y sensibilidad por umbral.
- Se incorporó un comparador temporal interactivo de dos años, que calcula cambios absolutos y relativos y permite descargar resultados CSV.
- Se reforzó la nota de interpretación: las series son municipales (Pasto) y no se deben extrapolar al departamento; informalidad conserva la distinción de marcos GEIH.
- Los cambios no agregan cifras nuevas ni inventan series regionales; para ampliar Nariño se requieren fuentes documentadas.

Verificación de esta iteración: compilación de sintaxis Python (`py_compile`) completada. No se ejecutó la app en una instancia de Streamlit en esta sesión.

## V7 – Integración de indicadores departamentales verificados
- Se añadió un bloque regional en la página “Contexto regional y estudio de Pasto”.
- Integra GEIH Nariño 2023–2024 (TGP, TO, TD), IPM departamental 2024, pobreza monetaria 2024 y PIB per cápita 2024 preliminar.
- Incluye tablas, gráfica de tasas laborales, descarga CSV y enlaces a fuentes DANE.
- Se incorporó un documento regional con contexto y referencias en `corpus/`, para que el asistente RAG pueda recuperarlo.
- Las cifras regionales se mantienen separadas de los resultados municipales del artículo de Pasto.
- La validación efectuada es de sintaxis y empaquetado; no sustituye una prueba de ejecución/deployment de Streamlit.


## V8 (copia de pruebas)
- Portada actualizada para reflejar que ya existen indicadores regionales oficiales, manteniendo separados Nariño y Pasto.
- Tablero general incorpora resumen departamental 2024, tabla de contexto socioeconómico y descarga CSV.
- Catálogo de variables incluye bloque de contexto regional con cobertura, unidades y notas.
- Contexto del RAG incluye explicitamente las cifras regionales y cautela sobre escala/IPM.


## V9 — revisión consolidada y correcciones de consistencia (28/11/2026)
- Corregido el texto de la sección regional: ahora reconoce que el paquete sí contiene indicadores departamentales oficiales; se elimina la advertencia contradictoria que decía que no había cifras regionales.
- RAG: eliminada la duplicación de la ficha de indicadores de Nariño en el contexto de recuperación.
- RAG: mejorado el ranking léxico con frecuencia inversa de documento (IDF) y normalización de frecuencia tipo BM25, manteniendo claro que no es búsqueda por embeddings.
- La generación continúa dependiendo de `OPENAI_API_KEY` y requiere prueba en Streamlit Cloud para confirmar respuesta real.
- Se conserva separación territorial Pasto/Nariño y cautelas sobre AF exploratoria, informalidad por marcos y asociación/no causalidad.
- Validación: compilación sintáctica y empaquetado; no se ejecutó prueba funcional web/Streamlit en este entorno.
