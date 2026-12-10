# PROYECTO BLOQUE 1 
# ALVARO LECERF
# JAIME GARCIA

import numpy as np
import pandas as pd
import re
from sklearn.linear_model import LinearRegression

# --------------------------------------------------------------------------------------------------------------------------------------------------------------
# APARTADO 1
# La carpeta datasetsWC26.zip dispone de varios archivos .csv con distintos datos sobre el Mundial 2026. Utilizando Pandas, impórtelos y realice una exploración
# inicial de todos ellos para entender su contenido, formato de datos y tamaño.

# Importamos todos los ficheros indicados
euro2001fem = pd.read_csv("2001eurocopa_fem_stats.csv", sep = ",")
lineups = pd.read_csv("2026match_lineups.csv", sep=";")
matchregister = pd.read_csv("2026match_register.csv", sep=";")
nationalteams = pd.read_csv("2026nationalteams.csv", sep=",")
playerstats = pd.read_csv("2026player_stats.csv", sep=";")
squadsandplayers = pd.read_csv("2026squads_and_players.csv", sep=";")
referees = pd.read_csv("index_referees.csv", sep=";")
matches202 = pd.read_csv("matches_mundial202.csv", sep=",")
matches2026 = pd.read_csv("matches_mundial2026.csv", sep=";")
stages = pd.read_csv("tournament_stages.csv", sep=",")
wcvenues = pd.read_csv("worldcup_venues.csv", sep=";")

lista_dataframes = [euro2001fem,lineups,matchregister,nationalteams,playerstats,squadsandplayers,referees,matches202,matches2026,stages,wcvenues]

"""aqui importamos todos los archivos necesarios para el proyecto"""
# Hacemos una exploración inicial de los ficheros descargados
for df in lista_dataframes:
    print("#######################################################################")
    print()
    print("DIMENSIONES:")
    print("numero de filas;",df.shape[0])
    print("numero de columnas;",df.shape[1])
    print("COLUMNAS:")
    print(df.columns)
    print("TIPOS DE DATOS:")
    print(df.dtypes)
    print("PRIMERAS 5 FILAS:")
    print(df.head(5))
    print("ULTIMAS 5 FILAS:")
    print(df.tail(5))
    print("VALORES NULOS:")
    print(df.isna().sum())
    print("RESUMEN")
    print(df.describe())

"""Creamos una lista con todos los dataframes para que nos sea mas facil hacer un resumen y comprobar que todo ha salido bien, 
en el codigo mostramos el numero de filas y de columnas con df.shape, despues mostramos los nombres de todas las columnas que 
hay, para ver los datos comprobamos el tipo de dato que son e imprimimos las primeras y ultimas 5 filas de cada dataframe
ademas sacamos la suma de nulos que hay en cada columna y por ultimo un resumen del dataframe con df.describe"""
# --------------------------------------------------------------------------------------------------------------------------------------------------------------

# --------------------------------------------------------------------------------------------------------------------------------------------------------------
# APARTADO 2
# Cree tres variables de tipo DataFrame llamadas partidos, eventos y jugadores, en las que almacenará únicamente la información requerida para el análisis
# posterior.

#Creamos los tres DataFrame sobre los que trabajaremos
partidos = pd.DataFrame()   
eventos = pd.DataFrame()
jugadores = pd.DataFrame()
"""aqui solo creamos los dataframes con los que vamos a trabajar mas tarde"""

# --------------------------------------------------------------------------------------------------------------------------------------------------------------

# --------------------------------------------------------------------------------------------------------------------------------------------------------------
# APARTADO 3
# Utilizando funciones y métodos de Pandas sobre los datasets originales, añada a los DataFrames partidos, eventos y jugadores las columnas y datos que se
# indican en la página siguiente. No deben existir columnas adicionales y deben respetarse los nombres y etiquetas indicados. Además, los tipos de datos deben
# estar correctamente aplicados (fechas, valores enteros, strings…).

# Primero, copiamos, fusionamos y eliminamos las columnas indicadas en el DataFrame partidos

partidos = matches2026[["match_id", "date", "stage_id", "venue_id","home_team_id", "away_team_id","home_score",
                         "away_score","home_penalty_score", "away_penalty_score", "result_type", "referee_id"]].copy()

