
import argparse
import time
from pathlib import Path
from datetime import datetime

import torch

from transformers import (
    AutoTokenizer,
    AutoModelForCausalLM
)


# ==========================================
# CONFIGURACION
# ==========================================

CARPETA_MODELOS = Path("modelos")

CARPETA_RESULTADOS = Path("resultados_generacion")

CARPETA_RESULTADOS.mkdir(
    parents=True,
    exist_ok=True
)


PROMPT_PREDETERMINADO = (
    "La historia y cultura del Perú"
)


# ==========================================
# BUSCAR MODELO
# ==========================================

def buscar_modelo(modelo, dispositivo, config):

    prefijo = (
        f"{modelo}_{dispositivo}_config{config}"
    )

    candidatos = []

    for carpeta in CARPETA_MODELOS.iterdir():

        if not carpeta.is_dir():
            continue

        if carpeta.name.startswith(prefijo):

            if (
                (carpeta / "config.json").exists()
                and (
                    (carpeta / "model.safetensors").exists()
                    or (carpeta / "pytorch_model.bin").exists()
                )
            ):

                candidatos.append(carpeta)

    if not candidatos:

        raise FileNotFoundError(
            f"No se encontro el modelo: {prefijo}"
        )

    # Elegir la ejecucion mas reciente por nombre

    return sorted(candidatos)[-1]


# ==========================================
# GENERACION
# ==========================================

def generar(modelo_nombre, dispositivo, config, prompt):

    if dispositivo == "gpu":

        if not torch.cuda.is_available():

            raise RuntimeError(
                "CUDA no esta disponible."
            )

        device = torch.device("cuda")

    else:

        device = torch.device("cpu")

    ruta_modelo = buscar_modelo(
        modelo_nombre,
        dispositivo,
        config
    )

    print("\nCargando modelo...")

    print(f"Ruta: {ruta_modelo}")

    tokenizer = AutoTokenizer.from_pretrained(
        str(ruta_modelo)
    )

    if tokenizer.pad_token is None:

        tokenizer.pad_token = tokenizer.eos_token

    modelo = AutoModelForCausalLM.from_pretrained(
        str(ruta_modelo)
    )

    modelo.config.pad_token_id = tokenizer.pad_token_id

    modelo.to(device)

    modelo.eval()

    # --------------------------------------
    # Preparar entrada
    # --------------------------------------

    entrada = tokenizer(
        prompt,
        return_tensors="pt"
    ).to(device)

    # --------------------------------------
    # Generar texto
    # --------------------------------------

    if device.type == "cuda":

        torch.cuda.synchronize()

    inicio = time.perf_counter()

    with torch.inference_mode():

        salida = modelo.generate(

            **entrada,

            max_new_tokens=100,

            do_sample=True,

            temperature=0.7,

            top_p=0.9,

            repetition_penalty=1.15,

            pad_token_id=tokenizer.pad_token_id,

            eos_token_id=tokenizer.eos_token_id
        )

    if device.type == "cuda":

        torch.cuda.synchronize()

    tiempo = time.perf_counter() - inicio

    texto = tokenizer.decode(
        salida[0],
        skip_special_tokens=True
    )

    # --------------------------------------
    # Guardar resultado
    # --------------------------------------

    fecha = datetime.now().strftime(
        "%Y%m%d_%H%M%S"
    )

    archivo = CARPETA_RESULTADOS / (
        f"{modelo_nombre}_{dispositivo}_"
        f"config{config}_{fecha}.txt"
    )

    with open(
        archivo,
        "w",
        encoding="utf-8"
    ) as f:

        f.write("MODELO: " + modelo_nombre + "\n")

        f.write("DISPOSITIVO: " + dispositivo + "\n")

        f.write("CONFIGURACION: " + str(config) + "\n")

        f.write("PROMPT: " + prompt + "\n\n")

        f.write("TEXTO GENERADO:\n")

        f.write(texto)

        f.write(
            f"\n\nTIEMPO: {tiempo:.4f} segundos"
        )

    print("\n========== RESULTADO ==========")

    print(texto)

    print("\nTiempo de generacion:", round(tiempo, 4), "segundos")

    print("Archivo:", archivo)


# ==========================================
# PROGRAMA PRINCIPAL
# ==========================================

if __name__ == "__main__":

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--modelo",
        choices=["gpt2", "qwen"],
        required=True
    )

    parser.add_argument(
        "--dispositivo",
        choices=["cpu", "gpu"],
        required=True
    )

    parser.add_argument(
        "--config",
        type=int,
        choices=[1, 2, 3],
        required=True
    )

    parser.add_argument(
        "--prompt",
        type=str,
        default=PROMPT_PREDETERMINADO
    )

    args = parser.parse_args()

    generar(
        args.modelo,
        args.dispositivo,
        args.config,
        args.prompt
    )
