from openai import OpenAI

from .instrucciones import INSTRUCCIONES_CLIMA

from .configuracion import (
    GROQ_API_KEY,
    GROQ_MODEL,
    GROQ_TEMPERATURA,
    GROQ_MAX_TOKENS
)


class GroqChatbot:

    def __init__(self):

        if not GROQ_API_KEY:
            raise ValueError(
                "GROQ_API_KEY no está configurada en .env"
            )

        self.cliente = OpenAI(
            api_key=GROQ_API_KEY,
            base_url="https://api.groq.com/openai/v1"
        )

    def generar_respuesta(self, mensaje, contexto=""):

        instrucciones = INSTRUCCIONES_CLIMA

        consulta = mensaje

        if contexto:

            consulta = (
                "DATOS CLIMÁTICOS DE REFERENCIA:\n"
                f"{contexto}\n\n"
                "PREGUNTA DEL USUARIO:\n"
                f"{mensaje}"
            )

        respuesta = self.cliente.chat.completions.create(
            model=GROQ_MODEL,
            messages=[
                {
                    "role": "system",
                    "content": instrucciones
                },
                {
                    "role": "user",
                    "content": consulta
                }
            ],
            temperature=GROQ_TEMPERATURA,
            max_completion_tokens=GROQ_MAX_TOKENS,
            reasoning_effort="low"
        )

        contenido = respuesta.choices[0].message.content

        if not contenido:
            return "No se pudo generar una respuesta."

        return contenido.strip()