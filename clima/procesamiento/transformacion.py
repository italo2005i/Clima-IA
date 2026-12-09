
from pathlib import Path
import json
import pandas as pd
from sklearn.preprocessing import MinMaxScaler


BASE_DIR = Path(__file__).resolve().parents[2]

ARCHIVO_ENTRADA = (
    BASE_DIR / "datos" / "clima" / "procesados"
    / "meteorologia_limpia.csv"
)

CARPETA_SALIDA = (
    BASE_DIR / "datos" / "clima" / "transformados"
)

CARPETA_SALIDA.mkdir(parents=True, exist_ok=True)

ARCHIVO_SALIDA = CARPETA_SALIDA / "meteorologia_transformada.csv"
ARCHIVO_SCALER = CARPETA_SALIDA / "parametros_normalizacion.json"


def cargar_datos():
    if not ARCHIVO_ENTRADA.exists():
        raise FileNotFoundError(
            f"No se encontró el archivo: {ARCHIVO_ENTRADA}"
        )

    df = pd.read_csv(ARCHIVO_ENTRADA)

    if df.empty:
        raise ValueError("El archivo está vacío.")

    print(f"[OK] Registros cargados: {len(df)}")

    return df


def transformar_datos(df):
    df = df.copy()

    if "fecha" not in df.columns:
        raise ValueError("No existe la columna fecha.")

    df["fecha"] = pd.to_datetime(
        df["fecha"],
        errors="coerce"
    )

    df = df.dropna(subset=["fecha"])
    df = df.sort_values("fecha").reset_index(drop=True)

    columnas_numericas = df.select_dtypes(
        include="number"
    ).columns.tolist()

    if not columnas_numericas:
        raise ValueError("No existen variables numéricas.")

    # Normalización Min-Max
    scaler = MinMaxScaler()

    df[columnas_numericas] = scaler.fit_transform(
        df[columnas_numericas]
    )

    # Guardar parámetros de normalización
    parametros = {}

    for indice, columna in enumerate(columnas_numericas):
        parametros[columna] = {
            "minimo": float(scaler.data_min_[indice]),
            "maximo": float(scaler.data_max_[indice]),
            "escala": float(scaler.scale_[indice]),
            "desplazamiento": float(scaler.min_[indice])
        }

    with open(ARCHIVO_SCALER, "w", encoding="utf-8") as archivo:
        json.dump(
            parametros,
            archivo,
            indent=4,
            ensure_ascii=False
        )

    print(f"[OK] Variables normalizadas: {len(columnas_numericas)}")

    return df


def guardar_datos(df):
    df.to_csv(
        ARCHIVO_SALIDA,
        index=False,
        encoding="utf-8-sig"
    )

    print(f"[OK] Dataset transformado: {ARCHIVO_SALIDA}")
    print(f"[OK] Parámetros guardados: {ARCHIVO_SCALER}")


def main():
    print("=" * 55)
    print("       TRANSFORMACIÓN DE DATOS CLIMÁTICOS")
    print("=" * 55)

    datos = cargar_datos()
    transformados = transformar_datos(datos)
    guardar_datos(transformados)

    print("\nTransformación finalizada.")


if __name__ == "__main__":
    main()
