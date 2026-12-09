import base64
import csv
import html
import json
from datetime import datetime
from pathlib import Path


# ==========================================
# RUTAS
# ==========================================

CARPETA_METRICAS = Path("metricas")
CARPETA_EVALUACION = CARPETA_METRICAS / "evaluacion"
CARPETA_MODELOS = Path("modelos")
CARPETA_GRAFICOS = Path("graficos")
CARPETA_GENERACION = Path("resultados_generacion")
CARPETA_DATOS = Path("datos")

ARCHIVO_SALIDA = Path("reporte_entrenamiento.html")


# ==========================================
# UTILIDADES
# ==========================================

def esc(valor):
    return html.escape("" if valor is None else str(valor))


def fmt(valor, decimales=2):
    if valor is None or valor == "":
        return "-"
    try:
        return f"{float(valor):,.{decimales}f}"
    except (ValueError, TypeError):
        return esc(valor)


def tabla(cabeceras, filas):
    if not filas:
        return "<p class='vacio'>Sin datos.</p>"

    th = "".join(f"<th>{esc(c)}</th>" for c in cabeceras)
    tr = "".join(
        "<tr>" + "".join(f"<td>{celda}</td>" for celda in fila) + "</tr>"
        for fila in filas
    )
    return (
        "<div class='scroll'><table>"
        f"<thead><tr>{th}</tr></thead><tbody>{tr}</tbody>"
        "</table></div>"
    )


# ==========================================
# LECTURA DE DATOS
# ==========================================

def leer_entrenamientos():
    corridas = []

    for dispositivo in ("cpu", "gpu"):
        for archivo in sorted((CARPETA_METRICAS / dispositivo).glob("*.json")):
            try:
                with open(archivo, "r", encoding="utf-8") as f:
                    datos = json.load(f)
                datos["_archivo"] = archivo.name
                corridas.append(datos)
            except (OSError, json.JSONDecodeError):
                continue

    corridas.sort(
        key=lambda c: (
            c.get("modelo", ""),
            c.get("configuracion", 0),
            c.get("dispositivo", ""),
            c.get("id_ejecucion", "")
        )
    )
    return corridas


def leer_evaluaciones():
    filas = []

    columnas = []

    archivos = list(CARPETA_METRICAS.glob("evaluacion_*.csv"))
    if CARPETA_EVALUACION.exists():
        archivos.extend(CARPETA_EVALUACION.glob("*.csv"))

    for archivo in sorted(set(archivos)):
        with open(archivo, "r", encoding="utf-8") as f:
            lector = csv.DictReader(f)
            for c in lector.fieldnames or []:
                if c not in columnas:
                    columnas.append(c)
            filas.extend(lector)

    return columnas, filas


def leer_ejemplos_evaluacion():
    ejemplos = []

    archivos = list(CARPETA_METRICAS.glob("evaluacion_*.json"))
    if CARPETA_EVALUACION.exists():
        archivos.extend(CARPETA_EVALUACION.glob("*.json"))

    for archivo in sorted(set(archivos)):
        with open(archivo, "r", encoding="utf-8") as f:
            evaluaciones = json.load(f)

        for evaluacion in evaluaciones:
            titulo = (
                f'{evaluacion.get("modelo", "Modelo")} - '
                f'{evaluacion.get("dispositivo", "").upper()} - '
                f'Config {evaluacion.get("configuracion", "-")}'
            )
            for ejemplo in evaluacion.get("ejemplos", []):
                ejemplos.append((
                    titulo,
                    ejemplo.get("prompt", ""),
                    ejemplo.get("texto_generado", ""),
                    ejemplo.get("tiempo_generacion_segundos")
                ))

    return ejemplos


def leer_textos_generados():
    textos = []

    if CARPETA_MODELOS.exists():
        for carpeta in sorted(CARPETA_MODELOS.iterdir()):
            archivo = carpeta / "texto_generado.txt"
            if archivo.exists():
                textos.append((
                    f"Entrenamiento: {carpeta.name}",
                    archivo.read_text(encoding="utf-8", errors="replace")
                ))

    if CARPETA_GENERACION.exists():
        for archivo in sorted(CARPETA_GENERACION.glob("*.txt")):
            textos.append((
                f"Generador: {archivo.name}",
                archivo.read_text(encoding="utf-8", errors="replace")
            ))

    return textos


