import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np

st.set_page_config(page_title="Dashboard", page_icon="🏢", layout="wide")

st.title("🏢 Dashboard Indicadores")
st.markdown("---")


# CARGAR DATOS





if "res_256" not in st.session_state:
    st.session_state.res_256 = pd.read_excel(r"C:\Users\isaia\Documents\ESE san rafael\TABLERO DE CONTROL 2025 v2 ajustada 0256.xlsx")

res_0256 = st.session_state.res_256
res_256 = res_0256.melt(id_vars=['SEDE', 'RESPONSABLE'], 
                  var_name='Mes', 
                  value_name='Rendimiento')

# Opcional: Asegurar que los meses tengan orden cronológico y no alfabético
orden_meses = ['ENE' , 'FEB',  'MAR',   'ABR',   'MAY',  'JUN',   
                    'JUL',  'AGO','SEP',   'OCT',  'NOV',   'DIC']
# Convertimos la columna Mes a categórica con orden específico
res_256['Mes'] = pd.Categorical(res_256['Mes'], categories=orden_meses, ordered=True)

# MOSTRAR ESTRUCTURA DEL DATAFRAME


with st.expander("👁️ Estructura de datos original"):
    st.dataframe(res_0256, use_container_width=True)
    st.caption(f"📊 Total de registros: {len(res_0256)}")
    st.caption(f"📋 Columnas: {', '.join(res_0256.columns.tolist())}")

st.markdown("---")


# FILTROS INTERACTIVOS


st.sidebar.markdown("---")
st.sidebar.header("🔍 Filtros")

# Filtro de Sedes
sedes_disponibles = sorted(res_256['SEDE'].unique().tolist())
sedes_seleccionadas = st.sidebar.multiselect(
    "🏢 Selecciona Sedes:",
    options=sedes_disponibles,
    default=sedes_disponibles,
    help="Puedes seleccionar una o varias sedes"
)

# Filtro de Líderes (dinámico basado en sedes seleccionadas)
if sedes_seleccionadas:
    lideres_disponibles = sorted(res_256[res_256['SEDE'].isin(sedes_seleccionadas)]['RESPONSABLE'].unique().tolist())
else:
    lideres_disponibles = sorted(res_256['RESPONSABLE'].unique().tolist())

lideres_seleccionados = st.sidebar.multiselect(
    "👤 Selecciona Líderes:",
    options=lideres_disponibles,
    default=lideres_disponibles,
    help="Los líderes se filtran según las sedes seleccionadas"
)

# Filtro de Meses
meses = ['ENE' , 'FEB',  'MAR',   'ABR',   'MAY',  'JUN',   
                    'JUL',  'AGO','SEP',   'OCT',  'NOV',   'DIC']

meses_seleccionados = st.sidebar.multiselect(
    "📅 Selecciona Meses:",
    options=meses,
    default=meses,
    help="Selecciona los meses que quieres analizar"
)

# Botón para resetear filtros
st.sidebar.markdown("---")
if st.sidebar.button("🔄 Resetear Todos los Filtros", use_container_width=True):
    st.rerun()


# APLICAR FILTROS


# Filtrar por Sede y Líder
df_filtrado = res_0256[
    (res_0256['SEDE'].isin(sedes_seleccionadas)) &
    (res_0256['RESPONSABLE'].isin(lideres_seleccionados))
].copy()

# Validar que hay datos después del filtro
if df_filtrado.empty:
    st.warning("⚠️ No hay datos con los filtros seleccionados. Por favor, ajusta los filtros.")
    st.stop()


# MÉTRICAS PRINCIPALES


st.header("📊 Resumen General")

# Calcular totales de los meses seleccionados
total_meses_seleccionados = df_filtrado[meses_seleccionados].sum().sum()
promedio_meses_seleccionados = df_filtrado[meses_seleccionados].mean().mean()

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        "🏢 Sedes Seleccionadas",
        len(sedes_seleccionadas),
        delta=f"de {len(sedes_disponibles)} total"
    )

with col2:
    st.metric(
        "👥 Líderes Seleccionados",
        len(lideres_seleccionados),
        delta=f"de {len(res_256['RESPONSABLE'].unique())} total"
    )

with col3:
    st.metric(
        "📅 Meses Analizados",
        len(meses_seleccionados),
        delta=f"de 12 meses"
    )

with col4:
    st.metric(
        "📈 Total Acumulado",
        f"{total_meses_seleccionados:,.0f}",
        delta=f"Prom: {promedio_meses_seleccionados:.1f}"
    )

st.markdown("---")


# GRÁFICOS INTERACTIVOS


st.header("📈 Análisis Gráfico")

tab1, tab2, tab3 = st.tabs(["📊 Por Meses", "🏢 Por Sedes", "👤 Por Líderes"])

with tab1:
    st.subheader("Evolución Mensual")
    
    # Preparar datos para gráfico mensual
    datos_meses = df_filtrado[meses_seleccionados].sum()
    
    fig_meses = go.Figure()
    fig_meses.add_trace(go.Bar(
        x=datos_meses.index,
        y=datos_meses.values,
        marker_color='lightblue',
        text=datos_meses.values,
        textposition='auto',
    ))
    
    fig_meses.update_layout(
        title="A traves de los Meses",
        xaxis_title="Mes",
        yaxis_title="Total",
        height=400
    )
    
    st.plotly_chart(fig_meses, use_container_width=True)
    
    # Gráfico de línea para ver tendencia
    fig_linea = px.line(
        x=datos_meses.index,
        y=datos_meses.values,
        markers=True,
        title="Tendencia Mensual"
    )
    fig_linea.update_traces(line_color='#1f77b4', line_width=3)
    st.plotly_chart(fig_linea, use_container_width=True)

