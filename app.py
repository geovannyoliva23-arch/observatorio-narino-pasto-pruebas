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
[data-testid="stPlotlyChart"]{border:1px solid #29313b;border-radius:14px;padding:4px}
[data-testid="stDataFrame"]{border:1px solid #29313b;border-radius:10px}
.stButton>button,.stDownloadButton>button{border-radius:10px;font-weight:600}
section[data-testid="stSidebar"] .stRadio label{padding-top:3px;padding-bottom:3px}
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

# Official departmental indicators for Nariño (DANE publications; values rounded as published).
# These series are kept separate from the municipal Pasto research dataset.
regional_labor=pd.DataFrame({'Año':[2023,2024],
 'TGP':[76.7,75.9], 'TO':[71.4,71.0], 'TD':[6.9,6.5],
 'Fuente':['DANE GEIH Departamentos 2023','DANE GEIH Departamentos 2024']})
regional_social=pd.DataFrame({'Indicador':['Pobreza multidimensional (IPM oficial)','Pobreza monetaria','PIB per cápita departamental'],
 'Valor':[18.1,37.4,15.1], 'Unidad':['% (2024)','% (2024)','millones COP (2024 preliminar)'],
 'Año':[2024,2024,2024],
 'Fuente':['DANE IPM Departamental 2024','DANE Pobreza monetaria departamental 2024','DANE PIB por departamento 2024 preliminar']})

# Sidebar navigation
st.sidebar.markdown('### 📍 Observatorio')
st.sidebar.caption('Nariño · Enfoque municipal Pasto')
page=st.sidebar.radio('Explorar módulos',['Portada e introducción','Contexto regional y estudio de Pasto','Tablero general','Variables e indicadores disponibles','Mercado laboral','Pobreza multidimensional exploratoria','Informalidad','Modelos y relaciones','Laboratorio de escenarios','Metodología y fuentes','Asistente documental (RAG)'])
st.sidebar.markdown('---')
st.sidebar.markdown('**Versión:** 1.4 · copia de pruebas')
st.sidebar.caption('Indicadores GEIH de Pasto (2016–2025), medida exploratoria de privaciones y documentación metodológica. Los escenarios no son predicciones causales.')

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
 hero('Observatorio Económico y Social de Nariño','Información territorial · análisis socioeconómico · evidencia para el estudio municipal de Pasto')
 st.markdown('### Un observatorio regional con un foco de investigación municipal')
 st.write('Esta plataforma organiza información económica y social del territorio de Nariño y presenta, como componente de investigación aplicado al municipio de Pasto, resultados del análisis de mercado laboral y privaciones multidimensionales a partir de la GEIH para 2016–2025.')
 c1,c2,c3=st.columns(3)
 with c1: st.markdown('#### 🗺️ Territorio'); st.write('Contexto regional con indicadores departamentales oficiales de mercado laboral, pobreza y actividad económica, separados de los resultados municipales de Pasto.')
 with c2: st.markdown('#### 📊 Evidencia'); st.write('Series laborales, informalidad, resultados exploratorios de pobreza y estimaciones de asociación.')
 with c3: st.markdown('#### 🔎 Investigación'); st.write('Consulta de documentos, revisión de resultados y exploración de escenarios con cautelas metodológicas.')
 st.info('Transparencia del alcance: el observatorio combina indicadores departamentales oficiales de Nariño con resultados consolidados del estudio para Pasto. Cada escala se identifica por separado y no debe mezclarse ni interpretarse como equivalente.')
 st.markdown('### Explora el observatorio')
 st.markdown('**Contexto regional y estudio de Pasto · Tablero general · Mercado laboral · Pobreza multidimensional exploratoria · Informalidad · Modelos y relaciones · Laboratorio de escenarios · Metodología y fuentes · Asistente documental**')
 st.caption('Proyecto académico de análisis económico y social territorial. Indicadores consolidados; no reemplaza las estadísticas oficiales.')

elif page=='Contexto regional y estudio de Pasto':
 hero('Contexto regional y estudio municipal','Nariño como contexto territorial · Pasto como unidad de análisis del estudio GEIH 2016–2025')
 st.markdown('### Dos escalas que deben distinguirse')
 regional,municipal=st.columns(2)
 with regional:
  st.markdown('#### Nariño · Contexto regional')
  st.write('El observatorio incorpora contexto departamental oficial de mercado laboral, pobreza y actividad económica, con series y coberturas distintas de las del estudio municipal. Estos indicadores permiten contextualizar Nariño sin extrapolar los resultados de Pasto.')
  st.success('Indicadores regionales documentados incluidos: mercado laboral GEIH 2023–2024, IPM y pobreza monetaria 2024, y PIB per cápita departamental 2024 preliminar. Cada dato se muestra con su año y fuente.')
 with municipal:
  st.markdown('#### Pasto · Investigación aplicada')
  st.write('El artículo estudia la relación entre pobreza multidimensional exploratoria y condiciones del mercado laboral en Pasto, con datos GEIH 2016–2025. Los resultados disponibles en los módulos se refieren a esta escala municipal.')
 st.markdown('### Indicadores del estudio para Pasto · 2025')
 latest=labor.iloc[-1]; latest_inf=informal.iloc[-1]; latest_af=af.iloc[-1]
 k1,k2,k3,k4=st.columns(4)
 with k1: metric('TGP',f'{latest.TGP:.2f}%')
 with k2: metric('Tasa de ocupación',f'{latest.TO:.2f}%')
 with k3: metric('Tasa de desempleo',f'{latest.TD:.2f}%')
 with k4: metric('Informalidad',f'{latest_inf.Informalidad:.2f}%')
 st.caption('La informalidad corresponde a 2025 bajo el marco GEIH 2018. No se concatena con el marco anterior como una serie homogénea.')
 st.markdown('### Qué aporta el estudio')
 st.write('El componente municipal permite examinar indicadores laborales y la medida AF exploratoria de privaciones del hogar, con sensibilidad a los umbrales de identificación y estimaciones de asociación. La medida exploratoria no sustituye al IPM oficial del DANE y las estimaciones no implican causalidad.')
 st.markdown('### Nariño · Indicadores departamentales oficiales')
 st.caption('Estas cifras provienen de publicaciones del DANE y se presentan separadas de las series de Pasto del artículo. No son comparables automáticamente con los indicadores municipales del estudio.')
 st.markdown('#### Mercado laboral departamental · GEIH')
 st.dataframe(regional_labor,use_container_width=True,hide_index=True)
 fig=px.line(regional_labor,x='Año',y=['TGP','TO','TD'],markers=True,title='Nariño · TGP, ocupación y desempleo (2023–2024)')
 st.plotly_chart(chart_style(fig),use_container_width=True)
 st.markdown('#### Condiciones socioeconómicas y economía')
 st.dataframe(regional_social,use_container_width=True,hide_index=True)
 st.markdown('**Fuentes oficiales:** [GEIH departamental 2024](https://www.dane.gov.co/files/operaciones/GEIH/bol-GEIHDepartamentos-2024.pdf) · [IPM departamental 2024](https://www.dane.gov.co/files/operaciones/PM/pres-PMultidimensional-2024.pdf) · [Pobreza monetaria departamental 2024](https://www.dane.gov.co/index.php/estadisticas-por-tema/pobreza-y-condiciones-de-vida/pobreza-monetaria/pobreza-monetaria-2024) · [PIB por departamento](https://www.dane.gov.co/index.php/estadisticas-por-tema/cuentas-nacionales/cuentas-nacionales-departamentales).')
 st.download_button('Descargar indicadores regionales Nariño (CSV)',pd.concat([regional_labor.assign(Bloque='Mercado laboral').rename(columns={'Fuente':'Fuente'})[['Bloque','Año','TGP','TO','TD','Fuente']],regional_social.assign(Bloque='Indicadores socioeconómicos')[['Bloque','Año','Indicador','Valor','Unidad','Fuente']]],ignore_index=True,sort=False).to_csv(index=False).encode('utf-8-sig'),file_name='indicadores_regionales_narino.csv',mime='text/csv')
 st.markdown('### Próxima ampliación regional')
 st.write('Este primer conjunto incorpora indicadores departamentales oficiales verificables. La expansión adicional debe mantener ficha de indicador, fuente, año, unidad y cobertura; se recomienda agregar estructura productiva, población, educación y ruralidad solo cuando se integre una base descargable con trazabilidad.')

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
 st.markdown('### Contexto departamental · Nariño (2024)')
 regional_row=regional_labor[regional_labor['Año']==2024].iloc[0]
 social_ipm=regional_social[regional_social['Indicador']=='Pobreza multidimensional (IPM oficial)'].iloc[0]
 social_pm=regional_social[regional_social['Indicador']=='Pobreza monetaria'].iloc[0]
 rcols=st.columns(4)
 with rcols[0]: metric('TGP departamental',f"{regional_row.TGP:.1f}%")
 with rcols[1]: metric('Ocupación departamental',f"{regional_row.TO:.1f}%")
 with rcols[2]: metric('Desempleo departamental',f"{regional_row.TD:.1f}%")
 with rcols[3]: metric('IPM oficial Nariño',f"{social_ipm.Valor:.1f}%")
 st.caption('Nariño 2024 · DANE. Contexto departamental separado de las series municipales de Pasto. La pobreza monetaria departamental reportada para 2024 es 37,4%.')
 st.dataframe(regional_social,use_container_width=True,hide_index=True)
 st.download_button('Descargar contexto regional (CSV)',pd.concat([regional_labor,regional_social],ignore_index=True,sort=False).to_csv(index=False).encode('utf-8-sig'),file_name='contexto_regional_narino.csv',mime='text/csv')
 st.markdown('#### Lectura rápida')
 st.write('En Pasto, el desempleo alcanzó su máximo de la serie en 2020 (17,07%) y luego descendió. La incidencia de privaciones AF con corte k=1/3 es baja, por lo que se interpreta como una medida exploratoria sensible a la estructura de indicadores y umbral, no como IPM oficial. Los indicadores de Nariño que aparecen arriba corresponden a otra escala territorial y a publicaciones oficiales del DANE.')

elif page=='Variables e indicadores disponibles':
 hero('Variables e indicadores disponibles','Exploración, comparación temporal y descarga de las series y resultados integrados')
 st.info('La sección trabaja con los resultados consolidados incluidos en esta copia. Los indicadores son de Pasto salvo que se indique; no son microdatos ni una base departamental de Nariño.')
 variable_catalog=pd.DataFrame([
  {'Bloque':'Mercado laboral','Variable':'Tasa Global de Participación (TGP)','Unidad':'Porcentaje (%)','Cobertura':'2016–2025','Definición':'Participación de la población de 15 años y más en la fuerza laboral.','Fuente/nota':'GEIH Pasto; series consolidadas del artículo.'},
  {'Bloque':'Mercado laboral','Variable':'Tasa de Ocupación (TO)','Unidad':'Porcentaje (%)','Cobertura':'2016–2025','Definición':'Proporción de población de 15 años y más ocupada.','Fuente/nota':'GEIH Pasto; series consolidadas del artículo.'},
  {'Bloque':'Mercado laboral','Variable':'Tasa de Desempleo (TD)','Unidad':'Porcentaje (%)','Cobertura':'2016–2025','Definición':'Proporción de la fuerza laboral que está desocupada.','Fuente/nota':'GEIH Pasto; series consolidadas del artículo.'},
  {'Bloque':'Informalidad','Variable':'Tasa de informalidad laboral','Unidad':'Porcentaje (%)','Cobertura':'2016–2025','Definición':'Indicador de informalidad laboral reportado para cada año.','Fuente/nota':'GEIH marco 2005 (2016–2021) y marco 2018 (2022–2025); no homogénea entre marcos.'},
  {'Bloque':'Privaciones AF','Variable':'Incidencia H · k=1/3','Unidad':'Porcentaje (%)','Cobertura':'2016–2025','Definición':'Proporción de hogares identificados como multidimensionalmente privados bajo el corte principal.','Fuente/nota':'Medida exploratoria Alkire-Foster; no es IPM oficial.'},
  {'Bloque':'Privaciones AF','Variable':'Intensidad A · k=1/3','Unidad':'Porcentaje (%)','Cobertura':'2016–2025','Definición':'Promedio de privaciones ponderadas entre hogares identificados como privados.','Fuente/nota':'Medida exploratoria Alkire-Foster.'},
  {'Bloque':'Privaciones AF','Variable':'M₀ ajustado · k=1/3','Unidad':'Índice','Cobertura':'2016–2025','Definición':'Producto de incidencia e intensidad de las privaciones.','Fuente/nota':'Medida exploratoria Alkire-Foster.'},
  {'Bloque':'Sensibilidad AF','Variable':'Incidencia H, intensidad A y M₀','Unidad':'Porcentaje / índice','Cobertura':'2016–2025; k=0,25, 1/3 y 0,40','Definición':'Resultados recalculados bajo tres umbrales de identificación.','Fuente/nota':'Sensibilidad al umbral.'},
  {'Bloque':'Modelos','Variable':'Efectos marginales promedio (AME)','Unidad':'Puntos porcentuales','Cobertura':'Estimaciones reportadas en el artículo','Definición':'Cambio asociado reportado para variaciones de 10 p.p. en covariables seleccionadas.','Fuente/nota':'Asociaciones condicionales; no inferencia causal.'},
  {'Bloque':'Contexto regional · Nariño','Variable':'Tasa Global de Participación (TGP)','Unidad':'Porcentaje (%)','Cobertura':'2023–2024','Definición':'Participación departamental en la fuerza laboral.','Fuente/nota':'DANE GEIH Departamentos; serie regional corta.'},
  {'Bloque':'Contexto regional · Nariño','Variable':'Tasa de Ocupación (TO)','Unidad':'Porcentaje (%)','Cobertura':'2023–2024','Definición':'Proporción departamental ocupada.','Fuente/nota':'DANE GEIH Departamentos; serie regional corta.'},
  {'Bloque':'Contexto regional · Nariño','Variable':'Tasa de Desempleo (TD)','Unidad':'Porcentaje (%)','Cobertura':'2023–2024','Definición':'Desocupación departamental como proporción de la fuerza laboral.','Fuente/nota':'DANE GEIH Departamentos; serie regional corta.'},
  {'Bloque':'Contexto regional · Nariño','Variable':'IPM oficial departamental','Unidad':'Porcentaje (%)','Cobertura':'2024','Definición':'Incidencia oficial de pobreza multidimensional del departamento.','Fuente/nota':'DANE; no confundir con medida AF exploratoria de Pasto.'},
  {'Bloque':'Contexto regional · Nariño','Variable':'Pobreza monetaria departamental','Unidad':'Porcentaje (%)','Cobertura':'2024','Definición':'Incidencia de pobreza monetaria para Nariño.','Fuente/nota':'DANE; indicador departamental.'},
  {'Bloque':'Contexto regional · Nariño','Variable':'PIB per cápita departamental','Unidad':'Millones de COP','Cobertura':'2024 preliminar','Definición':'Producto interno bruto departamental por habitante.','Fuente/nota':'DANE; cifra preliminar según el módulo regional.'},
 ])
 blocks=st.multiselect('Filtrar bloques temáticos',variable_catalog['Bloque'].unique().tolist(),default=variable_catalog['Bloque'].unique().tolist(),key='var_blocks_v6')
 filtered_catalog=variable_catalog[variable_catalog['Bloque'].isin(blocks)]
 st.dataframe(filtered_catalog,use_container_width=True,hide_index=True)
 st.download_button('Descargar catálogo filtrado (CSV)',filtered_catalog.to_csv(index=False).encode('utf-8-sig'),file_name='catalogo_variables_observatorio.csv',mime='text/csv')
 st.markdown('### Explorador de series')
 series_choice=st.selectbox('Bloque de datos',['Mercado laboral · Pasto','Informalidad por marco GEIH · Pasto','Privaciones AF · Pasto, corte k=1/3','Sensibilidad AF · Pasto por umbral','Mercado laboral · Nariño departamental','Indicadores socioeconómicos · Nariño 2024'],key='series_explorer_v10')
 if series_choice=='Mercado laboral · Pasto':
  df=labor.copy(); numeric=['TGP','TO','TD']
  fig=px.line(df,x='Año',y=numeric,markers=True,title='Indicadores laborales · Pasto, 2016–2025')
  st.plotly_chart(chart_style(fig),use_container_width=True)
 elif series_choice=='Informalidad por marco GEIH · Pasto':
  df=informal.copy(); numeric=['Informalidad']
  fig=px.line(df,x='Año',y='Informalidad',color='Marco',markers=True,title='Informalidad · marcos GEIH presentados por separado')
  st.plotly_chart(chart_style(fig),use_container_width=True)
 elif series_choice=='Privaciones AF · Pasto, corte k=1/3':
  df=af.copy(); numeric=['H_k033','A_k033','M0_k033']
  fig=px.line(df,x='Año',y=numeric,markers=True,title='Medida exploratoria AF · k=1/3')
  st.plotly_chart(chart_style(fig),use_container_width=True)
 elif series_choice=='Mercado laboral · Nariño departamental':
  df=regional_labor.copy(); numeric=['TGP','TO','TD']
  fig=px.line(df,x='Año',y=numeric,markers=True,title='Nariño · Indicadores laborales departamentales (2023–2024)')
  st.plotly_chart(chart_style(fig),use_container_width=True)
  st.caption('Fuente: DANE GEIH Departamentos. Serie regional 2023–2024; separada de Pasto.')
 elif series_choice=='Indicadores socioeconómicos · Nariño 2024':
  df=regional_social.copy()
  fig=px.bar(df,x='Indicador',y='Valor',text_auto='.2f',title='Nariño · Indicadores socioeconómicos 2024')
  st.plotly_chart(chart_style(fig),use_container_width=True)
  st.dataframe(df,use_container_width=True,hide_index=True)
  st.caption('Fuentes DANE; el PIB per cápita es preliminar y expresado en millones de COP.')
 else:
  selected_k=st.selectbox('Umbral de identificación k',options=[0.25,0.333,0.4],format_func=lambda x:'0,25' if x==0.25 else ('1/3' if x==0.333 else '0,40'),key='sensitivity_k_v10')
  df=sensitivity[sensitivity.k==selected_k].copy(); numeric=['H','A','M0']
  fig=px.line(df,x='Año',y=numeric,markers=True,title=f'Sensibilidad AF · k={selected_k}')
  st.plotly_chart(chart_style(fig),use_container_width=True)
 if series_choice in ['Mercado laboral · Pasto','Informalidad por marco GEIH · Pasto','Privaciones AF · Pasto, corte k=1/3','Sensibilidad AF · Pasto por umbral','Mercado laboral · Nariño departamental']:
  st.markdown('### Comparador temporal y variaciones')
  if series_choice=='Mercado laboral · Pasto':
   compare_data=labor.copy(); compare_cols=['TGP','TO','TD']
  elif series_choice=='Informalidad por marco GEIH · Pasto':
   compare_data=informal.copy(); compare_cols=['Informalidad']
  elif series_choice=='Privaciones AF · Pasto, corte k=1/3':
   compare_data=af.copy(); compare_cols=['H_k033','A_k033','M0_k033']
  elif series_choice=='Mercado laboral · Nariño departamental':
   compare_data=regional_labor.copy(); compare_cols=['TGP','TO','TD']
  else:
   compare_data=df.copy(); compare_cols=['H','A','M0']
  years=compare_data['Año'].tolist()
  y1,y2=st.columns(2)
  with y1: year_a=st.selectbox('Año inicial',years,index=0,key='compare_start_v10')
  with y2: year_b=st.selectbox('Año final',years,index=len(years)-1,key='compare_end_v10')
  row_a=compare_data[compare_data['Año']==year_a].iloc[0]; row_b=compare_data[compare_data['Año']==year_b].iloc[0]
  comparison=[]
  for c in compare_cols:
   va=float(row_a[c]); vb=float(row_b[c]); comparison.append({'Variable':c,'Valor inicial':va,'Valor final':vb,'Cambio absoluto':vb-va,'Cambio relativo (%)':((vb-va)/va*100 if va!=0 else np.nan)})
  comparison_df=pd.DataFrame(comparison)
  st.dataframe(comparison_df.style.format({'Valor inicial':'{:.3f}','Valor final':'{:.3f}','Cambio absoluto':'{:+.3f}','Cambio relativo (%)':'{:+.2f}%'}),use_container_width=True,hide_index=True)
  st.download_button('Descargar comparación temporal (CSV)',comparison_df.to_csv(index=False).encode('utf-8-sig'),file_name='comparacion_temporal_observatorio.csv',mime='text/csv')
  st.caption('El cambio absoluto se expresa en puntos porcentuales para tasas/porcentajes y en unidades del índice para M₀. El cambio relativo es una variación porcentual respecto al año inicial. Informalidad debe interpretarse respetando el cambio de marco GEIH.')
 st.markdown('### Resultados de modelos disponibles')
 effects_view=pd.DataFrame({'Variable':['Desempleo del hogar','Ocupación del hogar','Informalidad · marco 2005','Informalidad · marco 2018','Desempleo · logit k=.25'],'Cambio analizado':['+10 p.p.']*5,'AME reportado (p.p.)':[.260,-.056,.430,.443,1.166]})
 st.dataframe(effects_view,use_container_width=True,hide_index=True)
 st.caption('Catálogo y explorador limitados a series y estimaciones integradas. Para agregar variables regionales de Nariño se requiere incorporar fuentes departamentales documentadas, con año, cobertura y unidad.')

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
 hero('Asistente del Observatorio · IA y documentos','Asistente documental: recuperación léxica ponderada de documentos, archivos que agregues y series integradas del tablero. La respuesta generativa requiere API Key.')
 st.info('El asistente consulta documentos y una ficha de datos del tablero. Puede ayudarte a interpretar indicadores, explicar decisiones metodológicas, comparar años y resumir el artículo. Sin API Key, entrega fragmentos recuperados en lugar de una respuesta generativa.')
 st.markdown('**Ejemplos de preguntas**')
 st.caption('¿Cómo cambió el desempleo entre 2020 y 2025? · ¿Qué cautelas tiene la medida AF? · ¿Por qué no se concatena la informalidad entre marcos? · ¿Qué asociación se reporta entre desempleo del hogar y privaciones?')
 uploads=st.file_uploader('Añadir documentos de consulta (TXT, MD, PDF, DOCX)',accept_multiple_files=True,type=['txt','md','pdf','docx'])
 question=st.text_area('¿Qué deseas consultar?',placeholder='Escribe una pregunta sobre los datos, el artículo, el mercado laboral, la pobreza exploratoria, metodología o contexto del observatorio.',height=100)

 # Build structured context from data tables already present in the dashboard
 dashboard_context=(
  'DATOS DEL OBSERVATORIO (Pasto, 2016–2025):\n'
  + labor.to_string(index=False) + '\n\n'
  + 'INFORMALIDAD (separada por marcos GEIH):\n' + informal.to_string(index=False) + '\n\n'
  + 'POBREZA/PRIVACIONES AF EXPLORATORIA, k=1/3:\n' + af.to_string(index=False) + '\n\n'
  + 'SENSIBILIDAD AF:\n' + sensitivity.to_string(index=False) + '\n\n'
  + 'EFECTOS MARGINALES PROMEDIO REPORTADOS EN EL MÓDULO DE MODELOS: desempleo del hogar +10 p.p. asociado a +0.260 p.p. en puntaje AF; ocupación del hogar +10 p.p. asociado a -0.056 p.p.; informalidad +10 p.p. asociada a +0.430 p.p. (marco 2005) y +0.443 p.p. (marco 2018). Asociaciones, no causalidad.\n\n'
  + 'CATALOGO DE VARIABLES: TGP (participacion de poblacion 15+ en fuerza laboral), TO (ocupacion/poblacion 15+), TD (desocupados/fuerza laboral), informalidad (serie por marcos GEIH no concatenables), AF exploratoria H (incidencia), A (intensidad), M0 (H por A) y sensibilidad con k=.25, 1/3 y .40. Comparador temporal disponible para las series, con cambio absoluto y relativo. Estas series son del municipio de Pasto y no deben presentarse como Nariño departamental.\n'
  + 'CONTEXTO REGIONAL: Nariño 2023 TGP=76.7%, TO=71.4%, TD=6.9%; 2024 TGP=75.9%, TO=71.0%, TD=6.5%. Indicadores sociales regionales 2024: IPM oficial=18.1%, pobreza monetaria=37.4%, PIB per cápita departamental preliminar=15.1 millones COP. Fuentes: DANE GEIH Departamentos, IPM departamental, pobreza monetaria y PIB departamental. No equiparar IPM oficial departamental con medida AF exploratoria de Pasto.\n'
 )
 if 'obs_chat_history' not in st.session_state: st.session_state.obs_chat_history=[]
 if st.button('Limpiar conversación',key='clear_obs_chat'):
  st.session_state.obs_chat_history=[]
  st.rerun()

 if st.button('Consultar observatorio',type='primary',key='ask_obs_ai'):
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
       dc=Docx(str(cf)); docs.append((cf.name,'\n'.join(par.text for par in dc.paragraphs)+'\n'+'\n'.join('\n'.join(c.text for c in row.cells) for t in dc.tables for row in t.rows)))
    for f in uploads or []:
     b=f.getvalue(); nm=f.name.lower()
     if nm.endswith(('.txt','.md')): tx=b.decode('utf-8',errors='ignore')
     elif nm.endswith('.pdf'): tx='\n'.join(pg.extract_text() or '' for pg in PdfReader(io.BytesIO(b)).pages)
     elif nm.endswith('.docx'):
      du=Docx(io.BytesIO(b)); tx='\n'.join(par.text for par in du.paragraphs)+'\n'+'\n'.join('\n'.join(c.text for c in row.cells) for t in du.tables for row in t.rows)
     else: tx=''
     docs.append((f.name,tx))

    # Query expansion for common concepts and alternate phrasings in Spanish.
    synonyms={
     'desempleo':['desocupacion','td','tasa de desempleo','sin empleo'],
     'desocupacion':['desempleo','td','tasa de desempleo'],
     'ocupacion':['empleo','to','tasa de ocupacion','ocupados'],
     'empleo':['ocupacion','to','ocupados','trabajo','empleo adecuado','plazas laborales','trabajadores'],
     'trabajo':['empleo','ocupacion','laboral','puestos de trabajo','trabajadores'],
     'fuerza':['tgp','participacion','poblacion economicamente activa','pea'],
     'poblacion':['pea','poblacion en edad de trabajar','pet','participacion'],
     'calidad':['formalidad','informalidad','condiciones laborales','seguridad social'],
     'salario':['ingresos laborales','remuneracion','ingreso','brecha salarial'],
     'participacion':['tgp','fuerza laboral','poblacion economicamente activa'],
     'tgp':['participacion','fuerza laboral'],
     'informalidad':['informal','marco 2005','marco 2018'],
     'pobreza':['privaciones','af','multidimensional','m0','incidencia'],
     'privaciones':['pobreza','af','indicadores','dimensiones'],
     'metodologia':['metodo','marco','umbral','k','definicion'],
     'causalidad':['causal','asociacion','asociativo','correlacion'],
     '2020':['pandemia','covid','cobertura parcial'],
     '2021':['marco geih','transicion metodologica','exclusion'],
     'tendencia':['evolucion','serie','cambio','variacion','comportamiento'],
     'indicador':['tasa','variable','medida','dato','serie'],
     'brecha':['diferencia','desigualdad','disparidad','comparacion'],
     'hogar':['familia','privacion','desempleo del hogar','ocupacion del hogar'],
     'af':['alkire foster','incidencia','intensidad','m0','privaciones'],
     'marco':['metodologia','geih 2005','geih 2018','cambio metodologico'],
    }
    def norm(text):
     import unicodedata
     text=unicodedata.normalize('NFD',text.lower())
     return ''.join(ch for ch in text if unicodedata.category(ch)!='Mn')
    stopwords={'como','que','qué','por','para','una','uno','los','las','del','con','entre','sobre','desde','cual','cuáles','cual','cuando','donde','esto','esa','ese','esta','este','son','fue','ser','hay','tiene','tienen','puede','podria','podrían','de','el','la','en','y','o','a','se','su','sus','mi','me','lo','al','un','mas','más','menos','pero','porque','ante','despues','después','durante'}
    query_tokens=[t for t in re.findall(r'\w+',norm(question)) if len(t)>2 and t not in stopwords]
    expanded=set(query_tokens)
    for token in query_tokens:
     for key,alts in synonyms.items():
      if token==key or token in alts:
       expanded.update([key]+alts)
    # Add common conceptual expansions for compound economic questions.
    if any(t in expanded for t in ['desempleo','desocupacion','td']): expanded.update(['laboral','ocupacion','empleo','fuerza laboral'])
    if any(t in expanded for t in ['pobreza','privaciones','af','multidimensional']): expanded.update(['indicadores','dimensiones','incidencia','intensidad','m0'])
    # Dashboard data is indexed as a source so direct indicator/year questions can retrieve it.
    docs.append(('Ficha de datos integrada del observatorio',dashboard_context))
    chunks=[]
    question_norm=norm(question.strip())
    year_terms=set(re.findall(r'20\d{2}',question_norm))
    # Build a chunk collection first, then compute corpus-level inverse document
    # frequency so rare query terms are more informative than common terms.
    chunk_pool=[]
    for name,tx in docs:
     # Sentence/paragraph-aware chunks with overlap for context continuity (RAG retrieval).
     units=[u.strip() for u in re.split(r'\n{1,}|(?<=[.!?])\s+',tx) if u.strip()]
     # Split unusually long table rows or single paragraphs so one oversized block
     # cannot dominate retrieval or consume the whole model context.
     bounded=[]
     for unit in units:
      if len(unit)>1100:
       bounded.extend([unit[i:i+900] for i in range(0,len(unit),720)])
      else: bounded.append(unit)
     packed=[]; current=''
     for unit in bounded:
      if len(current)+len(unit)+1>950 and current:
       packed.append(current); current=current[-180:]+' '+unit
      else: current=(current+' '+unit).strip()
     if current: packed.append(current)
     for para in packed:
      npara=norm(para)
      terms=set(re.findall(r'\w+',npara))
      if not terms: continue
      chunk_pool.append((name,para,npara,terms))
    # Corpus-wide IDF and BM25-like term-frequency normalization (lightweight,
    # lexical retrieval only; this is not embedding/semantic search).
    doc_freq={}
    for _,_,_,terms in chunk_pool:
      for term in set(terms): doc_freq[term]=doc_freq.get(term,0)+1
    corpus_n=max(1,len(chunk_pool))
    avg_len=max(1.0,sum(len(re.findall(r'\w+',npara)) for _,_,npara,_ in chunk_pool)/corpus_n)
    from collections import Counter
    for name,para,npara,terms in chunk_pool:
      tokens=re.findall(r'\w+',npara)
      token_counts=Counter(tokens)
      exact_hits=sum(1 for t in query_tokens if t in terms)
      term_score=0.0
      doc_len=max(1,len(tokens))
      for token in query_tokens:
       tf=token_counts.get(token,0)
       if tf:
        idf=np.log(1+(corpus_n-doc_freq.get(token,0)+0.5)/(doc_freq.get(token,0)+0.5))
        norm_tf=(tf*2.2)/(tf+1.2*(0.25+0.75*doc_len/avg_len))
        term_score+=idf*norm_tf
      coverage=exact_hits/max(1,len(query_tokens))
      score=term_score+2.0*coverage
      expanded_hits=sum(1 for t in expanded if t in terms and t not in query_tokens)
      score+=0.35*expanded_hits
      # Small boosts for compound relevance, requested year, and exact phrase.
      if len(query_tokens)>1 and exact_hits>=2: score+=0.8
      if year_terms: score+=2.0*sum(y in npara for y in year_terms)
      if len(question_norm)>5 and question_norm in npara: score+=5.0
      if any(q in question_norm for q in ['tabla','datos','serie','indicadores']):
       score+=0.25*sum(t in terms for t in ['tgp','to','td','informalidad','h_k033','m0_k033'])
      if score>0: chunks.append((score,name,para[:2400]))
    # Deduplicate near-identical snippets and keep highest scoring evidence first.
    chunks.sort(key=lambda x:x[0],reverse=True)
    unique=[]; seen=set()
    for item in chunks:
     fingerprint=norm(item[2])[:180]
     if fingerprint not in seen:
      seen.add(fingerprint); unique.append(item)
    top=unique[:8]
    if not top: st.warning('No se encontraron fragmentos relacionados. Reformula la pregunta o agrega documentos.')
    else:
     context='\n\n'.join([f'FUENTE: {name}\n{snippet}' for _,name,snippet in top])
     context=context[:14000]  # bounded prompt context to keep responses focused
     st.markdown('### Fuentes consultadas')
     for score,name,snippet in top:
      with st.expander(f'{name} · coincidencia {score:.1f}',expanded=False): st.write(snippet)
     key=os.getenv('OPENAI_API_KEY','')
     # Support Streamlit Cloud Secrets as well as local environment variables.
     if not key:
      try: key=st.secrets.get('OPENAI_API_KEY','')
      except Exception: key=''
     if key:
      try:
       from openai import OpenAI
       client=OpenAI(api_key=key)
       # Keep a short conversational window, but ground each answer in retrieved context.
       recent=st.session_state.obs_chat_history[-6:]
       system_prompt=("Eres el asistente del Observatorio Económico y Social de Nariño–Pasto. "
        "Responde en español, con claridad y precisión, usando primero el contexto recuperado y los datos del tablero. "
        "Distingue datos observados, resultados del artículo, interpretaciones y escenarios hipotéticos. "
        "No inventes cifras ni afirmes que los datos son oficiales si son medidas exploratorias. "
        "La medida AF no es el IPM oficial del DANE; las informalidades de marcos GEIH 2005 y 2018 no deben concatenarse como serie homogénea; "
        "los resultados estadísticos son asociaciones, no efectos causales. Si la evidencia recuperada no alcanza, dilo y explica qué información falta. "
        "Cuando uses datos numéricos, indica año, indicador y unidad si están disponibles. "
        "Incluye al final una breve sección de fuentes consultadas usando los nombres de documentos o fichas recuperadas; no inventes páginas ni enlaces. "
        "No extrapoles a Nariño cifras calculadas para Pasto. Si una variable solicitada no está en las fuentes, indícalo explícitamente. "
        "Puedes responder preguntas generales del observatorio y de su investigación, pero señala cuando una respuesta exceda las fuentes disponibles.")
       response=client.responses.create(model='gpt-4.1-mini',input=[
        {'role':'system','content':system_prompt},
        *[{'role':m['role'],'content':m['content']} for m in recent],
        {'role':'user','content':f"Contexto recuperado:\n{context}\n\nPregunta actual: {question}"}
       ])
       answer=response.output_text
       st.markdown('### Respuesta del asistente')
       st.write(answer)
       st.session_state.obs_chat_history.append({'role':'user','content':question})
       st.session_state.obs_chat_history.append({'role':'assistant','content':answer})
      except Exception as e: st.warning(f'La recuperación de documentos funcionó, pero la respuesta generativa no estuvo disponible: {e}')
     else:
      st.warning('La búsqueda ampliada encontró fuentes relacionadas, pero la respuesta generativa no está habilitada. Configure OPENAI_API_KEY en los secretos del despliegue para activar la IA.')
      st.markdown('### Fragmentos relevantes')
      for _,name,snippet in top[:5]: st.write(f'**{name}** — {snippet}')
   except Exception as e: st.error(f'No se pudieron leer los documentos: {e}')
 if st.session_state.obs_chat_history:
  st.markdown('### Conversación reciente')
  for item in st.session_state.obs_chat_history[-8:]:
   with st.chat_message(item['role']): st.write(item['content'])
 st.caption('Asistente experimental. Recupera fragmentos con chunking por párrafos, ranking léxico con IDF y normalización de frecuencia (tipo BM25), expansión conceptual, coincidencia por año y deduplicación; integra los datos del tablero y documentos del corpus. La generación requiere OPENAI_API_KEY en variables de entorno o Secrets de Streamlit Cloud.')

st.sidebar.markdown('---')
st.sidebar.caption('Observatorio académico · Pasto GEIH 2016–2025')
