
from pathlib import Path
import pandas as pd


BASE_DIR = Path(__file__).resolve().parents[2]

ARCHIVO_ENTRADA = (
    BASE_DIR / "datos" / "clima" / "transformados"
    / "meteorologia_transformada.csv"
)

CARPETA_SALIDA = BASE_DIR / "datos" / "clima" / "datasets"

CARPETA_SALIDA.mkdir(parents=True, exist_ok=True)


VARIABLES = {
    "temperatura": [
        "temperatura_media_open_meteo",
        "temperatura_maxima_open_meteo",
        "temperatura_minima_open_meteo",
        "temperatura_media_nasa_power",
        "temperatura_maxima_nasa_power",
        "temperatura_minima_nasa_power"
    ],

    "precipitacion": [
        "precipitacion_open_meteo",
        "precipitacion_nasa_power"
    ],

    "radiacion_solar": [
        "radiacion_solar_open_meteo",
        "radiacion_solar_nasa_power"
    ]
}


def cargar_datos():
    if not ARCHIVO_ENTRADA.exists():
        raise FileNotFoundError(
            f"No se encontró el archivo: {ARCHIVO_ENTRADA}"
        )

    df = pd.read_csv(ARCHIVO_ENTRADA)

    if df.empty:
        raise ValueError("El archivo está vacío.")

    df["fecha"] = pd.to_datetime(
        df["fecha"],
        errors="coerce"
    )

    df = df.dropna(subset=["fecha"])
    df = df.sort_values("fecha").reset_index(drop=True)

    print(f"[OK] Registros cargados: {len(df)}")

    return df


def generar_datasets(df):
    resultados = {}

    for nombre, columnas in VARIABLES.items():

        columnas_disponibles = [
            columna for columna in columnas
            if columna in df.columns
        ]

        if not columnas_disponibles:
            print(f"[AVISO] No hay variables para {nombre}.")
            continue

        dataset = df[
            ["fecha"] + columnas_disponibles
        ].copy()

        dataset = dataset.dropna(
            subset=columnas_disponibles,
            how="all"
        )

        # Crear variables temporales para futuros modelos
        dataset["dia"] = dataset["fecha"].dt.day
        dataset["mes"] = dataset["fecha"].dt.month
        dataset["año"] = dataset["fecha"].dt.year
        dataset["dia_semana"] = dataset["fecha"].dt.dayofweek

        ruta = CARPETA_SALIDA / f"dataset_{nombre}.csv"

        dataset.to_csv(
            ruta,
            index=False,
            encoding="utf-8-sig"
        )

        resultados[nombre] = dataset

        print(
            f"[OK] Dataset {nombre}: "
            f"{len(dataset)} registros"
        )
        print(f"     Archivo: {ruta}")

    return resultados


def main():
    print("=" * 55)
    print("          GENERACIÓN DE DATASETS")
    print("=" * 55)

    datos = cargar_datos()
    generar_datasets(datos)

    print("\nGeneración de datasets finalizada.")


if __name__ == "__main__":
    main()
