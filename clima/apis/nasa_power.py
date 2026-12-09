
from pathlib import Path
import requests
import pandas as pd


class NASAPowerAPI:

    BASE_URL = (
        "https://power.larc.nasa.gov/api/temporal/daily/point"
    )

    LATITUDE = -9.93
    LONGITUDE = -76.24

    def __init__(self):

        self.output_dir = (
            Path(__file__).resolve().parents[2]
            / "datos"
            / "clima"
            / "nasa_power"
        )

        self.output_dir.mkdir(parents=True, exist_ok=True)

    def obtener_datos_historicos(
        self,
        fecha_inicio="2020-01-01",
        fecha_fin="2025-12-31"
    ):

        parametros = {
            "parameters": (
                "T2M,T2M_MAX,T2M_MIN,"
                "PRECTOTCORR,ALLSKY_SFC_SW_DWN"
            ),
            "community": "RE",
            "longitude": self.LONGITUDE,
            "latitude": self.LATITUDE,
            "start": fecha_inicio.replace("-", ""),
            "end": fecha_fin.replace("-", ""),
            "format": "JSON",
            "time-standard": "UTC"
        }

        print("\nConsultando NASA POWER...")
        print("Ubicación: Huánuco, Perú")
        print(f"Periodo: {fecha_inicio} hasta {fecha_fin}")

        try:

            respuesta = requests.get(
                self.BASE_URL,
                params=parametros,
                timeout=120
            )

            respuesta.raise_for_status()

            datos = respuesta.json()

            valores = datos["properties"]["parameter"]

            df = pd.DataFrame(valores)

            df.index.name = "fecha"
            df = df.reset_index()

            df["fecha"] = pd.to_datetime(
                df["fecha"],
                format="%Y%m%d"
            )

            df.rename(columns={
                "T2M": "temperatura_media",
                "T2M_MAX": "temperatura_maxima",
                "T2M_MIN": "temperatura_minima",
                "PRECTOTCORR": "precipitacion",
                "ALLSKY_SFC_SW_DWN": "radiacion_solar"
            }, inplace=True)

            # NASA POWER utiliza -999 como valor de dato faltante.
            columnas = [
                "temperatura_media",
                "temperatura_maxima",
                "temperatura_minima",
                "precipitacion",
                "radiacion_solar"
            ]

            df[columnas] = df[columnas].replace(-999, float("nan"))

            archivo = (
                self.output_dir
                / "huanuco_historico_nasa.csv"
            )

            df.to_csv(
                archivo,
                index=False,
                encoding="utf-8-sig"
            )

            print("\nDescarga completada correctamente.")
            print(f"Registros obtenidos: {len(df)}")
            print(f"Datos faltantes: {df.isna().sum().sum()}")
            print(f"Archivo guardado: {archivo}")

            print("\nPrimeros registros:")
            print(df.head())

            return df

        except requests.RequestException as error:

            print(f"Error de conexión con NASA POWER: {error}")
            return None

        except (KeyError, ValueError) as error:

            print(f"Error procesando los datos: {error}")
            return None


if __name__ == "__main__":

    api = NASAPowerAPI()

    api.obtener_datos_historicos(
        fecha_inicio="2020-01-01",
        fecha_fin="2025-12-31"
    )
