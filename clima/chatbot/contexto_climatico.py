from pathlib import Path
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
import unicodedata

import pandas as pd

from ..apis.pronostico_actual import obtener_pronostico_actual


BASE_DIR = Path(__file__).resolve().parents[2]

ZONA_HORARIA = "America/Lima"

RUTAS = {
    "predicciones": BASE_DIR / "resultados_clima/predicciones/predicciones_7_dias.csv",
    "evaluacion": BASE_DIR / "resultados_clima/analisis/evaluacion_modelos.csv",
    "comparacion": BASE_DIR / "resultados_clima/comparacion_modelos/comparacion_modelos.csv",
    "alertas": BASE_DIR / "resultados_clima/alertas/alertas_climaticas.csv",
    "datos_historicos": BASE_DIR / "datos/clima/procesados/meteorologia_limpia.csv",
    "tendencias": BASE_DIR / "resultados_clima/tendencias"
}


# ==========================================================
# NORMALIZAR TEXTO
# ==========================================================

def normalizar(texto):

    texto = texto.lower().strip()

    return "".join(
        caracter
        for caracter in unicodedata.normalize("NFD", texto)
        if unicodedata.category(caracter) != "Mn"
    )


# ==========================================================
# LECTURA OPTIMIZADA DE CSV
# ==========================================================

def leer_csv(ruta, limite=8):

    if not ruta.exists():
        return None

    try:

        df = pd.read_csv(ruta, nrows=limite)

        if df.empty:
            return None

        return df

    except Exception as error:

        print(f"Error leyendo {ruta.name}: {error}")

        return None


def resumir_csv(nombre, ruta, limite=8):

    df = leer_csv(ruta, limite)

    if df is None:

        return f"\n{nombre}: información no disponible.\n"

    return (
        f"\n--- {nombre.upper()} ---\n"
        f"{df.to_string(index=False)}\n"
    )


# ==========================================================
# PRONÓSTICO ACTUAL
# ==========================================================

def obtener_pronostico_actual_contexto():

    resultado = "\n--- PRONÓSTICO OPEN-METEO ---\n"

    try:

        datos = obtener_pronostico_actual()

        resultado += (
            f"Ubicación: {datos['ubicacion']}\n"
            f"Fuente: {datos['fuente']}\n"
            f"Fecha de consulta: {datos['fecha_consulta']}\n"
        )

        for dia in datos["pronosticos"]:

            resultado += (
                f"\nFecha: {dia['fecha']}\n"
                f"Condición: {dia['descripcion']}\n"
                f"Temperatura mínima: {dia['temperatura_minima']} °C\n"
                f"Temperatura máxima: {dia['temperatura_maxima']} °C\n"
                f"Temperatura media: {dia['temperatura_media']} °C\n"
                f"Precipitación: {dia['precipitacion_mm']} mm\n"
                f"Probabilidad de lluvia: {dia['probabilidad_lluvia']} %\n"
                f"Radiación solar: {dia['radiacion_solar_mj']} MJ/m²\n"
                f"Viento máximo: {dia['viento_maximo_kmh']} km/h\n"
                f"Índice UV: {dia['indice_uv_maximo']}\n"
            )

        return resultado

    except Exception as error:

        print(f"Error consultando Open-Meteo: {error}")

        return (
            resultado +
            "Pronóstico actualizado no disponible.\n"
        )


# ==========================================================
# PREDICCIONES DE MODELOS ENTRENADOS
# ==========================================================

def obtener_predicciones():

    df = leer_csv(
        RUTAS["predicciones"],
        limite=7
    )

    if df is None:

        return "\nPredicciones propias no disponibles.\n"

    resultado = (
        "\n--- PREDICCIONES DE LOS MODELOS CLIMA-IA ---\n"
        "Estimaciones obtenidas mediante modelos entrenados.\n"
    )

    if "fecha" in df.columns:

        fechas = pd.to_datetime(
            df["fecha"],
            errors="coerce"
        ).dropna()

        if not fechas.empty:

            fecha_inicio = fechas.min().date()
            fecha_fin = fechas.max().date()

            hoy = datetime.now(
                ZoneInfo(ZONA_HORARIA)
            ).date()

            resultado += (
                f"Periodo: {fecha_inicio} hasta {fecha_fin}\n"
            )

            if fecha_fin < hoy:

                resultado += (
                    "ADVERTENCIA: estas predicciones son pasadas. "
                    "No presentarlas como pronóstico actual.\n"
                )

    resultado += df.to_string(index=False)

    return resultado + "\n"


