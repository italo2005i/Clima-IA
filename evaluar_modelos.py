
import csv
import json
import math
import time
import re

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

ARCHIVO_VALIDACION = Path("datos/valid.txt")

CARPETA_METRICAS = Path("metricas/evaluacion")

CARPETA_METRICAS.mkdir(
    parents=True,
    exist_ok=True
)

MAX_LENGTH = 128

MAX_NEW_TOKENS = 60


PROMPTS = [

    "La historia del Perú comienza con",

    "La diversidad geográfica del Perú se caracteriza por",

    "Las tradiciones culturales peruanas incluyen"

]


# ==========================================
# SINCRONIZAR GPU
# ==========================================

def sincronizar(device):

    if device.type == "cuda":

        torch.cuda.synchronize()


# ==========================================
# DETECTAR EXPERIMENTOS
# ==========================================

def detectar_modelos():

    encontrados = []

    patron = re.compile(
        r"^(gpt2|qwen)_(cpu|gpu)_config([123])(?:_|$)"
    )

    for carpeta in CARPETA_MODELOS.iterdir():

        if not carpeta.is_dir():
            continue

        coincidencia = patron.match(carpeta.name)

        if not coincidencia:
            continue

        if not (carpeta / "config.json").exists():
            continue

        if not (
            (carpeta / "model.safetensors").exists()
            or (carpeta / "pytorch_model.bin").exists()
        ):
            continue

        encontrados.append({

            "ruta": carpeta,

            "modelo": coincidencia.group(1),

            "dispositivo": coincidencia.group(2),

            "configuracion": int(coincidencia.group(3))

        })

    return encontrados


# ==========================================
# CALCULAR PERPLEXITY
# ==========================================

def evaluar_perplexity(modelo, tokenizer, textos, device):

    perdida_total = 0.0

    total_tokens = 0

    modelo.eval()

    with torch.inference_mode():

        for texto in textos:

            entradas = tokenizer(

                texto,

                return_tensors="pt",

                truncation=True,

                max_length=MAX_LENGTH
            )

            input_ids = entradas["input_ids"].to(device)

            attention_mask = entradas["attention_mask"].to(device)

            if input_ids.shape[1] < 2:
                continue

            etiquetas = input_ids.clone()

            etiquetas[attention_mask == 0] = -100

            salida = modelo(

                input_ids=input_ids,

                attention_mask=attention_mask,

                labels=etiquetas
            )

            cantidad_tokens = int(
                (etiquetas[:, 1:] != -100).sum().item()
            )

            if cantidad_tokens == 0:
                continue

            perdida_total += (
                salida.loss.item() * cantidad_tokens
            )

            total_tokens += cantidad_tokens

    if total_tokens == 0:

        raise ValueError(
            "No existen suficientes tokens para evaluar."
        )

    eval_loss = perdida_total / total_tokens

    perplexity = math.exp(
        min(eval_loss, 100)
    )

    return eval_loss, perplexity


# ==========================================
# GENERAR EJEMPLOS
# ==========================================

def generar_ejemplos(modelo, tokenizer, device):

    resultados = []

    modelo.eval()

    for prompt in PROMPTS:

        entradas = tokenizer(
            prompt,
            return_tensors="pt"
        ).to(device)

        sincronizar(device)

        inicio = time.perf_counter()

        with torch.inference_mode():

            salida = modelo.generate(

                **entradas,

                max_new_tokens=MAX_NEW_TOKENS,

                do_sample=False,

                pad_token_id=tokenizer.pad_token_id,

                eos_token_id=tokenizer.eos_token_id
            )

        sincronizar(device)

        duracion = time.perf_counter() - inicio

        texto = tokenizer.decode(
            salida[0],
            skip_special_tokens=True
        )

        resultados.append({

            "prompt": prompt,

            "texto_generado": texto,

            "tiempo_generacion_segundos": round(
                duracion, 4
            )

        })

    return resultados


# ==========================================
# EVALUAR UN MODELO
# ==========================================

