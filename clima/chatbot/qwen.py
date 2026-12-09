import torch

from transformers import (
    AutoTokenizer,
    AutoModelForCausalLM
)

from .instrucciones import INSTRUCCIONES_CLIMA

from .configuracion import (
    MODELO_QWEN_05B,
    MODELO_QWEN_7B,
    MODELO_QWEN_ACTIVO,
    RUTA_MODELO_QWEN_05B,
    RUTA_MODELO_QWEN_7B,
    RUTA_QWEN_ANTERIOR,
    QWEN_TEMPERATURA,
    QWEN_MAX_TOKENS
)


class QwenChatbot:

    def __init__(self, modelo_qwen=None):

        self.tokenizer = None
        self.modelo = None

        self.dispositivo = "cpu"

        torch.set_num_threads(4)

        self.tamano_modelo = (
            modelo_qwen or MODELO_QWEN_ACTIVO
        ).strip().lower()

        if self.tamano_modelo == "0.5b":

            self.nombre_modelo = MODELO_QWEN_05B

            if RUTA_MODELO_QWEN_05B.is_dir():
                self.ruta_modelo = RUTA_MODELO_QWEN_05B
            else:
                self.ruta_modelo = RUTA_QWEN_ANTERIOR

        elif self.tamano_modelo == "7b":

            self.nombre_modelo = MODELO_QWEN_7B
            self.ruta_modelo = RUTA_MODELO_QWEN_7B

        else:

            raise ValueError(
                "Modelo Qwen inválido. Selecciona 0.5b o 7b."
            )

    # ======================================================
    # CARGAR MODELO
    # ======================================================

    def cargar_modelo(self):

        if self.modelo is not None:
            return

        if not self.ruta_modelo.is_dir():

            raise FileNotFoundError(
                f"No se encontró el modelo Qwen.\n"
                f"Modelo: {self.nombre_modelo}\n"
                f"Ruta: {self.ruta_modelo}"
            )

        print("\nCARGANDO QWEN...")
        print(f"Modelo: {self.nombre_modelo}")
        print(f"Tamaño: {self.tamano_modelo}")
        print(f"Ruta: {self.ruta_modelo}")
        print(f"Dispositivo: {self.dispositivo}")

        self.tokenizer = AutoTokenizer.from_pretrained(
            str(self.ruta_modelo),
            local_files_only=True
        )

        self.modelo = AutoModelForCausalLM.from_pretrained(
            str(self.ruta_modelo),
            dtype=torch.float32,
            device_map={"": "cpu"},
            local_files_only=True
        )

        self.modelo.eval()

        print("\nQwen cargado correctamente.")
        print(f"Dispositivo asignado: {self.modelo.device}")

    # ======================================================
    # GENERAR RESPUESTA
    # ======================================================

    def generar_respuesta(self, mensaje, contexto=""):

        self.cargar_modelo()

        import re
        import unicodedata

        pregunta = "".join(
            c for c in unicodedata.normalize("NFD", mensaje.lower())
            if unicodedata.category(c) != "Mn"
        )

        pregunta = re.sub(r"\bfonemo\b", "fenomeno", pregunta)
        pregunta = re.sub(r"\bfenemo\b", "fenomeno", pregunta)
        pregunta = pregunta.replace("fenomeno del nino", "fenomeno de el nino")

        instrucciones = """
Eres Clima-IA, especialista en clima y medioambiente.
Responde en espanol, de forma natural, clara y precisa.

Puedes explicar fenomenos climaticos, lluvia acida,
El Nino, La Nina, contaminacion, cambio climatico,
radiacion UV, desastres naturales, salud ambiental,
prevencion del dengue y otros temas relacionados.

Para explicar conceptos utiliza conocimientos cientificos.
No necesitas pronosticos ni mediciones para explicar conceptos.

Cuando recibas datos reales, respeta sus cifras y fechas.
No inventes mediciones ni resultados.

Los modelos propios predicen solamente temperatura,
precipitacion y radiacion solar.

Si la pregunta no tiene relacion con clima o ambiente,
responde:
Lo siento, soy Clima-IA. Esta inteligencia artificial
esta dedicada exclusivamente al clima, la meteorologia
y el medioambiente.

Puedes saludar y explicar tus capacidades.
"""

        fuera_de_tema = (
            "como hacer chaufa",
            "como preparar chaufa",
            "como hacer ceviche",
            "como preparar ceviche",
            "como programar",
            "como progamar",
            "ensename python",
            "dame una receta"
        )

        if any(p in pregunta for p in fuera_de_tema):
            return (
                "Lo siento, soy Clima-IA. Esta inteligencia "
                "artificial esta dedicada exclusivamente al "
                "clima, la meteorologia y el medioambiente."
            )

        temas = (
            "lluvia acida", "lluvias acidas",
            "el nino", "la nina", "dengue",
            "efecto invernadero", "capa de ozono",
            "nubes", "contaminacion",
            "cambio climatico", "radiacion uv",
            "calentamiento global"
        )

        teorica = any(p in pregunta for p in (
            "que es", "que son", "como cuid",
            "como preven", "como proteg", "como se",
            "por que", "como afecta", "explica"
        ))

        if teorica and any(t in pregunta for t in temas):

            contexto = ""

            conocimiento = []

            if "el nino" in pregunta:
                conocimiento.append(
                    "El Nino es el calentamiento anormal "
                    "del Pacifico ecuatorial central y oriental. "
                    "Modifica los patrones atmosfericos "
                    "y las precipitaciones."
                )

            if "la nina" in pregunta:
                conocimiento.append(
                    "La Nina es el enfriamiento anormal "
                    "del Pacifico ecuatorial central y oriental."
                )

            if "lluvia acida" in pregunta or "lluvias acidas" in pregunta:
                conocimiento.append(
                    "La lluvia acida se origina principalmente "
                    "por reacciones atmosfericas del dioxido "
                    "de azufre y los oxidos de nitrogeno. "
                    "Puede afectar ecosistemas, suelos y agua. "
                    "La contaminacion atmosferica asociada "
                    "puede perjudicar la salud respiratoria. "
                    "Conviene seguir los avisos de calidad del aire."
                )

            if "dengue" in pregunta:
                conocimiento.append(
                    "El dengue se transmite por mosquitos Aedes. "
                    "Elimina recipientes con agua estancada, "
                    "tapa depositos de agua y utiliza repelente "
                    "y ropa protectora."
                )

            if "nubes" in pregunta:
                conocimiento.append(
                    "Las nubes se forman cuando el aire humedo "
                    "se enfria y el vapor de agua se condensa "
                    "en gotas o cristales de hielo."
                )

            contenido_usuario = (
                "Pregunta: " + pregunta + "\n"
                + "Informacion cientifica de referencia:\n"
                + "\n".join(conocimiento)
                + "\nResponde directamente a la pregunta. "
                "No inventes detalles."
            )

        else:

            contenido_usuario = (
                "Pregunta: " + mensaje + "\n\n"
                + "Datos disponibles:\n" + contexto
                + "\nUtiliza los datos cuando correspondan. "
                "Para conceptos generales usa tus conocimientos. "
                "Responde sin inventar cifras."
            )

        mensajes = [
            {
                "role": "system",
                "content": instrucciones
            },
            {
                "role": "user",
                "content": contenido_usuario
            }
        ]

        texto = self.tokenizer.apply_chat_template(
            mensajes,
            tokenize=False,
            add_generation_prompt=True
        )

        entradas = self.tokenizer(
            texto,
            return_tensors="pt"
        )

        # Ampliar el contexto sin recortar la pregunta
        # ni romper la estructura del mensaje.

        limite_contexto = 4096

        if entradas["input_ids"].shape[1] > limite_contexto:

            tokens_contexto = self.tokenizer.encode(
                contexto,
                add_special_tokens=False
            )

            exceso = (
                entradas["input_ids"].shape[1]
                - limite_contexto
            )

            cantidad = max(
                0,
                len(tokens_contexto) - exceso - 32
            )

            contexto_reducido = self.tokenizer.decode(
                tokens_contexto[:cantidad],
                skip_special_tokens=True
            )

            mensajes[1]["content"] = (
                "DATOS DISPONIBLES DE CLIMA-IA:\n"
                f"{contexto_reducido}\n\n"
                f"PREGUNTA DEL USUARIO:\n{mensaje}\n\n"
                "Responde utilizando los datos disponibles. "
                "No inventes información."
            )

            texto = self.tokenizer.apply_chat_template(
                mensajes,
                tokenize=False,
                add_generation_prompt=True
            )

            entradas = self.tokenizer(
                texto,
                return_tensors="pt"
            )

        entradas = entradas.to(self.modelo.device)

        print("\nQwen está generando la respuesta...")
        print(
            f"Tokens de entrada: "
            f"{entradas['input_ids'].shape[1]}"
        )
        print(f"Contexto recibido: {len(contexto)} caracteres")

        with torch.inference_mode():

            salida = self.modelo.generate(
                **entradas,
                max_new_tokens=350,
                do_sample=False,
                repetition_penalty=1.05,
                use_cache=True,
                pad_token_id=self.tokenizer.eos_token_id,
                eos_token_id=self.tokenizer.eos_token_id
            )

        tokens_nuevos = salida[
            0
        ][
            entradas["input_ids"].shape[1]:
        ]

        respuesta = self.tokenizer.decode(
            tokens_nuevos,
            skip_special_tokens=True
        )

        print("Qwen terminó de generar la respuesta.")
        print(f"Tokens generados: {len(tokens_nuevos)}")

        return respuesta.strip()