# ==========================================================
# TENDENCIAS CLIMÁTICAS
# ==========================================================

def obtener_tendencias():

    carpeta = RUTAS["tendencias"]

    if not carpeta.exists():

        return "\nTendencias no disponibles.\n"

    archivos = sorted(carpeta.glob("*.csv"))

    if not archivos:

        return "\nNo existen archivos de tendencias.\n"

    resultado = "\n--- TENDENCIAS CLIMÁTICAS ---\n"

    for archivo in archivos:

        resultado += resumir_csv(
            archivo.stem,
            archivo,
            limite=6
        )

    return resultado


# ==========================================================
# ANOMALÍAS CLIMÁTICAS DETECTADAS
# ==========================================================

def obtener_alertas():

    ruta = RUTAS["alertas"]

    if not ruta.exists():

        return "\nArchivo de anomalías no disponible.\n"

    try:

        df = pd.read_csv(ruta)

        df["fecha"] = pd.to_datetime(
            df["fecha"],
            errors="coerce"
        )

        df = df.dropna(subset=["fecha"])

        if df.empty:

            return "\nNo existen anomalías válidas registradas.\n"

        df = df.sort_values(
            "fecha",
            ascending=False
        )

        hoy = datetime.now(
            ZoneInfo(ZONA_HORARIA)
        ).date()

        fecha_inicio = df["fecha"].min().date()
        ultima_fecha = df["fecha"].max().date()

        inicio_periodo = hoy - timedelta(days=6)

        recientes = df[
            (df["fecha"].dt.date >= inicio_periodo)
            & (df["fecha"].dt.date <= hoy)
        ]

        resultado = (
            "\n--- ANOMALÍAS CLIMÁTICAS DE CLIMA-IA ---\n"
            f"Fecha actual: {hoy}\n"
            f"Primera anomalía registrada: {fecha_inicio}\n"
            f"Última anomalía registrada: {ultima_fecha}\n"
            f"Total de registros: {len(df)}\n"
            f"Registros entre {inicio_periodo} y {hoy}: "
            f"{len(recientes)}\n"
        )

        if recientes.empty:

            resultado += (
                "No hay registros de anomalías en los últimos "
                "siete días, incluyendo hoy.\n"
                "Esto no significa que no hayan ocurrido anomalías.\n"
                "No existe información reciente suficiente "
                "para confirmarlas o descartarlas.\n"
            )

            registros = df.head(8)

            resultado += (
                "\nÚLTIMAS ANOMALÍAS HISTÓRICAS REGISTRADAS:\n"
            )

        else:

            registros = recientes.head(8)

            resultado += (
                "\nANOMALÍAS RECIENTES REGISTRADAS "
                "(máximo 8 registros):\n"
            )

        for _, fila in registros.iterrows():

            resultado += (
                f"\nFecha: {fila['fecha'].strftime('%Y-%m-%d')}\n"
                f"Categoría: {fila['categoria']}\n"
                f"Variable: {fila['variable']}\n"
                f"Anomalía: {fila['tipo_alerta']}\n"
                f"Fuente: {fila['fuente']}\n"
            )

        resultado += (
            "\nIMPORTANTE:\n"
            "Son anomalías estadísticas, no alertas oficiales.\n"
            "Los valores originales del archivo están normalizados.\n"
            "No interpretarlos como grados Celsius o milímetros.\n"
            "No inventar anomalías ni fechas.\n"
            "No presentar anomalías históricas como actuales.\n"
        )

        return resultado

    except Exception as error:

        print(f"Error leyendo anomalías: {error}")

        return (
            "\nNo fue posible consultar los registros "
            "de anomalías climáticas.\n"
        )


# ==========================================================
# CONTEXTO INTELIGENTE SEGÚN LA CONSULTA
# ==========================================================



