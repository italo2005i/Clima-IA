# Clima-IA

### Sistema inteligente de predicción, análisis y prevención de riesgos climáticos y ambientales en Huánuco

![Python](https://img.shields.io/badge/Python-3.12-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-green)
![Machine Learning](https://img.shields.io/badge/Machine%20Learning-Random%20Forest-orange)
![Estado](https://img.shields.io/badge/Estado-Proyecto%20academico-blue)

## Información académica

| Campo | Información |
|---|---|
| Universidad | Universidad de Huánuco |
| Facultad | Ingeniería |
| Programa académico | Ingeniería de Sistemas e Informática |
| Asignatura | Inteligencia Artificial A |
| Estudiante | Italo Gabriel Rondón Ávila |
| Docente | José Guillermo Beraún Barrantes |
| Periodo | 2026-II |
| Modalidad | Chatbot |

## Descripción del proyecto

Clima-IA es una aplicación web especializada en clima, meteorología,
atmósfera y medioambiente.

Integra modelos propios de aprendizaje automático e inteligencia
artificial conversacional para facilitar la consulta, interpretación
y análisis de información meteorológica.

Su propósito es contribuir a la educación ambiental, la prevención
de riesgos climáticos y la toma de decisiones informadas.

## Problemática

Las variaciones climáticas, la radiación ultravioleta, las lluvias
intensas y fenómenos como El Niño pueden afectar la salud,
la agricultura y las actividades cotidianas de la población.

La información meteorológica se encuentra distribuida en diferentes
fuentes y puede resultar difícil de interpretar para personas
sin conocimientos especializados.

Clima-IA busca facilitar el acceso a esta información mediante
consultas en lenguaje natural, análisis estadístico y predicciones.

## Funcionalidades

- Pronósticos meteorológicos mediante Open-Meteo.
- Predicciones mediante modelos propios entrenados.
- Análisis de temperatura, precipitación y radiación solar.
- Detección estadística de anomalías climáticas.
- Análisis de tendencias históricas.
- Evaluación y comparación de modelos predictivos.
- Educación climática y ambiental.
- Información sobre El Niño y La Niña.
- Protección frente a la radiación ultravioleta.
- Orientación preventiva ante fenómenos meteorológicos.
- Selección entre tres proveedores de inteligencia artificial.

## Inteligencia artificial conversacional

| Proveedor | Modelo | Tipo |
|---|---|---|
| Qwen | Qwen2.5-0.5B-Instruct | Local |
| OpenAI | GPT-4o-mini | API externa |
| Groq | GPT-OSS-120B | API externa |

## Modelos predictivos propios

Se entrenaron seis modelos Random Forest Regressor,
utilizando información histórica de Open-Meteo y NASA POWER.

| Variable | Open-Meteo | NASA POWER |
|---|---|---|
| Temperatura | Entrenado | Entrenado |
| Precipitación | Entrenado | Entrenado |
| Radiación solar | Entrenado | Entrenado |

### Configuración del entrenamiento

- Algoritmo: Random Forest Regressor.
- Aprendizaje supervisado.
- Número de árboles: 200.
- Profundidad máxima: 15.
- Muestras mínimas por hoja: 2.
- Semilla aleatoria: 42.
- Características predictoras: 13.
- División cronológica: 80% entrenamiento y 20% prueba.
- Horizonte de predicción: 7 días.
- Métricas: MAE, RMSE y R².

### Resultados de evaluación

| Variable | Fuente | MAE | RMSE | R² |
|---|---|---:|---:|---:|
| Temperatura | Open-Meteo | 0.4248 | 0.5557 | 0.6452 |
| Temperatura | NASA POWER | 0.5071 | 0.6607 | 0.6568 |
| Precipitación | Open-Meteo | 2.4945 | 3.9973 | 0.1137 |
| Precipitación | NASA POWER | 1.6334 | 2.8664 | -0.0012 |
| Radiación solar | Open-Meteo | 2.7850 | 3.6889 | 0.1364 |
| Radiación solar | NASA POWER | 0.6134 | 0.7746 | 0.2593 |

Los modelos de temperatura presentan el mayor rendimiento
según el coeficiente de determinación R².

## Datos y resultados

- 2192 registros meteorológicos diarios.
- Periodo histórico: 2020-2025.
- 6 modelos predictivos entrenados.
- 2047 registros de anomalías estadísticas.
- Experimentos previos con GPT-2 y Qwen.
- Gráficos y métricas de evaluación.

## Arquitectura

    Usuario
       |
    Interfaz web (HTML, CSS, JavaScript)
       |
    Backend Python / FastAPI
       |
    Contexto climático
       |
       +-- Open-Meteo
       +-- Datos históricos
       +-- Modelos Random Forest
       +-- Anomalías y tendencias
       |
    Qwen / OpenAI / Groq
       |
    Respuesta al usuario

## Tecnologías utilizadas

- Python
- FastAPI
- Pandas
- NumPy
- Scikit-learn
- PyTorch
- Transformers
- Joblib
- Matplotlib
- HTML
- CSS
- JavaScript

## Fuentes de información

- [Open-Meteo](https://open-meteo.com/)
- [NASA POWER](https://power.larc.nasa.gov/)
- [GDACS](https://www.gdacs.org/)
- [OpenAQ](https://openaq.org/) (integración experimental)

## Estructura del repositorio

    clima/                 Código fuente
    datos/                 Datasets
    graficos/              Gráficos experimentales
    metricas/              Métricas de entrenamiento
    modelos_clima/         Seis modelos entrenados
    resultados_clima/      Predicciones y análisis
    resultados_generacion/ Resultados experimentales
    static/                CSS y JavaScript
    templates/             Interfaz HTML
    app.py                 Aplicación principal
    requirements.txt       Dependencias
    .env.example           Configuración de ejemplo
    README.md              Documentación

## Instalación

Clonar el repositorio:

    git clone https://github.com/italo2005i/Clima-IA.git
    cd Clima-IA

Crear un entorno virtual:

    python -m venv env

Activar el entorno en Windows:

    .\env\Scripts\Activate.ps1

Instalar dependencias:

    pip install -r requirements.txt

Crear la configuración local:

    Copy-Item .env.example .env

Configurar las claves API correspondientes.

Para utilizar Qwen localmente, descargar el modelo
Qwen/Qwen2.5-0.5B-Instruct y almacenarlo en:

    modelos/qwen-instruct/

Los pesos descargados de los modelos de lenguaje no se incluyen
en el repositorio. Los seis modelos climáticos propios sí están incluidos.

## Ejecución

    python app.py

Abrir:

http://127.0.0.1:8000

## Ejemplos de consultas

- ¿Qué clima habrá mañana en Huánuco?
- ¿Qué predicen los modelos propios de Clima-IA?
- ¿Qué anomalías climáticas se detectaron?
- ¿Qué es el fenómeno de El Niño?
- ¿Cómo protegerme de la radiación ultravioleta?
- ¿Cómo afecta el cambio climático a la agricultura?
- ¿Cuál es el modelo predictivo con mejor rendimiento?

## Limitaciones y mejoras futuras

- Los datos históricos disponibles finalizan en 2025.
- Qwen puede generar respuestas incorrectas o fuera de tema.
- Los modelos de precipitación presentan un rendimiento limitado.
- Se requiere actualizar periódicamente los datos y las predicciones.
- Se propone integrar avisos meteorológicos oficiales del SENAMHI.
- Se propone mejorar la memoria conversacional.
- Se requiere reforzar la validación de las respuestas generadas.

Las anomalías estadísticas no constituyen alertas oficiales.
Clima-IA no sustituye los avisos de las autoridades competentes
ni las recomendaciones de especialistas.

## Autor

Italo Gabriel Rondón Ávila

Universidad de Huánuco - Perú, 2026.

Proyecto académico de Inteligencia Artificial.
