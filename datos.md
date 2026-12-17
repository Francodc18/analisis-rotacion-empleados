# Datos del proyecto

## 1. Fuente y acceso
- **Archivo original**: `WA_Fn-UseC_-HR-Employee-Attrition.csv`
- **Origen**: Dataset *IBM HR Analytics Employee Attrition & Performance* (conjunto de datos ficticio/educativo creado por científicos de datos de IBM).
- **URL de descarga (Kaggle)**: https://www.kaggle.com/datasets/pavansubhasht/ibm-hr-analytics-attrition-dataset
- **Fecha de verificación local**: 2026-12-17.
- **Licencia y privacidad**: Dataset sintético sin nombres, correos ni identificadores personales reales (usa `EmployeeNumber`). Apto para repositorio público citando la fuente y aclarando su carácter ficticio/educativo.

## 2. Método de obtención
- Dataset CSV ya disponible localmente en la raíz del proyecto.
- En la etapa de obtención se ubicará sin alteraciones en `data/raw/WA_Fn-UseC_-HR-Employee-Attrition.csv`.

## 3. Resumen de tamaño y calidad (inspección preliminar del 2026-12-17)
- **Dimensiones**: 1,470 filas × 35 columnas.
- **Variable objetivo (`Attrition`)**: `No` = 1,233 (83.88%), `Yes` = 237 (16.12%).
- **Valores faltantes**: 0 celdas vacías.
- **Duplicados**: 0 filas duplicadas por `EmployeeNumber` (1,470 valores únicos entre 1 y 2,068).
- **Columnas constantes (sin varianza)**:
  - `EmployeeCount`: siempre `1`
  - `Over18`: siempre `Y`
  - `StandardHours`: siempre `80`
- **Formatos y tipeo**: Las 8 variables de texto no presentan errores de tipeo visibles, aunque `BusinessTravel` mezcla guion bajo y guion medio (`Travel_Frequently`, `Travel_Rarely`, `Non-Travel`). En la limpieza se validarán espacios ocultos y consistencia lógica entre variables de antigüedad y edad.
- **Observación adicional**: `PerformanceRating` solo presenta valores `3` y `4` (sin registros en niveles 1 o 2).

## 4. Diccionario de variables (35 columnas observadas)

