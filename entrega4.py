import time
import pandas as pd
import requests
import plotly.express as px
import streamlit as st
import re

#Alvaro Lecerf 
#Jaime Garcia
# Importamos los ficheros que se usan para partidos
nationalteams = pd.read_csv("2026nationalteams.csv", sep=",")
referees = pd.read_csv("index_referees.csv", sep=";")
matches2026 = pd.read_csv("matches_mundial2026.csv", sep=";")
stages = pd.read_csv("tournament_stages.csv", sep=",")
wcvenues = pd.read_csv("worldcup_venues.csv", sep=";")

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

partidos = partidos[["index_partido", "fecha_partido", "ronda", "estadio", "ciudad_partido", "pais_partido","seleccion_local",
                      "seleccion_visitante", "marcador_local", "marcador_visitante","prorroga", "penalty_local", 
                     "penalty_visitante", "arbitro_partido"]].set_index("index_partido")

# Limpieza de partidos
partidos = partidos.drop_duplicates()
partidos["ronda"] = partidos["ronda"].str.strip()
partidos["pais_partido"] = partidos["pais_partido"].str.strip().str.upper()
partidos["penalty_local"] = partidos["penalty_local"].fillna(0).astype(int)
partidos["penalty_visitante"] = partidos["penalty_visitante"].fillna(0).astype(int)
partidos["marcador_local"] = partidos["marcador_local"].astype(int)
partidos["marcador_visitante"] = partidos["marcador_visitante"].astype(int)


# --------------------------------------------------------------------------------------------------------------------------------------------------------------
# APARTADO 2
# Analice la documentación de la API para poder realizar consultas y extraer información.

import pandas as pd
import requests

print("APARTADO 2")

url = "https://api.football-data.org/v4"
cabecera = {"X-Auth-Token": "9402c74fc1ad4bcc969d2a41530b99f8"}

@st.cache_data
def descargar_equipos(competicion):
    response = requests.get(url + "/competitions/" + competicion + "/teams", headers=cabecera, timeout=10)
    response.raise_for_status()
    return response.json()

# Consulta de las selecciones del Mundial con sus jugadores
mundial = descargar_equipos("WC")
print(mundial.keys())

# Pasamos todos los jugadores de todas las selecciones a un DataFrame
jugadores_mundial = pd.json_normalize(mundial["teams"], record_path="squad", meta=["name"], meta_prefix="seleccion_")
print(jugadores_mundial.head())

time.sleep(7)

# Consulta de los equipos de una de las 5 grandes ligas
liga = descargar_equipos("PD")
jugadores_liga = pd.json_normalize(liga["teams"], record_path="squad", meta=["name"], meta_prefix="equipo_")
print(jugadores_liga.head())

# Hemos elegido la api de football-data.org porque su plan gratuito no tiene limite diario de llamadas. Siguiendo su documentacion,
# hacemos las consultas con requests.get enviando el token en la cabecera, y comprobamos que la respuesta es correcta con 
# raise_for_status. La respuesta viene en json, asi que la pasamos a diccionario y despues a un dataframe con una fila por jugador.
# Hacemos una consulta de prueba con el Mundial, que usaremos en el apartado 3, y otra con LaLiga, como ejemplo de lo que haremos
# con las ligas en el apartado 4

# --------------------------------------------------------------------------------------------------------------------------------------------------------------
# --------------------------------------------------------------------------------------------------------------------------------------------------------------

# APARTADO 3
# Algunos estudios sugieren que existe relación entre el éxito deportivo y la fecha de nacimiento, de manera que el primero es mayor para los nacidos en los
# primeros meses del año. Analice la distribución de la fecha de nacimiento de todos los jugadores del Mundial 2026 y muestre la información en forma de
# gráfico utilizando el formato que considere más adecuado. ¿Qué conclusiones puede obtener?

print("APARTADO 3")

st.header("3) Fecha de nacimiento de los jugadores del Mundial 2026")