def leer_informe_dataset():
    archivo = CARPETA_DATOS / "informe_dataset.json"
    if not archivo.exists():
        return None
    try:
        with open(archivo, "r", encoding="utf-8") as f:
            return json.load(f)
    except (OSError, json.JSONDecodeError):
        return None


def imagen_base64(ruta):
    datos = base64.b64encode(ruta.read_bytes()).decode("ascii")
    return f"data:image/png;base64,{datos}"


# ==========================================
# SECCIONES
# ==========================================

def seccion_resumen(corridas):
    if not corridas:
        return ""

    con_tiempo = [c for c in corridas if c.get("tiempo_entrenamiento_segundos")]
    con_ppl = [c for c in corridas if c.get("perplexity")]

    tarjetas = [("Entrenamientos", str(len(corridas)))]

    if con_tiempo:
        mas_rapido = min(con_tiempo, key=lambda c: c["tiempo_entrenamiento_segundos"])
        tarjetas.append((
            "Mas rapido",
            f'{mas_rapido["modelo"]} C{mas_rapido["configuracion"]} '
            f'{mas_rapido["dispositivo"]} '
            f'({fmt(mas_rapido["tiempo_entrenamiento_minutos"])} min)'
        ))

    if con_ppl:
        mejor = min(con_ppl, key=lambda c: c["perplexity"])
        tarjetas.append((
            "Mejor perplexity",
            f'{mejor["modelo"]} C{mejor["configuracion"]} '
            f'{mejor["dispositivo"]} ({fmt(mejor["perplexity"])})'
        ))

    gpus = {c.get("nombre_gpu") for c in corridas if c.get("nombre_gpu")}
    if gpus:
        tarjetas.append(("GPU", ", ".join(sorted(gpus))))

    html_tarjetas = "".join(
        f"<div class='card'><span>{esc(t)}</span><strong>{esc(v)}</strong></div>"
        for t, v in tarjetas
    )
    return f"<section><h2>Resumen</h2><div class='cards'>{html_tarjetas}</div></section>"


def seccion_entrenamiento(corridas):
    cabeceras = [
        "Modelo", "Config", "Disp.", "Fecha", "Epocas", "LR", "Weight decay",
        "Tiempo (min)", "Eval loss", "Perplexity",
        "T. generacion (s)", "RAM final (MB)", "VRAM max (MB)"
    ]

    filas = []
    for c in corridas:
        filas.append([
            esc(c.get("modelo")),
            esc(c.get("configuracion")),
            esc(c.get("dispositivo")),
            esc(str(c.get("fecha_inicio", ""))[:19].replace("T", " ")),
            esc(c.get("epocas")),
            esc(c.get("learning_rate")),
            esc(c.get("weight_decay")),
            fmt(c.get("tiempo_entrenamiento_minutos")),
            fmt(c.get("eval_loss"), 4),
            fmt(c.get("perplexity")),
            fmt(c.get("tiempo_generacion_segundos"), 4),
            fmt(c.get("memoria_ram_final_mb")),
            fmt(c.get("memoria_vram_maxima_mb"))
        ])

    return (
        "<section><h2>Entrenamientos</h2>"
        + tabla(cabeceras, filas)
        + "</section>"
    )


