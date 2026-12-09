
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt


# ==========================================================
# CONFIGURACIÓN
# ==========================================================

BASE_DIR = Path(__file__).resolve().parents[2]

ARCHIVO_PREDICCIONES = (
    BASE_DIR
    / "resultados_clima"
    / "predicciones"
    / "predicciones_7_dias.csv"
)

CARPETA_GRAFICOS = (
    BASE_DIR
    / "resultados_clima"
    / "graficos_predicciones"
)


# ==========================================================
# CARGAR PREDICCIONES
# ==========================================================

def cargar_predicciones():

    if not ARCHIVO_PREDICCIONES.exists():
        raise FileNotFoundError(
            f"No se encontró el archivo: {ARCHIVO_PREDICCIONES}"
        )

    df = pd.read_csv(ARCHIVO_PREDICCIONES)

    df["fecha"] = pd.to_datetime(df["fecha"])

    if df.empty:
        raise ValueError("El archivo de predicciones está vacío.")

    return df


# ==========================================================
# GENERAR GRÁFICO COMPARATIVO
# ==========================================================

def generar_grafico(
    df,
    columna_open_meteo,
    columna_nasa,
    titulo,
    etiqueta_y,
    nombre_archivo
):

    plt.figure(figsize=(11, 5))

    plt.plot(
        df["fecha"],
        df[columna_open_meteo],
        marker="o",
        linewidth=2,
        label="Open-Meteo"
    )

    plt.plot(
        df["fecha"],
        df[columna_nasa],
        marker="s",
        linewidth=2,
        label="NASA POWER"
    )

    plt.title(titulo)
    plt.xlabel("Fecha")
    plt.ylabel(etiqueta_y)

    plt.xticks(
        df["fecha"],
        df["fecha"].dt.strftime("%d/%m/%Y"),
        rotation=35
    )

    plt.grid(True, linestyle="--", alpha=0.5)
    plt.legend()
    plt.tight_layout()

    ruta_salida = CARPETA_GRAFICOS / nombre_archivo

    plt.savefig(
        ruta_salida,
        dpi=300,
        bbox_inches="tight"
    )

    plt.close()

    print(f"Gráfico generado: {ruta_salida}")


# ==========================================================
# GENERAR TODOS LOS GRÁFICOS
# ==========================================================

def main():

    print("\n========================================")
    print(" VISUALIZACIÓN DE PREDICCIONES - CLIMA IA")
    print("========================================")

    CARPETA_GRAFICOS.mkdir(
        parents=True,
        exist_ok=True
    )

    df = cargar_predicciones()

    generar_grafico(
        df,
        "temperatura_open_meteo",
        "temperatura_nasa_power",
        "Predicción de temperatura - 7 días",
        "Temperatura (°C)",
        "prediccion_temperatura.png"
    )

    generar_grafico(
        df,
        "precipitacion_open_meteo",
        "precipitacion_nasa_power",
        "Predicción de precipitación - 7 días",
        "Precipitación (mm)",
        "prediccion_precipitacion.png"
    )

    generar_grafico(
        df,
        "radiacion_solar_open_meteo",
        "radiacion_solar_nasa_power",
        "Predicción de radiación solar - 7 días",
        "Radiación solar (MJ/m² y kWh/m², respectivamente)",
        "prediccion_radiacion_solar.png"
    )

    print("\n========================================")
    print("VISUALIZACIÓN COMPLETADA")
    print("========================================")


if __name__ == "__main__":
    main()
