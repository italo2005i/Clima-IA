
from pathlib import Path
import pandas as pd


BASE_DIR = Path(__file__).resolve().parents[2]

CARPETA_DATASETS = BASE_DIR / "datos" / "clima" / "datasets"
CARPETA_RESULTADOS = BASE_DIR / "resultados_clima" / "analisis"

CARPETA_RESULTADOS.mkdir(parents=True, exist_ok=True)


DATASETS = {
    "temperatura": "dataset_temperatura.csv",
    "precipitacion": "dataset_precipitacion.csv",
    "radiacion_solar": "dataset_radiacion_solar.csv"
}


def analizar_dataset(nombre, archivo):
    ruta = CARPETA_DATASETS / archivo

    if not ruta.exists():
        print(f"[AVISO] No existe: {ruta}")
        return None

    df = pd.read_csv(ruta)

    if df.empty:
        print(f"[AVISO] Dataset vacío: {nombre}")
        return None

    columnas_numericas = df.select_dtypes(
        include="number"
    ).columns

    estadisticas = df[columnas_numericas].describe().T

    estadisticas["valores_nulos"] = (
        df[columnas_numericas].isnull().sum()
    )

    estadisticas["valores_unicos"] = (
        df[columnas_numericas].nunique()
    )

    salida = CARPETA_RESULTADOS / f"analisis_{nombre}.csv"

    estadisticas.to_csv(
        salida,
        encoding="utf-8-sig"
    )

    print(f"\n[OK] Análisis de {nombre}")
    print(f"Registros: {len(df)}")
    print(f"Variables analizadas: {len(columnas_numericas)}")
    print(f"Resultado: {salida}")

    return estadisticas


def main():
    print("=" * 55)
    print("          ANÁLISIS CLIMÁTICO")
    print("=" * 55)

    for nombre, archivo in DATASETS.items():
        analizar_dataset(nombre, archivo)

    print("\nAnálisis climático finalizado.")


if __name__ == "__main__":
    main()
