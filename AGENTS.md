# Instrucciones para el agente (`AGENTS.md`)

## Stack y entorno confirmados
- **Lenguaje**: Python (`Python 3.14` vía comando `py`).
- **Librerías**: `pandas`, `matplotlib`, `seaborn` (ya instaladas) y `scipy` (a instalar en entorno virtual/proyecto para pruebas de hipótesis) registradas en `requirements.txt`.
- **Visualizaciones**: Gráficos estáticos en PNG con Matplotlib y Seaborn (sin Plotly ni modelos predictivos en v1).
- **Publicación**: Página estática en `docs/index.html` desplegada en GitHub Pages.

## Estructura del repositorio
```text
data/raw/          # Datos originales intactos (nunca editar a mano)
data/clean/        # Datos limpios generados por scripts de Python
analysis/          # Scripts .py por etapa (limpieza, análisis, gráficos)
outputs/
  tablas/          # Tablas resumen y pruebas estadísticas (CSV)
  graficos/        # Gráficos estáticos (PNG)
docs/              # Sitio estático para GitHub Pages (index.html + assets)
README.md          # Pregunta, fuente, instrucciones de ejecución y enlace a GitHub Pages
requirements.txt   # Dependencias exactas de Python
```

## Reglas de trabajo
1. Lee siempre `especificacion.md`, `datos.md` y `memory.md` antes de proponer o ejecutar cambios.
2. **No inventes datos ni cifras**: toda métrica, porcentaje, p-valor o hallazgo debe provenir de la ejecución real de scripts en Python sobre los datos del proyecto.
3. **Todo cálculo se hace en Python**: los scripts deben ser reproducibles de principio a fin.
4. **No modifiques `data/raw/`**: cualquier limpieza o transformación se escribe en `data/clean/`.
5. **Publicación fiel a `outputs/`**: `docs/index.html` solo puede mostrar cifras, tablas y gráficos generados en `outputs/`.
6. **Sin cambios silenciosos de alcance**: propón un plan antes de añadir nuevas preguntas, librerías o modelos predictivos.
7. **Avanza etapa por etapa**: verifica cada etapa contra los criterios de aceptación de `especificacion.md` y actualiza `memory.md` con resultados reales y el registro de IA.