partidos = partidos.merge(wcvenues[["venue_id", "stadium_name", "city", "country"]], on="venue_id")
partidos = partidos.merge(stages[["stage_id", "stage_name"]], on="stage_id")
partidos = partidos.merge(nationalteams[["team_id", "team_name"]].rename(columns={"team_id": "home_team_id", "team_name": "seleccion_local"}), on="home_team_id")
partidos = partidos.merge(nationalteams[["team_id", "team_name"]].rename(columns={"team_id": "away_team_id", "team_name": "seleccion_visitante"}), on="away_team_id")
partidos = partidos.merge(referees[["referee_id", "name"]].rename(columns={"name": "arbitro_partido"}), on="referee_id")

# Creamos la columna de prórroga a partir del tipo de resultado
partidos["result_type"] = partidos["result_type"].isin(["AET", "Penalties"]).map({True: "SI", False: "NO"})

partidos = partidos.rename(columns={
    "match_id": "index_partido",
    "date": "fecha_partido",
    "stage_name": "ronda",
    "stadium_name": "estadio",
    "city": "ciudad_partido",
    "country": "pais_partido",
    "home_score": "marcador_local",
    "away_score": "marcador_visitante",
    "home_penalty_score": "penalty_local",
    "away_penalty_score": "penalty_visitante",
    "result_type": "prorroga"
})

# Llenamos el dataset partidos
partidos = partidos[["index_partido", "fecha_partido", "ronda", "estadio", "ciudad_partido", "pais_partido","seleccion_local",
                      "seleccion_visitante", "marcador_local", "marcador_visitante","prorroga", "penalty_local", 
                     "penalty_visitante", "arbitro_partido"]].set_index("index_partido")

"""para crear el dataframe de partidos seleccionamos todas las columnas que necesitamos usando el merge y sacando columnas 
de distintos dataframes recogidos en el primer apartado, luego para la columna de prorroga la sobrescribimos nosotros
viendo si pone AET o penalties escribimos un SI y en otro caso NO. Luego cambiamos los nombres de las columnas a los que 
se nos piden en el enunciado. Por ultimo seleccionamos las columnas que queremos y ponemos el indice en index_partido"""

# Procedemos de igual forma en los otros dataset

eventos = matchregister[["event_id", "match_id", "minute", "event_type", "team_id", "player_id"]].copy()
eventos = eventos.merge(squadsandplayers[["player_id", "player_name"]].rename(columns={"player_name": "nombre_jugador"}), on="player_id", how="left")
eventos = eventos.merge(nationalteams[["team_id", "team_name"]].rename(columns={"team_name": "seleccion_evento"}), on="team_id", how="left")

eventos = eventos.rename(columns={
    "event_id": "index_evento",
    "minute": "minuto_evento",
    "match_id": "index_partido",
    "event_type": "tipo_evento"
})

eventos = eventos[["index_evento", "minuto_evento", "index_partido", "nombre_jugador", "tipo_evento", "seleccion_evento"]]
eventos = eventos.set_index("index_evento")


jugadores = squadsandplayers[[ "player_id", "team_id", "player_name", "position","club_team", "market_value_eur", "caps"]].copy()

jugadores = jugadores.merge(nationalteams[["team_id","team_name"]].rename(columns={"team_name":"seleccion_nacional"}), on = "team_id")
jugadores = jugadores.merge(playerstats[["player_id", "matches_played", "minutes_played", "goals", "assists","shots", "yellow_cards", 
                                         "red_cards", "saves", "goals_conceded", "average_rating"]],on="player_id")
jugadores = jugadores.rename(columns={
    "player_name": "nombre_jugador",
    "club_team": "club_jugador",
    "caps": "partidos_seleccion",
    "position": "posicion",
    "market_value_eur": "valor_mercado",
    "matches_played": "partidos_jugados",
    "minutes_played": "minutos_jugados",
    "goals": "goles",
    "assists": "asistencias",
    "shots": "tiros",
    "yellow_cards": "tarjetas_amarillas",
    "red_cards": "tarjetas_rojas",
    "saves": "paradas",
    "goals_conceded": "goles_concedidos",
    "average_rating": "calificacion_media"
})

jugadores = jugadores[[
    "nombre_jugador", "seleccion_nacional", "club_jugador", "partidos_seleccion",
    "posicion", "valor_mercado", "partidos_jugados", "minutos_jugados", "goles",
    "asistencias", "tiros", "tarjetas_amarillas", "tarjetas_rojas", "paradas",
    "goles_concedidos", "calificacion_media"
]].set_index("nombre_jugador")

"""De igua manera que tratamos jugadores tratamos eventos y jugadores correspondiente a lo que necesita para llegar al 
objetivo que se nos pide """


# Tratamos los DataFrame como copias para evitar avisos en futuras modificaciones
partidos_raw = partidos
partidos = partidos_raw.copy()
eventos_raw = eventos
eventos = eventos_raw.copy()
jugadores_raw = jugadores 
jugadores = jugadores_raw.copy()

