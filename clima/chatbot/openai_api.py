from openai import OpenAI

from .instrucciones import INSTRUCCIONES_CLIMA

from .configuracion import (
    OPENAI_API_KEY,
    OPENAI_MODEL,
    OPENAI_TEMPERATURA,
    OPENAI_MAX_TOKENS
)


class OpenAIChatbot:

    def __init__(self):

        if not OPENAI_API_KEY:

            raise ValueError(
                "OPENAI_API_KEY no está configurada en .env"
            )

        self.cliente = OpenAI(
            api_key=OPENAI_API_KEY
        )

    def generar_respuesta(self, mensaje, contexto=""):

        instrucciones = INSTRUCCIONES_CLIMA

        if contexto:

            instrucciones += (
                "\n\nCONTEXTO CLIMÁTICO:\n"
                + contexto
            )

        respuesta = self.cliente.chat.completions.create(
            model=OPENAI_MODEL,
            messages=[
                {
                    "role": "system",
                    "content": instrucciones
                },
                {
                    "role": "user",
                    "content": mensaje
                }
            ],
            temperature=OPENAI_TEMPERATURA,
            max_tokens=OPENAI_MAX_TOKENS
        )

        contenido = respuesta.choices[0].message.content

        if not contenido:
            return "No se pudo generar una respuesta."

        return contenido.strip()