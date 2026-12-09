
from pathlib import Path
import json
import joblib
import pandas as pd

from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score


# =====================================================
# CONFIGURACIÓN
# =====================================================

BASE_DIR = Path(__file__).resolve().parents[2]

ARCHIVO_DATOS = (
    BASE_DIR / "datos" / "clima" / "procesados"
    / "meteorologia_limpia.csv"
)

CARPETA_MODELOS = BASE_DIR / "modelos_clima"

HORIZONTE_PREDICCION = 7
PORCENTAJE_ENTRENAMIENTO = 0.80

RETRASOS = [1, 2, 3, 7, 14, 30]


# =====================================================
# VARIABLES Y FUENTES
# =====================================================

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
# CARGAR DATOS
# =====================================================

def cargar_datos():

    if not ARCHIVO_DATOS.exists():
        raise FileNotFoundError(
            f"No se encontró el archivo: {ARCHIVO_DATOS}"
        )

    df = pd.read_csv(ARCHIVO_DATOS)

    if "fecha" not in df.columns:
        raise ValueError("No existe la columna fecha.")

    df["fecha"] = pd.to_datetime(
        df["fecha"],
        errors="coerce"
    )

    df = df.dropna(subset=["fecha"])

    df = df.sort_values("fecha")

    df = df.drop_duplicates(
        subset=["fecha"],
        keep="last"
    ).reset_index(drop=True)

    print(f"[OK] Registros cargados: {len(df)}")

    return df


# =====================================================
# CREAR VARIABLES TEMPORALES
# =====================================================

def crear_caracteristicas(serie, fechas):

    datos = pd.DataFrame({
        "valor": serie.astype(float).values,
        "fecha": pd.to_datetime(fechas).values
    })

    for retraso in RETRASOS:
        datos[f"lag_{retraso}"] = (
            datos["valor"].shift(retraso)
        )

    datos["promedio_7"] = (
        datos["valor"].shift(1).rolling(7).mean()
    )

    datos["promedio_14"] = (
        datos["valor"].shift(1).rolling(14).mean()
    )

    datos["promedio_30"] = (
        datos["valor"].shift(1).rolling(30).mean()
    )

    datos["mes"] = datos["fecha"].dt.month
    datos["dia"] = datos["fecha"].dt.day
    datos["dia_semana"] = datos["fecha"].dt.day_of_week
    datos["dia_anual"] = datos["fecha"].dt.dayofyear

    datos = datos.dropna().reset_index(drop=True)

    columnas = [
        columna for columna in datos.columns
        if columna not in ["valor", "fecha"]
    ]

    X = datos[columnas]
    y = datos["valor"]

    return X, y, columnas


# =====================================================
# ENTRENAR MODELO
# =====================================================

def entrenar_modelo(df, variable, fuente, columna):

    if columna not in df.columns:
        print(f"[AVISO] No existe la columna {columna}")
        return None

    datos = df[["fecha", columna]].copy()

    datos[columna] = pd.to_numeric(
        datos[columna],
        errors="coerce"
    )

    datos = datos.dropna().sort_values("fecha")

    if len(datos) < 100:
        print(f"[AVISO] Datos insuficientes para {columna}")
        return None

    X, y, columnas = crear_caracteristicas(
        datos[columna],
        datos["fecha"]
    )

    if len(X) < 100:
        print(f"[AVISO] Registros insuficientes después de crear variables.")
        return None

    # División cronológica 80/20
    punto_corte = int(len(X) * PORCENTAJE_ENTRENAMIENTO)

    X_train = X.iloc[:punto_corte]
    X_test = X.iloc[punto_corte:]

    y_train = y.iloc[:punto_corte]
    y_test = y.iloc[punto_corte:]

    modelo = RandomForestRegressor(
        n_estimators=200,
        max_depth=15,
        min_samples_leaf=2,
        random_state=42,
        n_jobs=-1
    )

    print(f"\nEntrenando {variable} - {fuente}...")

    modelo.fit(X_train, y_train)

    predicciones = modelo.predict(X_test)

    mae = mean_absolute_error(y_test, predicciones)

    rmse = mean_squared_error(
        y_test,
        predicciones
    ) ** 0.5

    r2 = r2_score(y_test, predicciones)

    # Guardar modelo
    carpeta = CARPETA_MODELOS / variable
    carpeta.mkdir(parents=True, exist_ok=True)

    ruta_modelo = carpeta / f"{fuente}_modelo.joblib"

    joblib.dump(modelo, ruta_modelo)

    # Guardar configuración del modelo
    configuracion = {
        "variable": variable,
        "fuente": fuente,
        "columna_objetivo": columna,
        "horizonte_dias": HORIZONTE_PREDICCION,
        "algoritmo": "RandomForestRegressor",
        "registros_entrenamiento": len(X_train),
        "registros_prueba": len(X_test),
        "caracteristicas": columnas,
        "fecha_inicio": str(datos["fecha"].min().date()),
        "fecha_fin": str(datos["fecha"].max().date()),
        "mae": float(mae),
        "rmse": float(rmse),
        "r2": float(r2)
    }

    ruta_configuracion = (
        carpeta / f"{fuente}_configuracion.json"
    )

    with open(
        ruta_configuracion,
        "w",
        encoding="utf-8"
    ) as archivo:
        json.dump(
            configuracion,
            archivo,
            indent=4,
            ensure_ascii=False
        )

    print(f"[OK] Modelo guardado: {ruta_modelo}")
    print(f"MAE:  {mae:.6f}")
    print(f"RMSE: {rmse:.6f}")
    print(f"R²:   {r2:.6f}")

    return configuracion


# =====================================================
# ENTRENAMIENTO GENERAL
# =====================================================

def main():

    print("=" * 60)
    print("       ENTRENAMIENTO DE MODELOS CLIMA-IA")
    print("=" * 60)

    print(f"Horizonte de predicción: {HORIZONTE_PREDICCION} días")
    print("Algoritmo: Random Forest Regressor")
    print("División: 80% entrenamiento / 20% prueba")

    df = cargar_datos()

    resultados = []

    for variable, fuentes in VARIABLES.items():

        print("\n" + "=" * 60)
        print(f"VARIABLE: {variable.upper()}")
        print("=" * 60)

        for fuente, columna in fuentes.items():

            resultado = entrenar_modelo(
                df,
                variable,
                fuente,
                columna
            )

            if resultado is not None:
                resultados.append(resultado)

    # Guardar resumen
    if resultados:

        resumen = pd.DataFrame(resultados)

        carpeta_resumen = BASE_DIR / "resultados_clima"
        carpeta_resumen.mkdir(exist_ok=True)

        ruta_resumen = (
            carpeta_resumen / "resumen_entrenamiento.csv"
        )

        resumen.to_csv(
            ruta_resumen,
            index=False,
            encoding="utf-8-sig"
        )

        print("\n" + "=" * 60)
        print("RESUMEN DEL ENTRENAMIENTO")
        print("=" * 60)

        print(
            resumen[
                ["variable", "fuente", "mae", "rmse", "r2"]
            ].to_string(index=False)
        )

        print(f"\n[OK] Resumen guardado: {ruta_resumen}")

    else:
        print("[ERROR] No se pudo entrenar ningún modelo.")

    print("\nEntrenamiento finalizado.")


if __name__ == "__main__":
    main()