# --------------------------------------------------------------------------------------------------------------------------------------------------------------

# --------------------------------------------------------------------------------------------------------------------------------------------------------------
# APARTADOS 4 Y 5
# Utilizando las técnicas de clase, lleve a cabo la limpieza de los datasets y realice un tratamiento correcto de los valores duplicados, nulos y anómalos que pudieran 
# contener. Justifique las medidas adoptadas.
# Identifique en el dataset eventos los valores anómalos que deben excluirse, teniendo en cuenta los minutos anómalos o incorrectos y la consistencia en los tipos 
# de eventos. No elimine los registros sin minuto asociado ya que se imputarán más adelante.

# Primero vamos a limpiar el dataframe partidos 
# Hay que limpiar los arbitros, duplicados, numeros a int , nombres bien escritos y penaltis de NAN a 0
partidos = partidos.copy()

# Quitamos duplicados
partidos = partidos.drop_duplicates()

# Eliminamos inconsistencias
partidos["ronda"] = partidos["ronda"].str.strip()
partidos["pais_partido"] = partidos["pais_partido"].str.strip().str.upper()

# En los penaltis podemos cambiar los nulos por 0
partidos["penalty_local"] = partidos["penalty_local"].fillna(0).astype(int)
partidos["penalty_visitante"] = partidos["penalty_visitante"].fillna(0).astype(int)

# Aseguramos que el marcador sea int
partidos["marcador_local"] = partidos["marcador_local"].astype(int)
partidos["marcador_visitante"] = partidos["marcador_visitante"].astype(int)

"""para limpiar el dataframe partidos primero quitamos las filas duplicadas, despues eliminamos las inconsistencias de los
strings con el .strip y .upper para que todos sigan el mismo formato. Para los penaltis podemos suponeer que si el dato 
es Nan es que no ha habido penaltis por lo tanto lo ponemos a 0 y aseguramos que el tipo del dato sea int, por ultimo aseguramos
que el tido de datos de marcadores seea int tambien."""


# Ahora vamos a limpar el dataframe jugadores
jugadores.isna().sum()
# Primero vamos a limpiar las paradas
no_es_portero = jugadores["posicion"] != "GK"
jugadores.loc[no_es_portero,"paradas"] = jugadores.loc[no_es_portero,"paradas"].fillna(0)
no_jugaron = jugadores["minutos_jugados"] == 0
jugadores.loc[no_jugaron,"paradas"] = jugadores.loc[no_jugaron,"paradas"].fillna(0)
# Para goles concedidos vamos a hacer lo mismo 
no_es_portero = jugadores["posicion"] != "GK"
jugadores.loc[no_es_portero,"goles_concedidos"] = jugadores.loc[no_es_portero,"goles_concedidos"].fillna(0)
no_jugaron = jugadores["minutos_jugados"] == 0
jugadores.loc[no_jugaron,"goles_concedidos"] = jugadores.loc[no_jugaron,"goles_concedidos"].fillna(0)
"""par alimpiar las paradas y las porterias a 0 de los jugadores lo hacemos de igual manera con las mismas suposiciones
que son que si un jugador no es portero no tendra paradas ni goles concedidos por lo tanto los ponemos a 0, despues es razonable
pensar que si un portero no ha jugado no tendra ninguna parada o gol concedido por lo tanto lo ponemos a 0 tambien y con eso
ya se limpian todos los nulos"""

# Para goles, tiros y asistencias hacemos la media entre la seleccion y la posicion tomando tambien como suposicion que estas estadisticas
# de los porteros tienden a ser 0
df = ["goles","asistencias","tiros"]
for i in df:
    #Primero hacemos el caso de que no hayan jugado
    no_jugaron = jugadores["minutos_jugados"] == 0
    jugadores.loc[no_jugaron,df] = jugadores.loc[no_jugaron,df].fillna(0)
    ##################################################################################################3
    es_portero = jugadores["posicion"] == "GK"
    jugadores.loc[es_portero,df] = jugadores.loc[es_portero,df].fillna(0)
    #Esto es una comprobacion correcta porque es muy raro que un portero meta gol
    media_grupo = jugadores.groupby(["seleccion_nacional","posicion"])[i].transform("mean")
    jugadores[i] = jugadores[i].fillna(media_grupo)
