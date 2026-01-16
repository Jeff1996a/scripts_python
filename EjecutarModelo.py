#!/usr/bin/env python
# coding: utf-8

# In[9]:


# IMPORTAR LIBRERIAS NECESARIAS PARA REALIZAR EL MODELO DE ENTRENAMIENTO RANDOM FOREST
import  pandas as pd
import graphviz
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report
from sklearn.metrics import accuracy_score
from sklearn.metrics import confusion_matrix
from sklearn.preprocessing import LabelEncoder
from sklearn.tree import export_graphviz
from sklearn.tree import plot_tree
from utils.ProcesarDatosCO import procesar_co
from utils.ProcesarDatosNO2 import procesar_no2
from utils.ProcesarDatosO3 import procesar_o3
from utils.ProcesarDatosSO2 import procesar_so2
from utils.ProcesarDatosPM25 import procesar_pm25
# In[10]:


# EJECUTAR EL PROCESAMIENTO DE LOS DATOS DE ENTRENAMIENTO PARA EL MONOXIDO DE CARBONO
#get_ipython().run_line_magic('run', 'utils/ProcesarDatosCO.ipynb')
procesar_co()

# In[11]:


#LEER EL DATAFRAME PROCESADO PARA EL MONOXIDO DE CARBONO
df_co = pd.read_excel("datos_procesados/datosProcesadosCO.xlsx")
df_co = df_co.drop(columns=["COTOCOLLAO"]) # ELIMINAR LA COLUMNA COTOCOLLAO
df_co


# In[13]:


# EJECUTAR EL PROCESAMIENTO DE LOS DATOS DE ENTRENAMIENTO PARA EL DIOXIDO DE NITROGENO
#get_ipython().run_line_magic('run', 'utils/ProcesarDatosNO2.ipynb')
procesar_no2()

# In[14]:


#LEER EL DATAFRAME PROCESADO PARA EL DIOXIDO DE NITROGENO
df_no2 = pd.read_excel("datos_procesados/datosProcesadosNO2.xlsx")
df_no2 = df_no2.drop(columns=["COTOCOLLAO"]) # ELIMINAR LA COLUMNA COTOCOLLAO
df_no2


# In[15]:


# EJECUTAR EL PROCESAMIENTO DE LOS DATOS DE ENTRENAMIENTO PARA EL OZONO
#get_ipython().run_line_magic('run', 'utils/ProcesarDatosO3.ipynb')
procesar_o3()

# In[16]:


#LEER EL DATAFRAME PROCESADO PARA EL OZONO
df_o3 = pd.read_excel("datos_procesados/datosProcesadosO3.xlsx")
df_o3 = df_o3.drop(columns=["COTOCOLLAO"]) # ELIMINAR LA COLUMNA COTOCOLLAO
# RENOMBRAR LA COLUMNA POR FECHA
df_o3.rename(columns={
    "Fecha": "FECHA",
}, inplace=True)

df_o3


# In[17]:


# EJECUTAR EL PROCESAMIENTO DE LOS DATOS DE ENTRENAMIENTO PARA EL DIOXIDO DE AZUFRE
#get_ipython().run_line_magic('run', 'utils/ProcesarDatosSO2.ipynb')
procesar_so2()

# In[18]:


#LEER EL DATAFRAME PROCESADO PARA EL DIOXIDO DE AZUFRE
df_so2 = pd.read_excel("datos_procesados/datosProcesadosSO2.xlsx")
df_so2 = df_so2.drop(columns=["COTOCOLLAO"]) # ELIMINAR LA COLUMNA COTOCOLLAO
# RENOMBRAR LA COLUMNA POR FECHA
df_so2.rename(columns={
    "Fecha": "FECHA",
}, inplace=True)

df_so2


# In[19]:


# EJECUTAR EL PROCESAMIENTO DE LOS DATOS DE ENTRENAMIENTO PARA EL DIOXIDO DE NITROGENO
#get_ipython().run_line_magic('run', 'utils/ProcesarDatosPM25.ipynb')
procesar_pm25()


# In[20]:


#LEER EL DATAFRAME PROCESADO PARA PM25
df_pm25 = pd.read_excel("datos_procesados/datosProcesadosPM25.xlsx")
df_pm25


