import streamlit as st, pandas as pd, numpy as np, plotly.express as px, plotly.graph_objects as go, os, zipfile, io, re
from pathlib import Path

st.set_page_config(page_title='Observatorio Económico y Social | Nariño–Pasto', page_icon='📊', layout='wide')

st.markdown("""<style>
.block-container{padding-top:1.4rem;padding-bottom:2rem;max-width:1450px}
[data-testid="stSidebar"]{background:#11151b;border-right:1px solid #292f38}
[data-testid="stMetric"]{background:#20252d;border:1px solid #303844;padding:14px 16px;border-radius:12px}
[data-testid="stMetricLabel"]{color:#aeb8c5}
[data-testid="stMetricValue"]{color:#f6f7f9}
.stTabs [data-baseweb="tab"]{font-weight:600}
hr{border-color:#2c333d}
div[data-testid="stAlert"]{border-radius:10px}
</style>""", unsafe_allow_html=True)

# ---- Streamlit-native styling (avoid fragile raw HTML in deployment) ----
# Data embedded in article v5.1 reconciled tables. Rates are percentages.
labor=pd.DataFrame({'Año':[2016,2017,2018,2019,2020,2021,2022,2023,2024,2025],
 'TGP':[69.32,68.57,64.71,65.13,61.91,65.79,66.86,69.11,69.44,69.41],
 'TO':[62.75,62.00,58.91,58.23,51.41,56.87,58.86,61.67,61.79,62.84],
 'TD':[9.47,9.59,8.92,10.60,17.07,13.55,11.97,10.79,11.02,9.46]})
informal=pd.DataFrame({'Año':[2016,2017,2018,2019,2020,2021,2022,2023,2024,2025],
 'Marco':['2005']*6+['2018']*4,'Informalidad':[58.68,57.60,57.41,55.98,55.54,56.79,55.56,55.25,54.50,56.90],
 'Meses válidos':[12,12,12,12,10,8,12,12,12,12]})
af=pd.DataFrame({'Año':[2016,2017,2018,2019,2020,2021,2022,2023,2024,2025],
 'H_k033':[1.446,1.286,.781,1.200,.678,1.029,.526,.513,.595,.795],
 'A_k033':[39.32,38.55,38.36,38.20,38.69,35.20,32.50,34.80,34.96,38.67],
 'M0_k033':[.568,.498,.297,.455,.262,.398,.204,.196,.227,.308]})
sens=[]
vals={2016:[(0.25,15.88,26.29,4.177),(0.333,1.45,39.32,.568),(0.4,.16,32.06,.089)],2017:[(.25,15.45,26.14,4.041),(.333,1.29,38.55,.498),(.4,.13,24.67,.067)],2018:[(.25,12.79,25.82,3.301),(.333,.78,38.36,.297),(.4,.05,12.15,.023)],2019:[(.25,13.4,26.18,3.505),(.333,1.2,38.2,.455),(.4,.12,20.58,.057)],2020:[(.25,13.88,25.67,3.561),(.333,.68,38.69,.262),(.4,.05,23.21,.026)],2021:[(.25,10.38,26.34,2.737),(.333,1.03,35.2,.398),(.4,.08,13.48,.043)],2022:[(.25,6.68,26.06,1.743),(.333,.53,32.5,.204),(.4,.05,21.88,.027)],2023:[(.25,7.79,25.87,2.014),(.333,.51,34.8,.196),(.4,.03,8.68,.013)],2024:[(.25,9.68,25.85,2.498),(.333,.59,34.96,.227),(.4,.04,12.5,.019)],2025:[(.25,9.11,26.2,2.389),(.333,.79,38.67,.308),(.4,.07,22.92,.037)]}
for y,rows in vals.items():
 for k,h,a,m in rows: sens.append({'Año':y,'k':k,'H':h,'A':a,'M0':m})
sensitivity=pd.DataFrame(sens)

# Sidebar navigation
st.sidebar.markdown('### 📍 Observatorio')
st.sidebar.caption('Nariño · Enfoque municipal Pasto')
page=st.sidebar.radio('Explorar módulos',['Portada e introducción','Tablero general','Mercado laboral','Pobreza multidimensional exploratoria','Informalidad','Modelos y relaciones','Laboratorio de escenarios','Metodología y fuentes','Asistente documental (RAG)'])
st.sidebar.markdown('---')
st.sidebar.markdown('**Versión:** 1.0 · entrega académica')
st.sidebar.caption('Los indicadores de Pasto provienen del estudio GEIH 2016–2025. Los módulos de escenarios son exploratorios, no estimaciones causales.')

