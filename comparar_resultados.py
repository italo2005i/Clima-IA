import csv
import re
from pathlib import Path

import matplotlib.pyplot as plt


# ==========================================
# DIRECTORIOS
# ==========================================

CARPETA_METRICAS = Path("metricas")
CARPETA_EVALUACION = CARPETA_METRICAS / "evaluacion"
CARPETA_GRAFICOS = Path("graficos")

CARPETA_GRAFICOS.mkdir(parents=True, exist_ok=True)


# ==========================================
# FUNCIONES AUXILIARES
# ==========================================

def numero(valor):
    try:
        if valor is None or valor == "":
            return None
        return float(valor)
    except (ValueError, TypeError):
        return None


def leer_csv(ruta):
    with open(ruta, "r", encoding="utf-8") as archivo:
        return list(csv.DictReader(archivo))


def etiqueta(r):
    return f'{r["modelo"]}-C{r["configuracion"]}-{r["dispositivo"]}'


def obtener_datos_entrenamiento():

    resultados = []

    patron = re.compile(r"^(gpt2|qwen)_config([123])_(cpu|gpu)")

    for archivo in CARPETA_METRICAS.rglob("*.csv"):

        # Excluir archivos de evaluacion y comparaciones

        if CARPETA_EVALUACION in archivo.parents:
            continue

        coincidencia = patron.match(archivo.name)

        if not coincidencia:
            continue

        for fila in leer_csv(archivo):

            modelo = fila.get("modelo", coincidencia.group(1))
            configuracion = fila.get("configuracion", coincidencia.group(2))
            dispositivo = fila.get("dispositivo", coincidencia.group(3))

            tiempo = numero(fila.get("tiempo_entrenamiento_segundos"))

            if tiempo is None:
                tiempo = numero(fila.get("tiempo_segundos"))

            ram = numero(fila.get("memoria_ram_maxima_mb"))

            if ram is None:
                ram = numero(fila.get("memoria_ram_final_mb"))

            resultados.append({
                "modelo": modelo,
                "configuracion": int(configuracion),
                "dispositivo": dispositivo.upper(),
                "tiempo_entrenamiento_segundos": tiempo,
                "perplexity": numero(fila.get("perplexity")),
                "eval_loss": numero(fila.get("eval_loss")),
                "ram_mb": ram,
                "vram_mb": numero(fila.get("memoria_vram_maxima_mb")),
                "archivo_origen": str(archivo)
            })

    return resultados


def obtener_datos_evaluacion():

    resultados = []

    if not CARPETA_EVALUACION.exists():
        return resultados

    for archivo in CARPETA_EVALUACION.glob("*.csv"):

        for fila in leer_csv(archivo):

            resultados.append({
                "modelo": fila.get("modelo"),
                "configuracion": int(fila["configuracion"]),
                "dispositivo": fila.get("dispositivo").upper(),
                "perplexity": numero(fila.get("perplexity")),
                "eval_loss": numero(fila.get("eval_loss")),
                "tiempo_generacion_segundos": numero(
                    fila.get("tiempo_generacion_promedio_segundos")
                ),
                "tiempo_evaluacion_segundos": numero(
                    fila.get("tiempo_evaluacion_segundos")
                ),
                "memoria_vram_mb": numero(
                    fila.get("memoria_vram_maxima_mb")
                ),
                "archivo_origen": str(archivo)
            })

    return resultados


# ==========================================
# GUARDAR TABLAS
# ==========================================

def guardar_csv(ruta, resultados):

    if not resultados:
        return

    columnas = list(resultados[0].keys())

    with open(ruta, "w", newline="", encoding="utf-8") as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=columnas)
        escritor.writeheader()
        escritor.writerows(resultados)


# ==========================================
# GRAFICO GENERICO
# ==========================================

def grafico_barras(datos, clave, titulo, ylabel, nombre_archivo,
                   divisor=1, figsize=(12, 6), solo_gpu=False):

    filas = [r for r in datos if r.get(clave) is not None]

    if solo_gpu:
        filas = [r for r in filas if r["dispositivo"] == "GPU"]

    if not filas:
        print(f"No hay datos para: {titulo}")
        return

    etiquetas = [etiqueta(r) for r in filas]
    valores = [r[clave] / divisor for r in filas]

    plt.figure(figsize=figsize)
    plt.bar(etiquetas, valores)
    plt.title(titulo)
    plt.xlabel("Experimentos")
    plt.ylabel(ylabel)
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig(CARPETA_GRAFICOS / nombre_archivo, dpi=300)
    plt.close()


# ==========================================
# PROGRAMA PRINCIPAL
# ==========================================

def main():

    print("\n====================================")
    print("COMPARACION DE EXPERIMENTOS")
    print("====================================")

    entrenamiento = obtener_datos_entrenamiento()
    evaluacion = obtener_datos_evaluacion()

    if not entrenamiento:
        print("\nNo se encontraron CSV de entrenamiento.")
    else:
        archivo_entrenamiento = (
            CARPETA_METRICAS / "comparacion_entrenamiento.csv"
        )
        guardar_csv(archivo_entrenamiento, entrenamiento)
        print("\nCSV de entrenamiento:", archivo_entrenamiento)

    if evaluacion:
        archivo_evaluacion = (
            CARPETA_METRICAS / "comparacion_evaluacion.csv"
        )
        guardar_csv(archivo_evaluacion, evaluacion)
        print("CSV de evaluacion:", archivo_evaluacion)

    grafico_barras(
        entrenamiento, "tiempo_entrenamiento_segundos",
        "Tiempo de entrenamiento por experimento",
        "Tiempo (minutos)", "tiempos_entrenamiento.png", divisor=60
    )

    grafico_barras(
        entrenamiento, "perplexity",
        "Comparacion de Perplexity",
        "Perplexity", "comparacion_perplexity.png"
    )

    grafico_barras(
        evaluacion, "tiempo_generacion_segundos",
        "Tiempo promedio de generacion",
        "Tiempo (segundos)", "tiempo_generacion.png"
    )

    grafico_barras(
        entrenamiento, "ram_mb",
        "Uso de memoria RAM",
        "Memoria RAM (MB)", "uso_ram.png"
    )

    grafico_barras(
        entrenamiento, "vram_mb",
        "Uso de memoria VRAM",
        "VRAM (MB)", "uso_vram.png",
        figsize=(10, 6), solo_gpu=True
    )

    print("\n====================================")
    print("COMPARACION FINALIZADA")
    print("====================================")
    print("Entrenamientos encontrados:", len(entrenamiento))
    print("Evaluaciones encontradas:", len(evaluacion))
    print("Graficos guardados en:", CARPETA_GRAFICOS)


if __name__ == "__main__":
    main()