# In[21]:


# UNIR LOS DATAFRAMES CON IGUAL FECHGA
training_df = pd.merge(df_co, df_no2, on='FECHA', how='inner')
training_df = pd.merge(training_df, df_o3, on='FECHA', how='inner')
training_df = pd.merge(training_df, df_so2, on='FECHA', how='inner')
training_df = pd.merge(training_df, df_pm25, on='FECHA', how='inner')
training_df


# In[23]:


#ELIMINAMOS LAS FILAS CON VALORES NAN
training_df = training_df.dropna()
training_df


# In[24]:


print(training_df.columns)
print(training_df.dtypes)


# In[25]:


training_df = training_df.loc[:, ~training_df.columns.duplicated()]
training_df = training_df.drop(columns=['CO_ppm', 'NO2_ppb','O3_ppb', 'SO2_ppb','PM25 ug/m3'])
training_df


# In[26]:


# CALCULAR EL AQI OVERALL MÁXIMO DE UN DATO DE MUESTRA
aqi_cols = ['CO_AQI', 'NO2_AQI', 'O3_AQI', 'SO2_AQI', 'PM25_AQI']

training_df['AQI_OVERALL'] = training_df[aqi_cols].max(axis=1)

# FUNCIÓN PARA CALCULAR LA CATEGORÍA DEL AQI OVERALL
def aqi_category(aqi):
    if aqi <= 50:
        return 'Bueno'
    elif aqi <= 100:
        return 'Moderado'
    elif aqi <= 150:
        return 'No saludable para grupos sensibles'
    elif aqi <= 200:
        return 'No saludable'
    elif aqi <= 300:
        return 'Muy poco saludable'
    else:
        return 'Peligrosa'

training_df['AQI_CATEGORY'] = training_df['AQI_OVERALL'].apply(aqi_category)


training_df


# In[27]:


#IMPRIMIR EL ESTADO GENERAL Y UN RESUMEN DEL DATAFRAMAE CONSOLIDADO
print("ESTADO GENERAL DEL DATAFRAME")
print(training_df.info())
print("RESUMEN DEL DATAFRAME")
print(training_df.describe())


# In[103]:


# SELECCIONAR EL AÑO, MES Y DIA DE CADA MUESTRA PARA EL MODELO DE ENTRENAMIENTO
training_df["Anio"] = training_df["FECHA"].dt.year
training_df["Mes"] = training_df["FECHA"].dt.month
training_df["Dia"] = training_df["FECHA"].dt.day
training_df["Hora"] = training_df["FECHA"].dt.hour

training_df


# In[80]:


df_filtered = training_df[training_df["Anio"] >= 2018]


# In[81]:


# GRAFICAR LOS DATOS AQI OVERALL VS FECHA CON LÍMITES SALUDABLES
plt.figure(figsize=(14,6))
plt.plot(df_filtered["FECHA"], df_filtered["AQI_OVERALL"])

plt.axhline(50)
plt.axhline(100)
plt.axhline(150)
plt.axhline(200)
plt.axhline(300)

plt.xlabel("FECHA")
plt.ylabel("AQI OVERAL")
plt.title("AQI POR FECHA")
plt.show()


# In[72]:


# GRÁFICO DE CAJAS AQI OVERALL VS MES
plt.figure(figsize=(12,6))
training_df.boxplot(column="AQI_OVERALL", by="Mes")

plt.xlabel("MES")
plt.ylabel("AQI Overall")
plt.title("DISTRIBUCIÓN MENSUAL AQI OVERALL")
plt.suptitle("")  # elimina título automático
plt.show()


# In[89]:


# HISTOGRAMA PARA CADA CONTAMINANTE
pollutants = {
    "PM25_AQI": "PM2.5",
    "NO2_AQI": "NO₂",
    "O3_AQI": "O₃",
    "SO2_AQI": "SO₂",
    "CO_AQI": "CO",
    "AQI_OVERALL": "OVERALL AQI"
}

plt.figure(figsize=(14,8))

for i, (col, label) in enumerate(pollutants.items(), 1):
    if col in training_df.columns:
        plt.subplot(2, 3, i)
        plt.hist(training_df[col], bins=30)
        plt.xlabel(label)
        plt.ylabel("Frequency")
        plt.title(f"Histograma de {label}")

