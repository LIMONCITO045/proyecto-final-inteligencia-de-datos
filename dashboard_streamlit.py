"""
Dashboard Interactivo de Pronósticos ARIMA con Streamlit
Alternativa moderna y fácil de desplegar para visualización web
Autor: Martin
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

# Configuración de la página
st.set_page_config(
    page_title="Dashboard Pronósticos ARIMA",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# CSS personalizado
st.markdown("""
    <style>
    .main {
        padding: 0rem 1rem;
    }
    .stMetric {
        background-color: #f0f2f6;
        padding: 15px;
        border-radius: 10px;
    }
    </style>
    """, unsafe_allow_html=True)


@st.cache_data(ttl=3600)  # Cache por 1 hora
def cargar_datos():
    """Carga los datos del CSV generado por el modelo ARIMA"""
    try:
        df = pd.read_csv('forecast_powerbi.csv')
        df['Date'] = pd.to_datetime(df['Date'])
        return df
    except FileNotFoundError:
        st.error("⚠️ No se encontró el archivo 'forecast_powerbi.csv'. Por favor ejecuta primero 'arima_forecast_powerbi.py'")
        return None


def crear_grafico_principal(df, tipo_vista):
    """Crea el gráfico principal con histórico y pronóstico"""
    
    fig = go.Figure()
    
    # Datos históricos
    if tipo_vista in ["Completa", "Solo Histórico"]:
        df_hist = df[df['Type'] == 'Historical'].copy()
        fig.add_trace(go.Scatter(
            x=df_hist['Date'],
            y=df_hist['Value'],
            name='Valores Históricos',
            line=dict(color='#1f77b4', width=2),
            mode='lines',
            hovertemplate='<b>Fecha</b>: %{x|%Y-%m-%d}<br><b>Valor</b>: $%{y:.2f}<extra></extra>'
        ))
    
    # Pronósticos
    if tipo_vista in ["Completa", "Solo Pronóstico"]:
        df_forecast = df[df['Type'] == 'Forecast'].copy()
        
        # Línea de pronóstico
        fig.add_trace(go.Scatter(
            x=df_forecast['Date'],
            y=df_forecast['Forecast'],
            name='Pronóstico',
            line=dict(color='#d62728', width=2, dash='dash'),
            mode='lines',
            hovertemplate='<b>Fecha</b>: %{x|%Y-%m-%d}<br><b>Pronóstico</b>: $%{y:.2f}<extra></extra>'
        ))
        
        # Intervalo de confianza
        fig.add_trace(go.Scatter(
            x=df_forecast['Date'],
            y=df_forecast['Upper_CI'],
            fill=None,
            mode='lines',
            line_color='rgba(0,0,0,0)',
            showlegend=False,
            hoverinfo='skip'
        ))
        
        fig.add_trace(go.Scatter(
            x=df_forecast['Date'],
            y=df_forecast['Lower_CI'],
            fill='tonexty',
            mode='lines',
            line_color='rgba(0,0,0,0)',
            name='IC 95%',
            fillcolor='rgba(214, 39, 40, 0.2)',
            hovertemplate='<b>IC Superior</b>: $%{y:.2f}<extra></extra>'
        ))
    
    # Diseño del gráfico
    fig.update_layout(
        title={
            'text': '📈 Serie Temporal con Pronóstico ARIMA',
            'x': 0.5,
            'xanchor': 'center',
            'font': {'size': 24}
        },
        xaxis_title='Fecha',
        yaxis_title='Valor ($)',
        hovermode='x unified',
        template='plotly_white',
        height=500,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        )
    )
    
    return fig


def calcular_metricas(df):
    """Calcula las métricas principales del dashboard"""
    
    df_hist = df[df['Type'] == 'Historical'].copy()
    df_forecast = df[df['Type'] == 'Forecast'].copy()
    
    # Último valor histórico
    ultimo_valor = df_hist['Value'].iloc[-1]
    
    # Pronóstico a 7 días
    if len(df_forecast) >= 7:
        pronostico_7d = df_forecast['Forecast'].iloc[6]
        cambio_7d = ((pronostico_7d - ultimo_valor) / ultimo_valor) * 100
    else:
        pronostico_7d = None
        cambio_7d = None
    
    # Pronóstico a 30 días
    pronostico_30d = df_forecast['Forecast'].iloc[-1]
    cambio_30d = ((pronostico_30d - ultimo_valor) / ultimo_valor) * 100
    
    # Promedio pronóstico
    promedio_forecast = df_forecast['Forecast'].mean()
    
    # Volatilidad (desviación estándar)
    volatilidad = df_forecast['Forecast'].std()
    
    return {
        'ultimo_valor': ultimo_valor,
        'pronostico_7d': pronostico_7d,
        'cambio_7d': cambio_7d,
        'pronostico_30d': pronostico_30d,
        'cambio_30d': cambio_30d,
        'promedio_forecast': promedio_forecast,
        'volatilidad': volatilidad
    }


def main():
    """Función principal de la aplicación"""
    
    # Título principal
    st.title("📊 Dashboard de Pronósticos Financieros con ARIMA")
    st.markdown("---")
    
    # Cargar datos
    df = cargar_datos()
    
    if df is None:
        st.stop()
    
    # Sidebar
    st.sidebar.header("⚙️ Configuración")
    
    # Selector de vista
    tipo_vista = st.sidebar.selectbox(
        "Seleccionar vista",
        ["Completa", "Solo Histórico", "Solo Pronóstico"],
        index=0
    )
    
    # Información del modelo
    st.sidebar.markdown("---")
    st.sidebar.subheader("📋 Información del Modelo")
    st.sidebar.info("""
    **Modelo:** Auto ARIMA  
    **Fuente:** Yahoo Finance (AAPL)  
    **Intervalo:** Diario  
    **IC:** 95%
    """)
    
    # Fecha de última actualización
    st.sidebar.markdown("---")
    st.sidebar.caption(f"🕐 Última actualización: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    
    # Botón de recarga
    if st.sidebar.button("🔄 Actualizar Datos"):
        st.cache_data.clear()
        st.rerun()
    
    # Calcular métricas
    metricas = calcular_metricas(df)
    
    # KPIs principales
    st.subheader("📊 Indicadores Clave")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            label="💰 Último Valor Histórico",
            value=f"${metricas['ultimo_valor']:.2f}"
        )
    
    with col2:
        if metricas['pronostico_7d']:
            st.metric(
                label="📅 Pronóstico 7 Días",
                value=f"${metricas['pronostico_7d']:.2f}",
                delta=f"{metricas['cambio_7d']:.2f}%"
            )
        else:
            st.metric(
                label="📅 Pronóstico 7 Días",
                value="N/A"
            )
    
    with col3:
        st.metric(
            label="📆 Pronóstico 30 Días",
            value=f"${metricas['pronostico_30d']:.2f}",
            delta=f"{metricas['cambio_30d']:.2f}%"
        )
    
    with col4:
        st.metric(
            label="📊 Promedio Pronóstico",
            value=f"${metricas['promedio_forecast']:.2f}"
        )
    
    st.markdown("---")
    
    # Gráfico principal
    fig_principal = crear_grafico_principal(df, tipo_vista)
    st.plotly_chart(fig_principal, use_container_width=True)
    
    st.markdown("---")
    
    # Análisis detallado
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📈 Análisis de Tendencia")
        
        # Determinar tendencia
        if metricas['cambio_30d'] > 2:
            tendencia = "🟢 **Alcista Fuerte**"
            color = "success"
        elif metricas['cambio_30d'] > 0:
            tendencia = "🟢 **Alcista Moderada**"
            color = "success"
        elif metricas['cambio_30d'] > -2:
            tendencia = "🟡 **Bajista Moderada**"
            color = "warning"
        else:
            tendencia = "🔴 **Bajista Fuerte**"
            color = "error"
        
        st.markdown(f"**Tendencia a 30 días:** {tendencia}")
        st.markdown(f"**Cambio esperado:** {metricas['cambio_30d']:.2f}%")
        st.markdown(f"**Volatilidad:** ${metricas['volatilidad']:.2f}")
        
        # Interpretación
        st.info(f"""
        **Interpretación:**  
        El modelo proyecta un cambio de **{metricas['cambio_30d']:.2f}%** en los próximos 30 días.
        El valor podría oscilar entre **${metricas['ultimo_valor'] - metricas['volatilidad']:.2f}** 
        y **${metricas['ultimo_valor'] + metricas['volatilidad']:.2f}** considerando la volatilidad.
        """)
    
    with col2:
        st.subheader("📋 Datos Recientes")
        
        # Mostrar tabla con pronósticos
        df_forecast = df[df['Type'] == 'Forecast'].copy()
        df_tabla = df_forecast[['Date', 'Forecast', 'Lower_CI', 'Upper_CI']].head(10)
        df_tabla.columns = ['Fecha', 'Pronóstico', 'IC Inferior', 'IC Superior']
        df_tabla['Fecha'] = df_tabla['Fecha'].dt.strftime('%Y-%m-%d')
        
        # Formatear valores
        for col in ['Pronóstico', 'IC Inferior', 'IC Superior']:
            df_tabla[col] = df_tabla[col].apply(lambda x: f"${x:.2f}")
        
        st.dataframe(df_tabla, use_container_width=True, hide_index=True)
    
    st.markdown("---")
    
    # Estadísticas adicionales
    with st.expander("📊 Ver Estadísticas Completas"):
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Histórico")
            df_hist = df[df['Type'] == 'Historical'].copy()
            st.write(df_hist['Value'].describe())
        
        with col2:
            st.subheader("Pronóstico")
            df_forecast = df[df['Type'] == 'Forecast'].copy()
            st.write(df_forecast['Forecast'].describe())
    
    # Footer
    st.markdown("---")
    st.caption("Desarrollado con ❤️ usando Streamlit | Datos de Yahoo Finance | Modelo: Auto ARIMA")


if __name__ == "__main__":
    main()
