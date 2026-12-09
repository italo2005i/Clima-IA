
from datetime import date, timedelta

from clima.apis.open_meteo import OpenMeteoAPI
from clima.apis.nasa_power import NASAPowerAPI
from clima.apis.openaq import OpenAQAPI
from clima.apis.gdacs import GDACSAPI


FECHA_INICIO = "2020-01-01"
FECHA_FIN = "2025-12-31"


def ejecutar_api(nombre, funcion):

    print("\n" + "=" * 60)
    print(f"INICIANDO: {nombre}")
    print("=" * 60)

    try:
        resultado = funcion()

        if resultado is None:
            print(f"\n[AVISO] {nombre}: no se obtuvieron datos.")
            return False

        if hasattr(resultado, "empty") and resultado.empty:
            print(f"\n[AVISO] {nombre}: resultado vacío.")
            return False

        if isinstance(resultado, (list, dict)) and not resultado:
            print(f"\n[AVISO] {nombre}: resultado vacío.")
            return False

        print(f"\n[OK] {nombre}: ejecución completada.")
        return True

    except Exception as error:
        print(f"\n[ERROR] {nombre}: {error}")
        return False


def obtener_open_meteo():

    api = OpenMeteoAPI()

    return api.obtener_datos_historicos(
        fecha_inicio=FECHA_INICIO,
        fecha_fin=FECHA_FIN
    )


def obtener_nasa_power():

    api = NASAPowerAPI()

    return api.obtener_datos_historicos(
        fecha_inicio=FECHA_INICIO,
        fecha_fin=FECHA_FIN
    )


def obtener_openaq():

    api = OpenAQAPI()

    return api.obtener_datos_historicos(
        fecha_inicio=FECHA_INICIO,
        fecha_fin=FECHA_FIN
    )


def obtener_gdacs():

    api = GDACSAPI()

    fecha_fin = date.today()
    fecha_inicio = fecha_fin - timedelta(days=30)

    eventos = api.obtener_eventos(
        fecha_inicio=fecha_inicio,
        fecha_fin=fecha_fin,
        max_paginas=1
    )

    return api.guardar_datos(eventos)


def main():

    resultados = {}

    tareas = {
        "Open-Meteo": obtener_open_meteo,
        "NASA POWER": obtener_nasa_power,
        "OpenAQ": obtener_openaq,
        "GDACS": obtener_gdacs
    }

    print("\n")
    print("=" * 60)
    print("SISTEMA DE RECOPILACIÓN DE DATOS - CLIMA-IA")
    print("=" * 60)

    for nombre, funcion in tareas.items():

        resultados[nombre] = ejecutar_api(
            nombre,
            funcion
        )

    print("\n")
    print("=" * 60)
    print("RESUMEN DE EJECUCIÓN")
    print("=" * 60)

    for nombre, estado in resultados.items():

        estado_texto = (
            "COMPLETADO" if estado else "REVISAR"
        )

        print(f"{nombre}: {estado_texto}")

    completadas = sum(resultados.values())
    total = len(resultados)

    print("\n")
    print(f"APIs completadas: {completadas}/{total}")

    print("=" * 60)


if __name__ == "__main__":
    main()
