import re
import unicodedata

from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from .configuracion import (
    PROVEEDOR_ACTIVO,
    PROVEEDOR_QWEN,
    PROVEEDOR_OPENAI,
    PROVEEDOR_GROQ,
    GROQ_API_KEY,
    GROQ_MODEL,
    QWEN_DISPONIBLE,
    OPENAI_API_KEY,
    OPENAI_MODEL,
    MODELO_QWEN_ACTIVO,
    RUTA_MODELO_QWEN_05B,
    RUTA_MODELO_QWEN_7B,
    RUTA_QWEN_ANTERIOR
)

from .contexto_climatico import (
    obtener_contexto_climatico,
    consultar_anomalias_directas
)
from ..apis.pronostico_actual import obtener_pronostico_actual


from .contexto_climatico import consultar_fuentes_directas

class AsistenteClimatico:

    MESES = {
        "enero": 1,
        "febrero": 2,
        "marzo": 3,
        "abril": 4,
        "mayo": 5,
        "junio": 6,
        "julio": 7,
        "agosto": 8,
        "septiembre": 9,
        "octubre": 10,
        "noviembre": 11,
        "diciembre": 12
    }

    def __init__(self):

        self.proveedor = PROVEEDOR_ACTIVO
        self.modelo_qwen = MODELO_QWEN_ACTIVO
        self.modelo = None

        self._inicializar_proveedor()

    # ======================================================
    # INICIALIZAR PROVEEDOR
    # ======================================================

    def _inicializar_proveedor(self):

        if self.proveedor == PROVEEDOR_QWEN:

            ruta = self._obtener_ruta_qwen()

            if not ruta.is_dir():

                raise FileNotFoundError(
                    f"No se encontró el modelo Qwen.\n"
                    f"Modelo: {self.modelo_qwen}\n"
                    f"Ruta: {ruta}"
                )

            from .qwen import QwenChatbot

            self.modelo = QwenChatbot(
                modelo_qwen=self.modelo_qwen
            )

            print(
                f"Proveedor activo: Qwen local "
                f"({self.modelo_qwen})"
            )

        elif self.proveedor == PROVEEDOR_OPENAI:

            if not OPENAI_API_KEY:

                raise ValueError(
                    "No existe una clave API de OpenAI configurada."
                )

            from .openai_api import OpenAIChatbot

            self.modelo = OpenAIChatbot()

            print("Proveedor activo: OpenAI API")

        elif self.proveedor == PROVEEDOR_GROQ:

            if not GROQ_API_KEY:
                raise ValueError(
                    "No existe una clave API de Groq configurada."
                )

            from .groq_api import GroqChatbot

            self.modelo = GroqChatbot()

            print("Proveedor activo: Groq API")

        else:

            raise ValueError("Proveedor no válido.")

    # ======================================================
    # OBTENER RUTA QWEN
    # ======================================================

    def _obtener_ruta_qwen(self):

        if self.modelo_qwen == "0.5b":

            if RUTA_MODELO_QWEN_05B.is_dir():
                return RUTA_MODELO_QWEN_05B

            return RUTA_QWEN_ANTERIOR

        if self.modelo_qwen == "7b":
            return RUTA_MODELO_QWEN_7B

        raise ValueError(
            "Modelo Qwen inválido. Selecciona 0.5b o 7b."
        )

    # ======================================================
    # NORMALIZAR TEXTO
    # ======================================================

    @staticmethod
    def _normalizar(texto):

        texto = texto.lower().strip()

        return "".join(
            caracter
            for caracter in unicodedata.normalize("NFD", texto)
            if unicodedata.category(caracter) != "Mn"
        )

    # ======================================================
    # OBTENER FECHA DE CONSULTA
    # ======================================================

    def _obtener_fecha_consulta(self, mensaje):

        texto = self._normalizar(mensaje)

        hoy = datetime.now(
            ZoneInfo("America/Lima")
        ).date()

        if "pasado manana" in texto:
            return hoy + timedelta(days=2)

        if "manana" in texto:
            return hoy + timedelta(days=1)

        if "hoy" in texto:
            return hoy

        coincidencia = re.search(
            r"\b(\d{1,2})/(\d{1,2})(?:/(\d{4}))?\b",
            texto
        )

        if coincidencia:

            dia = int(coincidencia.group(1))
            mes = int(coincidencia.group(2))
            anio = int(coincidencia.group(3) or hoy.year)

            try:
                return datetime(anio, mes, dia).date()

            except ValueError:
                return None

        coincidencia = re.search(
            r"\b(\d{1,2})\s+de\s+"
            r"(enero|febrero|marzo|abril|mayo|junio|"
            r"julio|agosto|septiembre|octubre|noviembre|diciembre)"
            r"(?:\s+de\s+(\d{4}))?\b",
            texto
        )

        if coincidencia:

            dia = int(coincidencia.group(1))
            mes = self.MESES[coincidencia.group(2)]
            anio = int(coincidencia.group(3) or hoy.year)

            try:
                return datetime(anio, mes, dia).date()

            except ValueError:
                return None

        return None

    # ======================================================
    # RESOLVER CONSULTAS METEOROLÓGICAS DIRECTAS
    # ======================================================

    def _resolver_consulta_directa(self, mensaje):

        texto = self._normalizar(mensaje)

        palabras_clima = [
            "clima", "tiempo", "temperatura", "lluvia",
            "llover", "precipitacion", "pronostico",
            "probabilidad", "radiacion", "viento",
            "uv", "humedad", "calor", "frio"
        ]

        if not any(
            palabra in texto for palabra in palabras_clima
        ):
            return None

        datos = obtener_pronostico_actual()

        pronosticos = datos.get("pronosticos", [])

        if not pronosticos:
            return None

        fecha_solicitada = self._obtener_fecha_consulta(mensaje)

        consulta_probabilidad = any(
            palabra in texto
            for palabra in [
                "probabilidad", "posibilidad",
                "probable", "que dia llovera mas"
            ]
        )

        consulta_precipitacion = any(
            palabra in texto
            for palabra in [
                "precipitacion", "cuanto llueve",
                "cuanto llovera", "cuanta lluvia",
                "milimetros", "mm", "cantidad de lluvia"
            ]
        )

        consulta_maxima = any(
            palabra in texto
            for palabra in [
                "temperatura maxima", "maxima",
                "mas alta", "mas calor"
            ]
        )

        consulta_minima = any(
            palabra in texto
            for palabra in [
                "temperatura minima", "minima",
                "mas baja", "menos temperatura"
            ]
        )

        def fecha_de(registro):

            return datetime.strptime(
                registro["fecha"],
                "%Y-%m-%d"
            ).date()

        def formato_fecha(registro):

            return fecha_de(registro).strftime("%d/%m/%Y")

        # Mayor probabilidad de lluvia

        if consulta_probabilidad and fecha_solicitada is None:

            mejor = max(
                pronosticos,
                key=lambda x: x.get("probabilidad_lluvia", 0)
            )

            return (
                f"Según el pronóstico de Open-Meteo para "
                f"{datos.get('ubicacion', 'Huánuco')}, el día "
                f"{formato_fecha(mejor)} presenta la mayor "
                f"probabilidad de lluvia: "
                f"{mejor.get('probabilidad_lluvia', 0)}%."
            )

        # Mayor precipitación

        if consulta_precipitacion and fecha_solicitada is None:

            mayor = max(
                pronosticos,
                key=lambda x: x.get("precipitacion_mm", 0)
            )

            return (
                f"El día con mayor precipitación prevista es "
                f"{formato_fecha(mayor)}, con "
                f"{mayor.get('precipitacion_mm', 0)} mm."
            )

        # Buscar fecha solicitada

        registro = None

        if fecha_solicitada:

            for dia in pronosticos:

                if fecha_de(dia) == fecha_solicitada:
                    registro = dia
                    break

            if registro is None:

                primera = fecha_de(pronosticos[0])
                ultima = fecha_de(pronosticos[-1])

                return (
                    f"No tengo un pronóstico disponible para "
                    f"{fecha_solicitada.strftime('%d/%m/%Y')}. "
                    f"El pronóstico actual cubre desde "
                    f"{primera.strftime('%d/%m/%Y')} hasta "
                    f"{ultima.strftime('%d/%m/%Y')}."
                )

        # Temperatura máxima del período

        if registro is None and consulta_maxima:

            registro = max(
                pronosticos,
                key=lambda x: x.get("temperatura_maxima", 0)
            )

            return (
                f"La temperatura máxima más alta del pronóstico "
                f"se espera el {formato_fecha(registro)}: "
                f"{registro.get('temperatura_maxima')} °C."
            )

        # Temperatura mínima del período

        if registro is None and consulta_minima:

            registro = min(
                pronosticos,
                key=lambda x: x.get("temperatura_minima", 0)
            )

            return (
                f"La temperatura mínima más baja del pronóstico "
                f"se espera el {formato_fecha(registro)}: "
                f"{registro.get('temperatura_minima')} °C."
            )

        if registro is None:
            return None

        fecha_texto = formato_fecha(registro)

        if consulta_probabilidad:

            return (
                f"Para el {fecha_texto}, la probabilidad de lluvia "
                f"es del {registro.get('probabilidad_lluvia', 0)}%."
            )

        if consulta_precipitacion:

            return (
                f"Para el {fecha_texto}, se esperan "
                f"{registro.get('precipitacion_mm', 0)} mm "
                f"de precipitación."
            )

        if consulta_maxima:

            return (
                f"La temperatura máxima prevista para el "
                f"{fecha_texto} es de "
                f"{registro.get('temperatura_maxima')} °C."
            )

        if consulta_minima:

            return (
                f"La temperatura mínima prevista para el "
                f"{fecha_texto} es de "
                f"{registro.get('temperatura_minima')} °C."
            )

        return (
            f"Pronóstico para Huánuco - {fecha_texto}\n\n"
            f"Condición: {registro.get('descripcion', 'No disponible')}\n"
            f"Temperatura mínima: "
            f"{registro.get('temperatura_minima')} °C\n"
            f"Temperatura máxima: "
            f"{registro.get('temperatura_maxima')} °C\n"
            f"Temperatura media: "
            f"{registro.get('temperatura_media')} °C\n"
            f"Precipitación prevista: "
            f"{registro.get('precipitacion_mm')} mm\n"
            f"Probabilidad de lluvia: "
            f"{registro.get('probabilidad_lluvia')}%\n"
            f"Viento máximo: "
            f"{registro.get('viento_maximo_kmh')} km/h\n"
            f"Índice UV máximo: "
            f"{registro.get('indice_uv_maximo')}\n\n"
            f"Fuente: Open-Meteo."
        )

    # ======================================================
    # CAMBIAR MODELO QWEN
    # ======================================================

    def cambiar_modelo_qwen(self, nuevo_modelo):

        nuevo_modelo = nuevo_modelo.strip().lower()

        if nuevo_modelo not in ["0.5b", "7b"]:
            raise ValueError(
                "Modelo Qwen no válido. Selecciona 0.5b o 7b."
            )

        modelo_anterior = self.modelo_qwen
        instancia_anterior = self.modelo

        self.modelo_qwen = nuevo_modelo

        try:

            if self.proveedor == PROVEEDOR_QWEN:

                ruta = self._obtener_ruta_qwen()

                if not ruta.is_dir():

                    raise FileNotFoundError(
                        f"No se encontró el modelo Qwen seleccionado: "
                        f"{ruta}"
                    )

                from .qwen import QwenChatbot

                self.modelo = QwenChatbot(
                    modelo_qwen=nuevo_modelo
                )

            print(
                f"Modelo Qwen seleccionado: {nuevo_modelo}"
            )

            return self.obtener_estado_modelo()

        except Exception:

            self.modelo_qwen = modelo_anterior
            self.modelo = instancia_anterior

            raise

    # ======================================================
    # CAMBIAR PROVEEDOR
    # ======================================================

    def cambiar_proveedor(
        self,
        nuevo_proveedor,
        nuevo_modelo_qwen=None
    ):

        nuevo_proveedor = nuevo_proveedor.strip().lower()

        if nuevo_proveedor not in [
            PROVEEDOR_QWEN,
            PROVEEDOR_OPENAI,
            PROVEEDOR_GROQ
        ]:
            raise ValueError("Proveedor no válido.")

        proveedor_anterior = self.proveedor
        modelo_anterior = self.modelo
        tamano_anterior = self.modelo_qwen

        try:

            if nuevo_modelo_qwen is not None:

                nuevo_modelo_qwen = (
                    nuevo_modelo_qwen.strip().lower()
                )

                if nuevo_modelo_qwen not in ["0.5b", "7b"]:
                    raise ValueError(
                        "Modelo Qwen no válido."
                    )

                self.modelo_qwen = nuevo_modelo_qwen

            self.proveedor = nuevo_proveedor

            self._inicializar_proveedor()

            print(
                f"Proveedor cambiado a: {self.proveedor}"
            )

            return self.proveedor

        except Exception:

            self.proveedor = proveedor_anterior
            self.modelo = modelo_anterior
            self.modelo_qwen = tamano_anterior

            raise

    # ======================================================
    # CONSULTAR CLIMA-IA
    # ======================================================

    def consultar(self, mensaje):

        if not mensaje or not mensaje.strip():

            return "Por favor, escribe una consulta."

        mensaje = mensaje.strip()

        respuesta_fuentes = consultar_fuentes_directas(mensaje)
        if respuesta_fuentes is not None:
            return respuesta_fuentes

        respuesta_anomalias = consultar_anomalias_directas(mensaje)

        if respuesta_anomalias is not None:

            print('Respuesta estad?stica directa de Clima-IA')

            return respuesta_anomalias

        respuesta_directa = None

        try:

            # Obtener datos meteorológicos reales.

            try:

                respuesta_directa = (
                    self._resolver_consulta_directa(mensaje)
                )

            except Exception as error_api:

                print(
                    f"Error obteniendo pronóstico: {error_api}"
                )

            # Obtener contexto climático.

            contexto = obtener_contexto_climatico(mensaje)

            # Priorizar los datos meteorológicos exactos.

            if respuesta_directa:

                contexto = (
                    "DATOS METEOROLÓGICOS PRIORITARIOS:\n"
                    f"{respuesta_directa}\n\n"
                    "Utiliza estos datos para responder la consulta. "
                    "Explica los resultados con tus propias palabras, "
                    "sin modificar los valores numéricos "
                    "ni inventar información.\n\n"
                    "CONTEXTO CLIMÁTICO ADICIONAL:\n"
                    f"{contexto}"
                )

            # Generar respuesta con el modelo seleccionado.

            print(
                f"Generando respuesta con: {self.proveedor}"
            )

            respuesta = self.modelo.generar_respuesta(
                mensaje=mensaje,
                contexto=contexto
            )

            if not respuesta:

                if respuesta_directa:
                    return respuesta_directa

                return (
                    "No se pudo generar una respuesta. "
                    "Inténtalo nuevamente."
                )

            return respuesta

        except Exception as error:

            print(f"Error en Clima-IA: {error}")

            # Respuesta de respaldo si falla la IA.

            if respuesta_directa:

                return (
                    respuesta_directa +
                    "\n\nRespuesta directa de Open-Meteo. "
                    "El modelo de IA no pudo generar una respuesta."
                )

            return (
                "No fue posible procesar tu consulta. "
                "Verifica la conexión y la configuración "
                "del proveedor seleccionado."
            )
    # ======================================================
    # ESTADO DEL MODELO
    # ======================================================

    def obtener_estado_modelo(self):

        if self.proveedor == PROVEEDOR_QWEN:

            nombre_modelo = self.modelo.nombre_modelo

            dispositivo = self.modelo.dispositivo

            estado = (
                "Cargado"
                if self.modelo.modelo is not None
                else "Disponible, pendiente de carga"
            )

            return {
                "proveedor": PROVEEDOR_QWEN,
                "nombre_proveedor": "Qwen local",
                "modelo": nombre_modelo,
                "tipo": "IA local gratuita",
                "costo": "Gratuito",
                "dispositivo": dispositivo,
                "estado": estado,
                "modelo_qwen": self.modelo_qwen
            }

        if self.proveedor == PROVEEDOR_GROQ:

            return {
                "proveedor": PROVEEDOR_GROQ,
                "nombre_proveedor": "Groq API",
                "modelo": GROQ_MODEL,
                "tipo": "API externa gratuita",
                "costo": "Gratuito con límites",
                "dispositivo": "API externa",
                "estado": "Configurado",
                "modelo_qwen": self.modelo_qwen
            }

        return {
            "proveedor": PROVEEDOR_OPENAI,
            "nombre_proveedor": "OpenAI",
            "modelo": OPENAI_MODEL,
            "tipo": "API externa",
            "costo": "De pago",
            "dispositivo": "API externa",
            "estado": "Configurado",
            "modelo_qwen": self.modelo_qwen
        }


# ==========================================================
# EJECUCIÓN DIRECTA
# ==========================================================

if __name__ == "__main__":

    asistente = AsistenteClimatico()

    print("\nCLIMA-IA ESTÁ LISTO")
    print("=" * 50)

    print(f"Proveedor: {asistente.proveedor}")

    if asistente.proveedor == PROVEEDOR_QWEN:
        print(f"Modelo Qwen: {asistente.modelo_qwen}")

    print("Escribe 'salir' para finalizar.")

    while True:

        pregunta = input("\nTú: ").strip()

        if pregunta.lower() in ["salir", "exit", "quit"]:

            print("Finalizando Clima-IA...")
            break

        respuesta = asistente.consultar(pregunta)

        print("\nClima-IA:")
        print(respuesta)