# Nos quedamos con los jugadores que tienen fecha de nacimiento
fechas = jugadores_mundial[~jugadores_mundial["dateOfBirth"].isna()].copy()

# Sacamos el mes de nacimiento de la fecha (formato AAAA-MM-DD)
fechas["mes"] = fechas["dateOfBirth"].str.extract(r"^\d{4}-(\d{2})")[0].astype(int)

# Contamos cuantos jugadores nacieron en cada mes
nacidos_mes = fechas.groupby("mes").agg(jugadores=("mes", "count")).reset_index()
st.dataframe(nacidos_mes)

# Grafico de barras con el numero de jugadores por mes de nacimiento
fig3 = px.bar(data_frame=nacidos_mes, x="mes", y="jugadores",
              labels={"mes": "Mes de nacimiento", "jugadores": "Numero de jugadores"},
              title="Jugadores del Mundial 2026 por mes de nacimiento")
st.plotly_chart(fig3, use_container_width=True)

# Para analizar la fecha de nacimiento sacamos el mes de cada jugador y contamos cuantos han nacido en cada uno. Hemos elegido
# un grafico de barras porque asi se ve a simple vista si hay mas jugadores nacidos en los primeros meses del año

# Conclusiones: hay mas jugadores nacidos en los primeros meses del año que en los ultimos. Enero, febrero, marzo y junio pasan
# de 115 jugadores y noviembre y diciembre se quedan en unos 80, así que casi el 55% han nacido en el primer semestre. Esto encaja con
# la idea de que el éxito deportivo es mayor para los nacidos a principios de año, aunque la diferencia no es enorme y el mes de abril 
# rompe un poco la tendencia

# --------------------------------------------------------------------------------------------------------------------------------------------------------------
# --------------------------------------------------------------------------------------------------------------------------------------------------------------

# APARTADO 4
# En el fútbol, la Liga Española, Inglesa, Alemana, Italiana y Francesa se consideran las 5 "Grandes Ligas". Utilice los datos de las APIs mencionadas para
# extraer los jugadores que juegan en esas ligas y comprobar cuántos de ellos han disputado el Mundial 2026. Analice cuáles son las ligas más
# representadas y, para cada selección, la distribución de sus jugadores entre esas ligas y cualquier otra. ¿Qué conclusiones puede obtener? El Mundial de
# 2026 amplió el número de selecciones; a raíz de los datos indicados debajo de los Mundiales previos, ¿ha habido algún impacto en la distribución de los
# jugadores en las ligas? Apoye sus conclusiones con elementos gráficos.

print("APARTADO 4")
st.header("4) Jugadores del Mundial 2026 en las 5 grandes ligas")

# Códigos de las 5 grandes ligas en la API
ligas = {"PD": "LaLiga", "PL": "Premier League", "BL1": "Bundesliga", "SA": "Serie A", "FL1": "Ligue 1"}

# Sacamos los jugadores de cada liga en la temporada 2025/26
@st.cache_data
def descargar_ligas(ligas):
    lista_ligas = []
    for codigo in ligas:
        response = requests.get(url + "/competitions/" + codigo + "/teams", headers=cabecera, params={"season": 2025}, timeout=10)
        response.raise_for_status()
        datos = response.json()
        jugadores_liga = pd.json_normalize(datos["teams"], record_path="squad", meta=["name"], meta_prefix="equipo_")
        jugadores_liga["liga"] = ligas[codigo]
        lista_ligas.append(jugadores_liga)
        time.sleep(7)
    return lista_ligas

lista_ligas = descargar_ligas(ligas)

jugadores_ligas = pd.concat(lista_ligas)
jugadores_ligas = jugadores_ligas.drop_duplicates(subset=["id"])

# Unimos los jugadores del Mundial con su liga, los que no estan en las 5 grandes son "Otras ligas"
mundial_ligas = pd.merge(jugadores_mundial, jugadores_ligas[["id", "liga"]], on="id", how="left")
mundial_ligas["liga"] = mundial_ligas["liga"].fillna("Otras ligas")