with tab2:
    st.subheader("Comparación por Sedes")
    
    # Total por sede
    df_filtrado['Rendimiento'] = df_filtrado[meses_seleccionados].sum(axis=1)
    datos_sedes = df_filtrado.groupby('SEDE')['Rendimiento'].sum().reset_index()
    
    col1, col2 = st.columns(2)
    
    with col1:
        fig_sedes_bar = px.bar(
            datos_sedes,
            x='SEDE',
            y='Rendimiento',
            title='Total Acumulado por Sede',
            color='Rendimiento',
            color_continuous_scale='Blues'
        )
        st.plotly_chart(fig_sedes_bar, use_container_width=True)
    
    with col2:
        fig_sedes_pie = px.pie(
            datos_sedes,
            values='Rendimiento',
            names='SEDE',
            title='Distribución por Sede',
            hole=0.4
        )
        st.plotly_chart(fig_sedes_pie, use_container_width=True)
    
    # Detalle mensual por sede
    st.subheader("Gráfico por Sede")
    
    for sede in sedes_seleccionadas:
        df_sede = df_filtrado[df_filtrado['SEDE'] == sede]
        datos_sede_meses = df_sede[meses_seleccionados].sum()
        
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=datos_sede_meses.index,
            y=datos_sede_meses.values,
            mode='lines+markers',
            name=sede,
            line=dict(width=2),
            marker=dict(size=8)
        ))
        
        fig.update_layout(
            title=f"📍 {sede}",
            xaxis_title="Mes",
            yaxis_title="Total",
            height=300
        )
        
        st.plotly_chart(fig, use_container_width=True)

with tab3:
    st.subheader("Comparativo Líderes")
    
    # Total por líder
    datos_lideres = df_filtrado.groupby('RESPONSABLE')['Rendimiento'].sum().reset_index()
    datos_lideres = datos_lideres.sort_values('Rendimiento', ascending=False)
    
    col1, col2 = st.columns(2)
    
    with col1:
        fig_lideres = px.bar(
            datos_lideres,
            x='RESPONSABLE',
            y='Rendimiento',
            title='Ranking de Líderes',
            color='Rendimiento',
            color_continuous_scale='Viridis'
        )
        fig_lideres.update_layout(xaxis_tickangle=-45)
        st.plotly_chart(fig_lideres, use_container_width=True)
    
    with col2:
        fig_lideres_pie = px.pie(
            datos_lideres,
            values='Rendimiento',
            names='RESPONSABLE',
            title='Distribución por Líder'
        )
        st.plotly_chart(fig_lideres_pie, use_container_width=True)
    
    # Tabla de ranking
    st.subheader("🏆 Ranking de Líderes")
    
    ranking = datos_lideres.copy()
    ranking['Ranking'] = range(1, len(ranking) + 1)
    ranking['Promedio Mensual'] = ranking['Rendimiento'] / len(meses_seleccionados)
    
    st.dataframe(
        ranking[['Ranking', 'RESPONSABLE', 'Rendimiento', 'Promedio Mensual']],
        use_container_width=True,
        hide_index=True
    )



st.markdown("---")




# ANÁLISIS COMPARATIVO


with st.expander("🔬 Análisis Comparativo Avanzado"):
    st.subheader("Compara Sedes o Líderes")
    
    tipo_comparacion = st.radio(
        "¿Qué quieres comparar?",
        ["Sedes", "Líderes"],
        horizontal=True
    )
    
    if tipo_comparacion == "Sedes":
        items_comparar = st.multiselect(
            "Selecciona sedes para comparar:",
            options=sedes_seleccionadas,
            default=sedes_seleccionadas[:2] if len(sedes_seleccionadas) >= 2 else sedes_seleccionadas
        )
        columna_grupo = 'SEDE'
    else:
        items_comparar = st.multiselect(
            "Selecciona líderes para comparar:",
            options=lideres_seleccionados,
            default=lideres_seleccionados[:2] if len(lideres_seleccionados) >= 2 else lideres_seleccionados
        )
        columna_grupo = 'RESPONSABLE'
    
    if items_comparar and len(items_comparar) >= 2:
        # Crear gráfico comparativo
        fig_comparacion = go.Figure()
        
        for item in items_comparar:
            df_item = df_filtrado[df_filtrado[columna_grupo] == item]
            datos_item = df_item[meses_seleccionados].sum()
            
            fig_comparacion.add_trace(go.Scatter(
                x=datos_item.index,
                y=datos_item.values,
                mode='lines+markers',
                name=item,
                line=dict(width=3),
                marker=dict(size=8)
            ))
        
        fig_comparacion.update_layout(
            title=f"Comparación de {tipo_comparacion}",
            xaxis_title="Mes",
            yaxis_title="Total",
            height=500,
            hovermode='x unified'
        )
        
        st.plotly_chart(fig_comparacion, use_container_width=True)
        
        # Tabla comparativa
        st.subheader("Tabla Comparativa")
        
        datos_comparativos = []
        for item in items_comparar:
            df_item = df_filtrado[df_filtrado[columna_grupo] == item]
            fila = {columna_grupo: item}
            fila.update(df_item[meses_seleccionados].sum().to_dict())
            fila['Total'] = sum(fila[mes] for mes in meses_seleccionados)
            fila['Promedio'] = fila['Total'] / len(meses_seleccionados)
            datos_comparativos.append(fila)
        
        df_comparativo = pd.DataFrame(datos_comparativos)
        st.dataframe(df_comparativo, use_container_width=True, hide_index=True)




