"""Etapa 3: Análisis estadístico descriptivo, comparaciones, correlaciones y pruebas de hipótesis.

Lee data/clean/hr_attrition_clean.csv y genera en outputs/tablas/:
- 03_resumen_general.csv
- 03_rotacion_por_categoria.csv
- 03_pruebas_chi_cuadrado.csv
- 03_comparacion_numericas.csv
- 03_matriz_correlacion.csv
"""

from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats


ROOT = Path(__file__).resolve().parent.parent
CLEAN_PATH = ROOT / "data" / "clean" / "hr_attrition_clean.csv"
OUT_TABLAS = ROOT / "outputs" / "tablas"

CATEGORICAL_AND_ORDINAL_VARS = [
    ("Department", "Department"),
    ("JobRole", "JobRole"),
    ("OverTime", "OverTime"),
    ("BusinessTravel", "BusinessTravel"),
    ("MaritalStatus", "MaritalStatus"),
    ("Gender", "Gender"),
    ("EducationField", "EducationField"),
    ("JobLevel", "JobLevel"),
    ("StockOptionLevel", "StockOptionLevel"),
    ("JobSatisfaction", "JobSatisfactionLabel"),
    ("EnvironmentSatisfaction", "EnvironmentSatisfactionLabel"),
    ("WorkLifeBalance", "WorkLifeBalanceLabel"),
    ("JobInvolvement", "JobInvolvementLabel"),
    ("RelationshipSatisfaction", "RelationshipSatisfactionLabel"),
    ("Education", "EducationLabel"),
    ("PerformanceRating", "PerformanceRatingLabel"),
]

NUMERIC_VARS = [
    "MonthlyIncome",
    "Age",
    "TotalWorkingYears",
    "YearsAtCompany",
    "YearsInCurrentRole",
    "YearsWithCurrManager",
    "YearsSinceLastPromotion",
    "DistanceFromHome",
    "StockOptionLevel",
    "JobLevel",
    "NumCompaniesWorked",
    "PercentSalaryHike",
    "TrainingTimesLastYear",
    "DailyRate",
    "HourlyRate",
    "MonthlyRate",
    "JobSatisfaction",
    "EnvironmentSatisfaction",
    "WorkLifeBalance",
    "JobInvolvement",
    "RelationshipSatisfaction",
]

CORR_KEY_VARS = [
    "AttritionFlag",
    "MonthlyIncome",
    "Age",
    "TotalWorkingYears",
    "YearsAtCompany",
    "YearsInCurrentRole",
    "YearsWithCurrManager",
    "YearsSinceLastPromotion",
    "DistanceFromHome",
    "JobLevel",
    "StockOptionLevel",
    "JobSatisfaction",
    "EnvironmentSatisfaction",
    "WorkLifeBalance",
    "JobInvolvement",
]


def cramers_v(chi2: float, n: int, r: int, c: int) -> float:
    denom = n * min(r - 1, c - 1)
    if denom <= 0:
        return 0.0
    return float(np.sqrt(chi2 / denom))