| Variable | Tipo | Valores / Rango observado | Significado y unidad |
| --- | --- | --- | --- |
| `Age` | int64 | 18 – 60 | Edad del empleado (años). |
| `Attrition` | texto | `No`, `Yes` | **Variable objetivo**: si el empleado abandonó la empresa. |
| `BusinessTravel` | texto | `Non-Travel`, `Travel_Rarely`, `Travel_Frequently` | Frecuencia de viajes de trabajo. |
| `DailyRate` | int64 | 102 – 1,499 | Tarifa diaria (unidades monetarias; divisa no especificada en el CSV). |
| `Department` | texto | `Human Resources`, `Research & Development`, `Sales` | Departamento al que pertenece. |
| `DistanceFromHome` | int64 | 1 – 29 | Distancia del hogar al trabajo (unidad no especificada en CSV; ref. millas/km). |
| `Education` | int64 (ordinal) | 1 – 5 | Nivel educativo (1: Below College, 2: College, 3: Bachelor, 4: Master, 5: Doctor). |
| `EducationField` | texto | 6 categorías (`Human Resources`, `Life Sciences`, `Marketing`, `Medical`, `Other`, `Technical Degree`) | Área de formación académica. |
| `EmployeeCount` | int64 | 1 (constante) | Contador constante por registro (a eliminar en limpieza). |
| `EmployeeNumber` | int64 | 1 – 2,068 (1,470 únicos) | Identificador único del empleado (clave de verificación, no variable explicativa). |
| `EnvironmentSatisfaction` | int64 (ordinal) | 1 – 4 | Satisfacción con el ambiente laboral (1: Low, 2: Medium, 3: High, 4: Very High). |
| `Gender` | texto | `Female`, `Male` | Género registrado. |
| `HourlyRate` | int64 | 30 – 100 | Tarifa por hora (unidades monetarias; divisa no especificada en el CSV). |
| `JobInvolvement` | int64 (ordinal) | 1 – 4 | Nivel de involucramiento laboral (1: Low – 4: Very High). |
| `JobLevel` | int64 (ordinal) | 1 – 5 | Nivel jerárquico del puesto. |
| `JobRole` | texto | 9 roles (`Healthcare Representative`, `Human Resources`, `Laboratory Technician`, `Manager`, `Manufacturing Director`, `Research Director`, `Research Scientist`, `Sales Executive`, `Sales Representative`) | Cargo o puesto desempeñado. |
| `JobSatisfaction` | int64 (ordinal) | 1 – 4 | Satisfacción con el trabajo (1: Low – 4: Very High). |
| `MaritalStatus` | texto | `Divorced`, `Married`, `Single` | Estado civil. |
| `MonthlyIncome` | int64 | 1,009 – 19,999 | Ingreso mensual (unidades monetarias; divisa no especificada en el CSV). |
| `MonthlyRate` | int64 | 2,094 – 26,999 | Tarifa mensual interna (unidades monetarias; divisa no especificada en el CSV). |
| `NumCompaniesWorked` | int64 | 0 – 9 | Número de empresas en las que trabajó previamente. |
| `Over18` | texto | `Y` (constante) | Indicador de mayoría de edad (a eliminar en limpieza). |
| `OverTime` | texto | `No`, `Yes` | Si realiza horas extra. |
| `PercentSalaryHike` | int64 | 11 – 25 | Porcentaje de aumento salarial del último año (%). |
| `PerformanceRating` | int64 (ordinal) | 3 – 4 | Evaluación de desempeño (escala 1–4; solo presentes 3: Excellent y 4: Outstanding). |
| `RelationshipSatisfaction` | int64 (ordinal) | 1 – 4 | Satisfacción con las relaciones laborales (1: Low – 4: Very High). |
| `StandardHours` | int64 | 80 (constante) | Horas estándar (a eliminar en limpieza). |
| `StockOptionLevel` | int64 (ordinal) | 0 – 3 | Nivel de opciones sobre acciones otorgadas. |
| `TotalWorkingYears` | int64 | 0 – 40 | Años totales de experiencia laboral. |
| `TrainingTimesLastYear` | int64 | 0 – 6 | Cantidad de capacitaciones recibidas el último año. |
| `WorkLifeBalance` | int64 (ordinal) | 1 – 4 | Balance vida-trabajo (1: Bad, 2: Good, 3: Better, 4: Best). |
| `YearsAtCompany` | int64 | 0 – 40 | Años de antigüedad en la empresa actual. |
| `YearsInCurrentRole` | int64 | 0 – 18 | Años en el rol actual. |
| `YearsSinceLastPromotion` | int64 | 0 – 15 | Años transcurridos desde el último ascenso. |
| `YearsWithCurrManager` | int64 | 0 – 17 | Años trabajando con el jefe actual. |

## 5. Reglas de limpieza aplicadas (`analysis/02_limpieza.py`)
1. **Integridad verificada**: 1,470 filas antes y después; 0 nulos, 0 filas duplicadas exactas y 0 duplicados en `EmployeeNumber`.
2. **Limpieza de texto**: `.str.strip()` aplicado a todas las columnas de texto y normalización de `BusinessTravel` (`Travel_Frequently` → `Travel Frequently`, `Travel_Rarely` → `Travel Rarely`, `Non-Travel` → `Non-Travel`).
3. **Eliminación de columnas constantes**: removidas `EmployeeCount`, `Over18` y `StandardHours` (35 → 32 columnas originales).
4. **Validación lógica**: 0 registros inválidos en las 6 reglas de coherencia (`Age >= 18`, `MonthlyIncome > 0`, `YearsAtCompany <= TotalWorkingYears`, `YearsInCurrentRole <= YearsAtCompany`, `YearsSinceLastPromotion <= YearsAtCompany`, `YearsWithCurrManager <= YearsAtCompany`).
5. **Columnas derivadas añadidas (8)**: `AttritionFlag` (0/1), `EducationLabel`, `EnvironmentSatisfactionLabel`, `JobInvolvementLabel`, `JobSatisfactionLabel`, `RelationshipSatisfactionLabel`, `WorkLifeBalanceLabel` y `PerformanceRatingLabel` (total final en `data/clean/hr_attrition_clean.csv`: **1,470 filas × 40 columnas**).