# Helpers
accent='#F59E0B'; muted='#9ca3af'
def chart_style(fig):
 fig.update_layout(template='plotly_dark',paper_bgcolor='#181b21',plot_bgcolor='#181b21',font=dict(color='#d6dae2'),margin=dict(l=20,r=20,t=45,b=25),legend_title_text='')
 fig.update_xaxes(showgrid=False,zeroline=False); fig.update_yaxes(gridcolor='#2c3139',zeroline=False)
 return fig
def metric(label,value,delta=None): st.metric(label,value,delta)
def hero(title,subtitle):
 st.title(title)
 st.caption(subtitle)
 st.divider()

if page=='Portada e introducción':
 hero('Observatorio Económico y Social','Nariño · Información territorial, análisis socioeconómico y exploración de evidencia')
 st.markdown('### Una plataforma para observar, comparar, analizar y explorar')
 st.write('El observatorio integra indicadores, visualizaciones y herramientas exploratorias para facilitar la lectura del contexto económico y social. En esta versión, el módulo de Pasto concentra resultados reproducibles del estudio sobre mercado laboral y pobreza multidimensional construidos con la GEIH para 2016–2025.')
 c1,c2,c3=st.columns(3)
 with c1: st.markdown('#### 🧭 Contexto territorial'); st.write('Indicadores y series para entender cambios y brechas territoriales.')
 with c2: st.markdown('#### 📈 Exploración estadística'); st.write('Gráficos, tendencias, comparaciones y sensibilidad de resultados.')
 with c3: st.markdown('#### 🧪 Laboratorio'); st.write('Escenarios ilustrativos para examinar cómo cambiarían indicadores bajo supuestos definidos.')
 st.info('Alcance: El tablero Pasto usa tablas consolidadas del artículo GEIH 2016–2025. El observatorio no pretende sustituir las estadísticas oficiales; interpreta y organiza resultados de investigación con advertencias metodológicas explícitas.')
 st.markdown('### Módulos disponibles')
 st.markdown('**Tablero general · Mercado laboral · Pobreza multidimensional exploratoria · Informalidad · Modelos y relaciones · Laboratorio de escenarios · Metodología y fuentes · Asistente documental**')
 st.caption('Proyecto académico de análisis económico y social territorial.')

elif page=='Tablero general':
 hero('Tablero general · Pasto','Resumen del comportamiento laboral y del índice exploratorio de privaciones en el hogar')
 year=2025
 a=labor[labor.Año==year].iloc[0]; afrow=af[af.Año==year].iloc[0]
 cols=st.columns(4)
 with cols[0]: metric('Tasa global de participación',f'{a.TGP:.2f}%')
 with cols[1]: metric('Tasa de ocupación',f'{a.TO:.2f}%')
 with cols[2]: metric('Tasa de desempleo',f'{a.TD:.2f}%')
 with cols[3]: metric('Incidencia AF · k=1/3',f'{afrow.H_k033:.3f}%')
 left,right=st.columns(2)
 with left:
  fig=px.line(labor,x='Año',y=['TGP','TO','TD'],markers=True,title='Indicadores laborales · 2016–2025')
  st.plotly_chart(chart_style(fig),use_container_width=True)
 with right:
  fig=px.line(af,x='Año',y=['H_k033','M0_k033'],markers=True,title='AF exploratoria · Incidencia H y M₀ (k=1/3)')
  st.plotly_chart(chart_style(fig),use_container_width=True)
 st.markdown('#### Lectura rápida')
 st.write('El desempleo alcanzó su máximo de la serie en 2020 (17,07%) y luego descendió. La incidencia de privaciones AF con corte k=1/3 es baja, por lo que se interpreta como una medida exploratoria sensible a la estructura de indicadores y umbral, no como IPM oficial.')

elif page=='Mercado laboral':
 hero('Mercado laboral','Indicadores principales · Población de 15 años y más')
 selected=st.multiselect('Indicadores a visualizar',['TGP','TO','TD'],default=['TGP','TO','TD'])
 if selected:
  fig=px.line(labor,x='Año',y=selected,markers=True,title='Evolución anual de indicadores')
  st.plotly_chart(chart_style(fig),use_container_width=True)
 year=st.slider('Año',2016,2025,2025)
 row=labor[labor.Año==year].iloc[0]
 cols=st.columns(3)
 with cols[0]: metric('TGP',f'{row.TGP:.2f}%')
 with cols[1]: metric('TO',f'{row.TO:.2f}%')
 with cols[2]: metric('TD',f'{row.TD:.2f}%')
 st.dataframe(labor.style.format({'TGP':'{:.2f}','TO':'{:.2f}','TD':'{:.2f}'}),use_container_width=True,hide_index=True)
 st.markdown('#### Interpretación')
 st.write('TGP aproxima la participación en el mercado laboral; TO refleja la proporción ocupada; TD expresa la proporción desempleada dentro de la fuerza laboral. La tabla de tasas usa la definición de población 15+ y la metodología descrita en el artículo.')
 st.download_button('Descargar tabla laboral (CSV)',labor.to_csv(index=False).encode('utf-8'),file_name='indicadores_laborales_pasto_2016_2025.csv',mime='text/csv')

