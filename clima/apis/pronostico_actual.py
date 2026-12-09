
from datetime import datetime
from zoneinfo import ZoneInfo

import requests


URL_API = "https://api.open-meteo.com/v1/forecast"

LATITUD = -9.93
LONGITUD = -76.24

ZONA_HORARIA = "America/Lima"

VARIABLES_DIARIAS = [
    "weather_code",
    "temperature_2m_max",
    "temperature_2m_min",
    "precipitation_sum",
    "precipitation_probability_max",
    "shortwave_radiation_sum",
    "wind_speed_10m_max",
    "uv_index_max"
]


DESCRIPCIONES_CLIMA = {
    0: "Cielo despejado",
    1: "Mayormente despejado",
    2: "Parcialmente nublado",
    3: "Nublado",
    45: "Niebla",
    48: "Niebla con escarcha",
    51: "Llovizna ligera",
    53: "Llovizna moderada",
    55: "Llovizna intensa",
    56: "Llovizna helada ligera",
    57: "Llovizna helada intensa",
    61: "Lluvia ligera",
    63: "Lluvia moderada",
    65: "Lluvia intensa",
    66: "Lluvia helada ligera",
    67: "Lluvia helada intensa",
    71: "Nevada ligera",
    73: "Nevada moderada",
    75: "Nevada intensa",
    77: "Granizo pequeño",
    80: "Chubascos ligeros",
    81: "Chubascos moderados",
    82: "Chubascos intensos",
    85: "Chubascos de nieve ligeros",
    86: "Chubascos de nieve intensos",
    95: "Tormenta",
    96: "Tormenta con granizo ligero",
    99: "Tormenta con granizo intenso"
}


def obtener_pronostico_actual():
    """
    Obtiene el pronóstico meteorológico de Huánuco
    para los próximos siete días.
    """

    parametros = {
        "latitude": LATITUD,
        "longitude": LONGITUD,
        "daily": ",".join(VARIABLES_DIARIAS),
        "forecast_days": 7,
        "timezone": ZONA_HORARIA,
        "temperature_unit": "celsius",
        "precipitation_unit": "mm",
        "wind_speed_unit": "kmh"
    }

    try:
        respuesta = requests.get(
            URL_API,
            params=parametros,
            timeout=30
        )

        respuesta.raise_for_status()
        datos = respuesta.json()

        diario = datos.get("daily", {})

        fechas = diario.get("time", [])

        if not fechas:
            raise ValueError(
                "La API no devolvió fechas de pronóstico."
            )

        pronosticos = []

        for i, fecha in enumerate(fechas):

            temperatura_maxima = diario[
                "temperature_2m_max"
            ][i]

            temperatura_minima = diario[
                "temperature_2m_min"
            ][i]

            temperatura_media = None

            if (
                temperatura_maxima is not None
                and temperatura_minima is not None
            ):
                temperatura_media = round(
                    (
                        temperatura_maxima
                        + temperatura_minima
                    ) / 2,
                    1
                )

            codigo = diario["weather_code"][i]

            pronosticos.append({
                "fecha": fecha,

                "descripcion": DESCRIPCIONES_CLIMA.get(
                    codigo,
                    "Condición meteorológica no identificada"
                ),

                "codigo_clima": codigo,

                "temperatura_maxima": temperatura_maxima,
                "temperatura_minima": temperatura_minima,
                "temperatura_media": temperatura_media,

                "precipitacion_mm": diario[
                    "precipitation_sum"
                ][i],

                "probabilidad_lluvia": diario[
                    "precipitation_probability_max"
                ][i],

                "radiacion_solar_mj": diario[
                    "shortwave_radiation_sum"
                ][i],

                "viento_maximo_kmh": diario[
                    "wind_speed_10m_max"
                ][i],

                "indice_uv_maximo": diario[
                    "uv_index_max"
                ][i]
            })

        return {
            "ubicacion": "Huánuco, Perú",
            "fuente": "Open-Meteo",
            "fecha_consulta": datetime.now(
                ZoneInfo(ZONA_HORARIA)
            ).isoformat(timespec="seconds"),
            "cantidad_dias": len(pronosticos),
            "pronosticos": pronosticos
        }

    except requests.exceptions.Timeout:
        raise RuntimeError(
            "Tiempo de espera agotado al consultar Open-Meteo."
        )

    except requests.exceptions.RequestException as error:
        raise RuntimeError(
            f"Error de conexión con Open-Meteo: {error}"
        )

    except (KeyError, IndexError, TypeError) as error:
        raise RuntimeError(
            f"Respuesta de pronóstico incompleta: {error}"
        )


if __name__ == "__main__":

    print("\nPRONÓSTICO CLIMÁTICO - CLIMA-IA")
    print("=" * 55)

    try:
        resultado = obtener_pronostico_actual()

        print(f"Ubicación: {resultado['ubicacion']}")
        print(f"Fuente: {resultado['fuente']}")
        print(f"Consulta: {resultado['fecha_consulta']}")
        print("=" * 55)

        for dia in resultado["pronosticos"]:

            print(f"\nFecha: {dia['fecha']}")
            print(f"Clima: {dia['descripcion']}")

            print(
                f"Temperatura: "
                f"{dia['temperatura_minima']}°C - "
                f"{dia['temperatura_maxima']}°C"
            )

            print(
                f"Temperatura media: "
                f"{dia['temperatura_media']}°C"
            )

            print(
                f"Precipitación: "
                f"{dia['precipitacion_mm']} mm"
            )

            print(
                f"Probabilidad de lluvia: "
                f"{dia['probabilidad_lluvia']}%"
            )

            print(
                f"Radiación solar: "
                f"{dia['radiacion_solar_mj']} MJ/m²"
            )

            print(
                f"Viento máximo: "
                f"{dia['viento_maximo_kmh']} km/h"
            )

            print(
                f"Índice UV máximo: "
                f"{dia['indice_uv_maximo']}"
            )

            print("-" * 55)

    except Exception as error:
        print(f"\nERROR: {error}")
