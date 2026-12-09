
from pathlib import Path
from datetime import datetime
import pandas as pd


# ==========================================================
# CONFIGURACIÓN
# ==========================================================

BASE_DIR = Path(__file__).resolve().parents[2]

CARPETA_RESULTADOS = BASE_DIR / "resultados_clima"

ARCHIVOS = {
    "Evaluación de modelos":
        CARPETA_RESULTADOS / "analisis" / "evaluacion_modelos.csv",

    "Análisis de temperatura":
        CARPETA_RESULTADOS / "analisis" / "analisis_temperatura.csv",

    "Análisis de precipitación":
        CARPETA_RESULTADOS / "analisis" / "analisis_precipitacion.csv",

    "Análisis de radiación solar":
        CARPETA_RESULTADOS / "analisis" / "analisis_radiacion_solar.csv",

    "Alertas climáticas":
        CARPETA_RESULTADOS / "alertas" / "alertas_climaticas.csv",

    "Predicciones de siete días":
        CARPETA_RESULTADOS / "predicciones" / "predicciones_7_dias.csv",

    "Comparación de modelos":
        CARPETA_RESULTADOS / "comparacion_modelos" / "comparacion_modelos.csv"
}

CARPETA_TENDENCIAS = CARPETA_RESULTADOS / "tendencias"

CARPETA_INFORME = CARPETA_RESULTADOS / "informe"


# ==========================================================
# LEER ARCHIVOS
# ==========================================================

def leer_csv(ruta):

    try:
        if not ruta.exists():
            return None

        return pd.read_csv(ruta)

    except Exception as error:
        print(f"Error leyendo {ruta.name}: {error}")
        return None


# ==========================================================
# FORMATEAR TABLAS
# ==========================================================

def formatear_tabla(df, limite=10):

    if df is None:
        return "No se encontraron datos."

    if df.empty:
        return "El archivo no contiene registros."

    return df.head(limite).to_string(index=False)


# ==========================================================
# GENERAR INVENTARIO
# ==========================================================

def generar_inventario():

    registros = []

    archivos = list(ARCHIVOS.items())

    if CARPETA_TENDENCIAS.exists():

        for ruta in CARPETA_TENDENCIAS.glob("*.csv"):
            archivos.append((f"Tendencia: {ruta.stem}", ruta))

    for nombre, ruta in archivos:

        df = leer_csv(ruta)

        if df is None:
            estado = "NO DISPONIBLE"
            filas = 0
            columnas = 0
        else:
            estado = "DISPONIBLE"
            filas = len(df)
            columnas = len(df.columns)

        registros.append({
            "resultado": nombre,
            "archivo": ruta.name,
            "estado": estado,
            "registros": filas,
            "cantidad_columnas": columnas
        })

    return pd.DataFrame(registros)


# ==========================================================
# CONSTRUIR INFORME
# ==========================================================

