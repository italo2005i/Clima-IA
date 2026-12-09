
from pathlib import Path
import pandas as pd


BASE_DIR = Path(__file__).resolve().parents[2]

ARCHIVO_ENTRADA = (
    BASE_DIR / "datos" / "clima" / "integrados"
    / "meteorologia_combinada.csv"
)

CARPETA_SALIDA = (
    BASE_DIR / "datos" / "clima" / "procesados"
)

CARPETA_SALIDA.mkdir(parents=True, exist_ok=True)

ARCHIVO_SALIDA = CARPETA_SALIDA / "meteorologia_limpia.csv"


COLUMNAS_FECHA = [
    "fecha",
    "fecha_integracion",
    "date",
    "datetime",
    "time",
    "timestamp"
]


def cargar_datos():
    if not ARCHIVO_ENTRADA.exists():
        raise FileNotFoundError(
            f"No se encontró: {ARCHIVO_ENTRADA}"
        )

    df = pd.read_csv(ARCHIVO_ENTRADA)

    if df.empty:
        raise ValueError("El archivo está vacío.")

    print(f"[OK] Registros originales: {len(df)}")
    print(f"[INFO] Columnas encontradas: {list(df.columns)}")

    return df


def identificar_fecha(df):
    columnas = {
        columna.strip().lower(): columna
        for columna in df.columns
    }

    for nombre in COLUMNAS_FECHA:
        if nombre in columnas:
            return columnas[nombre]

    raise ValueError(
        "No se encontró una columna de fecha. "
        f"Columnas disponibles: {list(df.columns)}"
    )


def limpiar_datos(df):
    df = df.copy()

    df.columns = df.columns.str.strip()

    columna_fecha = identificar_fecha(df)

    # Estandarizar la columna de fecha
    df["fecha"] = pd.to_datetime(
        df[columna_fecha],
        errors="coerce"
    )

    if columna_fecha != "fecha":
        df = df.drop(columns=[columna_fecha])

    # Eliminar fechas inválidas
    df = df.dropna(subset=["fecha"])

    # Eliminar duplicados por fecha
    df = df.drop_duplicates(
        subset=["fecha"],
        keep="first"
    )

    # Ordenar cronológicamente
    df = df.sort_values("fecha").reset_index(drop=True)

    # Convertir variables a valores numéricos
    for columna in df.columns:
        if columna != "fecha":
            df[columna] = pd.to_numeric(
                df[columna],
                errors="coerce"
            )

    # Reemplazar valores infinitos
    df = df.replace(
        [float("inf"), float("-inf")],
        float("nan")
    )

    # Eliminar columnas completamente vacías
    df = df.dropna(axis=1, how="all")

    # Interpolar valores numéricos faltantes interiores
    columnas_numericas = df.select_dtypes(
        include="number"
    ).columns

    if len(columnas_numericas) > 0:
        df[columnas_numericas] = (
            df[columnas_numericas]
            .interpolate(
                method="linear",
                limit_area="inside"
            )
        )

    print(f"[OK] Registros limpios: {len(df)}")
    print(f"[OK] Columnas finales: {list(df.columns)}")

    return df


def guardar_datos(df):
    df.to_csv(
        ARCHIVO_SALIDA,
        index=False,
        encoding="utf-8-sig"
    )

    print(f"[OK] Archivo guardado: {ARCHIVO_SALIDA}")


def main():
    print("=" * 55)
    print("          LIMPIEZA DE DATOS CLIMÁTICOS")
    print("=" * 55)

    datos = cargar_datos()
    datos_limpios = limpiar_datos(datos)
    guardar_datos(datos_limpios)

    print("\nProceso de limpieza finalizado.")


if __name__ == "__main__":
    main()
