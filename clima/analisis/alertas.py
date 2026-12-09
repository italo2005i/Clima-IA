
from pathlib import Path
import pandas as pd


BASE_DIR = Path(__file__).resolve().parents[2]

CARPETA_DATASETS = BASE_DIR / "datos" / "clima" / "datasets"
CARPETA_SALIDA = BASE_DIR / "resultados_clima" / "alertas"

CARPETA_SALIDA.mkdir(parents=True, exist_ok=True)


DATASETS = {
    "temperatura": "dataset_temperatura.csv",
    "precipitacion": "dataset_precipitacion.csv",
    "radiacion_solar": "dataset_radiacion_solar.csv"
}


def cargar_dataset(nombre, archivo):
    ruta = CARPETA_DATASETS / archivo

    if not ruta.exists():
        print(f"[AVISO] No existe: {ruta}")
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

    return df


def detectar_alertas(nombre, df):
    alertas = []

    columnas = [
        columna
        for columna in df.select_dtypes(include="number").columns
        if columna not in [
            "dia", "mes", "año", "dia_semana"
        ]
    ]

    for columna in columnas:

        valores = df[columna].dropna()

        if len(valores) < 10:
            continue

        # Percentiles históricos
        limite_inferior = valores.quantile(0.05)
        limite_superior = valores.quantile(0.95)

        for indice, fila in df.iterrows():

            valor = fila[columna]

            if pd.isna(valor):
                continue

            tipo_alerta = None

            if nombre == "temperatura":
                if valor >= limite_superior:
                    tipo_alerta = "Temperatura inusualmente alta"

                elif valor <= limite_inferior:
                    tipo_alerta = "Temperatura inusualmente baja"

            elif nombre == "precipitacion":
                if valor >= limite_superior:
                    tipo_alerta = "Precipitación inusualmente alta"

            elif nombre == "radiacion_solar":
                if valor >= limite_superior:
                    tipo_alerta = "Radiación solar inusualmente alta"

                elif valor <= limite_inferior:
                    tipo_alerta = "Radiación solar inusualmente baja"

            if tipo_alerta:
                alertas.append({
                    "fecha": fila["fecha"],
                    "categoria": nombre,
                    "variable": columna,
                    "valor_normalizado": float(valor),
                    "tipo_alerta": tipo_alerta,
                    "limite_inferior": float(limite_inferior),
                    "limite_superior": float(limite_superior),
                    "fuente": (
                        "Open-Meteo"
                        if "open_meteo" in columna
                        else "NASA POWER"
                    )
                })

    return alertas


def generar_alertas():
    todas_las_alertas = []

    for nombre, archivo in DATASETS.items():

        df = cargar_dataset(nombre, archivo)

        if df is None:
            continue

        alertas = detectar_alertas(nombre, df)

        todas_las_alertas.extend(alertas)

        print(
            f"[OK] {nombre}: "
            f"{len(alertas)} observaciones inusuales"
        )

    resultado = pd.DataFrame(todas_las_alertas)

    if not resultado.empty:
        resultado = resultado.sort_values(
            "fecha"
        )

    ruta_salida = CARPETA_SALIDA / "alertas_climaticas.csv"

    resultado.to_csv(
        ruta_salida,
        index=False,
        encoding="utf-8-sig"
    )

    print("\n" + "=" * 55)
    print("RESUMEN DE ALERTAS")
    print("=" * 55)

    print(f"Total de observaciones inusuales: {len(resultado)}")
    print(f"Archivo generado: {ruta_salida}")

    return resultado


def main():
    print("=" * 55)
    print("          DETECCIÓN DE ALERTAS CLIMÁTICAS")
    print("=" * 55)

    generar_alertas()

    print("\nProceso de alertas finalizado.")


if __name__ == "__main__":
    main()