def main() -> None:
    if not CLEAN_PATH.exists():
        raise FileNotFoundError(f"No se encontró el archivo limpio en {CLEAN_PATH}")

    OUT_TABLAS.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(CLEAN_PATH)

    n_total = len(df)
    n_yes = int((df["AttritionFlag"] == 1).sum())
    n_no = int((df["AttritionFlag"] == 0).sum())
    tasa_global = round(n_yes / n_total * 100, 2)

    # 1. Resumen general
    resumen_df = pd.DataFrame(
        [
            {"indicador": "total_empleados", "valor": n_total},
            {"indicador": "empleados_rotacion_si", "valor": n_yes},
            {"indicador": "empleados_rotacion_no", "valor": n_no},
            {"indicador": "tasa_rotacion_global_pct", "valor": tasa_global},
            {"indicador": "mediana_edad", "valor": float(df["Age"].median())},
            {"indicador": "mediana_ingreso_mensual", "valor": float(df["MonthlyIncome"].median())},
            {"indicador": "mediana_anos_empresa", "valor": float(df["YearsAtCompany"].median())},
        ]
    )
    resumen_df.to_csv(OUT_TABLAS / "03_resumen_general.csv", index=False, encoding="utf-8")

    # 2. Tasas de rotación por categoría y pruebas chi-cuadrado
    cat_rows = []
    chi_rows = []

    for var_col, label_col in CATEGORICAL_AND_ORDINAL_VARS:
        group_cols = [var_col] if var_col == label_col else [var_col, label_col]
        grouped = (
            df.groupby(group_cols, observed=False)["AttritionFlag"]
            .agg(n="count", salidas="sum", tasa_rotacion_pct=lambda s: round(float(s.mean() * 100), 2))
            .reset_index()
        )
        # Ordenar: numérico si var_col es numérico, si no por tasa descendente
        if pd.api.types.is_numeric_dtype(df[var_col]):
            grouped = grouped.sort_values(var_col)
        else:
            grouped = grouped.sort_values("tasa_rotacion_pct", ascending=False)

        for _, row in grouped.iterrows():
            cat_rows.append(
                {
                    "variable": var_col,
                    "codigo": row[var_col],
                    "categoria": str(row[label_col]),
                    "n": int(row["n"]),
                    "salidas": int(row["salidas"]),
                    "permanecen": int(row["n"] - row["salidas"]),
                    "tasa_rotacion_pct": float(row["tasa_rotacion_pct"]),
                    "diferencia_vs_global_pp": round(float(row["tasa_rotacion_pct"]) - tasa_global, 2),
                }
            )

        contingency = pd.crosstab(df[var_col], df["AttritionFlag"])
        chi2, p_val, dof, _ = stats.chi2_contingency(contingency)
        v = cramers_v(float(chi2), n_total, contingency.shape[0], contingency.shape[1])
        chi_rows.append(
            {
                "variable": var_col,
                "categorias": int(contingency.shape[0]),
                "chi2": round(float(chi2), 4),
                "grados_libertad": int(dof),
                "p_valor": float(p_val),
                "cramers_v": round(v, 4),
                "significativa_005": bool(p_val < 0.05),
            }
        )

    cat_df = pd.DataFrame(cat_rows)
    chi_df = pd.DataFrame(chi_rows).sort_values("p_valor", ascending=True)
    cat_df.to_csv(OUT_TABLAS / "03_rotacion_por_categoria.csv", index=False, encoding="utf-8")
    chi_df.to_csv(OUT_TABLAS / "03_pruebas_chi_cuadrado.csv", index=False, encoding="utf-8")

    # 3. Comparación de variables numéricas/ordinales (Yes vs No) + Mann-Whitney U + Spearman
    num_rows = []
    df_yes = df[df["AttritionFlag"] == 1]
    df_no = df[df["AttritionFlag"] == 0]

    for col in NUMERIC_VARS:
        s_yes = df_yes[col]
        s_no = df_no[col]
        u_stat, p_val = stats.mannwhitneyu(s_yes, s_no, alternative="two-sided")
        rho, rho_p = stats.spearmanr(df[col], df["AttritionFlag"])

        med_yes = float(s_yes.median())
        med_no = float(s_no.median())
        iqr_yes = float(s_yes.quantile(0.75) - s_yes.quantile(0.25))
        iqr_no = float(s_no.quantile(0.75) - s_no.quantile(0.25))

        num_rows.append(
            {
                "variable": col,
                "media_si": round(float(s_yes.mean()), 2),
                "media_no": round(float(s_no.mean()), 2),
                "mediana_si": round(med_yes, 2),
                "mediana_no": round(med_no, 2),
                "dif_medianas_si_menos_no": round(med_yes - med_no, 2),
                "iqr_si": round(iqr_yes, 2),
                "iqr_no": round(iqr_no, 2),
                "mann_whitney_u": round(float(u_stat), 2),
                "p_valor_mw": float(p_val),
                "spearman_r": round(float(rho), 4),
                "p_valor_spearman": float(rho_p),
                "significativa_005": bool(p_val < 0.05),
            }
        )

    num_df = pd.DataFrame(num_rows).sort_values("p_valor_mw", ascending=True)
    num_df.to_csv(OUT_TABLAS / "03_comparacion_numericas.csv", index=False, encoding="utf-8")

    # 4. Matriz de correlación (Spearman) de variables clave
    corr_df = df[CORR_KEY_VARS].corr(method="spearman").round(4)
    corr_df.to_csv(OUT_TABLAS / "03_matriz_correlacion.csv", encoding="utf-8")

    # Imprimir resumen en consola
    print("=== RESUMEN GENERAL ===")
    print(resumen_df.to_string(index=False))

    print("\n=== TOP PRUEBAS CHI-CUADRADO (p < 0.05) ===")
    print(chi_df[chi_df["significativa_005"]].to_string(index=False))

    print("\n=== TOP VARIABLES NUMÉRICAS / ORDINALES (Mann-Whitney U, p < 0.05) ===")
    cols_show = ["variable", "mediana_si", "mediana_no", "dif_medianas_si_menos_no", "p_valor_mw", "spearman_r"]
    print(num_df[num_df["significativa_005"]][cols_show].to_string(index=False))

    print("\n=== TASAS CLAVE POR PREGUNTA ===")
    for v in ["Department", "JobRole", "OverTime", "BusinessTravel", "JobSatisfaction", "EnvironmentSatisfaction", "WorkLifeBalance", "JobInvolvement"]:
        sub = cat_df[cat_df["variable"] == v][["categoria", "n", "salidas", "tasa_rotacion_pct"]]
        print(f"\n-- {v} --")
        print(sub.to_string(index=False))


if __name__ == "__main__":
    main()
