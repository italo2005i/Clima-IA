
from pathlib import Path
import pandas as pd


# Directorios
BASE_DIR = Path(__file__).resolve().parents[2]
DATOS_DIR = BASE_DIR / "datos" / "clima"

OPEN_METEO = DATOS_DIR / "open_meteo" / "huanuco_historico.csv"
NASA_POWER = DATOS_DIR / "nasa_power" / "huanuco_historico_nasa.csv"
OPENAQ = DATOS_DIR / "openaq" / "huanuco_calidad_aire.csv"
GDACS = DATOS_DIR / "gdacs" / "eventos_gdacs.csv"

SALIDA = DATOS_DIR / "integrados"


def cargar_csv(ruta, nombre):

    if not ruta.exists():
        print(f"[AVISO] No existe el archivo de {nombre}: {ruta}")
        return None

    try:
        df = pd.read_csv(ruta)

        if df.empty:
            print(f"[AVISO] El archivo de {nombre} está vacío.")
            return None

        print(f"[OK] {nombre}: {len(df)} registros.")
        return df

    except Exception as error:
        print(f"[ERROR] Leyendo {nombre}: {error}")
        return None


def detectar_columna_fecha(df):

    posibles = [
        "date",
        "fecha",
        "datetime",
        "time",
        "timestamp",
        "fecha_inicio"
    ]

    columnas = {col.lower(): col for col in df.columns}

    for nombre in posibles:
        if nombre in columnas:
            return columnas[nombre]

    return None


def preparar_fecha(df, nombre):

    columna = detectar_columna_fecha(df)

    if columna is None:
        print(
            f"[AVISO] No se encontró columna de fecha "
            f"en {nombre}."
        )
        return None

    df = df.copy()

    df["fecha_integracion"] = pd.to_datetime(
        df[columna],
        errors="coerce",
        utc=True
    ).dt.tz_convert(None)

    df = df.dropna(subset=["fecha_integracion"])

    return df


def combinar_meteorologia():

    meteo = cargar_csv(OPEN_METEO, "Open-Meteo")
    nasa = cargar_csv(NASA_POWER, "NASA POWER")

    if meteo is None or nasa is None:
        print(
            "\n[AVISO] Se necesitan ambos archivos "
            "meteorológicos para combinarlos."
        )
        return None

    meteo = preparar_fecha(meteo, "Open-Meteo")
    nasa = preparar_fecha(nasa, "NASA POWER")

    if meteo is None or nasa is None:
        return None

    # Evitar nombres repetidos en las columnas originales.
    meteo = meteo.drop(
        columns=["fecha_integracion"],
        errors="ignore"
    )

    nasa = nasa.drop(
        columns=["fecha_integracion"],
        errors="ignore"
    )

    columna_meteo = detectar_columna_fecha(meteo)
    columna_nasa = detectar_columna_fecha(nasa)

    meteo["fecha_integracion"] = pd.to_datetime(
        meteo[columna_meteo],
        errors="coerce",
        utc=True
    ).dt.tz_convert(None).dt.normalize()

    nasa["fecha_integracion"] = pd.to_datetime(
        nasa[columna_nasa],
        errors="coerce",
        utc=True
    ).dt.tz_convert(None).dt.normalize()

    meteo = meteo.dropna(subset=["fecha_integracion"])
    nasa = nasa.dropna(subset=["fecha_integracion"])

    # Una fila por día en cada fuente.
    meteo = meteo.drop_duplicates(
        subset=["fecha_integracion"]
    )

    nasa = nasa.drop_duplicates(
        subset=["fecha_integracion"]
    )

    combinado = pd.merge(
        meteo,
        nasa,
        on="fecha_integracion",
        how="outer",
        suffixes=("_open_meteo", "_nasa_power")
    )

    combinado = combinado.sort_values(
        "fecha_integracion"
    )

    archivo = SALIDA / "meteorologia_combinada.csv"

    combinado.to_csv(
        archivo,
        index=False,
        encoding="utf-8-sig"
    )

    print("\n[OK] Datos meteorológicos combinados.")
    print(f"Registros: {len(combinado)}")
    print(f"Archivo: {archivo}")

    return combinado


def conservar_fuente(ruta, nombre, nombre_salida):

    df = cargar_csv(ruta, nombre)

    if df is None:
        return None

    archivo = SALIDA / nombre_salida

    df.to_csv(
        archivo,
        index=False,
        encoding="utf-8-sig"
    )

    print(f"[OK] Fuente conservada: {archivo}")

    return df


def main():

    SALIDA.mkdir(
        parents=True,
        exist_ok=True
    )

    print("\n" + "=" * 55)
    print("INTEGRACIÓN DE DATOS - CLIMA-IA")
    print("=" * 55)

    meteorologia = combinar_meteorologia()

    calidad_aire = conservar_fuente(
        OPENAQ,
        "OpenAQ",
        "calidad_aire_openaq.csv"
    )

    eventos = conservar_fuente(
        GDACS,
        "GDACS",
        "eventos_gdacs.csv"
    )

    print("\n" + "=" * 55)
    print("RESUMEN DE INTEGRACIÓN")
    print("=" * 55)

    print(
        "Meteorología:",
        "COMPLETADA" if meteorologia is not None else "REVISAR"
    )

    print(
        "Calidad del aire:",
        "DISPONIBLE" if calidad_aire is not None else "REVISAR"
    )

    print(
        "Eventos GDACS:",
        "DISPONIBLE" if eventos is not None else "REVISAR"
    )


if __name__ == "__main__":
    main()