def consultar_anomalias_directas(mensaje):

    import re

    texto = normalizar(mensaje)

    # Identificar consultas sobre anomalías.
    if not any(palabra in texto for palabra in [
        "anomalia",
        "alerta climatica",
        "alerta estadistica"
    ]):
        return None

    # Diferenciar alertas oficiales.
    if "oficial" in texto or "senamhi" in texto:
        return (
            "Clima-IA dispone de registros de anomalías "
            "estadísticas, no de alertas oficiales. "
            "Consulta los canales oficiales del SENAMHI."
        )

    # Las consultas te?ricas siguen utilizando la IA.
    if any(palabra in texto for palabra in [
        "que es",
        "que son",
        "por que",
        "como se producen",
        "como se detectan",
        "como prevenir",
        "que significa",
        "explica",
        "causas",
        "consecuencias"
    ]):
        return None

    ruta = RUTAS["alertas"]

    if not ruta.exists():
        return "El archivo de anomalías no está disponible."

    try:

        df = pd.read_csv(ruta)

        df["fecha"] = pd.to_datetime(
            df["fecha"],
            errors="coerce"
        )

        df = df.dropna(subset=["fecha"])

        if df.empty:
            return "No existen registros válidos disponibles."

        fecha_inicio = df["fecha"].min().date()
        fecha_fin = df["fecha"].max().date()

        hoy = datetime.now(
            ZoneInfo(ZONA_HORARIA)
        ).date()

        anios = [
            int(anio)
            for anio in re.findall(
                r"\b(?:19|20)\d{2}\b",
                texto
            )
        ]

        seleccion = df.copy()

        periodo = f"{fecha_inicio} hasta {fecha_fin}"

        # Filtrar intervalos de años.
        if len(anios) >= 2:

            inicio = min(anios)
            fin = max(anios)

            seleccion = seleccion[
                seleccion["fecha"].dt.year.between(
                    inicio, fin
                )
            ]

            periodo = f"{inicio} hasta {fin}"

        # Filtrar un año espec?fico.
        elif len(anios) == 1:

            anio = anios[0]

            if "hasta" in texto:

                seleccion = seleccion[
                    seleccion["fecha"].dt.year <= anio
                ]

                periodo = f"Hasta {anio}"

            elif "desde" in texto:

                seleccion = seleccion[
                    seleccion["fecha"].dt.year >= anio
                ]

                periodo = f"Desde {anio}"

            else:

                seleccion = seleccion[
                    seleccion["fecha"].dt.year == anio
                ]

                periodo = str(anio)

        # Consultar informaci?n reciente.
        elif any(palabra in texto for palabra in [
            "reciente",
            "actual",
            "hoy",
            "esta semana",
            "ultimos siete dias",
            "ultimos 7 dias"
        ]):

            inicio = (
                hoy if "hoy" in texto
                else hoy - timedelta(days=6)
            )

            seleccion = seleccion[
                (seleccion["fecha"].dt.date >= inicio)
                & (seleccion["fecha"].dt.date <= hoy)
            ]

            periodo = f"{inicio} hasta {hoy}"

        # Filtrar categor?as.
        categorias = []

        if "temperatura" in texto:
            categorias.append("temperatura")

        if "radiacion" in texto:
            categorias.append("radiacion_solar")

        if any(palabra in texto for palabra in [
            "precipitacion", "lluvia"
        ]):
            categorias.append("precipitacion")

        if categorias:

            seleccion = seleccion[
                seleccion["categoria"].isin(categorias)
            ]

        if seleccion.empty:

            return (
                f"No se encontraron registros para "
                f"el periodo consultado: {periodo}.\n\n"
                f"Los registros disponibles abarcan desde "
                f"{fecha_inicio} hasta {fecha_fin}.\n\n"
                "La ausencia de registros no demuestra "
                "que no hayan ocurrido anomalías."
            )

        # Año con mayor cantidad de anomalías.
        if any(p in texto.split() for p in ("ano", "anio", "anos", "anios")) and any(
            palabra in texto for palabra in [
                "mas", "mayor"
            ]
        ):

            conteo = (
                seleccion["fecha"].dt.year.value_counts()
            )

            maximo = int(conteo.max())

            mejores = conteo[
                conteo == maximo
            ].index.tolist()

            lista = ", ".join(
                str(anio) for anio in sorted(mejores)
            )

            return (
                f"Año(s) con más anomalías: {lista}.\n"
                f"Cantidad por año: {maximo} registros.\n"
                f"Periodo consultado: {periodo}.\n"
                "Fuente: registros históricos de Clima-IA."
            )

        # Construir respuesta con datos reales.
        respuesta = (
            "**Anomalías climáticas en Huánuco, Perú**\n\n"
            f"Periodo consultado: {periodo}.\n\n"
            f"**Total: {len(seleccion)} registros.**\n\n"
        )

        tipos = seleccion["tipo_alerta"].value_counts()

        for tipo, cantidad in tipos.items():

            respuesta += (
                f"- {tipo}: {cantidad} registros.\n"
            )

        respuesta += "\n**Distribución por fuente:**\n"

        fuentes = seleccion["fuente"].value_counts()

        for fuente, cantidad in fuentes.items():

            respuesta += (
                f"- {fuente}: {cantidad} registros.\n"
            )

        ultima_fecha = seleccion["fecha"].max().date()

        respuesta += (
            f"\nÚltimo registro de la selección: "
            f"{ultima_fecha}.\n\n"
            "Fuente: registros históricos de Clima-IA.\n\n"
            "Son anomalías estadísticas, no alertas "
            "meteorológicas oficiales. Los valores del "
            "archivo están normalizados y no representan "
            "directamente grados Celsius ni milímetros."
        )

        return respuesta

    except Exception as error:

        print(f"Error consultando anomalías: {error}")

        return (
            "No fue posible procesar los registros "
            "de anomalías climáticas."
        )




