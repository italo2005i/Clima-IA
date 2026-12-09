
from clima.servicios.obtener_datos import (
    obtener_open_meteo,
    obtener_nasa_power,
    obtener_openaq,
    obtener_gdacs
)

from clima.servicios.combinar_datos import combinar_meteorologia


def actualizar_api(nombre, funcion):
    print("\n" + "=" * 50)
    print(f"ACTUALIZANDO: {nombre}")
    print("=" * 50)

    try:
        resultado = funcion()

        if resultado is None:
            print(f"[AVISO] {nombre}: no se recibió información.")
            return False

        if hasattr(resultado, "empty") and resultado.empty:
            print(f"[AVISO] {nombre}: resultado vacío.")
            return False

        print(f"[OK] {nombre}: proceso ejecutado.")
        return True

    except Exception as error:
        print(f"[ERROR] {nombre}: {error}")
        return False


def actualizar_todas_las_apis():
    tareas = [
        ("Open-Meteo", obtener_open_meteo),
        ("NASA POWER", obtener_nasa_power),
        ("OpenAQ", obtener_openaq),
        ("GDACS", obtener_gdacs)
    ]

    resultados = {}

    for nombre, funcion in tareas:
        resultados[nombre] = actualizar_api(nombre, funcion)

    return resultados


def actualizar_integracion():
    print("\nActualizando integración meteorológica...")

    try:
        resultado = combinar_meteorologia()

        if resultado is not None and not resultado.empty:
            print("[OK] Integración actualizada.")
            return True

        print("[AVISO] No se pudo generar la integración.")
        return False

    except Exception as error:
        print(f"[ERROR] Integración: {error}")
        return False


def main():
    print("=" * 50)
    print("        ACTUALIZACIÓN DE CLIMA-IA")
    print("=" * 50)

    resultados = actualizar_todas_las_apis()

    integracion = actualizar_integracion()

    print("\n" + "=" * 50)
    print("RESUMEN")
    print("=" * 50)

    for nombre, estado in resultados.items():
        print(f"{nombre}: {'OK' if estado else 'REVISAR'}")

    print(f"Integración: {'OK' if integracion else 'REVISAR'}")

    print("\nProceso finalizado.")


if __name__ == "__main__":
    main()