"""para limpiar los goles y asistencias hacemos el mismo razonamiento pero al reves ya que es muy raro que un portero tenga 
algun gol,tiro o asistencia por lo tanto lo ponemos a 0, luego para los jugadores que no han jugado seguimos el mismo razonamiento
que con los porteros que no han jugado. Por ultimo los datos que siguen nulos que son los que si han jugado rellenamos los 
valores utilizando la media basada en la seleccion en la que juegan y su posicion ya que dependiendo de la posicion y su equipo 
es donde varian los resultados """

# Aquí hacemos lo mismo pero sin la suposicin que las estadisticas del portero tienden a ser 0 
df = ["tarjetas_amarillas", "tarjetas_rojas"]
for j in df:
    # Primero hacemos el caso de que no hayan jugado
    no_jugaron = jugadores["minutos_jugados"] == 0
    jugadores.loc[no_jugaron,df] = jugadores.loc[no_jugaron,df].fillna(0)
    media_grupo = jugadores.groupby(["seleccion_nacional","posicion"])[j].transform("mean")
    jugadores[j] = jugadores[j].fillna(media_grupo)
"""para las tarjetas solo podemos poner a 0 los jugadores que no hayan jugado ya que es poco probable que tengan alguna tarjeta
si no han jugado. Para el resto usamos el mismo razonamiento que antes, dependiendo de la posicion ya que es mas probable
que un defensa tenga una tarjeta antes que un delantero ya que son los que cometen las jugadas de mayor riesgo de tarjeta y 
del pais ya que es posible que cada seleccion juegue de maneras distintas y de las rondas que han pasado """

jugadores = jugadores.drop_duplicates()
"""aqui solo quitamos las filas duplicadas"""

df = ["tarjetas_amarillas", "tarjetas_rojas","goles","asistencias","tiros","goles_concedidos","paradas"]
for i in df:
    jugadores[df] = jugadores[df].astype(int) 
"""aqui al haber usado las medias es probable que nos queden decimales que es inicorrecto ya que no puede haber 0.4 goles por 
ejemplo por lo tanto ponemos los datos a int para que sean numeros redondos"""

# También limpiamos el dataframe eventos

minuto_valido = eventos['minuto_evento'].isna() | ((eventos['minuto_evento'] >= 0) & (eventos['minuto_evento'] <= 130))
eventos = eventos[minuto_valido]
indicevalido = eventos["index_partido"] >0
eventos = eventos[indicevalido]
eventos = eventos.drop_duplicates()

"""para limpiar eventos quitamos los datos donde los minutos no sean razonables como minutos negativos o minutos fuera del rango 
del tiempo de los partidos 130 en nuestro caso. Tambien eliminamos las filas donde el indice de los partidos sea negativo"""

# --------------------------------------------------------------------------------------------------------------------------------------------------------------

# --------------------------------------------------------------------------------------------------------------------------------------------------------------
# APARTADO 6
# La fecha de los partidos aparece en distintos formatos. Utilizando expresiones regulares, identifique el patrón correspondiente a cada registro y reconstruya una 
# columna “fecha_partido” homogénea con el día mes y año.

# Función para corregir fechas que no vengan en el formato deseado
def corregir(fecha):
    meses_mundial = {
        "junio": "06",
        "julio": "07",
        "jun": "06",
        "jul": "07",
        "june": "06",
        "july": "07"
    }

    # Formato con hora
    match = re.match(r"^(\d{4})-(\d{1,2})-(\d{1,2})T.*$", fecha)
    if match:
        a, m, d = match.groups()
        return f"{d.zfill(2)}/{m.zfill(2)}/{a}"

    # Formato solo numeros
    match = re.match(r"^(\d{4})(\d{2})(\d{2})$", fecha)
    if match:
        a, m, d = match.groups()
        return f"{d}/{m}/{a}"

    # Formato con mes primero
    match = re.match(r"^(\d{2})/(\d{2})/(\d{4})$", fecha)
    if match:
        m, d, a = match.groups()
        return f"{d}/{m}/{a}"

    # Formato d/mm/yyyy
    match = re.match(r"^(\d{1})/(\d{2})/(\d{4})$", fecha)
    if match:
        d, m, a = match.groups()
        return f"{d.zfill(2)}/{m}/{a}"

    # Formato con numeros y - o .
    match = re.match(r"^(\d{1,2})[.-](\d{1,2})[.-](\d{4})$", fecha)
    if match:
        d, m, a = match.groups()
        d, m = d.zfill(2), m.zfill(2)
        if m in ["06", "07"]:
            return f"{d}/{m}/{a}"
        else:
            return f"{m}/{d}/{a}"

    # Formato texto (español)
    match = re.match(r"^(\d{1,2})\s+de\s+([a-záéíóú]+)\s+de\s+(\d{4})$", fecha, re.IGNORECASE)
    if match:
        d, m, a = match.groups()
        m = meses_mundial.get(m.lower(), None)
        return f"{d.zfill(2)}/{m}/{a}"

    # Formato texto (ingles, mes primero)
    match = re.match(r"^([a-zA-Z]+)\s+(\d{1,2}),?\s+(\d{4})$", fecha, re.IGNORECASE)
    if match:
        m, d, a = match.groups()
        m = meses_mundial.get(m.lower(), None)
        return f"{d.zfill(2)}/{m}/{a}"

    # Formato texto (ingles, dia primero)
    match = re.match(r"^(\d{1,2})\s+([a-zA-Z]+)\s+(\d{4})$", fecha, re.IGNORECASE)
    if match:
        d, m, a = match.groups()
        m = meses_mundial.get(m.lower(), None)
        return f"{d.zfill(2)}/{m}/{a}"

    # Formato con guiones y mes en texto
    match = re.match(r"^(\d{1,2})-([a-zA-Z]{3})-(\d{2})$", fecha, re.IGNORECASE)
    if match:
        d, m, a = match.groups()
        a = "20" + a
        m = meses_mundial.get(m.lower(), None)
        return f"{d.zfill(2)}/{m}/{a}"

    return fecha

    