elif page=='Pobreza multidimensional exploratoria':
 hero('Pobreza multidimensional · Medida exploratoria AF','Indicadores de incidencia, intensidad y M₀ · No equivale al IPM oficial del DANE')
 st.info('La medida AF de este trabajo es exploratoria y utiliza 8 indicadores en 4 dimensiones. El umbral principal es k=1/3; se muestran también análisis de sensibilidad con k=0,25 y k=0,40.')
 fig=px.line(af,x='Año',y=['H_k033','A_k033','M0_k033'],markers=True,title='Medida AF exploratoria · k=1/3')
 st.plotly_chart(chart_style(fig),use_container_width=True)
 fig=px.line(sensitivity,x='Año',y='H',color='k',markers=True,title='Sensibilidad de incidencia H ante distintos umbrales')
 fig.update_yaxes(title='Incidencia (%)'); st.plotly_chart(chart_style(fig),use_container_width=True)
 k=st.selectbox('Umbral de identificación k',options=[0.25,0.333,0.4],index=1,format_func=lambda x: 'k = 0,25' if x==0.25 else ('k = 1/3' if x==0.333 else 'k = 0,40'))
 dat=sensitivity[sensitivity.k==k]
 fig=px.bar(dat,x='Año',y='H',title=f'Incidencia AF (H) con k={k:.3f}',text_auto='.2f')
 st.plotly_chart(chart_style(fig),use_container_width=True)
 st.dataframe(dat[['Año','k','H','A','M0']],use_container_width=True,hide_index=True)
 st.caption('H = incidencia; A = intensidad promedio entre hogares identificados como privados; M₀ = índice ajustado por incidencia e intensidad.')
 st.download_button('Descargar sensibilidad AF (CSV)',sensitivity.to_csv(index=False).encode('utf-8'),file_name='sensibilidad_AF.csv',mime='text/csv')

elif page=='Informalidad':
 hero('Informalidad laboral','Series por marco metodológico GEIH · No concatenar como serie homogénea')
 st.info('La transición entre marcos metodológicos GEIH se muestra explícitamente. El marco 2005 cubre 2016–2021; el marco 2018, 2022–2025. No se interpreta la discontinuidad como cambio puro de informalidad.')
 fig=px.line(informal,x='Año',y='Informalidad',color='Marco',markers=True,title='Informalidad laboral por marco')
 st.plotly_chart(chart_style(fig),use_container_width=True)
 image_candidates=[Path('assets/Figura_2_laboral_informalidad_por_marco.png'),Path('assets/Figura_2_informalidad_por_marco.png')]
 image_path=next((str(p) for p in image_candidates if p.exists()),None)
 if image_path:
  st.image(image_path,caption='Figura reproducida del artículo.')
 else:
  st.caption('Figura del artículo no incluida en este paquete; se presentan la serie y su visualización interactiva.')
 st.dataframe(informal,use_container_width=True,hide_index=True)
 st.download_button('Descargar serie (CSV)',informal.to_csv(index=False).encode('utf-8'),file_name='informalidad_por_marco.csv',mime='text/csv')

elif page=='Modelos y relaciones':
 hero('Modelos y relaciones','Asociaciones estimadas entre condiciones laborales y privaciones del hogar')
 effects=pd.DataFrame({'Variable':['Desempleo en el hogar','Ocupación en el hogar','Informalidad (marco 2005)','Informalidad (marco 2018)','Desempleo · logit k=.25'], 'Cambio':['+10 p.p.','+10 p.p.','+10 p.p.','+10 p.p.','+10 p.p.'],'AME (p.p.)':[.260,-.056,.430,.443,1.166]})
 fig=px.bar(effects,x='Variable',y='AME (p.p.)',text='AME (p.p.)',title='Efectos marginales promedio reportados',color='AME (p.p.)',color_continuous_scale='Oranges')
 st.plotly_chart(chart_style(fig),use_container_width=True)
 st.dataframe(effects,use_container_width=True,hide_index=True)
 st.markdown('#### Cómo leer los resultados')
 st.write('Los efectos marginales promedio reportados son asociaciones condicionales estimadas. No prueban causalidad. En el modelo de logit fraccional, un aumento de 10 puntos porcentuales en la proporción de desempleados del hogar se asocia con +0,260 p.p. en el puntaje AF; la proporción ocupada se asocia con −0,056 p.p. Las estimaciones de informalidad se calculan por marco y no se comparan como una sola serie.')
 st.markdown('#### Cautelas de reproducción')
 st.write('La auditoría del paquete v5.1 reporta 175 comparaciones numéricas conciliadas. La ejecución integral final de microdatos en Google Colab sigue siendo una verificación externa pendiente; el tablero presenta resultados consolidados y no reestima microdatos.')