# Para saber en que liga juega cada jugador del Mundial sacamos de la api los jugadores de las 5 grandes ligas y los unimos con 
# los del Mundial. Los jugadores que no aparecen en ninguna de las 5 ligas los marcamos como "Otras ligas" 

# Cuántos jugadores del Mundial juegan en las 5 grandes ligas
total_jugadores = mundial_ligas.shape[0]
jugadores_5_ligas = mundial_ligas[mundial_ligas["liga"] != "Otras ligas"].shape[0]
st.write("Jugadores totales:", total_jugadores)
st.write("Jugadores en las 5 grandes ligas:", jugadores_5_ligas)

# Ligas mas representadas
por_liga = mundial_ligas[mundial_ligas["liga"] != "Otras ligas"].groupby("liga").agg(jugadores=("id", "count")).reset_index()
por_liga = por_liga.sort_values(by="jugadores", ascending=False)
st.dataframe(por_liga)

fig4a = px.bar(data_frame=por_liga, x="liga", y="jugadores",
               labels={"liga": "Liga", "jugadores": "Numero de jugadores"},
               title="Jugadores del Mundial 2026 por liga")
st.plotly_chart(fig4a, use_container_width=True)

# Contamos cuantos jugadores del Mundial juegan en las 5 grandes ligas y cuantos en cada una, para ver cuales son las mas 
# representadas
# Distribucion de los jugadores de cada seleccion entre las ligas
por_seleccion = mundial_ligas.groupby(["seleccion_name", "liga"]).agg(jugadores=("id", "count")).reset_index()

fig4b = px.bar(data_frame=por_seleccion, x="seleccion_name", y="jugadores", color="liga",
               labels={"seleccion_name": "Seleccion", "jugadores": "Numero de jugadores", "liga": "Liga"},
               title="Distribucion de los jugadores de cada seleccion por liga")
st.plotly_chart(fig4b, use_container_width=True)
# Para cada seleccion calculamos cuantos de sus jugadores juegan en cada liga, y lo mostramos en un grafico de barras apiladas
# para ver de un vistazo como se reparten
# Comparacion con los Mundiales de 2018 y 2022 (en porcentaje, porque cada Mundial tiene distinto numero de jugadores)
comparacion = pd.DataFrame({"mundial": ["2018", "2022", "2026"], "porcentaje": [385 / 736 * 100, 417 / 831 * 100, jugadores_5_ligas / total_jugadores * 100]})
st.dataframe(comparacion)

fig4c = px.bar(data_frame=comparacion, x="mundial", y="porcentaje",
               labels={"mundial": "Mundial", "porcentaje": "Porcentaje (%)"},
               title="Porcentaje de jugadores en las 5 grandes ligas")
st.plotly_chart(fig4c, use_container_width=True)
# Para ver si la ampliacion de selecciones ha tenido impacto comparamos con los Mundiales de 2018 y 2022. Lo hacemos en 
# porcentaje porque cada Mundial tiene un numero distinto de jugadores

# Conclusiones: una parte importante de los jugadores del Mundial juega en las 5 grandes ligas, y la más representada es la Premier
# League con bastante diferencia, seguida de la Bundesliga, mientras que LaLiga, la Ligue 1 y la Serie A quedan mas parejas. Por 
# selecciones, las europeas son las que mas jugadores tienen en estas ligas y muchas de las demás tienen casi todos sus jugadores en 
# otras ligas. Respecto a los Mundiales anteriores el porcentaje ha bajado, asi que parece que la ampliacion de selecciones si ha 
# tenido impacto, porque han entrado mas selecciones con jugadores fuera de las grandes ligas

# --------------------------------------------------------------------------------------------------------------------------------------------------------------
# --------------------------------------------------------------------------------------------------------------------------------------------------------------

# APARTADO 5
# Analice la documentación de la API para poder extraer esta información (ver detalle más adelante).

print("APARTADO 5")

