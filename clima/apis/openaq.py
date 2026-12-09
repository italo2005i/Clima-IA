
from pathlib import Path
import os
import requests
import pandas as pd

from dotenv import load_dotenv


load_dotenv()


class OpenAQAPI:

    BASE_URL = "https://api.openaq.org/v3"

    LATITUDE = -9.93
    LONGITUDE = -76.24

    RADIO = 25000

    CONTAMINANTES = [
        "pm25",
        "pm10",
        "no2",
        "o3",
        "co",
        "so2"
    ]

    def __init__(self):

        self.api_key = os.getenv("OPENAQ_API_KEY")

        self.output_dir = (
            Path(__file__).resolve().parents[2]
            / "datos"
            / "clima"
            / "openaq"
        )

        self.output_dir.mkdir(
            parents=True,
            exist_ok=True
        )

        if not self.api_key:
            raise ValueError(
                "No se encontró OPENAQ_API_KEY en el archivo .env"
            )

        self.headers = {
            "X-API-Key": self.api_key
        }

    def consultar(self, endpoint, parametros=None):

        url = f"{self.BASE_URL}/{endpoint}"

        respuesta = requests.get(
            url,
            headers=self.headers,
            params=parametros,
            timeout=60
        )

        respuesta.raise_for_status()

        return respuesta.json()

    def obtener_estaciones(self):

        print("\nBuscando estaciones cercanas a Huánuco...")

        datos = self.consultar(
            "locations",
            {
                "coordinates": f"{self.LATITUDE},{self.LONGITUDE}",
                "radius": self.RADIO,
                "limit": 100,
                "page": 1
            }
        )

        estaciones = datos.get("results", [])

        print(f"Estaciones encontradas: {len(estaciones)}")

        return estaciones

    def obtener_datos_historicos(
        self,
        fecha_inicio="2020-01-01",
        fecha_fin="2025-12-31"
    ):

        try:

            estaciones = self.obtener_estaciones()

            if not estaciones:

                print(
                    "No existen estaciones disponibles "
                    "en el radio consultado."
                )

                return None

            registros = []

            for estacion in estaciones:

                nombre = estacion.get("name", "Sin nombre")
                sensores = estacion.get("sensors", [])

                print(f"\nEstación: {nombre}")

                for sensor in sensores:

                    parametro = sensor.get(
                        "parameter", {}
                    ).get("name", "").lower()

                    if parametro not in self.CONTAMINANTES:
                        continue

                    sensor_id = sensor.get("id")

                    print(
                        f"Consultando {parametro} "
                        f"(sensor {sensor_id})..."
                    )

                    try:

                        datos = self.consultar(
                            f"sensors/{sensor_id}/days",
                            {
                                "date_from": fecha_inicio,
                                "date_to": fecha_fin,
                                "limit": 1000,
                                "page": 1
                            }
                        )

                        resultados = datos.get("results", [])

                        for resultado in resultados:

                            periodo = resultado.get(
                                "period", {}
                            )

                            fecha = (
                                periodo.get("datetimeFrom", {})
                                .get("utc")
                            )

                            registros.append({
                                "fecha": fecha,
                                "estacion": nombre,
                                "sensor_id": sensor_id,
                                "contaminante": parametro,
                                "valor": resultado.get("value"),
                                "unidad": sensor.get("parameter", {}).get("units"),
                                "latitud": estacion.get(
                                    "coordinates", {}
                                ).get("latitude"),
                                "longitud": estacion.get(
                                    "coordinates", {}
                                ).get("longitude")
                            })

                    except requests.RequestException as error:

                        print(
                            f"Error consultando sensor "
                            f"{sensor_id}: {error}"
                        )

            if not registros:

                print(
                    "\nNo se encontraron mediciones históricas "
                    "para los sensores consultados."
                )

                return None

            df = pd.DataFrame(registros)

            df["fecha"] = pd.to_datetime(
                df["fecha"],
                errors="coerce",
                utc=True
            )

            archivo = (
                self.output_dir
                / "huanuco_calidad_aire.csv"
            )

            df.to_csv(
                archivo,
                index=False,
                encoding="utf-8-sig"
            )

            print("\nDescarga completada.")
            print(f"Total de registros: {len(df)}")
            print(f"Contaminantes: {df['contaminante'].unique()}")
            print(f"Archivo: {archivo}")

            print("\nPrimeros registros:")
            print(df.head())

            return df

        except requests.RequestException as error:

            print(f"Error de conexión con OpenAQ: {error}")
            return None


if __name__ == "__main__":

    api = OpenAQAPI()

    api.obtener_datos_historicos(
        fecha_inicio="2020-01-01",
        fecha_fin="2025-12-31"
    )
