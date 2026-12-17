"""Etapa 1: Exploración inicial y auditoría de integridad del dataset crudo.

Lee data/raw/WA_Fn-UseC_-HR-Employee-Attrition.csv sin modificarlo y genera:
- outputs/tablas/01_auditoria_columnas.csv
- outputs/tablas/01_validaciones_logicas.csv
"""

from pathlib import Path
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
RAW_PATH = ROOT / "data" / "raw" / "WA_Fn-UseC_-HR-Employee-Attrition.csv"
OUT_TABLAS = ROOT / "outputs" / "tablas"


def main() -> None:
    if not RAW_PATH.exists():
        raise FileNotFoundError(f"No se encontró el archivo crudo en {RAW_PATH}")

    OUT_TABLAS.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(RAW_PATH)

    print("=== 1. DIMENSIONES Y OBJETIVO ===")
    print(f"Filas: {df.shape[0]} | Columnas: {df.shape[1]}")
    attr_counts = df["Attrition"].value_counts(dropna=False)
    attr_pct = df["Attrition"].value_counts(normalize=True, dropna=False) * 100
    for k in attr_counts.index:
        print(f"  Attrition = {k}: {attr_counts[k]} ({attr_pct[k]:.2f}%)")

    print("\n=== 2. NULOS, DUPLICADOS Y CONSTANTES ===")
    total_nulls = int(df.isna().sum().sum())
    dup_rows = int(df.duplicated().sum())
    dup_emp = int(df["EmployeeNumber"].duplicated().sum())
    const_cols = [c for c in df.columns if df[c].nunique(dropna=False) <= 1]
    print(f"Total celdas nulas: {total_nulls}")
    print(f"Filas duplicadas exactas: {dup_rows}")
    print(f"Duplicados en EmployeeNumber: {dup_emp}")
    print(f"Columnas constantes ({len(const_cols)}): {const_cols}")

    print("\n=== 3. AUDITORÍA DE TEXTO (ESPACIOS Y CATEGORÍAS) ===")
    text_cols = df.select_dtypes(include=["object", "string"]).columns.tolist()
    whitespace_issues = {}
    for col in text_cols:
        s = df[col].astype(str)
        has_ws = int((s != s.str.strip()).sum())
        if has_ws > 0:
            whitespace_issues[col] = has_ws
        vals = sorted(df[col].dropna().unique().tolist())
        print(f"  {col} ({len(vals)} categorías): {vals}")
    print(f"Columnas con espacios al inicio/fin: {whitespace_issues if whitespace_issues else 'Ninguna'}")

    # Tabla resumen columna por columna
    audit_rows = []
    for col in df.columns:
        s = df[col]
        is_num = pd.api.types.is_numeric_dtype(s)
        audit_rows.append(
            {
                "columna": col,
                "tipo": str(s.dtype),
                "nulos": int(s.isna().sum()),
                "porcentaje_nulos": round(float(s.isna().mean() * 100), 2),
                "valores_unicos": int(s.nunique(dropna=False)),
                "es_constante": bool(s.nunique(dropna=False) <= 1),
                "min_o_ejemplo": s.min() if is_num else sorted(s.dropna().unique().tolist())[0],
                "max_o_ejemplo": s.max() if is_num else sorted(s.dropna().unique().tolist())[-1],
            }
        )
    audit_df = pd.DataFrame(audit_rows)
    audit_path = OUT_TABLAS / "01_auditoria_columnas.csv"
    audit_df.to_csv(audit_path, index=False, encoding="utf-8")

    print("\n=== 4. VALIDACIONES LÓGICAS ===")
    checks = [
        ("Age >= 18", df["Age"] >= 18),
        ("MonthlyIncome > 0", df["MonthlyIncome"] > 0),
        ("DistanceFromHome > 0", df["DistanceFromHome"] > 0),
        ("TotalWorkingYears >= 0", df["TotalWorkingYears"] >= 0),
        ("YearsAtCompany <= TotalWorkingYears", df["YearsAtCompany"] <= df["TotalWorkingYears"]),
        ("YearsInCurrentRole <= YearsAtCompany", df["YearsInCurrentRole"] <= df["YearsAtCompany"]),
        ("YearsSinceLastPromotion <= YearsAtCompany", df["YearsSinceLastPromotion"] <= df["YearsAtCompany"]),
        ("YearsWithCurrManager <= YearsAtCompany", df["YearsWithCurrManager"] <= df["YearsAtCompany"]),
        ("TotalWorkingYears <= Age - 14", df["TotalWorkingYears"] <= (df["Age"] - 14)),
    ]
    logic_rows = []
    for name, mask in checks:
        invalid = int((~mask).sum())
        logic_rows.append(
            {
                "regla": name,
                "registros_validos": int(mask.sum()),
                "registros_invalidos": invalid,
                "cumple": invalid == 0,
            }
        )
        print(f"  {name}: {invalid} inválidos")

    logic_df = pd.DataFrame(logic_rows)
    logic_path = OUT_TABLAS / "01_validaciones_logicas.csv"
    logic_df.to_csv(logic_path, index=False, encoding="utf-8")

    print(f"\nTablas guardadas en:\n  - {audit_path}\n  - {logic_path}")


if __name__ == "__main__":
    main()