url_osm = "https://nominatim.openstreetmap.org/search"
cabecera_osm = {"User-Agent": "proyecto-mundial2026-comillas/1.0 (practica de clase)"}

# Consulta de prueba con un estadio del Mundial
parametros = {"q": "MetLife Stadium", "format": "json", "limit": 1}
response = requests.get(url_osm, params=parametros, headers=cabecera_osm, timeout=30)
response.raise_for_status()
print(response.url)

resultado = response.json()
print(resultado[0].keys())
print(resultado[0]["display_name"])
print("latitud:", resultado[0]["lat"])
print("longitud:", resultado[0]["lon"])

# --------------------------------------------------------------------------------------------------------------------------------------------------------------
# --------------------------------------------------------------------------------------------------------------------------------------------------------------

# APARTADO 6
# Cree un script ejecutable en Python que, partiendo de un fichero Excel con nombres de estadios de fútbol, realice una consulta a la API 
# para extraer su posición geográfica en forma de latitud y longitud. Utilícelo para extraer dicha información para los estadios del Mundial 
# 2026.

print("APARTADO 6")

# Como no tenemos el excel de estadios, lo creamos
partidos_excel = pd.read_excel("partidosWC26.xlsx", index_col="index_partido")
partidos_excel = partidos_excel[~partidos_excel.index.duplicated()]
estadios_unicos = partidos_excel[["estadio", "ciudad_partido", "pais_partido"]].drop_duplicates().reset_index(drop=True)
estadios_unicos.to_excel("estadios_unicos.xlsx", index=False)

# Leemos el excel
df_estadios = pd.read_excel("estadios_unicos.xlsx")

# Hacemos las requests a openstreetmap y las guardamos en un Dataframe
@st.cache_data
def obtener_coordenadas(df):
    url_osm = "https://nominatim.openstreetmap.org/search"
    cabecera_osm = {"User-Agent": "proyecto-mundial2026-comillas/1.0 (practica de clase)"}
    filas = []

    for i in range(len(df)):
        estadio = df["estadio"].iloc[i]

        # Algunos estadios salen con nombres distintos en openstreetmap
        subs = {
            "Estadio Akron": "Estadio Chivas",
            "Estadio BBVA": "Estadio Monterrey",
            "Levi's Stadium": "Levis Stadium",
            "AT&T Stadium": "Cowboys Stadium"
        }

        # Cogemos el nombre real del estadio (el de paréntesis) y vemos si hay que sustituirlo
        match = re.search(r"\((.*?)\)", estadio)
        estadio_web = match.group(1) if match else estadio
        if estadio_web in subs:
            estadio_web = subs[estadio_web]

        parametros = {"q": f"{estadio_web}", "format": "json", "limit": 1}
        response = requests.get(url_osm, params=parametros, headers=cabecera_osm, timeout=30)
        response.raise_for_status()
        datos = response.json()
        filas.append({"estadio": estadio, "lat": float(datos[0]["lat"]), "lon": float(datos[0]["lon"])})

        time.sleep(1.1)

    return pd.DataFrame(filas)

coords = obtener_coordenadas(df_estadios)
print(coords.head())

# --------------------------------------------------------------------------------------------------------------------------------------------------------------
# --------------------------------------------------------------------------------------------------------------------------------------------------------------

# APARTADO 7
# Utilizando Streamlit y Ploty, cree un dashboard interactivo en el que se muestre un mapa de Norteamérica y aparezca cada estadio 
# representado con una burbuja en su localización, en el que el tamaño y color de la burbuja dependa del número de partidos jugados y 
# goles marcados en él. Debe incorporar un selector que permita escoger la ronda (Fase de Grupos, 16avos, etc.).

print("APARTADO 7")
st.header("7) Mapa de estadios del mundial 2026")

# Aprovechamos que ya tenemos cargado partidos de antes
partidos_excel["goles"] = partidos_excel["marcador_local"] + partidos_excel["marcador_visitante"]

