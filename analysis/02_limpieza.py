"""Etapa 2: Limpieza y preparación del dataset de rotación de empleados.

Lee data/raw/WA_Fn-UseC_-HR-Employee-Attrition.csv (sin modificarlo) y genera:
- data/clean/hr_attrition_clean.csv
- outputs/tablas/02_reporte_limpieza.csv
"""

from pathlib import Path
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
RAW_PATH = ROOT / "data" / "raw" / "WA_Fn-UseC_-HR-Employee-Attrition.csv"
CLEAN_PATH = ROOT / "data" / "clean" / "hr_attrition_clean.csv"
REPORT_PATH = ROOT / "outputs" / "tablas" / "02_reporte_limpieza.csv"

CONSTANT_COLS = ["EmployeeCount", "Over18", "StandardHours"]

BUSINESS_TRAVEL_MAP = {
    "Non-Travel": "Non-Travel",
    "Travel_Rarely": "Travel Rarely",
    "Travel_Frequently": "Travel Frequently",
}

SATISFACTION_MAP = {1: "Low", 2: "Medium", 3: "High", 4: "Very High"}
WORK_LIFE_MAP = {1: "Bad", 2: "Good", 3: "Better", 4: "Best"}
EDUCATION_MAP = {
    1: "Below College",
    2: "College",
    3: "Bachelor",
    4: "Master",
    5: "Doctor",
}
PERFORMANCE_MAP = {1: "Low", 2: "Good", 3: "Excellent", 4: "Outstanding"}


