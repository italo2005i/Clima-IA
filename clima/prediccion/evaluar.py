
from pathlib import Path
import json
import joblib
import pandas as pd
import numpy as np

from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score
)

# =====================================================
# CONFIGURACIÓN
# =====================================================

BASE_DIR = Path(__file__).resolve().parents[2]

ARCHIVO_DATOS = (
    BASE_DIR / "datos" / "clima" / "procesados"
    / "meteorologia_limpia.csv"
)

CARPETA_MODELOS = BASE_DIR / "modelos_clima"

ARCHIVO_RESULTADOS = (
    BASE_DIR / "resultados_clima" / "analisis"
    / "evaluacion_modelos.csv"
)

RETRASOS = [1, 2, 3, 7, 14, 30]
VENTANAS = [7, 14, 30]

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


# =====================================================
# CREAR CARACTERÍSTICAS
# =====================================================

def crear_caracteristicas(serie):

    datos = pd.DataFrame({
        "valor": serie.values,
        "fecha": pd.to_datetime(serie.index)
    })

    for retraso in RETRASOS:
        datos[f"lag_{retraso}"] = (
            datos["valor"].shift(retraso)
        )

    for ventana in VENTANAS:
        datos[f"promedio_{ventana}"] = (
            datos["valor"]
            .shift(1)
            .rolling(ventana)
            .mean()
        )

    datos["mes"] = datos["fecha"].dt.month
    datos["dia"] = datos["fecha"].dt.day
    datos["dia_semana"] = datos["fecha"].dt.day_of_week
    datos["dia_anual"] = datos["fecha"].dt.day_of_year

    datos = datos.dropna()

    X = datos.drop(columns=["valor", "fecha"])
    y = datos["valor"]

    return X, y


# =====================================================
# EVALUAR MODELO
# =====================================================

def evaluar_modelo(df, variable, fuente, columna):

    carpeta_variable = CARPETA_MODELOS / variable

    ruta_modelo = (
        carpeta_variable / f"{fuente}_modelo.joblib"
    )

    ruta_config = (
        carpeta_variable / f"{fuente}_configuracion.json"
    )

    if not ruta_modelo.exists():
        print(f"Modelo no encontrado: {ruta_modelo}")
        return None

    if not ruta_config.exists():
        print(f"Configuración no encontrada: {ruta_config}")
        return None

    modelo = joblib.load(ruta_modelo)

    with open(ruta_config, "r", encoding="utf-8") as archivo:
        config = json.load(archivo)

    datos = df[["fecha", columna]].copy()

    datos[columna] = pd.to_numeric(
        datos[columna],
        errors="coerce"
    )

    datos = (
        datos.dropna()
        .sort_values("fecha")
        .set_index("fecha")
    )

    X, y = crear_caracteristicas(datos[columna])

    # División cronológica 80/20, igual que el entrenamiento.
    cantidad_entrenamiento = int(len(X) * 0.80)

    X_test = X.iloc[cantidad_entrenamiento:]
    y_test = y.iloc[cantidad_entrenamiento:]

    if X_test.empty:
        print(f"Sin datos de prueba: {variable} - {fuente}")
        return None

    caracteristicas = config["caracteristicas"]

    faltantes = [
        nombre for nombre in caracteristicas
        if nombre not in X_test.columns
    ]

    if faltantes:
        raise ValueError(
            f"Características faltantes en {variable} "
            f"({fuente}): {faltantes}"
        )

    X_test = X_test[caracteristicas]

    predicciones = modelo.predict(X_test)

    mae = mean_absolute_error(y_test, predicciones)

    rmse = np.sqrt(
        mean_squared_error(y_test, predicciones)
    )

    r2 = r2_score(y_test, predicciones)

    resultado = {
        "variable": variable,
        "fuente": fuente,
        "MAE": round(float(mae), 4),
        "RMSE": round(float(rmse), 4),
        "R2": round(float(r2), 4),
        "registros_evaluados": len(y_test)
    }

    print("\n====================================")
    print(f"VARIABLE: {variable.upper()}")
    print(f"FUENTE: {fuente.upper()}")
    print(f"MAE: {mae:.4f}")
    print(f"RMSE: {rmse:.4f}")
    print(f"R2: {r2:.4f}")
    print(f"REGISTROS: {len(y_test)}")
    print("====================================")

    return resultado


# =====================================================
# PROCESO PRINCIPAL
# =====================================================

def main():

    print("\nINICIANDO EVALUACIÓN DE MODELOS CLIMÁTICOS")

    if not ARCHIVO_DATOS.exists():
        raise FileNotFoundError(
            f"No se encontró el archivo: {ARCHIVO_DATOS}"
        )

    df = pd.read_csv(ARCHIVO_DATOS)

    df["fecha"] = pd.to_datetime(
        df["fecha"],
        errors="coerce"
    )

    df = (
        df.dropna(subset=["fecha"])
        .sort_values("fecha")
        .drop_duplicates(subset=["fecha"])
    )

    resultados = []

    for variable, fuentes in VARIABLES.items():

        for fuente, columna in fuentes.items():

            if columna not in df.columns:
                print(f"Columna no encontrada: {columna}")
                continue

            resultado = evaluar_modelo(
                df,
                variable,
                fuente,
                columna
            )

            if resultado is not None:
                resultados.append(resultado)

    if resultados:

        ARCHIVO_RESULTADOS.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        pd.DataFrame(resultados).to_csv(
            ARCHIVO_RESULTADOS,
            index=False,
            encoding="utf-8-sig"
        )

        print("\nEVALUACIÓN COMPLETADA")
        print(f"Modelos evaluados: {len(resultados)}")
        print(f"Archivo generado: {ARCHIVO_RESULTADOS}")

    else:
        print("\nNo se pudo evaluar ningún modelo.")


if __name__ == "__main__":
    main()