def evaluar_experimento(experimento, textos_valid):

    ruta = experimento["ruta"]

    dispositivo = experimento["dispositivo"]

    if dispositivo == "gpu":

        if not torch.cuda.is_available():

            print(
                f"GPU no disponible. Se omite: {ruta.name}"
            )

            return None

        device = torch.device("cuda")

    else:

        device = torch.device("cpu")

    print("\n====================================")

    print("EVALUANDO:", ruta.name)

    print("====================================")

    tokenizer = AutoTokenizer.from_pretrained(
        str(ruta)
    )

    if tokenizer.pad_token is None:

        tokenizer.pad_token = tokenizer.eos_token

    modelo = AutoModelForCausalLM.from_pretrained(
        str(ruta)
    )

    modelo.config.pad_token_id = tokenizer.pad_token_id

    modelo.to(device)

    modelo.eval()

    if device.type == "cuda":

        torch.cuda.reset_peak_memory_stats()

    inicio = time.perf_counter()

    eval_loss, perplexity = evaluar_perplexity(

        modelo,

        tokenizer,

        textos_valid,

        device
    )

    tiempo_evaluacion = time.perf_counter() - inicio

    ejemplos = generar_ejemplos(

        modelo,

        tokenizer,

        device
    )

    tiempo_generacion_promedio = sum(

        ejemplo["tiempo_generacion_segundos"]

        for ejemplo in ejemplos

    ) / len(ejemplos)

    vram_maxima = None

    if device.type == "cuda":

        vram_maxima = round(

            torch.cuda.max_memory_allocated()
            / (1024 * 1024),

            2
        )

    resultado = {

        "fecha": datetime.now().isoformat(),

        "modelo": experimento["modelo"],

        "dispositivo": dispositivo,

        "configuracion": experimento["configuracion"],

        "ruta_modelo": str(ruta),

        "registros_validacion": len(textos_valid),

        "eval_loss": eval_loss,

        "perplexity": perplexity,

        "tiempo_evaluacion_segundos": round(
            tiempo_evaluacion, 2
        ),

        "tiempo_generacion_promedio_segundos": round(
            tiempo_generacion_promedio, 4
        ),

        "memoria_vram_maxima_mb": vram_maxima,

        "ejemplos": ejemplos

    }

    del modelo

    if device.type == "cuda":

        torch.cuda.empty_cache()

    return resultado


# ==========================================
# PROCESO PRINCIPAL
# ==========================================

def main():

    if not ARCHIVO_VALIDACION.exists():

        raise FileNotFoundError(
            "No existe datos/valid.txt. "
            "Ejecuta primero generar_dataset.py"
        )

    with open(
        ARCHIVO_VALIDACION,
        "r",
        encoding="utf-8"
    ) as archivo:

        textos_valid = [

            linea.strip()

            for linea in archivo

            if linea.strip()

        ]

    experimentos = detectar_modelos()

    if not experimentos:

        raise RuntimeError(
            "No se encontraron modelos entrenados."
        )

    print("\nEXPERIMENTOS DETECTADOS:", len(experimentos))

    resultados = []

    for experimento in experimentos:

        try:

            resultado = evaluar_experimento(
                experimento,
                textos_valid
            )

            if resultado is not None:

                resultados.append(resultado)

        except Exception as error:

            print(
                f"Error evaluando {experimento['ruta']}: {error}"
            )

    if not resultados:

        raise RuntimeError(
            "Ningun modelo pudo evaluarse."
        )

    fecha = datetime.now().strftime(
        "%Y%m%d_%H%M%S"
    )

    archivo_json = CARPETA_METRICAS / (
        f"evaluacion_{fecha}.json"
    )

    archivo_csv = CARPETA_METRICAS / (
        f"evaluacion_{fecha}.csv"
    )

    with open(
        archivo_json,
        "w",
        encoding="utf-8"
    ) as archivo:

        json.dump(
            resultados,
            archivo,
            indent=4,
            ensure_ascii=False
        )

    # CSV resumen, sin incluir ejemplos anidados

    columnas = [

        "modelo",

        "dispositivo",

        "configuracion",

        "ruta_modelo",

        "registros_validacion",

        "eval_loss",

        "perplexity",

        "tiempo_evaluacion_segundos",

        "tiempo_generacion_promedio_segundos",

        "memoria_vram_maxima_mb"

    ]

    with open(
        archivo_csv,
        "w",
        newline="",
        encoding="utf-8"
    ) as archivo:

        escritor = csv.DictWriter(
            archivo,
            fieldnames=columnas
        )

        escritor.writeheader()

        for resultado in resultados:

            escritor.writerow({

                columna: resultado.get(columna)

                for columna in columnas

            })

    print("\n====================================")

    print("EVALUACION FINALIZADA")

    print("====================================")

    print("Modelos evaluados:", len(resultados))

    print("CSV:", archivo_csv)

    print("JSON:", archivo_json)

    print("\nActualizando reporte HTML...")
    from Generar_reporte import main as generar_reporte
    generar_reporte()


if __name__ == "__main__":

    main()
