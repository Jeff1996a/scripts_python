#!/usr/bin/env python
# coding: utf-8

# In[1]:


import pandas as pd


# In[2]:


# DEFINE LOS LÍMITES PARA CALCULAR EL AQI DEL MONOXIDO DE CARBONO
co_breakpoints = [
    (0.0, 4.4, 0, 50),
    (4.5, 9.4, 51, 100),
    (9.5, 12.4, 101, 150),
    (12.5, 15.4, 151, 200),
    (15.5, 30.4, 201, 300),
]

# FUNCION PARA CALCULAR EL AQI DEL MONOXIDO DE CARBONO EN PPM
def calculate_co_aqi(co_ppm):
    if pd.isna(co_ppm):
        return None

    for c_lo, c_hi, i_lo, i_hi in co_breakpoints:
        if c_lo <= co_ppm <= c_hi:
            return ((i_hi - i_lo) / (c_hi - c_lo)) * (co_ppm - c_lo) + i_lo

    return None
    


# In[3]:


# FUNCIÓN PARA ESTABLECER LA CATEGORÍA DE CADA AQI CALCULADO
def aqi_category(aqi):
    if aqi <= 50:
        return "Bueno"
    elif aqi <= 100:
        return "Moderado"
    elif aqi <= 150:
        return "No saludable para grupos sensibles"
    elif aqi <= 200:
        return "No saludable"
    elif aqi <= 300:
        return "Muy poco saludable"
    else:
        return "Peligrosa"


# In[10]:


#FUNCIÓN PARA PROCESAR LOS DATOS DEL MONOXIDO DE CARBONO CO 
def procesar_co ():
    # LEER EL EXCEL CO_Cotocollao.xlsx
    df_co = pd.read_excel("datos_entrenamiento/CO_Cotocollao.xlsx")

    #ELIMINAR LAS FILAS CON VALORES NAN
    df_co = df_co.dropna(subset=["COTOCOLLAO"])

    # CONVERTIR MG/M3 A PPM PARA PODER CALCULAR EL AQI
    MW_CO = 28.01
    df_co.loc[:,"CO_ppm"] = df_co.loc[:,"COTOCOLLAO"] * (24.45 / MW_CO)

    # CALCULAR EL AQI PARA CADA VALOR DE MUESTRA
    df_co.loc[:,"CO_AQI"] = df_co.loc[:,"CO_ppm"].apply(calculate_co_aqi).round(0)

    # ESTABLECER UNA CATEGORIA PARA CADA AQI CALCULADO E IMPROME EL DATASET PROCESADO
    df_co.loc[:,"Categoria_CO"] = df_co.loc[:,"CO_AQI"].apply(aqi_category)

    # EXPORTAR E IMPRIMIR EL DATASET PRCOESADO
    df_co.to_excel("datos_procesados/datosProcesadosCO.xlsx", index=False)
    print("SE HA PROCESADO EL DATASET CORRECTAMENTE!!")
    print(df_co)


