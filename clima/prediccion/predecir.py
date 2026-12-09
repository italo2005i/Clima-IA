
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import json

import joblib
import numpy as np
import pandas as pd


# ==========================================================
# CONFIGURACIÓN
# ==========================================================

BASE_DIR = Path(__file__).resolve().parents[2]

ARCHIVO_DATOS = (
    BASE_DIR / "datos" / "clima" /
    "procesados" / "meteorologia_limpia.csv"
)

CARPETA_MODELOS = BASE_DIR / "modelos_clima"

CARPETA_RESULTADOS = (
    BASE_DIR / "resultados_clima" / "predicciones"
)

HORIZONTE_DIAS = 7

ZONA_HORARIA = "America/Lima"

VARIABLES = {
    "temperatura": {
        "open_meteo": "temperatura_media_open_meteo",
        "nasa_power": "temperatura_media_nasa_power"
    },
    "precipitacion": {
        "open_meteo": "precipitacion_open_meteo",
        "nasa_power": "precipitacion_nasa_power"
    },
    "radiacion_solar": {
        "open_meteo": "radiacion_solar_open_meteo",
        "nasa_power": "radiacion_solar_nasa_power"
    }
}


# ==========================================================
# CARGAR DATOS HISTÓRICOS
# ==========================================================

def cargar_datos():

    if not ARCHIVO_DATOS.exists():
        raise FileNotFoundError(
            f"No se encontró el archivo: {ARCHIVO_DATOS}"
        )

    df = pd.read_csv(ARCHIVO_DATOS)

    if "fecha" not in df.columns:
        raise ValueError(
            "El dataset no contiene la columna fecha."
        )

    df["fecha"] = pd.to_datetime(
        df["fecha"],
        errors="coerce"
    )

    df = df.dropna(subset=["fecha"])

    df = df.sort_values("fecha")
    df = df.drop_duplicates(subset=["fecha"])
    df = df.reset_index(drop=True)

    if len(df) < 30:
        raise ValueError(
            "Se necesitan al menos 30 registros históricos."
        )

    return df


# ==========================================================
# GENERAR CARACTERÍSTICAS
# ==========================================================

def generar_caracteristicas(valores, fecha):

    valores = np.asarray(valores, dtype=float)

    caracteristicas = {}

    caracteristicas["lag_1"] = valores[-1]
    caracteristicas["lag_2"] = valores[-2]
    caracteristicas["lag_3"] = valores[-3]
    caracteristicas["lag_7"] = valores[-7]
    caracteristicas["lag_14"] = valores[-14]
    caracteristicas["lag_30"] = valores[-30]

    caracteristicas["promedio_7"] = np.mean(
        valores[-7:]
    )

    caracteristicas["promedio_14"] = np.mean(
        valores[-14:]
    )

    caracteristicas["promedio_30"] = np.mean(
        valores[-30:]
    )

    caracteristicas["mes"] = fecha.month
    caracteristicas["dia"] = fecha.day
    caracteristicas["dia_semana"] = fecha.day_of_week
    caracteristicas["dia_anual"] = fecha.day_of_year

    return caracteristicas


# ==========================================================
# GENERAR PREDICCIONES RECURSIVAS
# ==========================================================

