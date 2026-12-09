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