def resumen_fuente(nombre, ruta, limite=5):

    try:
        if not ruta.exists():
            return f"{nombre}: datos no disponibles."

        df = pd.read_csv(ruta)

        if df.empty:
            return f"{nombre}: no existen registros."

        resultado = [
            nombre,
            f"Total de registros: {len(df)}",
            "Variables disponibles: " + ", ".join(df.columns)
        ]

        for columna in df.columns:
            if normalizar(columna) in ("fecha", "date", "datetime"):
                fechas = pd.to_datetime(
                    df[columna], errors="coerce"
                ).dropna()

                if not fechas.empty:
                    resultado.append(
                        f"Periodo: {fechas.min().date()} "
                        f"hasta {fechas.max().date()}"
                    )
                    df = df.assign(
                        _fecha_orden=pd.to_datetime(
                            df[columna], errors="coerce"
                        )
                    ).sort_values(
                        "_fecha_orden", ascending=False
                    ).drop(columns="_fecha_orden")

                break

        resultado.append("Muestra de registros:")
        resultado.append(
            df.head(limite).to_string(index=False)
        )

        return "\n".join(resultado)

    except Exception:
        return f"{nombre}: no fue posible leer los datos."




def consultar_openaq_actual():

    from ..apis.openaq import OpenAQAPI

    try:
        api = OpenAQAPI()
        estaciones = api.obtener_estaciones()

        if not estaciones:
            return (
                "OpenAQ: no se encontraron estaciones "
                "en un radio de 25 km alrededor de Huanuco. "
                "Esto no significa que el aire este libre "
                "de contaminacion."
            )

        resultado = [
            "Calidad del aire - OpenAQ",
            f"Estaciones encontradas: {len(estaciones)}",
            "Ultimas mediciones disponibles:"
        ]

        cantidad = 0
        errores = 0

        for estacion in estaciones[:3]:

            sensores = {
                s["id"]: s.get("parameter", {})
                for s in estacion.get("sensors", [])
                if "id" in s
            }

            try:
                datos = api.consultar(
                    f"locations/{estacion['id']}/latest",
                    {"limit": 100}
                )

                for fila in datos.get("results", []):

                    parametro = sensores.get(
                        fila.get("sensorsId"), {}
                    )

                    nombre = parametro.get("name", "")

                    if nombre.lower() not in api.CONTAMINANTES:
                        continue

                    valor = fila.get("value")

                    if valor is None:
                        continue

                    unidad = parametro.get("units", "")
                    fecha = fila.get("datetime", {}).get(
                        "utc", "Sin fecha"
                    )

                    resultado.append(
                        f"- {estacion.get('name')}: "
                        f"{nombre.upper()} = {valor} {unidad}. "
                        f"Fecha UTC: {fecha}"
                    )

                    cantidad += 1

            except Exception:
                errores += 1

        if cantidad == 0:
            resultado.append(
                "No se obtuvieron mediciones verificadas."
            )

        if errores:
            resultado.append(
                f"Estaciones con errores de consulta: {errores}"
            )

        resultado.append(
            "Se consultaron hasta tres estaciones. "
            "Las mediciones pueden no ser recientes."
        )

        return "\n".join(resultado)

    except ValueError:
        return "OpenAQ: revisar la configuracion de OPENAQ_API_KEY."

    except Exception as error:
        return (
            "OpenAQ: no fue posible consultar el servicio. "
            f"Tipo de error: {type(error).__name__}."
        )