def main() -> None:
    if not RAW_PATH.exists():
        raise FileNotFoundError(f"No se encontró el archivo crudo en {RAW_PATH}")

    CLEAN_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)

    df_raw = pd.read_csv(RAW_PATH)
    rows_before, cols_before = df_raw.shape
    nulls_before = int(df_raw.isna().sum().sum())
    dups_before = int(df_raw.duplicated().sum())
    emp_dups_before = int(df_raw["EmployeeNumber"].duplicated().sum())

    df = df_raw.copy()

    # 1. Limpieza de espacios en columnas de texto
    text_cols = df.select_dtypes(include=["object", "string"]).columns.tolist()
    for col in text_cols:
        df[col] = df[col].astype(str).str.strip()

    # 2. Normalización de etiquetas en BusinessTravel
    unmapped_travel = set(df["BusinessTravel"].unique()) - set(BUSINESS_TRAVEL_MAP.keys())
    if unmapped_travel:
        raise ValueError(f"Categorías no esperadas en BusinessTravel: {unmapped_travel}")
    df["BusinessTravel"] = df["BusinessTravel"].map(BUSINESS_TRAVEL_MAP)

    # 3. Eliminación de columnas constantes verificadas
    dropped_cols = [c for c in CONSTANT_COLS if c in df.columns and df[c].nunique(dropna=False) <= 1]
    df = df.drop(columns=dropped_cols)

    # 4. Variables derivadas para análisis y visualización
    df["AttritionFlag"] = df["Attrition"].map({"No": 0, "Yes": 1}).astype("int64")
    df["EducationLabel"] = df["Education"].map(EDUCATION_MAP)
    df["EnvironmentSatisfactionLabel"] = df["EnvironmentSatisfaction"].map(SATISFACTION_MAP)
    df["JobInvolvementLabel"] = df["JobInvolvement"].map(SATISFACTION_MAP)
    df["JobSatisfactionLabel"] = df["JobSatisfaction"].map(SATISFACTION_MAP)
    df["RelationshipSatisfactionLabel"] = df["RelationshipSatisfaction"].map(SATISFACTION_MAP)
    df["WorkLifeBalanceLabel"] = df["WorkLifeBalance"].map(WORK_LIFE_MAP)
    df["PerformanceRatingLabel"] = df["PerformanceRating"].map(PERFORMANCE_MAP)

    derived_cols = [
        "AttritionFlag",
        "EducationLabel",
        "EnvironmentSatisfactionLabel",
        "JobInvolvementLabel",
        "JobSatisfactionLabel",
        "RelationshipSatisfactionLabel",
        "WorkLifeBalanceLabel",
        "PerformanceRatingLabel",
    ]

    # 5. Verificaciones post-limpieza
    rows_after, cols_after = df.shape
    nulls_after = int(df.isna().sum().sum())
    dups_after = int(df.duplicated().sum())
    emp_dups_after = int(df["EmployeeNumber"].duplicated().sum())

    logic_checks = {
        "Age >= 18": int((~(df["Age"] >= 18)).sum()),
        "MonthlyIncome > 0": int((~(df["MonthlyIncome"] > 0)).sum()),
        "YearsAtCompany <= TotalWorkingYears": int((~(df["YearsAtCompany"] <= df["TotalWorkingYears"])).sum()),
        "YearsInCurrentRole <= YearsAtCompany": int((~(df["YearsInCurrentRole"] <= df["YearsAtCompany"])).sum()),
        "YearsSinceLastPromotion <= YearsAtCompany": int((~(df["YearsSinceLastPromotion"] <= df["YearsAtCompany"])).sum()),
        "YearsWithCurrManager <= YearsAtCompany": int((~(df["YearsWithCurrManager"] <= df["YearsAtCompany"])).sum()),
    }
    total_logic_errors = sum(logic_checks.values())

    assert rows_before == rows_after == 1470, f"Filas inesperadas: {rows_before} -> {rows_after}"
    assert nulls_after == 0, f"Se detectaron {nulls_after} valores nulos tras la limpieza"
    assert dups_after == 0, f"Se detectaron {dups_after} duplicados tras la limpieza"
    assert emp_dups_after == 0, f"Se detectaron {emp_dups_after} duplicados en EmployeeNumber"
    assert len(dropped_cols) == 3, f"Se esperaban 3 columnas constantes eliminadas, fueron {dropped_cols}"
    assert total_logic_errors == 0, f"Errores lógicos detectados: {logic_checks}"

    # 6. Guardar dataset limpio y reporte
    df.to_csv(CLEAN_PATH, index=False, encoding="utf-8")

    report_rows = [
        {"metrica": "filas_antes", "valor": rows_before},
        {"metrica": "filas_despues", "valor": rows_after},
        {"metrica": "columnas_antes", "valor": cols_before},
        {"metrica": "columnas_eliminadas_constantes", "valor": f"{len(dropped_cols)} ({', '.join(dropped_cols)})"},
        {"metrica": "columnas_derivadas_creadas", "valor": f"{len(derived_cols)} ({', '.join(derived_cols)})"},
        {"metrica": "columnas_despues", "valor": cols_after},
        {"metrica": "nulos_antes", "valor": nulls_before},
        {"metrica": "nulos_despues", "valor": nulls_after},
        {"metrica": "duplicados_exactos_antes", "valor": dups_before},
        {"metrica": "duplicados_exactos_despues", "valor": dups_after},
        {"metrica": "duplicados_EmployeeNumber_antes", "valor": emp_dups_before},
        {"metrica": "duplicados_EmployeeNumber_despues", "valor": emp_dups_after},
        {"metrica": "errores_logicos_despues", "valor": total_logic_errors},
        {"metrica": "tasa_attrition_pct", "valor": round(float(df["AttritionFlag"].mean() * 100), 2)},
    ]
    report_df = pd.DataFrame(report_rows)
    report_df.to_csv(REPORT_PATH, index=False, encoding="utf-8")

    print("=== REPORTE DE LIMPIEZA (ETAPA 2) ===")
    print(report_df.to_string(index=False))
    print(f"\nDataset limpio guardado en: {CLEAN_PATH}")
    print(f"Reporte guardado en: {REPORT_PATH}")


if __name__ == "__main__":
    main()
