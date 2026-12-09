
import random
import re
import json
from pathlib import Path
from datetime import datetime


# ==========================================
# CONFIGURACION
# ==========================================

RUTA_DATASET = Path("datos/dataset.txt")

RUTA_TRAIN = Path("datos/train.txt")

RUTA_VALID = Path("datos/valid.txt")

RUTA_INFORME = Path("datos/informe_dataset.json")

PORCENTAJE_VALIDACION = 0.20

SEMILLA = 42

MINIMO_REGISTROS = 20


# ==========================================
# LIMPIEZA DE TEXTOS
# ==========================================

def limpiar_texto(texto):

    texto = texto.strip()

    texto = re.sub(r"\s+", " ", texto)

    texto = re.sub(r"[ \t]+", " ", texto)

    return texto


# ==========================================
# CARGAR DATASET
# ==========================================

def cargar_dataset():

    if not RUTA_DATASET.exists():

        raise FileNotFoundError(
            "No existe datos/dataset.txt"
        )

    with open(
        RUTA_DATASET,
        "r",
        encoding="utf-8"
    ) as archivo:

        textos = [
            limpiar_texto(linea)
            for linea in archivo
            if linea.strip()
        ]

    # Eliminar duplicados exactos conservando el orden

    textos = list(dict.fromkeys(textos))

    if len(textos) < MINIMO_REGISTROS:

        raise ValueError(
            f"Dataset insuficiente: {len(textos)} registros. "
            f"Se requieren al menos {MINIMO_REGISTROS}."
        )

    return textos


# ==========================================
# DIVISION 80 / 20
# ==========================================

def dividir_dataset(textos):

    generador = random.Random(SEMILLA)

    textos = textos.copy()

    generador.shuffle(textos)

    cantidad_validacion = max(
        1,
        round(len(textos) * PORCENTAJE_VALIDACION)
    )

    textos_valid = textos[:cantidad_validacion]

    textos_train = textos[cantidad_validacion:]

    return textos_train, textos_valid


# ==========================================
# GUARDAR ARCHIVOS
# ==========================================

def guardar_textos(ruta, textos):

    with open(
        ruta,
        "w",
        encoding="utf-8"
    ) as archivo:

        for texto in textos:

            archivo.write(texto + "\n")


# ==========================================
# PROCESO PRINCIPAL
# ==========================================

def generar():

    print("\nPREPARANDO DATASET")

    textos = cargar_dataset()

    train, valid = dividir_dataset(textos)

    guardar_textos(RUTA_TRAIN, train)

    guardar_textos(RUTA_VALID, valid)

    palabras = sum(
        len(texto.split())
        for texto in textos
    )

    informe = {

        "fecha_generacion": datetime.now().isoformat(),

        "archivo_origen": str(RUTA_DATASET),

        "total_registros": len(textos),

        "registros_entrenamiento": len(train),

        "registros_validacion": len(valid),

        "porcentaje_entrenamiento": round(
            len(train) / len(textos) * 100, 2
        ),

        "porcentaje_validacion": round(
            len(valid) / len(textos) * 100, 2
        ),

        "total_palabras": palabras,

        "semilla": SEMILLA,

        "duplicados_eliminados": "Si"
    }

    with open(
        RUTA_INFORME,
        "w",
        encoding="utf-8"
    ) as archivo:

        json.dump(
            informe,
            archivo,
            indent=4,
            ensure_ascii=False
        )

    print("\nDATASET GENERADO CORRECTAMENTE")

    print(f"Total de registros: {len(textos)}")

    print(f"Entrenamiento: {len(train)}")

    print(f"Validacion: {len(valid)}")

    print(f"Palabras: {palabras}")

    print("\nArchivos generados:")

    print(RUTA_TRAIN)

    print(RUTA_VALID)

    print(RUTA_INFORME)


if __name__ == "__main__":

    generar()