def consultar_gdacs_actual():

    from ..apis.gdacs import GDACSAPI
    from concurrent.futures import ThreadPoolExecutor
    import requests

    api = GDACSAPI()

    hoy = datetime.now(
        ZoneInfo(ZONA_HORARIA)
    ).date()

    inicio = hoy - timedelta(days=7)

    def consultar(tipo, nivel):

        try:
            respuesta = requests.get(
                api.BASE_URL,
                params={
                    "eventlist": tipo,
                    "fromdate": inicio.isoformat(),
                    "todate": hoy.isoformat(),
                    "alertlevel": nivel,
                    "pagesize": 100,
                    "pagenumber": 1
                },
                timeout=(5, 10)
            )

            respuesta.raise_for_status()

            return respuesta.json().get("features", []), False

        except Exception:
            return [], True

    combinaciones = [
        (tipo, nivel)
        for tipo in api.TIPOS_EVENTOS
        for nivel in api.NIVELES_ALERTA
    ]

    with ThreadPoolExecutor(max_workers=6) as ejecutor:

        respuestas = list(ejecutor.map(
            lambda par: consultar(*par),
            combinaciones
        ))

    eventos = {}
    errores = 0

    for registros, fallo in respuestas:

        errores += int(fallo)

        for evento in registros:

            p = evento.get("properties", {})

            clave = (
                p.get("eventtype"),
                p.get("eventid")
            )

            eventos[clave] = p

    tipos = {
        "EQ": "Terremoto",
        "FL": "Inundacion",
        "TC": "Ciclon tropical",
        "VO": "Erupcion volcanica",
        "WF": "Incendio forestal",
        "DR": "Sequia"
    }

    resultado = [
        "GDACS - Consulta internacional",
        f"Periodo consultado: {inicio} hasta {hoy}",
        f"Eventos recuperados: {len(eventos)}"
    ]

    ordenados = sorted(
        eventos.values(),
        key=lambda p: str(p.get("fromdate") or ""),
        reverse=True
    )

    for p in ordenados[:8]:

        tipo = tipos.get(
            p.get("eventtype"),
            p.get("eventtype")
        )

        resultado.append(
            f"- {tipo} | "
            f"{p.get('country')} | "
            f"Nivel: {p.get('alertlevel')} | "
            f"Fecha: {p.get('fromdate')}"
        )

    if errores:
        resultado.append(
            f"Consultas con error: {errores}. "
            "Resultados incompletos."
        )

    resultado.append(
        "Consulta limitada a una pagina por tipo y nivel. "
        "No constituye un inventario completo de eventos."
    )

    return "\n".join(resultado)


def consultar_fuentes_directas(mensaje):

    texto = normalizar(mensaje)


    if any(p in texto for p in (
        "openaq", "calidad del aire", "pm2.5", "pm10"
    )):
        return consultar_openaq_actual()

    if "gdacs" in texto and any(p in texto for p in (
        "actual", "hoy", "reciente", "ultimos"
    )):
        return consultar_gdacs_actual()

    if "gdacs" in texto:

        return resumen_fuente(
            "GDACS - Eventos naturales registrados",
            BASE_DIR / "datos/clima/gdacs/eventos_gdacs.csv"
        ) + (
            "\n\nSon registros almacenados, "
            "no alertas actuales verificadas."
        )

    if "nasa power" in texto:

        return resumen_fuente(
            "NASA POWER - Datos historicos de Huanuco",
            BASE_DIR /
            "datos/clima/nasa_power/huanuco_historico_nasa.csv"
        )

    if any(p in texto for p in (
        "openaq",
        "calidad del aire",
        "pm2.5",
        "pm10"
    )):

        return (
            "Clima-IA dispone de una integracion con OpenAQ. "
            "Sin embargo, no hay mediciones de calidad del aire "
            "verificadas disponibles para esta consulta. "
            "No se proporcionaran valores inventados."
        )

    if any(p in texto for p in (
        "predicciones de tus modelos",
        "predicciones propias",
        "predicciones de los modelos",
        "que predicen tus modelos",
        "que predicen los modelos"
    )):

        return (
            "Los seis modelos Random Forest de Clima-IA "
            "predicen temperatura, precipitacion y radiacion solar "
            "a partir de Open-Meteo y NASA POWER.\n\n"
            + obtener_predicciones()
        )

    if any(p in texto for p in (
        "tendencias climaticas se detectaron",
        "tendencias climaticas registradas"
    )):

        resultados = []

        for ruta in sorted(
            RUTAS["tendencias"].glob("tendencias_*.csv")
        ):

            resultados.append(
                resumen_fuente(ruta.stem, ruta, 10)
            )

        return (
            "\n\n".join(resultados)
            if resultados
            else "No hay resultados de tendencias disponibles."
        )

    return None