elif page=='Laboratorio de escenarios':
 hero('Laboratorio de escenarios','Exploración aritmética de cambios hipotéticos en indicadores')
 st.info('Este simulador aplica variaciones directas sobre tasas de referencia. No incorpora elasticidades estimadas, identificación causal, comportamiento individual ni proyecciones oficiales. Úselo como ejercicio de sensibilidad, no como predicción.')
 ref=labor.iloc[-1]
 c1,c2=st.columns(2)
 with c1: d_unemp=st.slider('Cambio hipotético en TD (p.p.)',-5.0,5.0,0.0,0.25)
 with c2: d_occ=st.slider('Cambio hipotético en TO (p.p.)',-5.0,5.0,0.0,0.25)
 sim_td=max(0,min(100,ref.TD+d_unemp)); sim_to=max(0,min(100,ref.TO+d_occ))
 cols=st.columns(3)
 with cols[0]: metric('TD referencia 2025',f'{ref.TD:.2f}%')
 with cols[1]: metric('TD escenario',f'{sim_td:.2f}%',f'{d_unemp:+.2f} p.p.')
 with cols[2]: metric('TO escenario',f'{sim_to:.2f}%',f'{d_occ:+.2f} p.p.')
 sc=pd.DataFrame({'Indicador':['TD','TO'],'Referencia 2025':[ref.TD,ref.TO],'Escenario':[sim_td,sim_to]})
 fig=px.bar(sc,x='Indicador',y=['Referencia 2025','Escenario'],barmode='group',title='Comparación escenario vs referencia')
 st.plotly_chart(chart_style(fig),use_container_width=True)
 st.write('La simulación permite visualizar la magnitud de una variación hipotética. No estima cómo una política concreta produciría el cambio ingresado.')

elif page=='Metodología y fuentes':
 hero('Metodología, fuentes y documentación','Transparencia de indicadores, decisiones metodológicas y reproducibilidad')
 st.markdown('### Fuentes principales')
 st.markdown('- **DANE – Gran Encuesta Integrada de Hogares (GEIH):** fuente principal para los indicadores laborales y variables del ejercicio AF.\n- **Diccionarios y documentación GEIH:** consulta para homologar variables y códigos entre marcos.\n- **Artículo de investigación GEIH Pasto 2016–2025:** fuente de las series y resultados mostrados en esta versión.')
 st.markdown('### Criterios metodológicos')
 st.markdown('- Tasas laborales anuales: promedio simple de tasas mensuales ponderadas.\n- Universo común para series laborales: población de 15 años y más.\n- Informalidad: series separadas por marco 2005 y marco 2018.\n- AF exploratoria: 8 indicadores, 4 dimensiones; corte principal k=1/3; sensibilidad k=.25 y k=.40.\n- Modelos: efectos marginales reportados en el artículo; lectura asociativa, no causal.')
 st.markdown('### Advertencias de calidad')
 st.markdown('- 2021 se excluye del puente de marcos para evitar mezcla metodológica.\n- Para 2020, disponibilidad de datos de AF es parcial (7 meses); tasas laborales tienen cobertura anual.\n- Los modelos de informalidad se estiman por separado para marcos antiguo y nuevo.\n- El tablero no descarga ni procesa microdatos en tiempo real; utiliza resultados consolidados.\n- El IPM oficial del DANE no se reproduce ni se sustituye por el AF exploratorio.')
 st.markdown('### Artículo y archivos de apoyo')
 st.write('Los archivos de reproducción y auditoría incluidos en el paquete de entrega permiten ampliar la verificación de resultados. La validación integral final de descarga y ejecución en Colab es una tarea externa pendiente.')
 st.markdown('### Indicadores y dimensiones AF')
 weights=pd.DataFrame({'Dimensión':['Educación','Educación','Salud','Vivienda','Vivienda','Servicios','Servicios','Servicios'],'Indicador':['Analfabetismo','Inasistencia escolar','No afiliación','Paredes inadecuadas','Pisos inadecuados','Sin alcantarillado','Sin recolección','Sin acueducto'],'Peso':[.125,.125,.25,.125,.125,.0833,.0833,.0833]})
 st.dataframe(weights,use_container_width=True,hide_index=True)
 st.caption('Los pesos mostrados corresponden a las reglas operativas de la medida exploratoria de privaciones usada en el estudio.')