# Patrón usual (mide del 10 de junio al 20 de julio, un dia antes y despues del primer y ultimo partido)
patron = r"^(?:(1[0-9]|2[0-9]|3[0-1])/06|(0[1-9]|1[0-9]|20)/07)/2026$"
for idx in partidos.index:
    dia = partidos.at[idx, "fecha_partido"]
    if not re.match(patron, dia):
        partidos.at[idx, "fecha_partido"] = corregir(dia)

# --------------------------------------------------------------------------------------------------------------------------------------------------------------

# --------------------------------------------------------------------------------------------------------------------------------------------------------------
# APARTADO 7
# Observará que hay datos faltantes en algunas filas. Complete la información faltante utilizando las siguientes Técnicas de Imputación:
# Valor_mercado: complete los datos faltantes utilizando Imputación por la Media de todos los jugadores de la misma Selección del jugador a imputar.
# Calificacion_media: complete los datos faltantes con Imputación por Regresión basada en la correlación con las estadísticas de goles, asistencias, tarjetas 
# amarillas y rojas, paradas o goles concedidos (Consejo: distinga el caso de porteros y otras posiciones)
# Minuto_evento: complete los datos faltantes utilizando Imputación por Interpolación considerando los eventos previos y posteriores del mismo partido.

# Valor mercado
jugadores["valor_mercado"] = jugadores["valor_mercado"].fillna(jugadores.groupby("seleccion_nacional")["valor_mercado"].transform("mean").round(4))

# Calificación media
cols_no_portero = ["goles", "asistencias", "tarjetas_amarillas", "tarjetas_rojas"]
cols_portero = ["paradas", "goles_concedidos", "tarjetas_amarillas", "tarjetas_rojas"]

def imputar_calificacion(df, posicion, cols):
    df = df.copy()
    sub = df[posicion]
    entrenar = sub.dropna(subset=["calificacion_media"] + cols)

    x = entrenar[cols]
    y = entrenar["calificacion_media"]

    modelo = LinearRegression()
    modelo.fit(x, y)

    mascara = sub["calificacion_media"].isna() & sub[cols].notna().all(axis=1)

    x_falta = sub.loc[mascara, cols]
    prediccion = modelo.predict(x_falta)
    df.loc[sub.index[mascara], "calificacion_media"] = pd.Series(prediccion.round(2), index=sub.index[mascara])

    return df

es_portero = jugadores["posicion"].isin(["GK"])

jugadores = imputar_calificacion(jugadores, ~es_portero, cols_no_portero)
jugadores = imputar_calificacion(jugadores, es_portero, cols_portero)

# Minuto evento
eventos = eventos.sort_values(by=["index_partido", "index_evento"])
eventos["minuto_evento"] = (
    eventos.groupby("index_partido")["minuto_evento"].transform(lambda grupo: grupo.interpolate(method="linear", limit_direction="both"))
)

# --------------------------------------------------------------------------------------------------------------------------------------------------------------

# --------------------------------------------------------------------------------------------------------------------------------------------------------------
# APARTADO 8
# Finalmente, exporte los tres DataFrames a tres documentos Excel: partidosWC26.xlsx, eventosWC26.xlsx y jugadoresWC2026.xlsx

