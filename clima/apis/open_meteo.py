
from pathlib import Path
from datetime import date
import requests
import pandas as pd


class OpenMeteoAPI:

    BASE_URL = "https://archive-api.open-meteo.com/v1/archive"

    LATITUDE = -9.93
    LONGITUDE = -76.24

    def __init__(self):
        self.output_dir = (
            Path(__file__).resolve().parents[2]
            / "datos"
            / "clima"
            / "open_meteo"
        )

        self.output_dir.mkdir(parents=True, exist_ok=True)

    def obtener_datos_historicos(
        self,
        fecha_inicio="2020-01-01",
        fecha_fin="2025-12-31"
    ):

        parametros = {
            "latitude": self.LATITUDE,
            "longitude": self.LONGITUDE,
            "start_date": fecha_inicio,
            "end_date": fecha_fin,
            "daily": [
                "temperature_2m_mean",
                "temperature_2m_max",
                "temperature_2m_min",
                "precipitation_sum",
                "shortwave_radiation_sum"
            ],
            "timezone": "America/Lima"
        }

        print("\nConsultando Open-Meteo...")
        print(f"Ubicación: Huánuco, Perú")
        print(f"Periodo: {fecha_inicio} hasta {fecha_fin}")

        try:
            respuesta = requests.get(
                self.BASE_URL,
                params=parametros,
                timeout=60
            )

            respuesta.raise_for_status()

            datos = respuesta.json()

            if "daily" not in datos:
                raise ValueError("La API no devolvió datos diarios.")

            df = pd.DataFrame(datos["daily"])

            df.rename(columns={
                "time": "fecha",
                "temperature_2m_mean": "temperatura_media",
                "temperature_2m_max": "temperatura_maxima",
                "temperature_2m_min": "temperatura_minima",
                "precipitation_sum": "precipitacion",
                "shortwave_radiation_sum": "radiacion_solar"
            }, inplace=True)

            df["fecha"] = pd.to_datetime(df["fecha"])

            archivo = self.output_dir / "huanuco_historico.csv"

            df.to_csv(
                archivo,
                index=False,
                encoding="utf-8-sig"
            )

            print("\nDescarga completada correctamente.")
            print(f"Registros obtenidos: {len(df)}")
            print(f"Archivo guardado: {archivo}")

            print("\nPrimeros registros:")
            print(df.head())

            return df

        except requests.RequestException as error:
            print(f"Error de conexión con Open-Meteo: {error}")
            return None

        except (ValueError, KeyError) as error:
            print(f"Error procesando los datos: {error}")
            return None


if __name__ == "__main__":

    api = OpenMeteoAPI()

    api.obtener_datos_historicos(
        fecha_inicio="2020-01-01",
        fecha_fin="2025-12-31"
    )
