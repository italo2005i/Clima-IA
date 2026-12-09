
from pathlib import Path
from datetime import date, timedelta
import requests
import pandas as pd
import json


class GDACSAPI:

    BASE_URL = (
        "https://www.gdacs.org/gdacsapi/api/"
        "Events/geteventlist/SEARCH"
    )

    TIPOS_EVENTOS = ["EQ", "FL", "TC", "VO", "WF", "DR"]
    NIVELES_ALERTA = ["green", "orange", "red"]

    def __init__(self):

        self.output_dir = (
            Path(__file__).resolve().parents[2]
            / "datos"
            / "clima"
            / "gdacs"
        )

        self.output_dir.mkdir(
            parents=True,
            exist_ok=True
        )

    def obtener_eventos(
        self,
        fecha_inicio=None,
        fecha_fin=None,
        max_paginas=10
    ):

        if fecha_fin is None:
            fecha_fin = date.today()

        if fecha_inicio is None:
            fecha_inicio = fecha_fin - timedelta(days=30)

        if isinstance(fecha_inicio, str):
            fecha_inicio = date.fromisoformat(fecha_inicio)

        if isinstance(fecha_fin, str):
            fecha_fin = date.fromisoformat(fecha_fin)

        eventos = []
        ids_eventos = set()

        print("\nConsultando GDACS...")
        print(f"Periodo: {fecha_inicio} hasta {fecha_fin}")

        for tipo in self.TIPOS_EVENTOS:

            for nivel in self.NIVELES_ALERTA:

                print(f"\nConsultando: {tipo} - {nivel}")

                for pagina in range(1, max_paginas + 1):

                    parametros = {
                        "eventlist": tipo,
                        "fromdate": fecha_inicio.isoformat(),
                        "todate": fecha_fin.isoformat(),
                        "alertlevel": nivel,
                        "pagesize": 100,
                        "pagenumber": pagina
                    }

                    try:

                        respuesta = requests.get(
                            self.BASE_URL,
                            params=parametros,
                            headers={
                                "Accept": "application/json",
                                "User-Agent": "Clima-IA/1.0"
                            },
                            timeout=(15, 60)
                        )

                        if respuesta.status_code == 400:
                            print(
                                "GDACS rechazó los parámetros "
                                f"de {tipo} - {nivel}."
                            )
                            print("Respuesta:", respuesta.text[:500])
                            break

                        respuesta.raise_for_status()

                        datos = respuesta.json()

                        elementos = datos.get("features", [])

                        if not elementos:
                            break

                        nuevos = 0

                        for evento in elementos:

                            propiedades = evento.get(
                                "properties", {}
                            )

                            event_id = propiedades.get("eventid")

                            if event_id is None:
                                clave = json.dumps(
                                    evento,
                                    sort_keys=True
                                )
                            else:
                                clave = str(event_id)

                            if clave not in ids_eventos:
                                ids_eventos.add(clave)
                                eventos.append(evento)
                                nuevos += 1

                        print(
                            f"Página {pagina}: "
                            f"{len(elementos)} recibidos, "
                            f"{nuevos} nuevos"
                        )

                        if len(elementos) < 100:
                            break

                    except requests.Timeout:
                        print(
                            f"Timeout en {tipo} - {nivel}, "
                            f"página {pagina}."
                        )
                        break

                    except requests.HTTPError as error:
                        print(
                            f"Error HTTP en {tipo} - {nivel}: "
                            f"{error}"
                        )
                        break

                    except requests.RequestException as error:
                        print(
                            f"Error de conexión en {tipo} - "
                            f"{nivel}: {error}"
                        )
                        break

                    except ValueError as error:
                        print(
                            f"Error procesando JSON: {error}"
                        )
                        break

        print(
            f"\nTotal de eventos únicos obtenidos: "
            f"{len(eventos)}"
        )

        return eventos

    def guardar_datos(self, eventos):

        if eventos is None:
            return None

        if not eventos:
            print("\nNo se encontraron eventos.")
            return None

        archivo_geojson = (
            self.output_dir / "eventos_gdacs.geojson"
        )

        geojson = {
            "type": "FeatureCollection",
            "features": eventos
        }

        with open(
            archivo_geojson,
            "w",
            encoding="utf-8"
        ) as archivo:

            json.dump(
                geojson,
                archivo,
                ensure_ascii=False,
                indent=2
            )

        registros = []

        for evento in eventos:

            propiedades = evento.get("properties", {})
            geometria = evento.get("geometry", {})

            coordenadas = geometria.get("coordinates", [])

            longitud = None
            latitud = None

            if (
                geometria.get("type") == "Point"
                and len(coordenadas) >= 2
            ):

                longitud = coordenadas[0]
                latitud = coordenadas[1]

            registros.append({

                "id": propiedades.get("eventid"),
                "nombre": propiedades.get("name"),
                "tipo": propiedades.get("eventtype"),
                "nivel_alerta": propiedades.get("alertlevel"),
                "fecha_inicio": propiedades.get("fromdate"),
                "fecha_fin": propiedades.get("todate"),
                "pais": propiedades.get("country"),
                "latitud": latitud,
                "longitud": longitud,
                "url": propiedades.get("url")

            })

        df = pd.DataFrame(registros)

        archivo_csv = (
            self.output_dir / "eventos_gdacs.csv"
        )

        df.to_csv(
            archivo_csv,
            index=False,
            encoding="utf-8-sig"
        )

        print("\nDescarga completada.")
        print(f"Total de eventos: {len(df)}")
        print(f"GeoJSON: {archivo_geojson}")
        print(f"CSV: {archivo_csv}")

        print("\nEventos por tipo:")
        print(df["tipo"].value_counts())

        print("\nPrimeros registros:")
        print(df.head())

        return df


if __name__ == "__main__":

    api = GDACSAPI()

    fecha_fin = date.today()
    fecha_inicio = fecha_fin - timedelta(days=30)

    eventos = api.obtener_eventos(
        fecha_inicio=fecha_inicio,
        fecha_fin=fecha_fin,
        max_paginas=1
    )

    api.guardar_datos(eventos)
