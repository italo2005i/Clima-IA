from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt


# ==========================================================
# CONFIGURACIÓN
# ==========================================================

BASE_DIR = Path(__file__).resolve().parents[2]

ARCHIVO_EVALUACION = (
    BASE_DIR
    / "resultados_clima"
    / "analisis"
    / "evaluacion_modelos.csv"
)

ARCHIVO_ENTRENAMIENTO = (
    BASE_DIR
    / "resultados_clima"
    / "resumen_entrenamiento.csv"
)

CARPETA_RESULTADOS = (
    BASE_DIR
    / "resultados_clima"
    / "comparacion_modelos"
)


# ==========================================================
# CARGAR RESULTADOS
# ==========================================================

def cargar_resultados():

    if not ARCHIVO_EVALUACION.exists():
        raise FileNotFoundError(
            f"No se encontró: {ARCHIVO_EVALUACION}"
        )

    df = pd.read_csv(ARCHIVO_EVALUACION)

    if df.empty:
        raise ValueError("El archivo de evaluación está vacío.")

    # Normalizar nombres de columnas
    df.columns = (
        df.columns
        .str.strip()
        .str.lower()
        .str.replace(" ", "_")
    )

    # Reconocer posibles nombres alternativos
    equivalencias = {
        "fuente_datos": "fuente",
        "modelo": "fuente",
        "variable_climatica": "variable",
        "error_absoluto_medio": "mae",
        "error_cuadratico_medio": "rmse",
        "coeficiente_determinacion": "r2",
        "registros_evaluacion": "registros"
    }

    df = df.rename(columns=equivalencias)

    columnas = ["variable", "fuente", "mae", "rmse", "r2"]

    faltantes = [
        columna for columna in columnas
        if columna not in df.columns
    ]

    if faltantes:
        print("\nCOLUMNAS ENCONTRADAS:")
        print(df.columns.tolist())

        raise ValueError(
            f"Faltan columnas en evaluación: {faltantes}"
        )

    return df

# ==========================================================
# CLASIFICAR MODELOS
# ==========================================================

def clasificar_modelos(df):

    resultados = []

    for variable, grupo in df.groupby("variable"):

        grupo = grupo.copy()

        # Menor MAE y RMSE son mejores.
        # Mayor R2 es mejor.
        grupo["puesto_mae"] = grupo["mae"].rank(
            ascending=True,
            method="min"
        )

        grupo["puesto_rmse"] = grupo["rmse"].rank(
            ascending=True,
            method="min"
        )

        grupo["puesto_r2"] = grupo["r2"].rank(
            ascending=False,
            method="min"
        )

        grupo["puntuacion"] = (
            grupo["puesto_mae"]
            + grupo["puesto_rmse"]
            + grupo["puesto_r2"]
        )

        grupo = grupo.sort_values(
            ["puntuacion", "mae", "rmse"]
        )

        resultados.append(grupo)

    return pd.concat(resultados, ignore_index=True)


# ==========================================================
# GENERAR GRÁFICOS
# ==========================================================

def generar_graficos(df):

    metricas = [
        ("mae", "MAE"),
        ("rmse", "RMSE"),
        ("r2", "R²")
    ]

    for variable, grupo in df.groupby("variable"):

        for columna, nombre in metricas:

            plt.figure(figsize=(9, 5))

            etiquetas = grupo["fuente"].str.upper()

            plt.bar(
                etiquetas,
                grupo[columna]
            )

            plt.title(
                f"Comparación de {nombre} - {variable.upper()}"
            )

            plt.xlabel("Fuente de datos")
            plt.ylabel(nombre)

            plt.grid(
                axis="y",
                linestyle="--",
                alpha=0.4
            )

            plt.tight_layout()

            archivo = (
                CARPETA_RESULTADOS
                / f"{variable}_{columna}.png"
            )

            plt.savefig(
                archivo,
                dpi=300,
                bbox_inches="tight"
            )

            plt.close()

            print(f"Gráfico generado: {archivo}")


# ==========================================================
# PROCESO PRINCIPAL
# ==========================================================

def main():

    print("\n========================================")
    print(" COMPARACIÓN DE MODELOS - CLIMA IA")
    print("========================================")

    CARPETA_RESULTADOS.mkdir(
        parents=True,
        exist_ok=True
    )

    df = cargar_resultados()

    df = clasificar_modelos(df)

    archivo_csv = (
        CARPETA_RESULTADOS
        / "comparacion_modelos.csv"
    )

    df.to_csv(
        archivo_csv,
        index=False
    )

    print("\nRESULTADOS COMPARATIVOS:")

    for variable, grupo in df.groupby("variable"):

        mejor = grupo.iloc[0]

        print(f"\nVARIABLE: {variable.upper()}")
        print(f"Mejor fuente: {mejor['fuente']}")
        print(f"MAE: {mejor['mae']:.4f}")
        print(f"RMSE: {mejor['rmse']:.4f}")
        print(f"R2: {mejor['r2']:.4f}")

    generar_graficos(df)

    print("\n========================================")
    print("COMPARACIÓN COMPLETADA")
    print(f"Archivo generado: {archivo_csv}")
    print("========================================")


if __name__ == "__main__":
    main()