def predecir_modelo(
    variable,
    fuente,
    columna,
    fechas_futuras,
    datos
):

    ruta_modelo = (
        CARPETA_MODELOS /
        variable /
        f"{fuente}_modelo.joblib"
    )

    ruta_configuracion = (
        CARPETA_MODELOS /
        variable /
        f"{fuente}_configuracion.json"
    )

    if not ruta_modelo.exists():
        raise FileNotFoundError(
            f"No existe el modelo: {ruta_modelo}"
        )

    if not ruta_configuracion.exists():
        raise FileNotFoundError(
            f"No existe la configuración: {ruta_configuracion}"
        )

    if columna not in datos.columns:
        raise ValueError(
            f"No existe la columna {columna} en los datos."
        )

    modelo = joblib.load(ruta_modelo)

    with open(
        ruta_configuracion,
        "r",
        encoding="utf-8"
    ) as archivo:

        configuracion = json.load(archivo)

    valores = (
        datos[["fecha", columna]]
        .dropna(subset=[columna])
        .sort_values("fecha")[columna]
        .astype(float)
        .tolist()
    )

    if len(valores) < 30:
        raise ValueError(
            f"Datos insuficientes para {variable} - {fuente}"
        )

    caracteristicas_modelo = configuracion[
        "caracteristicas"
    ]

    predicciones = []

    for fecha in fechas_futuras:

        caracteristicas = generar_caracteristicas(
            valores,
            fecha
        )

        X = pd.DataFrame(
            [caracteristicas],
            columns=caracteristicas_modelo
        )

        prediccion = float(
            modelo.predict(X)[0]
        )

        if variable in [
            "precipitacion",
            "radiacion_solar"
        ]:
            prediccion = max(0.0, prediccion)

        predicciones.append(prediccion)

        valores.append(prediccion)

    return predicciones


# ==========================================================
# PROCESO PRINCIPAL
# ==========================================================

def main():

    print("\n==========================================")
    print("       PREDICCIÓN CLIMÁTICA - CLIMA-IA")
    print("==========================================")

    df = cargar_datos()

    fecha_actual = datetime.now(
        ZoneInfo(ZONA_HORARIA)
    ).date()

    fecha_inicio = pd.Timestamp(fecha_actual) + pd.Timedelta(days=1)

    fechas_futuras = pd.date_range(
        start=fecha_inicio,
        periods=HORIZONTE_DIAS,
        freq="D"
    )

    print(f"\nÚltima fecha histórica: {df['fecha'].max().date()}")
    print(f"Fecha de generación: {fecha_actual}")
    print(f"Primera fecha predicha: {fechas_futuras[0].date()}")
    print(f"Horizonte: {HORIZONTE_DIAS} días")

    resultados = pd.DataFrame({
        "fecha": fechas_futuras
    })

    errores = []

    for variable, fuentes in VARIABLES.items():

        for fuente, columna in fuentes.items():

            print(
                f"\nPrediciendo: "
                f"{variable.upper()} - {fuente.upper()}"
            )

            try:

                predicciones = predecir_modelo(
                    variable,
                    fuente,
                    columna,
                    fechas_futuras,
                    df
                )

                nombre_columna = (
                    f"{variable}_{fuente}"
                )

                resultados[nombre_columna] = predicciones

                for fecha, valor in zip(
                    fechas_futuras,
                    predicciones
                ):

                    print(
                        f"{fecha.date()} -> {valor:.4f}"
                    )

            except Exception as error:

                errores.append(
                    f"{variable} - {fuente}: {error}"
                )

                print(f"ERROR: {error}")

    columnas_prediccion = [
        columna
        for columna in resultados.columns
        if columna != "fecha"
    ]

    if not columnas_prediccion:
        raise RuntimeError(
            "No se pudo generar ninguna predicción."
        )

    # ======================================================
    # GUARDAR RESULTADOS
    # ======================================================

    CARPETA_RESULTADOS.mkdir(
        parents=True,
        exist_ok=True
    )

    archivo_salida = (
        CARPETA_RESULTADOS /
        "predicciones_7_dias.csv"
    )

    resultados.to_csv(
        archivo_salida,
        index=False,
        date_format="%Y-%m-%d"
    )

    print("\n==========================================")
    print("PREDICCIONES COMPLETADAS")
    print("==========================================")

    print(f"\nArchivo generado: {archivo_salida}")

    print("\nRESUMEN DE PREDICCIONES:")
    print(resultados.to_string(index=False))

    if errores:

        print("\nMODELOS CON ERRORES:")

        for error in errores:
            print(f"- {error}")


if __name__ == "__main__":
    main()