partidos.to_excel("partidosWC26.xlsx")
eventos.to_excel("eventosWC26.xlsx")
jugadores.to_excel("jugadoresWC2026.xlsx")



# ------------------------------------------------------------
# BLOQUE 3 modificaciones del bloque 1 
# ------------------------------------------------------------

# Cada partido pasa a tener una fila por selección
base = partidos.reset_index()

# Vista de la selección local
local = base.copy()
local["seleccion"] = local["seleccion_local"]
local["rival"] = local["seleccion_visitante"]
local["goles_favor"] = local["marcador_local"]
local["goles_contra"] = local["marcador_visitante"]

# Vista de la selección visitante
visit = base.copy()
visit["seleccion"] = visit["seleccion_visitante"]
visit["rival"] = visit["seleccion_local"]
visit["goles_favor"] = visit["marcador_visitante"]
visit["goles_contra"] = visit["marcador_local"]

partidos_pbi = pd.concat([local, visit], ignore_index=True)

# Resultado de la selección en el partido
partidos_pbi["resultado"] = "Empate"
partidos_pbi.loc[partidos_pbi["goles_favor"] > partidos_pbi["goles_contra"], "resultado"] = "Victoria"
partidos_pbi.loc[partidos_pbi["goles_favor"] < partidos_pbi["goles_contra"], "resultado"] = "Derrota"

# Exportamos los 3 Excel en la carpeta bloque3
partidos_pbi.to_excel("partidosWC26.xlsx", index=False)
eventos.to_excel("eventosWC26.xlsx")
jugadores.to_excel("jugadoresWC2026.xlsx")


# ------------------------------------------------------------
# BLOQUE 2 
# ------------------------------------------------------------
import plotly.express as px
import streamlit as st

st.title("Bloque 2 · Mundial 2026")
# ------------------------------------------------------------
# 1) 
# ------------------------------------------------------------
st.header("1) Eventos de un partido")

# Nombre de cada partido (índice = index_partido)
nombre_partido = partidos["seleccion_local"] + " vs " + partidos["seleccion_visitante"] + " (" + partidos["ronda"] + ")"
lista_partidos = nombre_partido.tolist()

# La final queda seleccionada por defecto
indice_final = partidos[partidos["ronda"] == "Final"].index[0]
posicion_final = lista_partidos.index(nombre_partido[indice_final])
partido_elegido = st.selectbox("Partido", lista_partidos, index=posicion_final)

indice_elegido = nombre_partido[nombre_partido == partido_elegido].index[0]
ev_partido = eventos[eventos["index_partido"] == indice_elegido].copy()

# Cada evento es una barra de altura 1
ev_partido["evento"] = 1

fig1 = px.bar(ev_partido,
              x="minuto_evento",
              y="evento",
              color="tipo_evento",
              hover_data=["nombre_jugador", "minuto_evento"],
              labels={"minuto_evento": "Minuto", "evento": "Eventos", "tipo_evento": "Tipo de evento"},
              title=partido_elegido)
st.plotly_chart(fig1, use_container_width=True)

# ------------------------------------------------------------
# 2) 
# ------------------------------------------------------------
st.header("2) Mapa de calor de eventos")

# Añadimos la ronda a cada evento con map
ev = eventos.copy()
ev["ronda"] = ev["index_partido"].map(partidos["ronda"])

# Selectores
tipos = st.multiselect("Tipo de evento", ev["tipo_evento"].unique(), default=ev["tipo_evento"].unique())
rondas = st.multiselect("Ronda", ev["ronda"].unique(), default=ev["ronda"].unique())

# Filtro
ev_filtrado = ev[ev["tipo_evento"].isin(tipos) & ev["ronda"].isin(rondas)]

fig2 = px.density_heatmap(ev_filtrado, x="minuto_evento", y="tipo_evento", nbinsx=12,
                          color_continuous_scale="YlOrRd",
                          labels={"minuto_evento": "Minuto", "tipo_evento": "Tipo de evento"})
st.plotly_chart(fig2, use_container_width=True)

# ------------------------------------------------------------
# 3) 
# ------------------------------------------------------------
st.header("3) Eventos de una selección")

seleccion_elegida = st.selectbox("Selección", sorted(partidos["seleccion_local"].unique()))

# Partidos de la selección, como local o visitante
jugados = partidos[(partidos["seleccion_local"] == seleccion_elegida) | (partidos["seleccion_visitante"] == seleccion_elegida)].index
ev_seleccion = eventos[eventos["index_partido"].isin(jugados)].copy()

