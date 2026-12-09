
from pathlib import Path
import numpy as np
import pandas as pd


BASE_DIR = Path(__file__).resolve().parents[2]

CARPETA_DATASETS = BASE_DIR / "datos" / "clima" / "datasets"
CARPETA_SALIDA = BASE_DIR / "resultados_clima" / "tendencias"

CARPETA_SALIDA.mkdir(parents=True, exist_ok=True)


DATASETS = {
    "temperatura": "dataset_temperatura.csv",
    "precipitacion": "dataset_precipitacion.csv",
    "radiacion_solar": "dataset_radiacion_solar.csv"
}


COLUMNAS_CALENDARIO = [
    "dia",
    "mes",
    "año",
    "dia_semana"
]


def cargar_dataset(nombre, archivo):
    ruta = CARPETA_DATASETS / archivo

    if not ruta.exists():
        print(f"[AVISO] No existe el dataset: {ruta}")
        return None

    df = pd.read_csv(ruta)

    if df.empty:
        print(f"[AVISO] Dataset vacío: {nombre}")
        return None

    df["fecha"] = pd.to_datetime(
        df["fecha"],
        errors="coerce"
    )

    df = df.dropna(subset=["fecha"])
    df = df.sort_values("fecha")

    return df


def calcular_tendencia(df, columna):
    datos = df[["fecha", columna]].dropna().copy()

    if len(datos) < 2:
        return None

    # Tiempo transcurrido expresado en años
    tiempo = (
        datos["fecha"] - datos["fecha"].min()
    ).dt.total_seconds() / (365.25 * 24 * 60 * 60)

    valores = datos[columna].astype(float)

    pendiente, intercepto = np.polyfit(
        tiempo,
        valores,
        1
    )

    if pendiente > 0.000001:
        direccion = "Creciente"
    elif pendiente < -0.000001:
        direccion = "Decreciente"
    else:
        direccion = "Estable"

    return {
        "variable": columna,
        "pendiente_anual": float(pendiente),
        "intercepto": float(intercepto),
        "tendencia": direccion,
        "registros": len(datos)
    }


def analizar_tendencias(nombre, df):
    columnas = [
        columna
        for columna in df.select_dtypes(include="number").columns
        if columna not in COLUMNAS_CALENDARIO
    ]

    resultados = []

    for columna in columnas:
        resultado = calcular_tendencia(df, columna)

        if resultado is not None:
            resultados.append(resultado)

    if not resultados:
        print(f"[AVISO] No hay tendencias calculables para {nombre}.")
        return

    tendencias = pd.DataFrame(resultados)

    # Guardar tendencias
    ruta_tendencias = (
        CARPETA_SALIDA / f"tendencias_{nombre}.csv"
    )

    tendencias.to_csv(
        ruta_tendencias,
        index=False,
        encoding="utf-8-sig"
    )

    # Promedios mensuales
    promedios_mensuales = (
        df.groupby(df["fecha"].dt.month)[columnas]
        .mean()
        .reset_index()
        .rename(columns={"fecha": "mes"})
    )

    ruta_mensual = (
        CARPETA_SALIDA / f"promedios_mensuales_{nombre}.csv"
    )

    promedios_mensuales.to_csv(
        ruta_mensual,
        index=False,
        encoding="utf-8-sig"
    )

    # Promedios anuales
    promedios_anuales = (
        df.groupby(df["fecha"].dt.year)[columnas]
        .mean()
        .reset_index()
        .rename(columns={"fecha": "año"})
    )

    ruta_anual = (
        CARPETA_SALIDA / f"promedios_anuales_{nombre}.csv"
    )

    promedios_anuales.to_csv(
        ruta_anual,
        index=False,
        encoding="utf-8-sig"
    )

    print(f"\n[OK] Tendencias de {nombre}")
    print(tendencias[["variable", "tendencia", "pendiente_anual"]])
    print(f"[OK] Resultados guardados en {CARPETA_SALIDA}")


def main():
    print("=" * 55)
    print("          ANÁLISIS DE TENDENCIAS CLIMÁTICAS")
    print("=" * 55)

    for nombre, archivo in DATASETS.items():
        df = cargar_dataset(nombre, archivo)

        if df is not None:
            analizar_tendencias(nombre, df)

    print("\nAnálisis de tendencias finalizado.")


if __name__ == "__main__":
    main()
