from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

from clima.chatbot.asistente import AsistenteClimatico
from clima.chatbot.configuracion import (
    PROVEEDOR_QWEN,
    PROVEEDOR_OPENAI,
    PROVEEDOR_GROQ,
    OPENAI_MODEL,
    GROQ_MODEL
)

BASE_DIR = Path(__file__).resolve().parent

app = FastAPI(
    title="Clima-IA",
    description="Asistente inteligente climático para Huánuco",
    version="1.0.0"
)

app.mount(
    "/static",
    StaticFiles(directory=BASE_DIR / "static"),
    name="static"
)

asistente = AsistenteClimatico()


# ==========================================
# MODELOS DE DATOS
# ==========================================

class Consulta(BaseModel):
    mensaje: str


class CambioProveedor(BaseModel):
    proveedor: str


# ==========================================
# INFORMACIÓN DEL PROVEEDOR
# ==========================================

def obtener_informacion_proveedor():

    proveedor = asistente.proveedor

    if proveedor == PROVEEDOR_QWEN:

        modelo = asistente.modelo

        return {
            "proveedor": "qwen",
            "nombre_proveedor": "Qwen local",
            "modelo": getattr(
                modelo,
                "nombre_modelo",
                "Qwen2.5-0.5B-Instruct"
            ),
            "tipo": "GRATUITO",
            "costo": "Sin costo por consulta",
            "dispositivo": getattr(
                modelo,
                "dispositivo",
                "CPU"
            ),
            "descripcion": (
                "Modelo de inteligencia artificial local"
            ),
            "estado": (
                "Cargado"
                if getattr(modelo, "modelo", None) is not None
                else "Disponible"
            )
        }

    elif proveedor == PROVEEDOR_OPENAI:

        return {
            "proveedor": "openai",
            "nombre_proveedor": "OpenAI API",
            "modelo": OPENAI_MODEL,
            "tipo": "DE PAGO",
            "costo": "Consumo facturado por API",
            "dispositivo": "API externa",
            "descripcion": (
                "Modelo de inteligencia artificial de OpenAI"
            ),
            "estado": "Configurado"
        }

    elif proveedor == PROVEEDOR_GROQ:

        return {
            "proveedor": "groq",
            "nombre_proveedor": "Groq API",
            "modelo": GROQ_MODEL,
            "tipo": "GRATUITO",
            "costo": "Gratuito con límites de uso",
            "dispositivo": "API externa",
            "descripcion": (
                "Modelo de inteligencia artificial mediante Groq Cloud"
            ),
            "estado": "Configurado"
        }

    return {
        "proveedor": proveedor,
        "nombre_proveedor": "Desconocido",
        "modelo": "No identificado",
        "tipo": "No identificado",
        "costo": "No disponible",
        "dispositivo": "No disponible",
        "descripcion": "Proveedor no identificado",
        "estado": "Desconocido"
    }


# ==========================================
# PÁGINA PRINCIPAL
# ==========================================

@app.get("/", response_class=HTMLResponse)
async def inicio():

    archivo = BASE_DIR / "templates" / "index.html"

    if not archivo.exists():
        raise HTTPException(
            status_code=404,
            detail="No se encontró la página principal."
        )

    return archivo.read_text(encoding="utf-8")


# ==========================================
# ESTADO DEL MODELO
# ==========================================

@app.get("/estado-modelo")
async def estado_modelo():

    return obtener_informacion_proveedor()


# ==========================================
# CONSULTAR CLIMA-IA
# ==========================================

@app.post("/consultar")
async def consultar(datos: Consulta):

    mensaje = datos.mensaje.strip()

    if not mensaje:
        raise HTTPException(
            status_code=400,
            detail="Escribe tu consulta."
        )

    try:

        respuesta = asistente.consultar(mensaje)

        if not respuesta:
            raise HTTPException(
                status_code=500,
                detail="Clima-IA no generó una respuesta."
            )

        return {
            "respuesta": respuesta,
            "proveedor": asistente.proveedor,
            "estado_modelo": obtener_informacion_proveedor()
        }

    except HTTPException:
        raise

    except Exception as error:

        print(f"Error en endpoint consultar: {error}")

        raise HTTPException(
            status_code=500,
            detail="Ocurrió un error al procesar la consulta."
        )


# ==========================================
# CAMBIAR PROVEEDOR
# ==========================================

@app.post("/cambiar-proveedor")
async def cambiar_proveedor(datos: CambioProveedor):

    try:

        proveedor = asistente.cambiar_proveedor(
            datos.proveedor
        )

        return {
            "mensaje": "Proveedor cambiado correctamente.",
            "proveedor": proveedor,
            "estado_modelo": obtener_informacion_proveedor()
        }

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception as error:

        print(f"Error al cambiar proveedor: {error}")

        raise HTTPException(
            status_code=500,
            detail="No se pudo cambiar el proveedor."
        )


# ==========================================
# EJECUCIÓN
# ==========================================

if __name__ == "__main__":

    import uvicorn

    uvicorn.run(
        app,
        host="127.0.0.1",
        port=8000,
        reload=False
    )