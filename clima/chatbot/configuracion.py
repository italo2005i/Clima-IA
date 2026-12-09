import os
from pathlib import Path
from dotenv import load_dotenv


# ==========================================================
# RUTAS PRINCIPALES
# ==========================================================

BASE_DIR = Path(__file__).resolve().parents[2]

load_dotenv(BASE_DIR / ".env")


# ==========================================================
# PROVEEDORES DE INTELIGENCIA ARTIFICIAL
# ==========================================================

PROVEEDOR_QWEN = "qwen"
PROVEEDOR_OPENAI = "openai"
PROVEEDOR_GROQ = "groq"

PROVEEDORES_VALIDOS = [
    PROVEEDOR_QWEN,
    PROVEEDOR_OPENAI,
    PROVEEDOR_GROQ
]

PROVEEDOR_ACTIVO = os.getenv(
    "CLIMA_IA_PROVEEDOR",
    PROVEEDOR_QWEN
).strip().lower()

if PROVEEDOR_ACTIVO not in PROVEEDORES_VALIDOS:
    raise ValueError(
        "Proveedor inválido. Selecciona qwen, openai o groq."
    )


# ==========================================================
# CONFIGURACIÓN DE MODELOS QWEN
# ==========================================================

# Qwen 2.5 0.5B
MODELO_QWEN_05B = "Qwen/Qwen2.5-0.5B-Instruct"

RUTA_MODELO_QWEN_05B = (
    BASE_DIR / "modelos" / "qwen-instruct-05b"
)


# Qwen 2.5 7B
MODELO_QWEN_7B = "Qwen/Qwen2.5-7B-Instruct"

RUTA_MODELO_QWEN_7B = (
    BASE_DIR / "modelos" / "qwen-instruct-7b"
)


# Compatibilidad con la instalación anterior.
RUTA_QWEN_ANTERIOR = (
    BASE_DIR / "modelos" / "qwen-instruct"
)


# ==========================================================
# SELECCIÓN DEL MODELO QWEN
# ==========================================================

MODELO_QWEN_ACTIVO = os.getenv(
    "CLIMA_IA_MODELO_QWEN",
    "0.5b"
).strip().lower()

MODELOS_QWEN_VALIDOS = [
    "0.5b",
    "7b"
]

if MODELO_QWEN_ACTIVO not in MODELOS_QWEN_VALIDOS:
    raise ValueError(
        "Modelo Qwen inválido. Selecciona 0.5b o 7b."
    )


# ==========================================================
# DETECCIÓN DE MODELOS INSTALADOS
# ==========================================================

QWEN_05B_DISPONIBLE = (
    RUTA_MODELO_QWEN_05B.is_dir()
    or RUTA_QWEN_ANTERIOR.is_dir()
)

QWEN_7B_DISPONIBLE = (
    RUTA_MODELO_QWEN_7B.is_dir()
)


# ==========================================================
# IDENTIFICACIÓN DEL MODELO SELECCIONADO
# ==========================================================

if MODELO_QWEN_ACTIVO == "0.5b":

    NOMBRE_MODELO_QWEN = MODELO_QWEN_05B

    if RUTA_MODELO_QWEN_05B.is_dir():
        RUTA_QWEN = RUTA_MODELO_QWEN_05B
    else:
        RUTA_QWEN = RUTA_QWEN_ANTERIOR

    QWEN_DISPONIBLE = QWEN_05B_DISPONIBLE

else:

    NOMBRE_MODELO_QWEN = MODELO_QWEN_7B

    RUTA_QWEN = RUTA_MODELO_QWEN_7B

    QWEN_DISPONIBLE = QWEN_7B_DISPONIBLE


# ==========================================================
# PARÁMETROS DE GENERACIÓN QWEN
# ==========================================================

QWEN_TEMPERATURA = 0.7
QWEN_MAX_TOKENS = 700


# ==========================================================
# CONFIGURACIÓN OPENAI
# ==========================================================

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

OPENAI_MODEL = os.getenv(
    "OPENAI_MODEL",
    "gpt-4o-mini"
)

OPENAI_TEMPERATURA = 0.7
OPENAI_MAX_TOKENS = 700


# ==========================================================
# CONFIGURACIÓN GROQ
# ==========================================================

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

GROQ_MODEL = os.getenv(
    "GROQ_MODEL",
    "openai/gpt-oss-120b"
)

GROQ_TEMPERATURA = float(
    os.getenv("GROQ_TEMPERATURA", "0.3")
)

GROQ_MAX_TOKENS = int(
    os.getenv("GROQ_MAX_TOKENS", "512")
)


# ==========================================================
# CONFIGURACIÓN GENERAL DEL ASISTENTE
# ==========================================================

NOMBRE_ASISTENTE = "Clima-IA"

IDIOMA = "es"

MAX_HISTORIAL = 10

CONTEXTO_CLIMATICO = True


# ==========================================================
# VALIDACIÓN DE CONFIGURACIÓN
# ==========================================================

def validar_configuracion():

    print("\nCONFIGURACIÓN DE CLIMA-IA")
    print("=" * 50)

    print(f"Asistente: {NOMBRE_ASISTENTE}")

    print(f"Proveedor seleccionado: {PROVEEDOR_ACTIVO}")


    # ------------------------------------------------------
    # MODELOS QWEN
    # ------------------------------------------------------

    print("\nCONFIGURACIÓN QWEN")
    print("-" * 50)

    print(f"Modelo seleccionado: {MODELO_QWEN_ACTIVO}")

    print(f"Identificador: {NOMBRE_MODELO_QWEN}")

    print(f"Ruta seleccionada: {RUTA_QWEN}")

    print(
        "Qwen 0.5B:",
        "INSTALADO" if QWEN_05B_DISPONIBLE else "NO INSTALADO"
    )

    print(
        "Qwen 7B:",
        "INSTALADO" if QWEN_7B_DISPONIBLE else "NO INSTALADO"
    )

    print(
        "Modelo seleccionado:",
        "DISPONIBLE" if QWEN_DISPONIBLE else "NO DISPONIBLE"
    )


    # ------------------------------------------------------
    # OPENAI
    # ------------------------------------------------------

    print("\nCONFIGURACIÓN OPENAI")
    print("-" * 50)

    print(
        "Clave OpenAI:",
        "CONFIGURADA" if OPENAI_API_KEY else "NO CONFIGURADA"
    )

    print(f"Modelo OpenAI: {OPENAI_MODEL}")


    # ------------------------------------------------------
    # GROQ
    # ------------------------------------------------------

    print("\nCONFIGURACIÓN GROQ")
    print("-" * 50)

    print(
        "Clave Groq:",
        "CONFIGURADA" if GROQ_API_KEY else "NO CONFIGURADA"
    )

    print(f"Modelo Groq: {GROQ_MODEL}")


    # ------------------------------------------------------
    # VALIDAR PROVEEDOR ACTIVO
    # ------------------------------------------------------

    if PROVEEDOR_ACTIVO == PROVEEDOR_QWEN:

        if not QWEN_DISPONIBLE:

            raise FileNotFoundError(
                "\nNo se encontró el modelo Qwen seleccionado.\n"
                f"Modelo: {NOMBRE_MODELO_QWEN}\n"
                f"Ruta esperada: {RUTA_QWEN}"
            )

    elif PROVEEDOR_ACTIVO == PROVEEDOR_OPENAI:

        if not OPENAI_API_KEY:

            raise ValueError(
                "\nDebes configurar OPENAI_API_KEY "
                "en el archivo .env"
            )

    elif PROVEEDOR_ACTIVO == PROVEEDOR_GROQ:

        if not GROQ_API_KEY:

            raise ValueError(
                "\nDebes configurar GROQ_API_KEY "
                "en el archivo .env"
            )


    print("\nConfiguración básica validada correctamente.")


# ==========================================================
# EJECUCIÓN DIRECTA
# ==========================================================

if __name__ == "__main__":

    validar_configuracion()