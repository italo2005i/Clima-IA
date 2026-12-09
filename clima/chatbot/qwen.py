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

        instrucciones = (
            INSTRUCCIONES_CLIMA
            + "\n\nREGLAS IMPORTANTES:\n"
            "Responde siempre en español.\n"
            "Utiliza los datos proporcionados.\n"
            "Los datos pertenecen al sistema Clima-IA.\n"
            "Puedes consultar información mediante "
            "los datos que recibe tu mensaje.\n"
            "No digas que no tienes acceso a los datos "
            "cuando estos aparecen en el contexto.\n"
            "No inventes fechas, temperaturas ni resultados.\n"
            "Diferencia datos históricos de pronósticos actuales.\n"
            "Responde de manera clara, breve y precisa.\n"
        )

        # Separar los datos de las instrucciones.

        contenido_usuario = (
            f"DATOS DISPONIBLES DEL SISTEMA CLIMA-IA:\n"
            f"{contexto}\n\n"
            f"PREGUNTA DEL USUARIO:\n"
            f"{mensaje}\n\n"
            "Responde la pregunta utilizando los datos "
            "anteriores cuando sean relevantes. "
            "Si los datos son insuficientes, indícalo."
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