plt.tight_layout()
plt.show()


# In[92]:


# GRAFICAR LA MATRIZ DE CORRELACIÓN DE CADA CONTAMINANTE
pollutants = ["PM25_AQI", "CO_AQI", "NO2_AQI", "SO2_AQI", "O3_AQI", "AQI_OVERALL"]

plt.figure(figsize=(8,6))
sns.heatmap(training_df[pollutants].corr(), annot=True, cmap="coolwarm")
plt.title("Correlation Between Pollutants and AQI")
plt.show()


# In[98]:


# GRAFICAR LA CALIDAD DEL AIRE USANDO EL AQI OVERALL POR HORA DEL DÍA
hourly_mean = training_df.groupby("Hora")["AQI_OVERALL"].mean()

plt.figure(figsize=(8,5))
plt.plot(hourly_mean.index, hourly_mean.values)
plt.xlabel("HORA DEL DÍA")
plt.ylabel("AQI OVERALL")
plt.title("AQI OVERALL POR HORA (EFECTO DEL TRÁFICO)")
plt.show()


# In[144]:


# SELECCIONA EL AQI DE CADA DATASET COMO ENTRADA X PARA EL MODELO DE ENTRENAMIENTO
X = training_df[["PM25_AQI","CO_AQI", "NO2_AQI", "SO2_AQI","O3_AQI", "Anio", "Mes", "Dia", "Hora"]]

# ESTABLECE LA VARIABLE DE SALIDA
y = training_df['AQI_CATEGORY']


# In[145]:


# CODIFICAR LA VARIABLE DE SALIDA (FEATURE ENGINERING)
le = LabelEncoder()
y_encoded = le.fit_transform(y)
y_encoded


# In[146]:


# DIVIDIR EL DATASET  DATOS DE ENTRENAMIENTO Y PRUEBA
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y_encoded,
    test_size=0.2, 
    random_state=42,
    stratify=y_encoded
)


# In[147]:


rf = RandomForestClassifier(
    n_estimators=200, # DEFINE EL NÚMERO DE ARBOLES A GENERAR
    max_depth=3, # DEFINE EL TAMAÑO MÁXIMO DE CADA ÁRBOL
    random_state=42,
    n_jobs=-1
)

rf.fit(X_train, y_train)


# In[148]:


y_pred = rf.predict(X_test)


# In[149]:


decision_tree = rf.estimators_[0]   # first tree


# In[127]:


plt.figure(figsize=(20, 10))
plot_tree(
    decision_tree,
    feature_names=list(X.columns),
    class_names=list(le.classes_),
    filled=True,
)
plt.show()


# In[128]:


# DECODIFICAR LOS DATOS CODIFICADOS USANDO FEATURE ENGINERING
y_pred_labels = le.inverse_transform(y_pred)
y_test_labels = le.inverse_transform(y_test)


# In[129]:


#training_df.rename(columns={training_df.columns[0]: "FECHA"}, inplace=True)
#training_df.rename(columns={"Unnamed: 0": "FECHA"}, inplace=True)
print(training_df.describe)


# In[130]:


class_names = [
    "Bueno",
    "Moderado",
    "NSGS",
    "No saludable",
    "Muy poco saludable",
    "Peligrosa"
]


# In[150]:


print(classification_report(y_test, y_pred))


# In[100]:


def plot_confusion_matrix(model, X_test, y_test, title, class_names):
    cm = confusion_matrix(y_test, model.predict(X_test))

    plt.figure(figsize=(6, 5))
    sns.heatmap(
        cm,
        annot=True,
        fmt="d",
        cmap="Blues",
        xticklabels=class_names,
        yticklabels=class_names
    )
    plt.xlabel("PREDICCIONES")
    plt.ylabel("VALORES REALES")
    plt.title(title)
    plt.tight_layout()
    plt.show()


# In[151]:


# GRAFICAR LA MATRIZ DE CONFUSIÓN 
plot_confusion_matrix(rf, X_test, y_test, "GRÁFICO DE CONFUSION", class_names)


# In[138]:


new_data = pd.DataFrame({
    "FECHA": ["2026-01-07 15:00:00"],
    "CO_AQI":[20],
    "Categoria_CO": ["Bueno"],
    "NO2_AQI": [11],
    "Categoria_NO2": ["No saludable"],
    "O3_AQI": [12],
    "Categoria_O3": ["No Saludable"],
    "SO2_AQI": [44],
    "Categoria_SO2": ["Bueno"],
    "PM25_AQI": [24],
    "Categoria_PM25": ["Bueno"]
})

new_data['FECHA'] = pd.to_datetime(new_data['FECHA'])

new_data["Anio"] = new_data["FECHA"].dt.year
new_data["Mes"] = new_data["FECHA"].dt.month
new_data["Dia"] = new_data["FECHA"].dt.day
new_data["Hora"] = new_data["FECHA"].dt.hour

new_data


# In[139]:


print(new_data.dtypes)


# In[83]:


print("Predicted classes:")
for y in y_pred:
 print(y)


# In[124]:


#PROBAMOS EL MODELO
new_data2 = pd.DataFrame({
    "FECHA": ["2026-09-07 16:00:00"],
    "CO_AQI":[120],
    "Categoria_CO": ["Bueno"],
    "NO2_AQI": [11],
    "Categoria_NO2": ["No saludable"],
    "O3_AQI": [12],
    "Categoria_O3": ["No Saludable"],
    "SO2_AQI": [44],
    "Categoria_SO2": ["Bueno"],
    "PM25_AQI": [100],
    "Categoria_PM25": ["Bueno"]
})

new_data2['FECHA'] = pd.to_datetime(new_data2['FECHA'])

new_data2["Anio"] = new_data2["FECHA"].dt.year
new_data2["Mes"] = new_data2["FECHA"].dt.month
new_data2["Dia"] = new_data2["FECHA"].dt.day
new_data2["Hora"] = new_data2["FECHA"].dt.hour

new_data2


# In[134]:


#PROBAMOS EL MODELO
new_data3 = pd.DataFrame({
    "FECHA": ["2026-10-07 16:00:00"],
    "CO_AQI":[100],
    "Categoria_CO": ["Bueno"],
    "NO2_AQI": [110],
    "Categoria_NO2": ["No saludable"],
    "O3_AQI": [120],
    "Categoria_O3": ["No Saludable"],
    "SO2_AQI": [44],
    "Categoria_SO2": ["Bueno"],
    "PM25_AQI": [230],
    "Categoria_PM25": ["Bueno"]
})

new_data3['FECHA'] = pd.to_datetime(new_data3['FECHA'])

new_data3["Anio"] = new_data3["FECHA"].dt.year
new_data3["Mes"] = new_data3["FECHA"].dt.month
new_data3["Dia"] = new_data3["FECHA"].dt.day
new_data3["Hora"] = new_data3["FECHA"].dt.hour

new_data3


# In[314]:


#PROBAMOS EL MODELO
new_data4 = pd.DataFrame({
    "FECHA": ["2026-12-16 17:00:00"],
    "CO_AQI":[12],
    "Categoria_CO": ["Bueno"],
    "NO2_AQI": [170],
    "Categoria_NO2": ["No saludable"],
    "O3_AQI": [200],
    "Categoria_O3": ["No Saludable"],
    "SO2_AQI": [30],
    "Categoria_SO2": ["Bueno"],
    "PM25_AQI": [80],
    "Categoria_PM25": ["Bueno"]
})

new_data4['FECHA'] = pd.to_datetime(new_data4['FECHA'])

new_data4["Anio"] = new_data4["FECHA"].dt.year
new_data4["Mes"] = new_data4["FECHA"].dt.month
new_data4["Dia"] = new_data4["FECHA"].dt.day
new_data4["Hora"] = new_data4["FECHA"].dt.hour

new_data4


# In[140]:


X_test = new_data[["PM25_AQI", "CO_AQI", "NO2_AQI", "SO2_AQI","O3_AQI", "Anio", "Mes", "Dia", "Hora"]]
X_test


# In[141]:


y_pred = rf.predict(X_test)


# In[142]:


y_pred_labels = le.inverse_transform(y_pred)

print("Predicted classes:")
for y in y_pred_labels:
 print(y)


# In[ ]:




