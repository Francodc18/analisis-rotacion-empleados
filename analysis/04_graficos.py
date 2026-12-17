"""Etapa 4: Generación de visualizaciones estáticas en PNG (Matplotlib y Seaborn).

Lee data/clean/hr_attrition_clean.csv y tablas de outputs/tablas/ y genera en outputs/graficos/:
- 01_p1_departamento_y_puesto.png
- 02_p2_condiciones_laborales.png
- 03_p3_compensacion_y_trayectoria.png
- 04_p3_correlaciones_spearman.png
- 05_p4_satisfaccion_y_clima.png
"""

from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns


ROOT = Path(__file__).resolve().parent.parent
CLEAN_PATH = ROOT / "data" / "clean" / "hr_attrition_clean.csv"
TABLAS_DIR = ROOT / "outputs" / "tablas"
OUT_GRAFICOS = ROOT / "outputs" / "graficos"

COLOR_NO = "#2B5B84"      # Azul petróleo (permanece / por debajo de media)
COLOR_YES = "#D64550"     # Coral (rotación / por encima de media)
COLOR_REF = "#334155"     # Gris pizarra oscuro (línea de referencia)
COLOR_BG = "#FFFFFF"
FUENTE = "Fuente: IBM HR Analytics Employee Attrition (dataset sintético, n = 1,470). Cálculos en Python."


LABEL_BBOX = dict(boxstyle="round,pad=0.15", facecolor="white", edgecolor="none", alpha=0.88)


def configure_style() -> None:
    sns.set_theme(style="whitegrid", context="notebook")
    plt.rcParams.update(
        {
            "figure.facecolor": COLOR_BG,
            "axes.facecolor": COLOR_BG,
            "axes.edgecolor": "#CBD5E1",
            "axes.titleweight": "bold",
            "axes.titlesize": 12,
            "axes.labelsize": 10.5,
            "xtick.labelsize": 9.5,
            "ytick.labelsize": 9.5,
            "grid.color": "#E2E8F0",
            "grid.linestyle": "--",
            "grid.alpha": 0.7,
        }
    )


def format_p(p: float) -> str:
    if p < 0.0001:
        return "p < 0.0001"
    return f"p = {p:.4f}"


def plot_p1(cat_df: pd.DataFrame, chi_df: pd.DataFrame, tasa_global: float) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(14, 6), gridspec_kw={"width_ratios": [1, 1.55]})
    fig.suptitle(
        "P1. Tasa de rotación según departamento y puesto de trabajo",
        fontsize=14,
        fontweight="bold",
        y=0.98,
    )

    # Panel izquierdo: Department
    dep = cat_df[cat_df["variable"] == "Department"].sort_values("tasa_rotacion_pct", ascending=True)
    p_dep = float(chi_df.loc[chi_df["variable"] == "Department", "p_valor"].iloc[0])
    v_dep = float(chi_df.loc[chi_df["variable"] == "Department", "cramers_v"].iloc[0])

    colors_dep = [COLOR_YES if x > tasa_global else COLOR_NO for x in dep["tasa_rotacion_pct"]]
    axes[0].barh(dep["categoria"], dep["tasa_rotacion_pct"], color=colors_dep, height=0.55)
    axes[0].axvline(tasa_global, color=COLOR_REF, linestyle="--", linewidth=1.4, label=f"Global ({tasa_global:.2f}%)")
    for i, (_, r) in enumerate(dep.iterrows()):
        axes[0].text(
            r["tasa_rotacion_pct"] + 0.6,
            i,
            f"{r['tasa_rotacion_pct']:.1f}% (n={int(r['n'])})",
            va="center",
            fontsize=9.5,
            fontweight="bold",
            color="#1E293B",
            bbox=LABEL_BBOX,
            zorder=5,
        )
    axes[0].set_xlim(0, 30)
    axes[0].set_xlabel("Tasa de rotación (%)")
    axes[0].set_title(f"Por departamento ({format_p(p_dep)}, V = {v_dep:.3f})", pad=10)
    axes[0].legend(loc="lower right", frameon=True)
    axes[0].spines[["top", "right"]].set_visible(False)

    # Panel derecho: JobRole
    role = cat_df[cat_df["variable"] == "JobRole"].sort_values("tasa_rotacion_pct", ascending=True)
    p_role = float(chi_df.loc[chi_df["variable"] == "JobRole", "p_valor"].iloc[0])
    v_role = float(chi_df.loc[chi_df["variable"] == "JobRole", "cramers_v"].iloc[0])

    colors_role = [COLOR_YES if x > tasa_global else COLOR_NO for x in role["tasa_rotacion_pct"]]
    axes[1].barh(role["categoria"], role["tasa_rotacion_pct"], color=colors_role, height=0.65)
    axes[1].axvline(tasa_global, color=COLOR_REF, linestyle="--", linewidth=1.4, label=f"Global ({tasa_global:.2f}%)")
    for i, (_, r) in enumerate(role.iterrows()):
        axes[1].text(
            r["tasa_rotacion_pct"] + 0.7,
            i,
            f"{r['tasa_rotacion_pct']:.1f}% ({int(r['salidas'])}/{int(r['n'])})",
            va="center",
            fontsize=9,
            fontweight="bold",
            color="#1E293B",
        )
    axes[1].set_xlim(0, 52)
    axes[1].set_xlabel("Tasa de rotación (%)")
    axes[1].set_title(f"Por puesto de trabajo ({format_p(p_role)}, V = {v_role:.3f})", pad=10)
    axes[1].legend(loc="lower right", frameon=True)
    axes[1].spines[["top", "right"]].set_visible(False)

    fig.text(0.5, 0.01, FUENTE, ha="center", fontsize=8.8, color="#475569")
    plt.tight_layout(rect=[0, 0.04, 1, 0.93])
    plt.savefig(OUT_GRAFICOS / "01_p1_departamento_y_puesto.png", dpi=200)
    plt.close(fig)


def plot_p2(df: pd.DataFrame, cat_df: pd.DataFrame, chi_df: pd.DataFrame, num_df: pd.DataFrame, tasa_global: float) -> None:
    fig, axes = plt.subplots(1, 3, figsize=(15, 5.4))
    fig.suptitle(
        "P2. Condiciones laborales y su relación con la rotación de empleados",
        fontsize=14,
        fontweight="bold",
        y=0.98,
    )

    # Panel A: OverTime
    ot = cat_df[cat_df["variable"] == "OverTime"].sort_values("tasa_rotacion_pct", ascending=False)
    p_ot = float(chi_df.loc[chi_df["variable"] == "OverTime", "p_valor"].iloc[0])
    v_ot = float(chi_df.loc[chi_df["variable"] == "OverTime", "cramers_v"].iloc[0])
    colors_ot = [COLOR_YES if c == "Yes" else COLOR_NO for c in ot["categoria"]]

    axes[0].bar(ot["categoria"], ot["tasa_rotacion_pct"], color=colors_ot, width=0.5)
    axes[0].axhline(tasa_global, color=COLOR_REF, linestyle="--", linewidth=1.3, label=f"Global ({tasa_global:.2f}%)")
    for i, (_, r) in enumerate(ot.iterrows()):
        axes[0].text(
            i,
            r["tasa_rotacion_pct"] + 0.9,
            f"{r['tasa_rotacion_pct']:.1f}%\n({int(r['salidas'])}/{int(r['n'])})",
            ha="center",
            va="bottom",
            fontsize=9.5,
            fontweight="bold",
            color="#1E293B",
        )
    axes[0].set_ylim(0, 39)
    axes[0].set_xlabel("Horas extra (OverTime)")
    axes[0].set_ylabel("Tasa de rotación (%)")
    axes[0].set_title(f"Horas extra\n({format_p(p_ot)}, V = {v_ot:.3f})", pad=8)
    axes[0].legend(loc="upper right", frameon=True, fontsize=8.8)
    axes[0].spines[["top", "right"]].set_visible(False)

    # Panel B: BusinessTravel
    order_bt = ["Travel Frequently", "Travel Rarely", "Non-Travel"]
    bt = cat_df[cat_df["variable"] == "BusinessTravel"].set_index("categoria").loc[order_bt].reset_index()
    p_bt = float(chi_df.loc[chi_df["variable"] == "BusinessTravel", "p_valor"].iloc[0])
    v_bt = float(chi_df.loc[chi_df["variable"] == "BusinessTravel", "cramers_v"].iloc[0])
    colors_bt = [COLOR_YES if x > tasa_global else COLOR_NO for x in bt["tasa_rotacion_pct"]]

    axes[1].bar(bt["categoria"], bt["tasa_rotacion_pct"], color=colors_bt, width=0.55)
    axes[1].axhline(tasa_global, color=COLOR_REF, linestyle="--", linewidth=1.3, label=f"Global ({tasa_global:.2f}%)")
    for i, (_, r) in enumerate(bt.iterrows()):
        axes[1].text(
            i,
            r["tasa_rotacion_pct"] + 0.8,
            f"{r['tasa_rotacion_pct']:.1f}%\n({int(r['salidas'])}/{int(r['n'])})",
            ha="center",
            va="bottom",
            fontsize=9,
            fontweight="bold",
            color="#1E293B",
            bbox=LABEL_BBOX,
            zorder=5,
        )
    axes[1].set_ylim(0, 33)
    axes[1].set_xlabel("Frecuencia de viajes")
    axes[1].set_ylabel("Tasa de rotación (%)")
    axes[1].set_xticks([0, 1, 2])
    axes[1].set_xticklabels(["Frecuente", "Ocasional", "Sin viajes"])
    axes[1].set_title(f"Viajes de trabajo\n({format_p(p_bt)}, V = {v_bt:.3f})", pad=8)
    axes[1].legend(loc="upper right", frameon=True, fontsize=8.8)
    axes[1].spines[["top", "right"]].set_visible(False)

    # Panel C: DistanceFromHome
    p_dist = float(num_df.loc[num_df["variable"] == "DistanceFromHome", "p_valor_mw"].iloc[0])
    med_no = float(num_df.loc[num_df["variable"] == "DistanceFromHome", "mediana_no"].iloc[0])
    med_yes = float(num_df.loc[num_df["variable"] == "DistanceFromHome", "mediana_si"].iloc[0])

    sns.boxplot(
        data=df,
        x="Attrition",
        y="DistanceFromHome",
        order=["No", "Yes"],
        hue="Attrition",
        palette={"No": COLOR_NO, "Yes": COLOR_YES},
        legend=False,
        width=0.5,
        ax=axes[2],
    )
    axes[2].text(0, med_no + 0.7, f"Mediana: {med_no:.0f}", ha="center", fontsize=9.2, fontweight="bold", color="#FFFFFF")
    axes[2].text(1, med_yes + 0.7, f"Mediana: {med_yes:.0f}", ha="center", fontsize=9.2, fontweight="bold", color="#FFFFFF")
    axes[2].set_xlabel("Rotación (Attrition)")
    axes[2].set_ylabel("Distancia al trabajo (unidades del dataset)")
    axes[2].set_xticks([0, 1])
    axes[2].set_xticklabels(["Permanece (No)", "Abandona (Yes)"])
    axes[2].set_title(f"Distancia del hogar al trabajo\n(Mann-Whitney {format_p(p_dist)})", pad=8)
    axes[2].spines[["top", "right"]].set_visible(False)

    fig.text(0.5, 0.01, FUENTE, ha="center", fontsize=8.8, color="#475569")
    plt.tight_layout(rect=[0, 0.04, 1, 0.92])
    plt.savefig(OUT_GRAFICOS / "02_p2_condiciones_laborales.png", dpi=200)
    plt.close(fig)


def plot_p3_boxplots(df: pd.DataFrame, cat_df: pd.DataFrame, chi_df: pd.DataFrame, num_df: pd.DataFrame, tasa_global: float) -> None:
    fig, axes = plt.subplots(2, 2, figsize=(13.5, 9.5))
    fig.suptitle(
        "P3. Compensación, trayectoria y opciones sobre acciones frente a la rotación",
        fontsize=14,
        fontweight="bold",
        y=0.98,
    )

    specs = [
        ("MonthlyIncome", "Ingreso mensual (unidades monetarias)", axes[0, 0]),
        ("Age", "Edad (años)", axes[0, 1]),
        ("YearsAtCompany", "Antigüedad en la empresa (años)", axes[1, 0]),
    ]

    for col, ylabel, ax in specs:
        row_n = num_df.loc[num_df["variable"] == col].iloc[0]
        p_mw = float(row_n["p_valor_mw"])
        r_s = float(row_n["spearman_r"])
        med_no = float(row_n["mediana_no"])
        med_yes = float(row_n["mediana_si"])

        sns.boxplot(
            data=df,
            x="Attrition",
            y=col,
            order=["No", "Yes"],
            hue="Attrition",
            palette={"No": COLOR_NO, "Yes": COLOR_YES},
            legend=False,
            width=0.48,
            ax=ax,
        )
        ymax = float(df[col].max())
        offset = ymax * 0.03
        fmt = "{:,.0f}" if col == "MonthlyIncome" else "{:.0f}"
        ax.text(0, med_no + offset, f"Mediana: {fmt.format(med_no)}", ha="center", fontsize=9.2, fontweight="bold", color="#0F172A",
                bbox=dict(boxstyle="round,pad=0.2", facecolor="white", edgecolor="#CBD5E1", alpha=0.9))
        ax.text(1, med_yes + offset, f"Mediana: {fmt.format(med_yes)}", ha="center", fontsize=9.2, fontweight="bold", color="#0F172A",
                bbox=dict(boxstyle="round,pad=0.2", facecolor="white", edgecolor="#CBD5E1", alpha=0.9))

        ax.set_xlabel("Rotación (Attrition)")
        ax.set_ylabel(ylabel)
        ax.set_xticks([0, 1])
        ax.set_xticklabels(["Permanece (No, n=1,233)", "Abandona (Yes, n=237)"])
        ax.set_title(f"{ylabel}\n(Mann-Whitney {format_p(p_mw)}, r_s = {r_s:.3f})", pad=8)
        ax.spines[["top", "right"]].set_visible(False)

    # Panel 4: StockOptionLevel (tasa de rotación por nivel 0-3)
    ax_s = axes[1, 1]
    stock = cat_df[cat_df["variable"] == "StockOptionLevel"].copy()
    stock["codigo_int"] = stock["codigo"].astype(float).astype(int)
    stock = stock.sort_values("codigo_int")
    p_st = float(chi_df.loc[chi_df["variable"] == "StockOptionLevel", "p_valor"].iloc[0])
    v_st = float(chi_df.loc[chi_df["variable"] == "StockOptionLevel", "cramers_v"].iloc[0])
    colors_st = [COLOR_YES if x > tasa_global else COLOR_NO for x in stock["tasa_rotacion_pct"]]
    x_st = [f"Nivel {c}" for c in stock["codigo_int"]]

    ax_s.bar(x_st, stock["tasa_rotacion_pct"], color=colors_st, width=0.55)
    ax_s.axhline(tasa_global, color=COLOR_REF, linestyle="--", linewidth=1.3, label=f"Global ({tasa_global:.2f}%)")
    for i, (_, r) in enumerate(stock.iterrows()):
        ax_s.text(
            i,
            r["tasa_rotacion_pct"] + 0.7,
            f"{r['tasa_rotacion_pct']:.1f}%\n({int(r['salidas'])}/{int(r['n'])})",
            ha="center",
            va="bottom",
            fontsize=9,
            fontweight="bold",
            color="#1E293B",
            bbox=LABEL_BBOX,
            zorder=5,
        )
    ax_s.set_ylim(0, 31)
    ax_s.set_xlabel("Nivel de opciones sobre acciones (StockOptionLevel)")
    ax_s.set_ylabel("Tasa de rotación (%)")
    ax_s.set_title(f"Rotación según opciones sobre acciones\n(Chi-cuadrado {format_p(p_st)}, V = {v_st:.3f})", pad=8)
    ax_s.legend(loc="upper right", frameon=True, fontsize=9)
    ax_s.spines[["top", "right"]].set_visible(False)

    fig.text(0.5, 0.01, FUENTE, ha="center", fontsize=8.8, color="#475569")
    plt.tight_layout(rect=[0, 0.03, 1, 0.94])
    plt.savefig(OUT_GRAFICOS / "03_p3_compensacion_y_trayectoria.png", dpi=200)
    plt.close(fig)


def plot_p3_correlaciones(corr_df: pd.DataFrame) -> None:
    fig, ax = plt.subplots(figsize=(12, 9.5))
    mask = np.triu(np.ones_like(corr_df, dtype=bool), k=1)

    sns.heatmap(
        corr_df,
        mask=mask,
        annot=True,
        fmt=".2f",
        cmap="RdBu_r",
        center=0,
        vmin=-1,
        vmax=1,
        linewidths=0.5,
        cbar_kws={"shrink": 0.82, "label": "Correlación de Spearman (r_s)"},
        annot_kws={"size": 8.5},
        ax=ax,
    )
    ax.set_title(
        "P3 (complemento). Matriz de correlación de Spearman entre variables clave y AttritionFlag",
        fontsize=13,
        fontweight="bold",
        pad=14,
    )
    plt.xticks(rotation=40, ha="right")
    plt.yticks(rotation=0)

    fig.text(0.5, 0.01, FUENTE, ha="center", fontsize=8.8, color="#475569")
    plt.tight_layout(rect=[0, 0.03, 1, 0.98])
    plt.savefig(OUT_GRAFICOS / "04_p3_correlaciones_spearman.png", dpi=200)
    plt.close(fig)


def plot_p4(cat_df: pd.DataFrame, chi_df: pd.DataFrame, tasa_global: float) -> None:
    fig, axes = plt.subplots(2, 2, figsize=(13.5, 9.2))
    fig.suptitle(
        "P4. Tasa de rotación según indicadores de satisfacción y clima laboral",
        fontsize=14,
        fontweight="bold",
        y=0.98,
    )

    panels = [
        ("JobInvolvement", "Involucramiento laboral (JobInvolvement)", axes[0, 0]),
        ("EnvironmentSatisfaction", "Satisfacción con el ambiente (EnvironmentSatisfaction)", axes[0, 1]),
        ("JobSatisfaction", "Satisfacción con el trabajo (JobSatisfaction)", axes[1, 0]),
        ("WorkLifeBalance", "Balance vida-trabajo (WorkLifeBalance)", axes[1, 1]),
    ]

    for var, title, ax in panels:
        sub = cat_df[cat_df["variable"] == var].sort_values("codigo")
        p_val = float(chi_df.loc[chi_df["variable"] == var, "p_valor"].iloc[0])
        v_val = float(chi_df.loc[chi_df["variable"] == var, "cramers_v"].iloc[0])
        colors = [COLOR_YES if x > tasa_global else COLOR_NO for x in sub["tasa_rotacion_pct"]]
        x_labels = [f"{int(r['codigo'])} - {r['categoria']}" for _, r in sub.iterrows()]

        ax.bar(x_labels, sub["tasa_rotacion_pct"], color=colors, width=0.55)
        ax.axhline(tasa_global, color=COLOR_REF, linestyle="--", linewidth=1.3, label=f"Global ({tasa_global:.2f}%)")
        for i, (_, r) in enumerate(sub.iterrows()):
            ax.text(
                i,
                r["tasa_rotacion_pct"] + 0.8,
                f"{r['tasa_rotacion_pct']:.1f}%\n(n={int(r['n'])})",
                ha="center",
                va="bottom",
                fontsize=9,
                fontweight="bold",
                color="#1E293B",
                bbox=LABEL_BBOX,
                zorder=5,
            )
        ax.set_ylim(0, 41)
        ax.set_ylabel("Tasa de rotación (%)")
        ax.set_xlabel("Nivel ordinal")
        ax.set_title(f"{title}\n(Chi-cuadrado {format_p(p_val)}, V = {v_val:.3f})", pad=8)
        ax.legend(loc="upper right", frameon=True, fontsize=8.8)
        ax.spines[["top", "right"]].set_visible(False)

    fig.text(0.5, 0.01, FUENTE, ha="center", fontsize=8.8, color="#475569")
    plt.tight_layout(rect=[0, 0.03, 1, 0.94])
    plt.savefig(OUT_GRAFICOS / "05_p4_satisfaccion_y_clima.png", dpi=200)
    plt.close(fig)


def main() -> None:
    OUT_GRAFICOS.mkdir(parents=True, exist_ok=True)
    configure_style()

    df = pd.read_csv(CLEAN_PATH)
    resumen = pd.read_csv(TABLAS_DIR / "03_resumen_general.csv").set_index("indicador")["valor"]
    cat_df = pd.read_csv(TABLAS_DIR / "03_rotacion_por_categoria.csv")
    chi_df = pd.read_csv(TABLAS_DIR / "03_pruebas_chi_cuadrado.csv")
    num_df = pd.read_csv(TABLAS_DIR / "03_comparacion_numericas.csv")
    corr_df = pd.read_csv(TABLAS_DIR / "03_matriz_correlacion.csv", index_col=0)

    tasa_global = float(resumen["tasa_rotacion_global_pct"])

    plot_p1(cat_df, chi_df, tasa_global)
    plot_p2(df, cat_df, chi_df, num_df, tasa_global)
    plot_p3_boxplots(df, cat_df, chi_df, num_df, tasa_global)
    plot_p3_correlaciones(corr_df)
    plot_p4(cat_df, chi_df, tasa_global)

    pngs = sorted(OUT_GRAFICOS.glob("*.png"))
    print(f"Gráficos generados ({len(pngs)}):")
    for p in pngs:
        print(f"  - {p.name} ({p.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