# Evento a favor (de la selección) o en contra (del rival)
ev_seleccion["lado"] = "en contra"
ev_seleccion.loc[ev_seleccion["seleccion_evento"] == seleccion_elegida, "lado"] = "a favor"
ev_seleccion["categoria"] = ev_seleccion["tipo_evento"] + " " + ev_seleccion["lado"]

# Contamos los eventos de cada categoría
cuenta = ev_seleccion["categoria"].value_counts().reset_index()
cuenta.columns = ["categoria", "total"]

fig3 = px.pie(cuenta, names="categoria", values="total", title="Eventos de " + seleccion_elegida)
fig3.update_traces(textinfo="label+value")
st.plotly_chart(fig3, use_container_width=True)

# ------------------------------------------------------------
# 4)
# ------------------------------------------------------------
st.header("4) Valor de mercado vs calificación media")

# Solo jugadores con al menos 180 minutos
jug = jugadores[jugadores["minutos_jugados"] >= 180].reset_index()
# Selectores en la barra lateral
selecciones_jug = st.sidebar.multiselect("Selección (apartado 4)", sorted(jug["seleccion_nacional"].unique()),
                                         default=sorted(jug["seleccion_nacional"].unique()))
posiciones_jug = st.sidebar.multiselect("Posición (apartado 4)", sorted(jug["posicion"].unique()),
                                        default=sorted(jug["posicion"].unique()))
rango_partidos = st.sidebar.slider("Partidos jugados (apartado 4)", 0, int(jug["partidos_jugados"].max()),
                                   (0, int(jug["partidos_jugados"].max())))

# Filtro
vista = jug[jug["seleccion_nacional"].isin(selecciones_jug) & jug["posicion"].isin(posiciones_jug)
            & jug["partidos_jugados"].between(rango_partidos[0], rango_partidos[1])]

fig4 = px.scatter(vista, x="valor_mercado", y="calificacion_media", color="posicion",
                  hover_data=["nombre_jugador", "seleccion_nacional"],
                  labels={"valor_mercado": "Valor de mercado (M€)", "calificacion_media": "Calificación media"})
st.plotly_chart(fig4, use_container_width=True)
# Correlación
st.dataframe(vista[["valor_mercado", "calificacion_media"]].corr())

# ------------------------------------------------------------
# 5)
# ------------------------------------------------------------

jugadores_stats = jug.copy()
jugadores_stats = jug.reset_index()

jugadores_stats["goles/m"] = jugadores_stats["goles"]/jugadores_stats["minutos_jugados"]
jugadores_stats["asistencias/m"] = jugadores_stats["asistencias"]/jugadores_stats["minutos_jugados"]
jugadores_stats["goles_y_asistencias/m"] = (jugadores_stats["goles"]+jugadores_stats["asistencias"])/jugadores_stats["minutos_jugados"]
jugadores_stats["tarjetas_amarillas/m"] = jugadores_stats["tarjetas_amarillas"]/jugadores_stats["minutos_jugados"]
jugadores_stats["tarjetas_rojas/m"] = jugadores_stats["tarjetas_rojas"]/jugadores_stats["minutos_jugados"]
jugadores_stats["goles_en_contra/m"] = jugadores_stats["goles_concedidos"]/jugadores_stats["minutos_jugados"]

# Creamos una rúbrica personalizada
jugadores_stats["rúbrica"] = (
    jugadores_stats["goles/m"] * 8 +
    jugadores_stats["asistencias/m"] * 5 -
    jugadores_stats["tarjetas_amarillas/m"] * 3 -
    jugadores_stats["tarjetas_rojas/m"] * 1 -
    jugadores_stats["goles_en_contra/m"] * 4 
)
# Ranking de valor de mercado
jugadores_stats["ranking_vm"] = jugadores_stats["valor_mercado"].rank(ascending=False, method="min").astype(int)

st.subheader("APARTADO 5")

metricas = ["goles/m", "asistencias/m", "goles_y_asistencias/m", "tarjetas_amarillas/m", "tarjetas_rojas/m", "goles_en_contra/m", "rúbrica"]
metrica_sel = st.selectbox("Elije la métrica: ", metricas)

# Elegimos el top 15 de la métrica elegida 
top15 = jugadores_stats.nlargest(15, metrica_sel).copy()
top15["etiqueta"] = top15["nombre_jugador"] + "(" + top15["ranking_vm"].astype(str) + "º)"
top15 = top15.sort_values(metrica_sel, ascending=True)

