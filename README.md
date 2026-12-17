# Análisis de Rotación de Empleados (`HR Employee Attrition`)

Proyecto de análisis de datos reproducible en **Python** que investiga qué variables laborales, salariales, demográficas y de satisfacción se relacionan de forma más marcada con la decisión de un trabajador de abandonar la empresa (`Attrition`).

- **Sitio publicado (GitHub Pages)**: https://francodc18.github.io/analisis-rotacion-empleados/
- **Repositorio**: https://github.com/Francodc18/analisis-rotacion-empleados
- **Público objetivo**: Evaluación académica / portafolio técnico y lectura ejecutiva para equipos de Recursos Humanos.

---

## Pregunta principal
> ¿Qué variables laborales, salariales, demográficas y de satisfacción se relacionan de forma más marcada con la decisión de un trabajador de abandonar la empresa (`Attrition`), a partir del dataset de rotación de empleados?

## Fuente de datos
- **Archivo**: `data/raw/WA_Fn-UseC_-HR-Employee-Attrition.csv`
- **Origen**: [IBM HR Analytics Employee Attrition & Performance (Kaggle)](https://www.kaggle.com/datasets/pavansubhasht/ibm-hr-analytics-attrition-dataset) (dataset sintético/educativo sin datos personales reales, `1,470` registros × `35` columnas).
- **Limitaciones**: Corte transversal sin fechas (permite analizar asociaciones estadísticas, no causalidad ni tendencias temporales).

---

## Estructura del repositorio
```text
data/raw/          # Dataset original intacto (nunca editar a mano)
data/clean/        # Dataset limpio generado por código (hr_attrition_clean.csv)
analysis/          # Scripts reproducibles por etapa (01 a 05)
outputs/
  tablas/          # Tablas resumen y pruebas estadísticas (CSV)
  graficos/        # Gráficos estáticos en PNG (Matplotlib y Seaborn)
docs/              # Sitio estático para GitHub Pages (index.html + assets)
especificacion.md  # Alcance, preguntas, supuestos y criterios de aceptación
datos.md           # Diccionario de variables, calidad y reglas de limpieza
memory.md          # Estado, comprobaciones reales y registro de IA
requirements.txt   # Dependencias exactas de Python
```

---

## Cómo reproducir el análisis

```powershell
# 1. Crear entorno virtual e instalar dependencias
py -m venv .venv
.\.venv\Scripts\pip.exe install -r requirements.txt

# 2. Ejecutar el flujo completo en orden
.\.venv\Scripts\python.exe analysis\01_exploracion.py
.\.venv\Scripts\python.exe analysis\02_limpieza.py
.\.venv\Scripts\python.exe analysis\03_analisis.py
.\.venv\Scripts\python.exe analysis\04_graficos.py
.\.venv\Scripts\python.exe analysis\05_construir_web.py
```

---

## Resumen de asociaciones observadas (`n = 1,470`, tasa global = `16.12%`)
Los resultados describen diferencias y asociaciones estadísticas en un dataset simulado; no demuestran causalidad directa.

- **Horas extra (`OverTime`)**: mayor asociación categórica observada ($\chi^2 = 87.56$, $p < 0.0001$, $V = 0.244$). El grupo con horas extra registra una tasa de **30.53%** frente a **10.44%** en el grupo sin horas extra.
- **Puesto de trabajo (`JobRole`)**: amplia variación entre roles ($\chi^2 = 86.19$, $p < 0.0001$, $V = 0.242$). Se observa **39.76%** en **Sales Representative**, **23.94%** en **Laboratory Technician** y **23.08%** en **Human Resources**, frente a **2.50%** en **Research Director**.
- **Compensación y trayectoria**: los registros con rotación presentan medianas menores de ingreso mensual (**3,202** vs. **5,204** unidades monetarias), experiencia total (**7** vs. **10** años), antigüedad (**3** vs. **6** años) y edad (**32** vs. **36** años), además de una mayor tasa en `StockOptionLevel = 0` (**24.41%**), todas con $p < 0.0001$ (Mann-Whitney U / chi-cuadrado).
- **Satisfacción y clima laboral**: los niveles mínimos de involucramiento laboral (**33.73%**), balance vida-trabajo (**31.25%**), satisfacción ambiental (**25.35%**) y satisfacción laboral (**22.84%**) registran tasas por encima del promedio global ($p < 0.001$).

### Limitaciones del análisis estadístico
- **Corte transversal bivariado**: no demuestra causalidad ni controla por variables confusoras (como la colinealidad entre ingreso, nivel jerárquico y experiencia).
- **Comparaciones múltiples**: se evaluaron numerosas variables de forma independiente (16 pruebas chi-cuadrado y 21 Mann-Whitney U con $\alpha = 0.05$ sin corrección por pruebas múltiples), por lo que algunos resultados cercanos al umbral podrían deberse al azar y deben interpretarse de forma exploratoria junto con el tamaño de efecto.
- **Datos simulados**: las posibles líneas de evaluación para RR. HH. se plantean a modo exploratorio y no representan recomendaciones para una empresa real.