def generar_informe():

    lineas = []

    lineas.append("=" * 65)
    lineas.append("                 INFORME CLIMÁTICO - CLIMA IA")
    lineas.append("=" * 65)

    lineas.append(
        f"\nFecha de generación: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}"
    )

    lineas.append("Ubicación de estudio: Huánuco, Perú")
    lineas.append("Periodo histórico previsto: 2020-2025")
    lineas.append("Horizonte de predicción: 7 días")

    lineas.append("\n" + "=" * 65)
    lineas.append("1. RESULTADOS DEL ANÁLISIS CLIMÁTICO")
    lineas.append("=" * 65)

    for nombre in [
        "Análisis de temperatura",
        "Análisis de precipitación",
        "Análisis de radiación solar"
    ]:

        ruta = ARCHIVOS[nombre]
        df = leer_csv(ruta)

        lineas.append(f"\n{nombre.upper()}")
        lineas.append("-" * 65)
        lineas.append(formatear_tabla(df))

    # ------------------------------------------------------
    # TENDENCIAS
    # ------------------------------------------------------

    lineas.append("\n" + "=" * 65)
    lineas.append("2. TENDENCIAS CLIMÁTICAS")
    lineas.append("=" * 65)

    if CARPETA_TENDENCIAS.exists():

        archivos_tendencias = sorted(
            CARPETA_TENDENCIAS.glob("*.csv")
        )

        if archivos_tendencias:

            for ruta in archivos_tendencias:

                df = leer_csv(ruta)

                lineas.append(f"\nARCHIVO: {ruta.name}")
                lineas.append("-" * 65)
                lineas.append(formatear_tabla(df))

        else:
            lineas.append("No hay archivos de tendencias disponibles.")

    else:
        lineas.append("No existe la carpeta de tendencias.")

    # ------------------------------------------------------
    # ALERTAS
    # ------------------------------------------------------

    lineas.append("\n" + "=" * 65)
    lineas.append("3. ALERTAS CLIMÁTICAS")
    lineas.append("=" * 65)

    df_alertas = leer_csv(ARCHIVOS["Alertas climáticas"])

    if df_alertas is not None:

        lineas.append(
            f"Registros analizados: {len(df_alertas)}"
        )

        lineas.append(formatear_tabla(df_alertas, limite=15))

        lineas.append(
            "\nNota: estas alertas son indicadores estadísticos "
            "de valores atípicos, no avisos meteorológicos oficiales."
        )

    else:
        lineas.append("No hay archivo de alertas disponible.")

    # ------------------------------------------------------
    # EVALUACIÓN DE MODELOS
    # ------------------------------------------------------

    lineas.append("\n" + "=" * 65)
    lineas.append("4. EVALUACIÓN DE MODELOS PREDICTIVOS")
    lineas.append("=" * 65)

    df_evaluacion = leer_csv(ARCHIVOS["Evaluación de modelos"])

    if df_evaluacion is not None:

        lineas.append(formatear_tabla(df_evaluacion, limite=20))

        lineas.append(
            "\nInterpretación: MAE y RMSE representan errores; "
            "valores menores son mejores. R² mide el ajuste predictivo."
        )

    else:
        lineas.append("No hay evaluación de modelos disponible.")

    # ------------------------------------------------------
    # COMPARACIÓN
    # ------------------------------------------------------

    lineas.append("\n" + "=" * 65)
    lineas.append("5. COMPARACIÓN DE MODELOS")
    lineas.append("=" * 65)

    df_comparacion = leer_csv(ARCHIVOS["Comparación de modelos"])

    if df_comparacion is not None:
        lineas.append(formatear_tabla(df_comparacion, limite=20))
    else:
        lineas.append("No hay comparación de modelos disponible.")

    # ------------------------------------------------------
    # PREDICCIONES
    # ------------------------------------------------------

    lineas.append("\n" + "=" * 65)
    lineas.append("6. PREDICCIONES CLIMÁTICAS")
    lineas.append("=" * 65)

    df_predicciones = leer_csv(
        ARCHIVOS["Predicciones de siete días"]
    )

    if df_predicciones is not None:

        lineas.append(
            f"Cantidad de fechas predichas: {len(df_predicciones)}"
        )

        lineas.append(formatear_tabla(df_predicciones, limite=10))

        if "fecha" in df_predicciones.columns:

            fechas = pd.to_datetime(
                df_predicciones["fecha"],
                errors="coerce"
            ).dropna()

            if not fechas.empty:

                lineas.append(
                    f"\nPrimera fecha: {fechas.min().date()}"
                )

                lineas.append(
                    f"Última fecha: {fechas.max().date()}"
                )

        lineas.append(
            "\nNota: las predicciones corresponden al periodo posterior "
            "al último registro histórico disponible. No representan "
            "necesariamente el pronóstico meteorológico actual."
        )

    else:
        lineas.append("No hay predicciones disponibles.")

    # ------------------------------------------------------
    # CONCLUSIÓN
    # ------------------------------------------------------

    lineas.append("\n" + "=" * 65)
    lineas.append("7. CONCLUSIÓN GENERAL")
    lineas.append("=" * 65)

    lineas.append(
        "Clima-IA integra información meteorológica de Open-Meteo "
        "y NASA POWER para analizar temperatura, precipitación "
        "y radiación solar."
    )

    lineas.append(
        "El sistema incorpora procesamiento de datos, análisis "
        "histórico, tendencias, alertas estadísticas, entrenamiento "
        "y evaluación de modelos, además de predicciones a siete días."
    )

    lineas.append(
        "Los resultados deben interpretarse considerando las "
        "diferencias entre fuentes, unidades y capacidad predictiva "
        "de cada modelo."
    )

    lineas.append("\n" + "=" * 65)
    lineas.append("                 FIN DEL INFORME")
    lineas.append("=" * 65)

    return "\n".join(lineas)


# ==========================================================
# PROCESO PRINCIPAL
# ==========================================================

def main():

    print("\n========================================")
    print(" GENERACIÓN DEL INFORME - CLIMA IA")
    print("========================================")

    CARPETA_INFORME.mkdir(
        parents=True,
        exist_ok=True
    )

    # Generar informe TXT
    contenido = generar_informe()

    archivo_txt = CARPETA_INFORME / "informe_climatico.txt"

    archivo_txt.write_text(
        contenido,
        encoding="utf-8"
    )

    # Generar inventario CSV
    inventario = generar_inventario()

    archivo_csv = CARPETA_INFORME / "inventario_resultados.csv"

    inventario.to_csv(
        archivo_csv,
        index=False,
        encoding="utf-8-sig"
    )

    print("\nINFORME GENERADO CORRECTAMENTE")
    print(f"\nTXT: {archivo_txt}")
    print(f"CSV: {archivo_csv}")

    print("\nESTADO DE LOS RESULTADOS:")
    print(inventario.to_string(index=False))


if __name__ == "__main__":
    main()