def obtener_contexto_climatico(mensaje=""):

    texto = normalizar(mensaje)

    hoy = datetime.now(
        ZoneInfo(ZONA_HORARIA)
    ).date()

    manana = hoy + timedelta(days=1)

    pasado_manana = hoy + timedelta(days=2)

    contexto = (
        "Sistema Clima-IA.\n"
        "Ubicación de los datos: Huánuco, Perú.\n"
        f"Fecha actual: {hoy}\n"
        f"Mañana: {manana}\n"
        f"Pasado mañana: {pasado_manana}\n"
        "Open-Meteo proporciona pronósticos externos.\n"
        "Los modelos propios proporcionan estimaciones.\n"
        "No mezclar fuentes ni inventar datos.\n"
        "No confundir alertas estadísticas con oficiales.\n"
        "Utilizar los registros disponibles antes de responder.\n"
        "Si los datos son antiguos, indicar su fecha.\n"
        "Si no existen datos recientes, reconocerlo claramente.\n"
    )

    def contiene(palabras):

        return any(
            palabra in texto
            for palabra in palabras
        )

    # Consultas sobre modelos propios.

    consulta_predicciones = contiene([
        "prediccion",
        "predice",
        "predicen",
        "modelos propios",
        "modelos entrenados",
        "estimacion",
        "aprendizaje automatico"
    ])

    # Evaluación de modelos.

    consulta_evaluacion = contiene([
        "evaluacion",
        "precision",
        "exactitud",
        "rendimiento",
        "mejor modelo",
        "comparacion",
        "comparar",
        "mae",
        "rmse",
        "mse",
        "metricas"
    ])

    # Anomalías climáticas.

    consulta_alertas = contiene([
        "alerta",
        "anomalia",
        "anomalo",
        "anomala",
        "atipico",
        "atipica",
        "inusual",
        "evento extremo",
        "temperatura anormal",
        "lluvia anormal",
        "precipitacion anormal"
    ])

    # Tendencias climáticas.

    consulta_tendencias = contiene([
        "tendencia",
        "evolucion",
        "cambio climatico"
    ])

    # Información histórica.

    consulta_historica = contiene([
        "historico",
        "historica",
        "historial",
        "datos pasados",
        "nasa power"
    ])

    # Pronóstico meteorológico.

    consulta_pronostico = contiene([
        "hoy",
        "manana",
        "pronostico",
        "proximos dias",
        "esta semana",
        "habra",
        "llovera",
        "temperatura actual",
        "clima actual",
        "temperatura maxima",
        "temperatura minima",
        "probabilidad de lluvia"
    ])

    # Anomalías climáticas.
    # Se colocan primero para priorizar estos datos.

    if consulta_alertas:

        print("Consultando anomalías climáticas...")

        contexto += obtener_alertas()

    # Pronósticos meteorológicos externos.

    if consulta_pronostico:

        print("Consultando Open-Meteo...")

        contexto += obtener_pronostico_actual_contexto()

    # Resultados de los modelos entrenados.

    if consulta_predicciones:

        print("Consultando modelos propios...")

        contexto += obtener_predicciones()

    # Evaluación y comparación.

    if consulta_evaluacion:

        print("Consultando evaluación de modelos...")

        contexto += resumir_csv(
            "Evaluación de modelos",
            RUTAS["evaluacion"]
        )

        contexto += resumir_csv(
            "Comparación de modelos",
            RUTAS["comparacion"]
        )

    # Tendencias climáticas.

    if consulta_tendencias:

        print("Consultando tendencias...")

        contexto += obtener_tendencias()

    # Datos históricos.

    if consulta_historica:

        print("Consultando datos históricos...")

        contexto += resumir_csv(
            "Datos meteorológicos históricos",
            RUTAS["datos_historicos"],
            limite=5
        )

    return contexto


# ==========================================================
# EJECUCIÓN DIRECTA
# ==========================================================

if __name__ == "__main__":

    pregunta = input("Escribe una consulta: ")

    contexto = obtener_contexto_climatico(pregunta)

    print(contexto)