# Selector de ronda y filtrado
rondas = ["Todas"] + list(partidos_excel["ronda"].unique())
ronda_elegida = st.selectbox("Elige la ronda del mundial:", rondas)

if ronda_elegida != "Todas":
    partidos_grafico = partidos_excel[partidos_excel["ronda"] == ronda_elegida]
else:
    partidos_grafico = partidos_excel

# Agrupamos por estadio
resumen_estadios = partidos_grafico.groupby("estadio").agg(
    partidos_jugados = ("goles", "count"),
    goles_marcados = ("goles", "sum")
).reset_index()

# Juntamos las coordenadas del apartado 6 
resumen_estadios = pd.merge(resumen_estadios, coords, on="estadio", how="left")

st.dataframe(resumen_estadios)

# Creamos el gráfico
fig7 = px.scatter_geo(
    data_frame = resumen_estadios,
    lat = "lat",
    lon = "lon",
    size = "partidos_jugados",
    color = "goles_marcados",
    hover_name = "estadio",
    scope = "north america",
    color_continuous_scale = "YlOrRd",
    size_max = 30,
    labels = {
        "partidos_jugados": "Partidos jugados",
        "goles_marcados": "Goles marcados",
    },
    title = f"Partidos y goles por estadio en {ronda_elegida}"
)

fig7.update_geos(
    showcountries = True,
    countrycolor="LightGray",
    showland=True,
    landcolor="whitesmoke",
    showocean=True,
    oceancolor="aliceblue"
)

st.plotly_chart(fig7, use_container_width = True)

# --------------------------------------------------------------------------------------------------------------------------------------------------------------
# --------------------------------------------------------------------------------------------------------------------------------------------------------------

# Hemos usado IA (Claude) para modificar los apartados 2 y 4 por el error 429 de la api. Las consultas siguen siendo las mismas, 
# pero en el apartado 2 las hemos metido en la funcion descargar_equipos y en el 4 el bucle de las ligas en la funcion descargar_ligas,
# las dos con @st.cache_data para que streamlit no repita las llamadas cada vez que se guarda el codigo. Tambien hemos añadido time.sleep 
# entre consultas para respetar el limite de 10 por minuto, hemos añadido import time y hemos quitado el print de las cabeceras del 
# apartado 2, que ya no se podía usar


# # Consulta de las selecciones del Mundial con sus jugadores
# response = requests.get(url + "/competitions/WC/teams", headers=cabecera, timeout=10)
# response.raise_for_status()
# print(response.headers)

# mundial = response.json()
# print(mundial.keys())

# # Pasamos todos los jugadores de todas las selecciones a un DataFrame
# jugadores_mundial = pd.json_normalize(mundial["teams"], record_path="squad", meta=["name"], meta_prefix="seleccion_")
# print(jugadores_mundial.head())

# # Consulta de los equipos de una de las 5 grandes ligas
# response = requests.get(url + "/competitions/PD/teams", headers=cabecera, timeout=10)
# response.raise_for_status()

# liga = response.json()
# jugadores_liga = pd.json_normalize(liga["teams"], record_path="squad", meta=["name"], meta_prefix="equipo_")
# print(jugadores_liga.head())

# Este es el código del apartado 2 que teniamos 


# # Sacamos los jugadores de cada liga en la temporada 2025/26
# lista_ligas = []
# for codigo in ligas:
#     response = requests.get(url + "/competitions/" + codigo + "/teams", headers=cabecera, params={"season": 2025}, timeout=10)
#     response.raise_for_status()
#     datos = response.json()
#     jugadores_liga = pd.json_normalize(datos["teams"], record_path="squad", meta=["name"], meta_prefix="equipo_")
#     jugadores_liga["liga"] = ligas[codigo]
#     lista_ligas.append(jugadores_liga)
    
# Y esto es lo que teníamos del 4 donde descargar ligas


# También se ha usado IA (Gemini) en el apartado 7 para elementos visuales del gráfico, como centrarlo en NA, añadir fronteras y distinguir tierra y mar












