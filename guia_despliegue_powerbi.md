# 📊 Guía Completa de Despliegue - Dashboard Power BI con Pronósticos ARIMA

**Proyecto:** Sistema de Pronósticos Financieros  
**Presentación:** Martes 2 de Diciembre, 7:00 AM  
**Autor:** Martin

---

## 📋 Tabla de Contenidos

1. [Preparación del Entorno](#1-preparación-del-entorno)
2. [Ejecución del Modelo ARIMA](#2-ejecución-del-modelo-arima)
3. [Integración con Power BI](#3-integración-con-power-bi)
4. [Opciones de Despliegue Web](#4-opciones-de-despliegue-web)
5. [Grabación del Video Demo](#5-grabación-del-video-demo)
6. [Checklist de Presentación](#6-checklist-de-presentación)

---

## 1. Preparación del Entorno

### 1.1 Requisitos del Sistema

```bash
# Instalar Python 3.8 o superior
python --version

# Instalar librerías necesarias
pip install pandas numpy yfinance pmdarima statsmodels matplotlib seaborn
```

### 1.2 Estructura de Archivos

```
proyecto-pronosticos/
├── arima_forecast_powerbi.py    # Script de pronósticos
├── forecast_powerbi.csv         # Datos exportados
├── Fase_prototipado_final.pbix  # Dashboard Power BI
├── requirements.txt             # Dependencias
└── docs/
    └── guia_despliegue.md       # Esta guía
```

### 1.3 Crear requirements.txt

```txt
pandas>=2.0.0
numpy>=1.24.0
yfinance>=0.2.0
pmdarima>=2.0.0
statsmodels>=0.14.0
matplotlib>=3.7.0
seaborn>=0.12.0
```

---

## 2. Ejecución del Modelo ARIMA

### 2.1 Ejecutar el Script Principal

```bash
# Opción 1: Ejecutar directamente
python arima_forecast_powerbi.py

# Opción 2: Ejecutar con output detallado
python arima_forecast_powerbi.py > log_ejecucion.txt 2>&1
```

### 2.2 Verificar la Salida

El script generará:
- ✅ `forecast_powerbi.csv` - Archivo con datos históricos y pronósticos
- ✅ Logs en consola mostrando el progreso
- ✅ Métricas del modelo (AIC, orden ARIMA)

### 2.3 Estructura del CSV Generado

| Columna    | Descripción                              | Tipo      |
|------------|------------------------------------------|-----------|
| Date       | Fecha de la observación/pronóstico       | DateTime  |
| Value      | Valor histórico real (nulo para forecast)| Float     |
| Type       | 'Historical' o 'Forecast'                | String    |
| Forecast   | Valor pronosticado (nulo para histórico) | Float     |
| Lower_CI   | Límite inferior intervalo de confianza   | Float     |
| Upper_CI   | Límite superior intervalo de confianza   | Float     |

---

## 3. Integración con Power BI

### 3.1 Cargar Datos en Power BI

#### Opción A: Desde Archivo CSV
1. Abrir `Fase_prototipado_final.pbix`
2. Ir a **Inicio** → **Obtener datos** → **Texto/CSV**
3. Seleccionar `forecast_powerbi.csv`
4. Clic en **Transformar datos**
5. Verificar tipos de datos:
   - Date → Fecha
   - Value, Forecast, Lower_CI, Upper_CI → Decimal
   - Type → Texto

#### Opción B: Desde Python (Recomendado para actualización automática)
1. **Inicio** → **Obtener datos** → **Más** → **Otro** → **Script de Python**
2. Pegar el siguiente código:

```python
import pandas as pd
import sys

# Ejecutar el script de pronósticos
exec(open('arima_forecast_powerbi.py').read())

# Cargar los datos generados
df = pd.read_csv('forecast_powerbi.csv')
```

3. Clic en **Aceptar**
4. Seleccionar la tabla `df`

### 3.2 Crear Visualizaciones

#### Gráfico de Líneas con Pronóstico
1. **Visualizaciones** → **Gráfico de líneas**
2. Configurar:
   - **Eje X:** Date
   - **Eje Y:** Value, Forecast
   - **Leyenda:** Type
3. Formato:
   - Línea histórica: Azul sólido
   - Línea pronóstico: Rojo punteado
   - Área de confianza: Gris sombreado

#### KPIs Principales
1. **Último valor histórico**
   ```DAX
   Ultimo_Valor = 
   CALCULATE(
       MAX('Datos'[Value]),
       'Datos'[Type] = "Historical"
   )
   ```

2. **Pronóstico promedio**
   ```DAX
   Pronostico_Promedio = 
   CALCULATE(
       AVERAGE('Datos'[Forecast]),
       'Datos'[Type] = "Forecast"
   )
   ```

3. **Tendencia**
   ```DAX
   Tendencia = 
   VAR UltimoHistorico = [Ultimo_Valor]
   VAR PronosticoPromedio = [Pronostico_Promedio]
   RETURN
   IF(PronosticoPromedio > UltimoHistorico, "📈 Alcista", "📉 Bajista")
   ```

#### Tabla de Métricas
| Métrica                    | Valor          |
|----------------------------|----------------|
| Último valor histórico     | $XXX.XX        |
| Pronóstico 7 días          | $XXX.XX        |
| Pronóstico 30 días         | $XXX.XX        |
| Intervalo de confianza     | ±$XX.XX        |
| Modelo utilizado           | ARIMA(p,d,q)   |
| AIC del modelo             | XXX.XX         |

### 3.3 Configurar Actualización Automática

#### Para Actualización Manual:
1. **Inicio** → **Actualizar**

#### Para Actualización Programada (Power BI Service):
1. Publicar el informe en Power BI Service
2. Configurar **Gateway** si es necesario
3. **Configuración** → **Programar actualización**
4. Establecer frecuencia (diaria recomendada)

---

## 4. Opciones de Despliegue Web

### 4.1 Power BI Service (Recomendado)

#### Ventajas:
✅ Oficial de Microsoft  
✅ Integración nativa con Power BI Desktop  
✅ Seguridad empresarial  
✅ Acceso desde cualquier dispositivo  

#### Pasos:
1. **Publicar desde Power BI Desktop**
   - Archivo → Publicar → Publicar en Power BI
   - Seleccionar área de trabajo

2. **Configurar permisos**
   - Ir a PowerBI.com
   - Seleccionar el informe
   - **Compartir** → Agregar usuarios/grupos

3. **Obtener enlace de acceso**
   - **Archivo** → **Insertar** → **Sitio web público**
   - Copiar URL/iframe code

4. **Resultado:** 
   ```
   URL: https://app.powerbi.com/view?r=XXXXX
   ```

### 4.2 Power BI Embedded

Para aplicaciones web personalizadas:

```javascript
// Ejemplo de embed en HTML
<iframe 
    width="800" 
    height="600" 
    src="https://app.powerbi.com/view?r=XXXXX" 
    frameborder="0" 
    allowFullScreen="true">
</iframe>
```

### 4.3 Alternativa: Export to Web + Hosting

Si necesitas hosting propio:

1. **Exportar a PDF/Image (Estático)**
   ```
   Archivo → Exportar → PDF
   ```

2. **Crear Web Simple con Python Flask**
   ```python
   # app.py
   from flask import Flask, render_template
   app = Flask(__name__)

   @app.route('/')
   def dashboard():
       return render_template('dashboard.html')

   if __name__ == '__main__':
       app.run(host='0.0.0.0', port=5000)
   ```

3. **Deploy en servicios gratuitos:**
   - **Render.com** (Fácil, gratis)
   - **Railway.app** (Similar a tu experiencia con n8n)
   - **PythonAnywhere** (Específico para Python)

### 4.4 Opción: Dashboard con Streamlit (Alternativa Interactiva)

Si quieres algo más personalizable:

```python
# dashboard_streamlit.py
import streamlit as st
import pandas as pd
import plotly.graph_objects as go

st.title("📊 Dashboard de Pronósticos Financieros")

# Cargar datos
df = pd.read_csv('forecast_powerbi.csv')
df['Date'] = pd.to_datetime(df['Date'])

# Filtros
st.sidebar.header("Filtros")
tipo_vista = st.sidebar.selectbox("Vista", ["Completa", "Solo Histórico", "Solo Pronóstico"])

# Gráfico
fig = go.Figure()

if tipo_vista in ["Completa", "Solo Histórico"]:
    df_hist = df[df['Type'] == 'Historical']
    fig.add_trace(go.Scatter(
        x=df_hist['Date'], 
        y=df_hist['Value'],
        name='Histórico',
        line=dict(color='blue')
    ))

if tipo_vista in ["Completa", "Solo Pronóstico"]:
    df_forecast = df[df['Type'] == 'Forecast']
    fig.add_trace(go.Scatter(
        x=df_forecast['Date'], 
        y=df_forecast['Forecast'],
        name='Pronóstico',
        line=dict(color='red', dash='dash')
    ))
    
    # Intervalo de confianza
    fig.add_trace(go.Scatter(
        x=df_forecast['Date'],
        y=df_forecast['Upper_CI'],
        fill=None,
        mode='lines',
        line_color='rgba(255,0,0,0)',
        showlegend=False
    ))
    fig.add_trace(go.Scatter(
        x=df_forecast['Date'],
        y=df_forecast['Lower_CI'],
        fill='tonexty',
        mode='lines',
        line_color='rgba(255,0,0,0)',
        name='IC 95%',
        fillcolor='rgba(255,0,0,0.2)'
    ))

st.plotly_chart(fig, use_container_width=True)

# KPIs
col1, col2, col3 = st.columns(3)
with col1:
    st.metric("Último Valor", f"${df[df['Type']=='Historical']['Value'].iloc[-1]:.2f}")
with col2:
    st.metric("Pronóstico 7d", f"${df[df['Type']=='Forecast']['Forecast'].iloc[6]:.2f}")
with col3:
    st.metric("Pronóstico 30d", f"${df[df['Type']=='Forecast']['Forecast'].iloc[-1]:.2f}")
```

**Deploy Streamlit:**
```bash
# Crear cuenta en Streamlit Cloud (gratis)
# Conectar con GitHub
# Deploy automático desde repositorio
```

---

## 5. Grabación del Video Demo

### 5.1 Estructura del Video (Máx. 5 minutos)

**Minuto 0-1: Introducción**
- Presentar el proyecto
- Objetivo: Pronósticos financieros con ARIMA
- Tecnologías utilizadas

**Minuto 1-2: Demostración del Modelo**
- Mostrar ejecución del script Python
- Explicar brevemente ARIMA
- Mostrar métricas del modelo (AIC, orden)

**Minuto 2-4: Dashboard en Power BI**
- Navegación por el dashboard
- Explicar visualizaciones
- Mostrar KPIs principales
- Demostrar interactividad (filtros, tooltips)

**Minuto 4-5: Despliegue Web**
- Mostrar acceso desde navegador
- Demostrar acceso desde diferentes dispositivos (opcional)
- Conclusiones y siguientes pasos

### 5.2 Herramientas de Grabación

**Para Windows:**
- **OBS Studio** (gratis, profesional)
- **Loom** (fácil, tiene marca de agua gratis)
- **Grabadora de Windows** (Windows + G)

**Para Mac:**
- **QuickTime Player**
- **OBS Studio**
- **Loom**

### 5.3 Checklist Pre-Grabación

- [ ] Cerrar pestañas/aplicaciones innecesarias
- [ ] Modo "No molestar" activado
- [ ] Resolución de pantalla 1920x1080
- [ ] Audio del micrófono funcionando
- [ ] Script/guion preparado
- [ ] Dashboard Power BI cargado
- [ ] Enlace web funcionando
- [ ] Datos actualizados

### 5.4 Script de Narración Sugerido

```
"Buen día, soy [Tu Nombre] y les presento mi proyecto de pronósticos financieros 
utilizando modelos ARIMA integrados con Power BI.

El objetivo de este proyecto es predecir valores futuros de activos financieros 
utilizando análisis de series temporales, específicamente el modelo Auto ARIMA, 
que automáticamente selecciona los mejores parámetros.

[Mostrar ejecución del script]
Como pueden ver, el script descarga datos históricos, entrena el modelo, y genera 
pronósticos para los próximos 30 días. El modelo seleccionado es ARIMA(X,Y,Z) 
con un AIC de XXX.

[Mostrar Power BI]
Estos datos se integran en Power BI donde podemos visualizar tanto los valores 
históricos en azul, como los pronósticos en rojo con su intervalo de confianza.

Los KPIs principales muestran el último valor histórico, los pronósticos a 7 y 
30 días, y la tendencia general.

[Mostrar despliegue web]
Finalmente, el dashboard está desplegado en Power BI Service, accesible desde 
cualquier navegador mediante este enlace, permitiendo análisis en tiempo real 
desde cualquier dispositivo.

Gracias por su atención."
```

---

## 6. Checklist de Presentación

### Día Antes (Lunes 1 de Diciembre)

- [ ] **Ejecutar el modelo ARIMA**
  - [ ] Verificar que los datos se descarguen correctamente
  - [ ] Confirmar que forecast_powerbi.csv se genera
  - [ ] Revisar métricas del modelo

- [ ] **Actualizar Power BI**
  - [ ] Cargar nuevos datos
  - [ ] Verificar todas las visualizaciones
  - [ ] Probar interactividad

- [ ] **Despliegue Web**
  - [ ] Publicar en Power BI Service
  - [ ] Probar enlace de acceso
  - [ ] Verificar en diferentes navegadores
  - [ ] Probar en móvil (opcional)

- [ ] **Video Demo**
  - [ ] Grabar video completo
  - [ ] Revisar audio y video
  - [ ] Editar si es necesario
  - [ ] Subir a plataforma (YouTube, Drive, etc.)

- [ ] **Documentación**
  - [ ] Preparar presentación PPT (opcional)
  - [ ] Tener README.md actualizado
  - [ ] Preparar respuestas a preguntas frecuentes

### Mañana de la Presentación (Martes 2 de Diciembre, antes de 7:00 AM)

- [ ] **Verificaciones Técnicas** (6:30 AM)
  - [ ] Conexión a internet estable
  - [ ] Dashboard accesible vía web
  - [ ] Video cargado y reproducible
  - [ ] Backup local del PBIX
  - [ ] Backup del CSV

- [ ] **Preparación Personal** (6:45 AM)
  - [ ] Revisar notas/script
  - [ ] Probar micrófono/cámara
  - [ ] Cerrar aplicaciones innecesarias
  - [ ] Agua cerca :)

### Durante la Presentación (7:00 AM)

- [ ] **Introducción** (1 min)
  - Saludar y presentarse
  - Contexto del proyecto
  - Objetivos

- [ ] **Demostración Técnica** (2-3 min)
  - Mostrar modelo ARIMA (brevemente)
  - Navegar dashboard Power BI
  - Explicar visualizaciones clave
  - Mostrar acceso web

- [ ] **Video Demo** (Si aplica, 3-5 min)
  - Reproducir video grabado
  - Estar listo para pausar y explicar

- [ ] **Cierre** (1 min)
  - Conclusiones
  - Limitaciones y mejoras futuras
  - Agradecer y abrir a preguntas

---

## 7. Preguntas Frecuentes (FAQ)

### ¿Qué es ARIMA?
**R:** AutoRegressive Integrated Moving Average - modelo estadístico para series temporales que combina:
- **AR (p):** Autoregresión (valores pasados)
- **I (d):** Integración (diferenciación para estacionariedad)
- **MA (q):** Media móvil (errores pasados)

### ¿Por qué Auto ARIMA?
**R:** Selecciona automáticamente los mejores parámetros (p, d, q) usando criterios como AIC, evitando configuración manual.

### ¿Cómo se actualiza el dashboard?
**R:** 
- **Manual:** Ejecutar script + actualizar en Power BI
- **Automático:** Power BI Service con actualización programada

### ¿Qué hacer si el modelo falla?
**R:** 
1. Verificar conexión a internet (para descargar datos)
2. Revisar formato de fechas
3. Aumentar datos históricos (mín. 50 observaciones)
4. Revisar logs de error

### ¿Se puede usar con otros datos?
**R:** Sí, modificar la función `descargar_datos_financieros()` o proporcionar CSV propio.

### ¿Cuánto tiempo toma entrenar el modelo?
**R:** Típicamente 1-3 minutos dependiendo del tamaño de datos y recursos del sistema.

---

## 8. Recursos Adicionales

### Documentación Oficial
- [Power BI Documentation](https://docs.microsoft.com/power-bi/)
- [pmdarima Documentation](http://alkaline-ml.com/pmdarima/)
- [statsmodels ARIMA](https://www.statsmodels.org/stable/generated/statsmodels.tsa.arima.model.ARIMA.html)

### Tutoriales Recomendados
- [DataSchool: Sharing Dashboard Strategies](https://dataschool.com/how-to-design-a-dashboard/sharing-the-dashboard-distribution-strategies/)
- [Time Series Forecasting with Python](https://www.machinelearningplus.com/time-series/arima-model-time-series-forecasting-python/)

### Comunidades
- [Power BI Community](https://community.powerbi.com/)
- [Stack Overflow - Time Series Tag](https://stackoverflow.com/questions/tagged/time-series)

---

## 9. Contacto y Soporte

**Autor:** Martin  
**Proyecto:** Dashboard Pronósticos ARIMA + Power BI  
**Fecha:** Diciembre 2024

Para consultas o problemas durante la implementación, documentar en:
- Logs del script Python
- Capturas de pantalla de errores
- Versiones de librerías utilizadas

---

## ✨ ¡Buena suerte en tu presentación del martes 2 de diciembre! ✨

Recuerda:
- Practicar al menos 2 veces completas
- Tener plan B (backup local)
- Llegar 15 minutos antes
- Respirar profundo y confiar en tu preparación

**¡Éxito!** 🚀📊
