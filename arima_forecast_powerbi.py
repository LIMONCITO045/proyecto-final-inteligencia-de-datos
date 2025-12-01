"""
Script de Pronóstico ARIMA para Power BI
Genera pronósticos de series temporales financieras y exporta a CSV para visualización
Autor: Martin
Fecha: Diciembre 2024
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

# Instalar librerías necesarias (ejecutar una sola vez)
# pip install yfinance pmdarima statsmodels

def descargar_datos_financieros(symbol='AAPL', start_date='2018-01-01'):
    """
    Descarga datos históricos de acciones usando yfinance
    
    Args:
        symbol: Símbolo de la acción (por defecto AAPL)
        start_date: Fecha de inicio para los datos históricos
    
    Returns:
        DataFrame con datos históricos
    """
    import yfinance as yf
    
    end_date = datetime.now().strftime('%Y-%m-%d')
    print(f"📊 Descargando datos de {symbol} desde {start_date} hasta {end_date}")
    
    df = yf.download(symbol, start=start_date, end=end_date, progress=False)
    df = df.reset_index()
    
    print(f"✅ Datos descargados: {len(df)} registros")
    return df


def preparar_datos_serie_temporal(df, columna_valor='Close'):
    """
    Prepara los datos para análisis de series temporales
    
    Args:
        df: DataFrame con los datos
        columna_valor: Columna a usar para pronósticos (por defecto 'Close')
    
    Returns:
        Serie temporal preparada
    """
    print(f"\n🔧 Preparando datos para pronóstico...")
    
    # Asegurarse de que la columna de fecha sea el índice
    if 'Date' in df.columns:
        df['Date'] = pd.to_datetime(df['Date'])
        df = df.set_index('Date')
    
    # Extraer la serie temporal
    serie = df[columna_valor].dropna()
    
    print(f"✅ Serie temporal preparada: {len(serie)} observaciones")
    print(f"   Rango de fechas: {serie.index.min()} a {serie.index.max()}")
    
    return serie


def entrenar_modelo_auto_arima(serie, periodos_pronostico=30):
    """
    Entrena un modelo Auto ARIMA y genera pronósticos
    
    Args:
        serie: Serie temporal para entrenar
        periodos_pronostico: Número de períodos a pronosticar
    
    Returns:
        Tupla (modelo, pronóstico_df)
    """
    from pmdarima import auto_arima
    
    print(f"\n🤖 Entrenando modelo Auto ARIMA...")
    print(f"   Esto puede tomar algunos minutos...")
    
    # Entrenar modelo Auto ARIMA
    modelo = auto_arima(
        serie,
        start_p=1, start_q=1,
        max_p=5, max_q=5,
        m=1,  # Frecuencia estacional (1 = no estacional)
        seasonal=False,
        d=None,  # Auto-detectar diferenciación
        trace=True,  # Mostrar progreso
        error_action='ignore',
        suppress_warnings=True,
        stepwise=True
    )
    
    print(f"\n✅ Modelo entrenado exitosamente")
    print(f"   Orden del modelo: {modelo.order}")
    print(f"   AIC: {modelo.aic():.2f}")
    
    # Generar pronósticos
    print(f"\n📈 Generando pronósticos para {periodos_pronostico} períodos...")
    pronostico, intervalo_confianza = modelo.predict(
        n_periods=periodos_pronostico,
        return_conf_int=True
    )
    
    # Crear fechas futuras
    ultima_fecha = serie.index[-1]
    fechas_futuras = pd.date_range(
        start=ultima_fecha + timedelta(days=1),
        periods=periodos_pronostico,
        freq='D'
    )
    
    # Crear DataFrame con pronósticos
    pronostico_df = pd.DataFrame({
        'Date': fechas_futuras,
        'Forecast': pronostico,
        'Lower_CI': intervalo_confianza[:, 0],
        'Upper_CI': intervalo_confianza[:, 1]
    })
    
    print(f"✅ Pronósticos generados")
    
    return modelo, pronostico_df


def combinar_historico_y_pronostico(df_historico, pronostico_df, columna_valor='Close'):
    """
    Combina datos históricos con pronósticos para Power BI
    
    Args:
        df_historico: DataFrame con datos históricos
        pronostico_df: DataFrame con pronósticos
        columna_valor: Columna de valores históricos
    
    Returns:
        DataFrame combinado para Power BI
    """
    print(f"\n🔗 Combinando datos históricos y pronósticos...")
    
    # Preparar datos históricos
    df_hist = df_historico.reset_index()
    df_hist = df_hist[['Date', columna_valor]].copy()
    df_hist.rename(columns={columna_valor: 'Value'}, inplace=True)
    df_hist['Type'] = 'Historical'
    df_hist['Forecast'] = np.nan
    df_hist['Lower_CI'] = np.nan
    df_hist['Upper_CI'] = np.nan
    
    # Preparar pronósticos
    df_forecast = pronostico_df.copy()
    df_forecast['Value'] = np.nan
    df_forecast['Type'] = 'Forecast'
    df_forecast.rename(columns={'Forecast': 'Forecast_Value'}, inplace=True)
    
    # Ajustar columnas para que coincidan
    df_forecast_final = pd.DataFrame({
        'Date': df_forecast['Date'],
        'Value': df_forecast['Value'],
        'Type': df_forecast['Type'],
        'Forecast': df_forecast['Forecast_Value'],
        'Lower_CI': df_forecast['Lower_CI'],
        'Upper_CI': df_forecast['Upper_CI']
    })
    
    # Combinar
    df_combined = pd.concat([df_hist, df_forecast_final], ignore_index=True)
    df_combined['Date'] = pd.to_datetime(df_combined['Date'])
    df_combined = df_combined.sort_values('Date')
    
    print(f"✅ Datos combinados: {len(df_combined)} registros totales")
    print(f"   - Históricos: {len(df_hist)}")
    print(f"   - Pronósticos: {len(df_forecast_final)}")
    
    return df_combined


def exportar_a_csv(df, nombre_archivo='forecast_powerbi.csv'):
    """
    Exporta el DataFrame a CSV para Power BI
    
    Args:
        df: DataFrame a exportar
        nombre_archivo: Nombre del archivo CSV
    """
    print(f"\n💾 Exportando datos a {nombre_archivo}...")
    
    df.to_csv(nombre_archivo, index=False, encoding='utf-8')
    
    print(f"✅ Archivo exportado exitosamente")
    print(f"   Ubicación: {nombre_archivo}")
    print(f"   Tamaño: {len(df)} filas x {len(df.columns)} columnas")


def main():
    """
    Función principal que ejecuta todo el pipeline
    """
    print("="*60)
    print("🚀 PIPELINE DE PRONÓSTICO ARIMA PARA POWER BI")
    print("="*60)
    
    # 1. Descargar datos
    df_datos = descargar_datos_financieros(
        symbol='AAPL',
        start_date='2020-01-01'
    )
    
    # 2. Preparar serie temporal
    serie_temporal = preparar_datos_serie_temporal(df_datos, columna_valor='Close')
    
    # 3. Entrenar modelo y generar pronósticos
    modelo, pronostico_df = entrenar_modelo_auto_arima(
        serie_temporal,
        periodos_pronostico=30  # Pronosticar 30 días
    )
    
    # 4. Combinar histórico y pronóstico
    df_final = combinar_historico_y_pronostico(
        df_datos,
        pronostico_df,
        columna_valor='Close'
    )
    
    # 5. Exportar a CSV
    exportar_a_csv(df_final, 'forecast_powerbi.csv')
    
    # Mostrar resumen
    print("\n" + "="*60)
    print("📊 RESUMEN DE RESULTADOS")
    print("="*60)
    print(f"Modelo ARIMA: {modelo.order}")
    print(f"AIC: {modelo.aic():.2f}")
    print(f"\nÚltimos 5 valores históricos:")
    print(serie_temporal.tail())
    print(f"\nPrimeros 5 pronósticos:")
    print(pronostico_df.head())
    print("\n✨ ¡Pipeline completado exitosamente!")
    print("="*60)


if __name__ == "__main__":
    main()