elif page=='Asistente documental (RAG)':
 hero('Asistente documental · RAG','Consulta el artículo, metodología y archivos de investigación. Recuperación local disponible; generación con IA opcional.')
 st.info('Carga documentos de apoyo o consulta los artículos incluidos en el paquete. Sin API, el asistente recupera fragmentos relevantes localmente; con OPENAI_API_KEY puede generar una respuesta sintetizada.')
 uploads=st.file_uploader('Añadir documentos (TXT, MD, PDF, DOCX)',accept_multiple_files=True,type=['txt','md','pdf','docx'])
 question=st.text_area('Pregunta',placeholder='Ej. ¿Por qué se separaron los marcos de informalidad?')
 if st.button('Buscar / consultar',type='primary'):
  if not question.strip(): st.warning('Escribe una pregunta para continuar.')
  else:
   try:
    from pypdf import PdfReader
    from docx import Document as Docx
    docs=[]
    corpus_dir=Path('corpus')
    if corpus_dir.exists():
     for cf in corpus_dir.iterdir():
      if cf.suffix.lower() in ['.md','.txt']:
       docs.append((cf.name,cf.read_text(encoding='utf-8',errors='ignore')))
      elif cf.suffix.lower()=='.docx':
       dc=Docx(str(cf)); docs.append((cf.name,'\n'.join(p.text for p in dc.paragraphs)+'\n'+'\n'.join('\n'.join(c.text for c in row.cells) for t in dc.tables for row in t.rows)))
    for f in uploads or []:
     b=f.getvalue(); nm=f.name.lower()
     if nm.endswith(('.txt','.md')): tx=b.decode('utf-8',errors='ignore')
     elif nm.endswith('.pdf'): tx='\n'.join(pg.extract_text() or '' for pg in PdfReader(io.BytesIO(b)).pages)
     elif nm.endswith('.docx'):
      du=Docx(io.BytesIO(b)); tx='\n'.join(p.text for p in du.paragraphs)+'\n'+'\n'.join('\n'.join(c.text for c in row.cells) for t in du.tables for row in t.rows)
     else: tx=''
     docs.append((f.name,tx))
    # Local lexical retrieval, no external service required
    terms=[t.lower() for t in re.findall(r'\w+',question) if len(t)>2]
    chunks=[]
    for name,tx in docs:
     paras=[x.strip() for x in re.split(r'\n{1,}|(?<=[.!?])\s+',tx) if x.strip()]
     for para in paras:
      score=sum(para.lower().count(term) for term in terms)
      if score: chunks.append((score,name,para[:1800]))
    chunks.sort(key=lambda x:x[0],reverse=True)
    top=chunks[:6]
    if not top: st.warning('No se encontraron coincidencias en los documentos cargados. Intenta reformular la pregunta o añade documentos.')
    else:
     context='\n\n'.join([f'FUENTE: {name}\n{snippet}' for _,name,snippet in top])
     st.markdown('### Fragmentos recuperados')
     for score,name,snippet in top:
      with st.expander(f'{name} · relevancia {score}',expanded=len(top)<=3): st.write(snippet)
     key=os.getenv('OPENAI_API_KEY','')
     if key:
      try:
       from openai import OpenAI
       client=OpenAI(api_key=key)
       response=client.responses.create(model='gpt-4.1-mini',input=f'Responde en español con base exclusiva en estos fragmentos. Si no hay evidencia suficiente, indícalo.\n\n{context}\n\nPregunta: {question}')
       st.markdown('### Respuesta sintetizada')
       st.write(response.output_text)
      except Exception as e: st.warning(f'La búsqueda local funcionó, pero la síntesis con IA no estuvo disponible: {e}')
     else: st.caption('Modo de recuperación local activo. Para síntesis generativa, configure OPENAI_API_KEY en el entorno de despliegue.')
   except Exception as e: st.error(f'No se pudieron leer los documentos: {e}')
 st.caption('Sistema documental experimental: búsqueda léxica local, con síntesis generativa opcional. No usar para tomar decisiones sin revisar las fuentes.')

st.sidebar.markdown('---')
st.sidebar.caption('Observatorio académico · Pasto GEIH 2016–2025')
