# Memoria del proyecto (`memory.md`)

## 1. Estado actual
- **Fase**: **Proyecto v1 completado y verificado (Etapas 1 a 5 cumplidas)**.
- **Sitio público activo**: `https://francodc18.github.io/analisis-rotacion-empleados/` (HTTP 200 en `index.html` y en los 5 gráficos PNG).
- **Repositorio**: `https://github.com/Francodc18/analisis-rotacion-empleados`.

## 2. Decisiones confirmadas
- **Pregunta principal**: Identificar qué variables se relacionan con la rotación de empleados (`Attrition`) en el dataset de RR. HH.
- **Público objetivo**: Principalmente evaluación académica y portafolio técnico, con claridad ejecutiva para un equipo de Recursos Humanos.
- **Tecnología**: Python (`pandas`, `matplotlib`, `seaborn`, `scipy`), gráficos estáticos PNG.
- **Alcance estadístico v1**: Descriptivos, comparaciones entre grupos, correlaciones y pruebas de hipótesis pertinentes (chi-cuadrado, Mann-Whitney U). Sin modelos predictivos ni ML.
- **Publicación**: Repositorio nuevo en GitHub + despliegue en GitHub Pages desde `docs/`.

## 3. Comprobaciones ejecutadas

| Etapa | Comprobación | Resultado esperado | Estado |
| --- | --- | --- | --- |
| **Preparación** | Inspección preliminar de `WA_Fn-UseC_-HR-Employee-Attrition.csv` | Confirmar filas, columnas, nulos, duplicados y distribución de `Attrition`. | Cumplida (`1,470` filas, `35` columnas, `0` nulos, `0` duplicados en `EmployeeNumber`, `Attrition`: `Yes=237` / `No=1,233`, `3` columnas constantes) |
| **Preparación** | Verificación de entorno Python | Confirmar versión de Python y librerías base. | Cumplida (`Python 3.14.8` con `.venv`: `pandas 3.1.2`, `matplotlib 3.11.2`, `seaborn 0.13.2`, `scipy 1.18.1` fijados en `requirements.txt`) |
| **Obtención** | Crear estructura del repositorio, ubicar el CSV en `data/raw/` y ejecutar `analysis/01_exploracion.py` | `data/raw/WA_Fn-UseC_-HR-Employee-Attrition.csv` intacto (`1,470×35`) y auditoría inicial generada. | Cumplida (SHA-256 verificado; `0` nulos, `0` duplicados, `0` espacios ocultos, `0` errores en 9 reglas lógicas; `3` columnas constantes; tablas en `outputs/tablas/`) |
| **Limpieza** | Ejecutar script de auditoría y limpieza (`analysis/02_limpieza.py`) | `data/clean/hr_attrition_clean.csv` + reporte de calidad. | Cumplida (`1,470` filas antes/después; `35 → 40` columnas: `-3` constantes, `+8` derivadas; `0` nulos, `0` duplicados, `0` errores lógicos; reporte en `outputs/tablas/02_reporte_limpieza.csv`) |
| **Análisis** | Ejecutar análisis descriptivo, correlaciones y pruebas de hipótesis (`analysis/03_analisis.py`) | Tablas CSV en `outputs/tablas/`. | Cumplida (5 tablas generadas: `03_resumen_general.csv`, `03_rotacion_por_categoria.csv`, `03_pruebas_chi_cuadrado.csv`, `03_comparacion_numericas.csv`, `03_matriz_correlacion.csv`; 12 variables categóricas/ordinales y 16 numéricas/ordinales significativas a `p < 0.05`) |
| **Visualización** | Generar gráficos estáticos PNG (P1–P4) con `analysis/04_graficos.py` | Gráficos en `outputs/graficos/`. | Cumplida (5 PNG generados e inspeccionados visualmente: `01_p1_departamento_y_puesto.png`, `02_p2_condiciones_laborales.png`, `03_p3_compensacion_y_trayectoria.png`, `04_p3_correlaciones_spearman.png`, `05_p4_satisfaccion_y_clima.png`; sin advertencias ni solapamientos) |
| **Publicación** | Crear `docs/index.html` desde `outputs/`, subir a GitHub y activar GitHub Pages | Sitio público verificado en la URL de GitHub Pages. | Cumplida (HTTP 200 verificado el 2026-12-17 en `https://francodc18.github.io/analisis-rotacion-empleados/` y en los 5 gráficos PNG de `assets/graficos/`) |

## 4. Preguntas abiertas
- Ninguna (repositorio confirmado y creado: `Francodc18/analisis-rotacion-empleados`).

## 5. Próximo paso concreto
Proyecto v1 publicado y pulido visualmente en `https://francodc18.github.io/analisis-rotacion-empleados/`. Listo para entrega académica y portafolio técnico.

## 6. Registro de IA

