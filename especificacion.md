# Especificación del proyecto: Análisis de Rotación de Empleados

## 1. Pregunta principal
¿Qué variables laborales, salariales, demográficas y de satisfacción se relacionan de forma más marcada con la decisión de un trabajador de abandonar la empresa (`Attrition`), a partir del dataset de rotación de empleados?

## 2. Usuario objetivo y decisión que apoya
- **Público principal**: evaluación académica (Evaluación Integral - FCD) y portafolio técnico, priorizando orden metodológico, reproducibilidad y claridad estadística.
- **Público secundario**: equipo de Recursos Humanos / gerencia, que necesita comprender los hallazgos clave sin sobrecarga técnica para priorizar factores de riesgo de rotación (horas extra, compensación, antigüedad o clima laboral).

## 3. Alcance inicial (v1)
- Auditoría de calidad y limpieza reproducible en Python (valores faltantes, duplicados, errores de tipeo, formatos, columnas constantes y reglas lógicas).
- Análisis estadístico descriptivo, comparaciones entre grupos (`Attrition = Yes` vs. `No`), correlaciones y pruebas de hipótesis pertinentes (chi-cuadrado de independencia para variables categóricas y Mann-Whitney U para variables numéricas/ordinales).
- Visualizaciones estáticas en PNG generadas exclusivamente con **Matplotlib** y **Seaborn**.
- Publicación de resultados en un repositorio nuevo de GitHub con despliegue en **GitHub Pages** desde `docs/index.html`.

### Fuera de alcance en v1 (para después)
- Modelos predictivos o de machine learning (regresión logística, árboles de decisión, clasificación, etc.).
- Dashboards dinámicos con backend o gráficos interactivos en JavaScript/Plotly.
- Análisis temporal (el dataset no contiene columna de fecha).

## 4. Flujo del proyecto
`obtener → limpiar → analizar → visualizar → publicar`

| Etapa | Entrada | Proceso (Python) | Salida |
| --- | --- | --- | --- |
| **1. Obtención** | `WA_Fn-UseC_-HR-Employee-Attrition.csv` (archivo local actual) | Organizar el archivo intacto en `data/raw/` y verificar integridad (filas, columnas, tipos). | `data/raw/WA_Fn-UseC_-HR-Employee-Attrition.csv` |
| **2. Limpieza** | `data/raw/WA_Fn-UseC_-HR-Employee-Attrition.csv` | Verificar nulos, duplicados, espacios/tipeo, rangos lógicos; normalizar etiquetas; eliminar columnas constantes (`EmployeeCount`, `Over18`, `StandardHours`); generar variable binaria auxiliar `AttritionFlag` (0/1). | `data/clean/hr_attrition_clean.csv` y reporte de limpieza en `outputs/tablas/` |
| **3. Análisis** | `data/clean/hr_attrition_clean.csv` | Calcular descriptivos, tasas de rotación por grupo, correlaciones y pruebas de hipótesis (`chi-cuadrado`, `Mann-Whitney U`). | Tablas resumen (CSV) en `outputs/tablas/` |
| **4. Visualización** | `data/clean/hr_attrition_clean.csv` y tablas en `outputs/tablas/` | Generar gráficos estáticos claros y consistentes con Matplotlib y Seaborn (título, ejes, unidades, tamaño de muestra y fuente). | Gráficos PNG en `outputs/graficos/` |
| **5. Publicación** | Tablas y gráficos de `outputs/` | Construir página estática en `docs/index.html` (copiando o enlazando los recursos generados en `outputs/`), subir a un repositorio nuevo de GitHub y activar GitHub Pages. | Sitio público en GitHub Pages (`docs/`) |

## 5. Preguntas de análisis

