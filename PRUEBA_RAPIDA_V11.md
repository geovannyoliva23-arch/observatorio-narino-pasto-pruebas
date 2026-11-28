# Prueba rápida — V11 candidata

## Publicación en repositorio de pruebas
1. No tocar el repositorio original ni la aplicación original.
2. En `observatorio-narino-pasto-pruebas`, cargar los archivos y carpetas de este ZIP en la raíz, reemplazando los archivos de la copia.
3. Confirmar que `app.py`, `requirements.txt` y `corpus/` queden en la raíz del repositorio.
4. En Streamlit Community Cloud, desplegar/Restart app usando `app.py` como archivo principal.

## Pruebas funcionales mínimas
- Navegar por todos los módulos sin errores de carga.
- En Variables, filtrar por Contexto regional y explorar series de Nariño.
- Comparar 2016 vs. 2025 para Pasto en Mercado laboral.
- Revisar Informalidad y confirmar que se advierte la discontinuidad entre marcos GEIH.
- En RAG, preguntar: `¿Cómo cambió el desempleo en Pasto entre 2020 y 2025?`
- Preguntar: `¿Qué diferencia hay entre el IPM oficial de Nariño y la medida AF exploratoria de Pasto?`
- Preguntar: `¿Por qué no se debe concatenar la informalidad de 2021 y 2022?`
- Probar una pregunta de seguimiento para comprobar historial conversacional.
- Si la IA no genera respuestas, revisar que `OPENAI_API_KEY` esté en Secrets de Streamlit (no en el código ni en GitHub).

## Validación conocida
La sintaxis Python se comprobó con `ast.parse`. El ZIP se validó estructuralmente. La app no se ha ejecutado en Streamlit real en este entorno, por lo que la validación visual/funcional debe realizarse en la instancia de pruebas.