| Fecha | Qué se pidió al agente | Qué se aceptó o cambió | Cómo se comprobó |
| --- | --- | --- | --- |
| 2026-12-17 | Revisar e instalar las skills de `santiagozevallosq/inicia-tu-proyecto`. | Se instalaron `inicia-tu-proyecto` e `inicia-tu-proyecto-datos` en `.agents/skills/`. | Lectura directa de ambos `SKILL.md` y listado de archivos copiados. |
| 2026-12-17 | Revisar planteamiento de proyecto de rotación de empleados y proponer plan con `inicia-tu-proyecto-datos`. | Se confirmó público híbrido (académico/portafolio + RR. HH.), gráficos estáticos con Matplotlib/Seaborn y análisis estadístico sin ML; se redactaron los 5 archivos de arranque. | Inspección real del CSV con PowerShell y `py` (`1,470×35`, tipos, rangos, nulos, duplicados) y verificación de Python 3.14.8. |
| 2026-12-17 | Ejecutar Etapa 1 (estructura, datos en `data/raw/`, entorno y exploración inicial). | Se crearon carpetas, `.gitignore`, `.venv` + `requirements.txt` (con `scipy`) y `analysis/01_exploracion.py`; se movió el CSV intacto a `data/raw/`. | Verificación SHA-256 del CSV y ejecución de `.venv/Scripts/python.exe analysis/01_exploracion.py` (exit 0; tablas `01_auditoria_columnas.csv` y `01_validaciones_logicas.csv`). |
| 2026-12-17 | Ejecutar Etapa 2 (limpieza y generación de `data/clean/`). | Se creó y ejecutó `analysis/02_limpieza.py`: limpieza de texto, normalización de `BusinessTravel`, eliminación de 3 columnas constantes y creación de 8 columnas derivadas (`AttritionFlag` + etiquetas ordinales). | Ejecución de `.venv/Scripts/python.exe analysis/02_limpieza.py` (exit 0; 6 aserciones de integridad pasadas; salidas `hr_attrition_clean.csv` y `02_reporte_limpieza.csv`). |
| 2026-12-17 | Ejecutar Etapa 3 (análisis estadístico descriptivo, correlaciones y pruebas de hipótesis). | Se creó y ejecutó `analysis/03_analisis.py` (se corrigió `groupby` cuando columna y etiqueta coinciden); se exportaron 5 tablas resumen en `outputs/tablas/`. | Ejecución de `.venv/Scripts/python.exe analysis/03_analisis.py` (exit 0; chi-cuadrado + Cramér's V, Mann-Whitney U y correlación de Spearman verificados). |
| 2026-12-17 | Ejecutar Etapa 4 (gráficos estáticos PNG con Matplotlib y Seaborn). | Se creó y ejecutó `analysis/04_graficos.py`; tras inspección visual se añadieron fondos blancos a etiquetas sobre líneas de referencia, formato entero en `StockOptionLevel` y `set_xticks` explícitos. | Ejecución limpia sin warnings (exit 0) e inspección visual directa de los 5 PNG en `outputs/graficos/`. |
| 2026-12-17 | Ejecutar Etapa 5 (generar `docs/index.html`, crear repo en GitHub y desplegar en GitHub Pages). | Se creó `analysis/05_construir_web.py` (siguiendo tablas accesibles de Modern Web Guidance), `docs/index.html`, `README.md`, repo `Francodc18/analisis-rotacion-empleados` y push a `main`; se corrigió el origen de Pages de `/ (root)` a `/docs`. | HTTP 200 verificado en `https://francodc18.github.io/analisis-rotacion-empleados/` (`25,939` bytes) y en los 5 PNG de `assets/graficos/`. |
| 2026-12-17 | Instalar `pbakaus/impeccable` y mejorar el diseño visual de `docs/index.html`. | Se instaló `impeccable` en `.agent/skills/impeccable/`; se rediseñó `analysis/05_construir_web.py` en estilo editorial (Read mode: `Newsreader` + `Source Sans 3` + `IBM Plex Mono`, barra lateral fija, franja de indicadores sin bordes gruesos, tablas con margen interno y contraste WCAG AA). | `impeccable detect docs/index.html` pasó de `7` antipatrones a `0` antipatrones y `0` avisos (exit 0), y cambios subidos a `main`. |
| 2026-12-17 | Confirmar URL oficial de Kaggle del dataset en `datos.md`. | Se agregó el enlace canónico `https://www.kaggle.com/datasets/pavansubhasht/ibm-hr-analytics-attrition-dataset` en `datos.md`, `README.md` y `docs/index.html` (vía `05_construir_web.py`). | Regeneración de `docs/index.html`, verificación con `impeccable detect` (0 antipatrones) y push a `main`. |
| 2026-12-17 | Reemplazar referencias a `USD` por `unidades monetarias` al no haber confirmación oficial de divisa. | Se actualizaron `datos.md`, `especificacion.md`, `analysis/04_graficos.py` y `analysis/05_construir_web.py`, y se regeneraron los gráficos PNG y `docs/index.html`. | Búsqueda global (0 coincidencias de `USD`/`dólar`), regeneración de PNG/HTML, `impeccable detect` (0 antipatrones) y push a `main`. |
| 2026-12-17 | Revisar redacción interpretativa (evitar lenguaje causal, enmarcar recomendaciones para RR. HH. sobre datos simulados y añadir limitaciones por comparaciones múltiples). | Se refinaron textos de `analysis/05_construir_web.py` (`docs/index.html`) y `README.md` sin alterar cálculos, gráficos PNG ni diseño. | Regeneración de `docs/index.html`, `impeccable detect` (0 antipatrones) y push a `main`. |
| 2026-12-17 | Incorporar explícitamente la pregunta principal del `README.md` debajo de la descripción inicial en `docs/index.html`. | Se añadió el bloque discreto `.research-question` en el encabezado de `analysis/05_construir_web.py` con la pregunta literal del `README.md`. | Regeneración de `docs/index.html`, `impeccable detect` (0 antipatrones) y push a `main`. |
| 2026-12-17 | Ajustar descripción introductoria y pregunta principal en `docs/index.html` para continuidad sin repetición y aclaración de datos simulados. | Se actualizaron únicamente `.lead` y `.research-question` en `analysis/05_construir_web.py` manteniendo título, diseño y estructura. | Regeneración de `docs/index.html`, `impeccable detect` (0 antipatrones) y push a `main`. |