| # | Pregunta de análisis | Cálculo estadístico | Gráfico estático (Matplotlib / Seaborn) |
| --- | --- | --- | --- |
| **P1** | ¿Cuál es la tasa general de rotación y cómo varía según departamento y puesto (`Department`, `JobRole`)? | Conteo, tasa de rotación (%) por grupo y prueba chi-cuadrado de independencia. | Barras horizontales ordenadas por tasa de rotación con línea vertical de referencia global (16.12%). |
| **P2** | ¿Cómo se relacionan las condiciones laborales (`OverTime`, `BusinessTravel`, `DistanceFromHome`) con la rotación? | Tasa de rotación por categoría + chi-cuadrado (`OverTime`, `BusinessTravel`); mediana, IQR y Mann-Whitney U (`DistanceFromHome`). | Panel comparativo: barras de tasa de rotación por `OverTime` y `BusinessTravel` + boxplot de `DistanceFromHome` por `Attrition`. |
| **P3** | ¿Existen diferencias en compensación y trayectoria (`MonthlyIncome`, `Age`, `YearsAtCompany`, `StockOptionLevel`) entre quienes abandonan y quienes permanecen? | Mediana, media, IQR, Mann-Whitney U y matriz de correlación con `AttritionFlag`. | Boxplots comparativos (`Attrition = Yes` vs. `No`) para ingreso/antigüedad/edad y heatmap de correlaciones numéricas clave. |
| **P4** | ¿Cómo se asocian la satisfacción y el clima laboral (`JobSatisfaction`, `EnvironmentSatisfaction`, `WorkLifeBalance`, `JobInvolvement`) con la rotación? | Tasa de rotación por nivel ordinal (1–4) y prueba chi-cuadrado / Mann-Whitney U. | Heatmap o panel de barras de tasa de rotación por nivel de satisfacción y clima laboral. |

## 6. Supuestos y limitaciones
- **Origen sintético**: El archivo corresponde al conjunto de datos educativo *IBM HR Analytics Employee Attrition & Performance*; los resultados tienen fines analíticos y académicos, no corresponden a empleados reales.
- **Corte transversal**: No existe fecha de contratación ni fecha de salida, por lo que se identifican **asociaciones estadísticas**, no relaciones causales ni tendencias temporales.
- **Desbalance de clases**: La rotación representa el 16.12% (237 de 1,470 registros); en subgrupos pequeños (por ejemplo, ciertos puestos), las tasas deben interpretarse junto con su tamaño de muestra (`n`).
- **Unidades monetarias**: `MonthlyIncome`, `DailyRate`, `HourlyRate` y `MonthlyRate` no especifican divisa en el CSV ni en la documentación oficial de Kaggle; por rigor metodológico se expresan en **unidades monetarias** sin asumir moneda.

## 7. Criterios de aceptación

| Etapa | Comprobación | Resultado esperado | Estado |
| --- | --- | --- | --- |
| **Obtención** | Archivo original ubicado en `data/raw/` sin modificaciones manuales. | `1,470` filas y `35` columnas verificadas por script. | Cumplida (2026-12-17) |
| **Limpieza** | Ejecutar script de limpieza sobre `data/raw/`. | `data/clean/hr_attrition_clean.csv` generado; 0 nulos, 0 duplicados en `EmployeeNumber`, 3 columnas constantes eliminadas, reglas lógicas verificadas y reporte de filas antes/después guardado. | Cumplida (2026-12-17) |
| **Análisis** | Ejecutar script de análisis estadístico sobre `data/clean/`. | Tablas resumen y resultados de pruebas (estadístico, p-valor, `n`) guardados en `outputs/tablas/` y reproducibles. | Cumplida (2026-12-17) |
| **Visualización** | Ejecutar script de gráficos con Matplotlib/Seaborn. | Al menos 1 gráfico PNG por cada pregunta (P1–P4) en `outputs/graficos/`, con título, ejes etiquetados, unidades y fuente legibles. | Cumplida (2026-12-17) |
| **Publicación** | Subir repositorio a GitHub y habilitar GitHub Pages desde `docs/`. | URL pública de GitHub Pages responde sin errores, carga todos los gráficos y muestra únicamente cifras generadas desde `outputs/`. | Cumplida (2026-12-17) |