fig5 = px.bar(
    top15,
    x=metrica_sel,
    y="etiqueta",
    title=f"Top 15 en {metrica_sel}",
    labels={"etiqueta": "Jugador (Ranking Valor Mercado)", metrica_sel: "Puntuación"}
)
st.plotly_chart(fig5)
# ------------------------------------------------------------
# 6)
# ------------------------------------------------------------
st.header("6) Relación minutos jugados - calificación media - valor de mercado")

jug_6 = jugadores_stats.copy()

jug_6["goleador"] = jug_6["goles"] > 0

# Selectores
selecciones_jug_6 = st.multiselect("Selección (apartado 6)", sorted(jug_6["seleccion_nacional"].unique()),
                                         default=sorted(jug_6["seleccion_nacional"].unique()))
posiciones_jug_6 = st.multiselect("Posición (apartado 6)", sorted(jug_6["posicion"].unique()),
                                        default=sorted(jug_6["posicion"].unique()))

# Aplicar selectores
vista_6 = jug_6[jug_6["seleccion_nacional"].isin(selecciones_jug_6) & jug["posicion"].isin(posiciones_jug_6)]

# Crear scatterplot
fig6 = px.scatter(
    vista_6,
    x="minutos_jugados",
    y="calificacion_media",
    size="valor_mercado",
    color="goleador",
    color_discrete_map={True:"green", False:"red"},
    hover_name="nombre_jugador",
    hover_data=["posicion", "goles", "valor_mercado"],
    title="Relación minutos jugados - calificación media - valor de mercado",
    labels={
        "minutos_jugados": "Minutos jugados",
        "calificacion_media": "Calificación media",
        "goleador": "¿Ha marcado?"
    }
)

st.plotly_chart(fig6, use_container_width=True)
# ------------------------------------------------------------
# 7)
# ------------------------------------------------------------
st.header("7) Tarjetas por partido según la ronda")

# Filtramos las tarjetas y las contamos por partido
tarjetas = eventos[eventos["tipo_evento"].isin(["Yellow Card", "Red Card"])]
tarjetas_por_partido = tarjetas.groupby("index_partido").size()

# Partimos de todos los partidos, para incluir los que no tuvieron tarjetas (0)
df_7 = partidos.reset_index()[["index_partido", "ronda", "seleccion_local", "seleccion_visitante"]].copy()
df_7["total_tarjetas"] = df_7["index_partido"].map(tarjetas_por_partido).fillna(0).astype(int)
df_7["partido"] = df_7["seleccion_local"] + " vs " + df_7["seleccion_visitante"]

# Orden de las rondas a lo largo del torneo
orden_rondas = ["Group Stage", "Round of 32", "Round of 16", "Quarter-finals",
                "Semi-finals", "Third-place match", "Final"]

# Creamos el boxplot con un punto por partido
fig7 = px.box(df_7,
              x="ronda",
              y="total_tarjetas",
              points="all",
              hover_data=["partido", "index_partido"],
              category_orders={"ronda": orden_rondas},
              labels={"ronda": "Ronda", "total_tarjetas": "Tarjetas"},
              title="Tarjetas por partido por ronda")
st.plotly_chart(fig7, use_container_width=True)

# ------------------------------------------------------------
# 8)
# ------------------------------------------------------------
st.header("8) Índice de Intervención Arbitral")

pesos = {"Yellow Card": 1, "Red Card": 3, "VAR Review": 1, "Goal": 0.2}
ev8 = eventos.copy()
ev8["peso"] = ev8["tipo_evento"].map(pesos).fillna(0)
ev8["ronda"] = ev8["index_partido"].map(partidos["ronda"])
ev8["arbitro_partido"] = ev8["index_partido"].map(partidos["arbitro_partido"])


rondas8 = st.multiselect("Ronda", partidos["ronda"].unique(), default=partidos["ronda"].unique())
seleccion8 = st.selectbox("Selección", ["Todas"] + sorted(partidos["seleccion_local"].unique()))
part8 = partidos[partidos["ronda"].isin(rondas8)]
if seleccion8 != "Todas":
    part8 = part8[(part8["seleccion_local"] == seleccion8) | (part8["seleccion_visitante"] == seleccion8)]

ev8 = ev8[ev8["index_partido"].isin(part8.index)]

df8 = part8.groupby("arbitro_partido").size().rename("partidos").to_frame()
df8["indice"] = ev8.groupby("arbitro_partido")["peso"].sum().reindex(df8.index).fillna(0)
df8["media"] = df8["indice"] / df8["partidos"]
df8 = df8.reset_index()

fig8 = px.scatter(df8, x="media", y="arbitro_partido", hover_data=["indice", "partidos"])
st.plotly_chart(fig8, use_container_width=True)