def seccion_speedup(corridas):
    # Se usa la ejecucion mas reciente de cada combinacion
    ultimas = {}
    for c in corridas:
        clave = (c.get("modelo"), c.get("configuracion"), c.get("dispositivo"))
        previa = ultimas.get(clave)
        if previa is None or c.get("id_ejecucion", "") > previa.get("id_ejecucion", ""):
            ultimas[clave] = c

    pares = sorted({(m, cfg) for (m, cfg, _) in ultimas})
    filas = []

    for modelo, cfg in pares:
        cpu = ultimas.get((modelo, cfg, "CPU"))
        gpu = ultimas.get((modelo, cfg, "GPU"))
        if not cpu or not gpu:
            continue

        t_cpu = cpu.get("tiempo_entrenamiento_segundos")
        t_gpu = gpu.get("tiempo_entrenamiento_segundos")
        if not t_cpu or not t_gpu:
            continue

        filas.append([
            esc(modelo),
            esc(cfg),
            fmt(t_cpu / 60),
            fmt(t_gpu / 60),
            f"<strong>{t_cpu / t_gpu:.2f}x</strong>",
            fmt(cpu.get("perplexity")),
            fmt(gpu.get("perplexity"))
        ])

    return (
        "<section><h2>CPU vs GPU</h2>"
        "<p class='nota'>Se usa la ejecucion mas reciente de cada combinacion.</p>"
        + tabla(
            ["Modelo", "Config", "CPU (min)", "GPU (min)",
             "Aceleracion", "Perplexity CPU", "Perplexity GPU"],
            filas
        )
        + "</section>"
    )


def seccion_epocas(corridas):
    bloques = []

    for c in corridas:
        tiempos = c.get("tiempo_epocas_segundos") or []
        if not tiempos:
            continue

        maximo = max(tiempos) or 1
        barras = "".join(
            "<div class='fila-epoca'>"
            f"<span>Epoca {i}</span>"
            f"<div class='barra'><div style='width:{t / maximo * 100:.1f}%'></div></div>"
            f"<span>{t:.1f} s</span></div>"
            for i, t in enumerate(tiempos, start=1)
        )

        titulo = (
            f'{c.get("modelo")} - Config {c.get("configuracion")} - '
            f'{c.get("dispositivo")} - {c.get("id_ejecucion")}'
        )
        bloques.append(
            f"<details><summary>{esc(titulo)}</summary>{barras}</details>"
        )

    if not bloques:
        return ""

    return "<section><h2>Tiempo por epoca</h2>" + "".join(bloques) + "</section>"


def seccion_evaluacion():
    columnas, filas = leer_evaluaciones()
    if not filas:
        return ""

    celdas = [[esc(f.get(c, "")) for c in columnas] for f in filas]
    return (
        "<section><h2>Evaluacion de modelos</h2>"
        + tabla(columnas, celdas)
        + "</section>"
    )


def seccion_ejemplos_evaluacion():
    ejemplos = leer_ejemplos_evaluacion()
    if not ejemplos:
        return ""

    bloques = "".join(
        "<details>"
        f"<summary>{esc(titulo)} — {esc(fmt(tiempo, 4))} s</summary>"
        f"<p><strong>Prompt:</strong> {esc(prompt)}</p>"
        f"<pre>{esc(texto)}</pre>"
        "</details>"
        for titulo, prompt, texto, tiempo in ejemplos
    )
    return (
        "<section><h2>Ejemplos de evaluacion</h2>"
        + bloques
        + "</section>"
    )


def seccion_graficos():
    if not CARPETA_GRAFICOS.exists():
        return ""

    imagenes = sorted(CARPETA_GRAFICOS.glob("*.png"))
    if not imagenes:
        return ""

    figuras = "".join(
        f"<figure><img src='{imagen_base64(img)}' alt='{esc(img.stem)}'>"
        f"<figcaption>{esc(img.stem.replace('_', ' '))}</figcaption></figure>"
        for img in imagenes
    )
    return f"<section><h2>Graficos</h2><div class='graficos'>{figuras}</div></section>"


def seccion_textos():
    textos = leer_textos_generados()
    if not textos:
        return ""

    bloques = "".join(
        f"<details><summary>{esc(titulo)}</summary><pre>{esc(texto)}</pre></details>"
        for titulo, texto in textos
    )
    return f"<section><h2>Textos generados</h2>{bloques}</section>"


def seccion_dataset():
    informe = leer_informe_dataset()
    if not informe:
        return ""

    filas = [
        [esc(k), esc(json.dumps(v, ensure_ascii=False) if isinstance(v, (dict, list)) else v)]
        for k, v in informe.items()
    ]
    return (
        "<section><h2>Dataset</h2>"
        + tabla(["Campo", "Valor"], filas)
        + "</section>"
    )


# ==========================================
# PAGINA
# ==========================================

CSS = """
:root {
  --bg: #f6f7f9; --panel: #ffffff; --texto: #1c2430; --suave: #5b6675;
  --borde: #dde2e8; --acento: #2563eb; --cabecera: #eef1f5;
}
@media (prefers-color-scheme: dark) {
  :root {
    --bg: #0f141a; --panel: #18202a; --texto: #e6ebf1; --suave: #98a4b3;
    --borde: #2a3441; --acento: #60a5fa; --cabecera: #1f2833;
  }
}
* { box-sizing: border-box; }
body { margin: 0; background: var(--bg); color: var(--texto);
  font-family: system-ui, -apple-system, "Segoe UI", sans-serif; line-height: 1.5; }
main { max-width: 1200px; margin: 0 auto; padding: 24px 16px 64px; }
h1 { margin: 0 0 4px; font-size: 1.6rem; }
h2 { margin: 0 0 12px; font-size: 1.15rem; }
.sub { color: var(--suave); margin: 0 0 24px; }
section { background: var(--panel); border: 1px solid var(--borde);
  border-radius: 12px; padding: 18px; margin-bottom: 18px; }
.cards { display: grid; grid-template-columns: repeat(auto-fit, minmax(210px, 1fr)); gap: 12px; }
.card { background: var(--cabecera); border-radius: 10px; padding: 12px 14px; }
.card span { display: block; color: var(--suave); font-size: .8rem; }
.card strong { font-size: 1rem; }
.scroll { overflow-x: auto; }
table { border-collapse: collapse; width: 100%; font-size: .88rem; }
th, td { padding: 8px 10px; border-bottom: 1px solid var(--borde);
  text-align: left; white-space: nowrap; }
th { background: var(--cabecera); position: sticky; top: 0; }
tbody tr:hover { background: var(--cabecera); }
.nota, .vacio { color: var(--suave); font-size: .85rem; margin: 0 0 10px; }
details { border: 1px solid var(--borde); border-radius: 8px; padding: 8px 12px; margin-bottom: 8px; }
summary { cursor: pointer; font-weight: 600; }
pre { white-space: pre-wrap; word-wrap: break-word; margin: 10px 0 0; font-family: inherit; }
.fila-epoca { display: grid; grid-template-columns: 80px 1fr 70px; gap: 10px;
  align-items: center; font-size: .85rem; margin-top: 6px; }
.barra { background: var(--cabecera); border-radius: 6px; height: 12px; overflow: hidden; }
.barra div { background: var(--acento); height: 100%; }
.graficos { display: grid; grid-template-columns: repeat(auto-fit, minmax(420px, 1fr)); gap: 16px; }
figure { margin: 0; }
img { max-width: 100%; height: auto; border-radius: 8px; border: 1px solid var(--borde); background: #fff; }
figcaption { color: var(--suave); font-size: .85rem; text-align: center; margin-top: 4px; }
"""


def main():
    corridas = leer_entrenamientos()

    if not corridas:
        print("No se encontraron JSON de entrenamiento en metricas/cpu ni metricas/gpu.")
        print("Primero ejecuta los entrenamientos.")
        return

    import comparar_resultados

    comparar_resultados.main()

    ahora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    cuerpo = "".join([
        seccion_resumen(corridas),
        seccion_entrenamiento(corridas),
        seccion_speedup(corridas),
        seccion_epocas(corridas),
        seccion_evaluacion(),
        seccion_ejemplos_evaluacion(),
        seccion_graficos(),
        seccion_textos(),
        seccion_dataset()
    ])

    pagina = (
        "<!DOCTYPE html><html lang='es'><head><meta charset='utf-8'>"
        "<meta name='viewport' content='width=device-width, initial-scale=1'>"
        "<title>Reporte de entrenamiento</title>"
        f"<style>{CSS}</style></head><body><main>"
        "<h1>Reporte de entrenamiento</h1>"
        f"<p class='sub'>Generado el {ahora}</p>"
        f"{cuerpo}</main></body></html>"
    )

    ARCHIVO_SALIDA.write_text(pagina, encoding="utf-8")

    print("\nReporte generado:", ARCHIVO_SALIDA.resolve())
    print("Entrenamientos incluidos:", len(corridas))


if __name__ == "__main__":
    main()
