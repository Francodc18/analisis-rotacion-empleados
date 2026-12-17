"""Etapa 5: Construcción del sitio estático para GitHub Pages desde outputs/.

Lee exclusivamente los archivos generados en outputs/tablas/ y outputs/graficos/
para construir:
- docs/assets/graficos/*.png
- docs/index.html
"""

from html import escape
from pathlib import Path
import shutil
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
TABLAS_DIR = ROOT / "outputs" / "tablas"
GRAFICOS_SRC = ROOT / "outputs" / "graficos"
DOCS_DIR = ROOT / "docs"
GRAFICOS_DST = DOCS_DIR / "assets" / "graficos"


def fmt_p(p: float) -> str:
    if p < 0.0001:
        return "&lt; 0.0001"
    return f"{p:.4f}"


def fmt_int(val: float | int) -> str:
    return f"{int(round(val)):,}"


def main() -> None:
    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    GRAFICOS_DST.mkdir(parents=True, exist_ok=True)

    # 1. Copiar gráficos PNG generados en outputs/graficos/
    pngs = sorted(GRAFICOS_SRC.glob("*.png"))
    if not pngs:
        raise FileNotFoundError(f"No se encontraron gráficos PNG en {GRAFICOS_SRC}")
    for png in pngs:
        shutil.copy2(png, GRAFICOS_DST / png.name)

    # 2. Cargar tablas reales de outputs/tablas/
    resumen = pd.read_csv(TABLAS_DIR / "03_resumen_general.csv").set_index("indicador")["valor"]
    limpieza = pd.read_csv(TABLAS_DIR / "02_reporte_limpieza.csv").set_index("metrica")["valor"]
    chi_df = pd.read_csv(TABLAS_DIR / "03_pruebas_chi_cuadrado.csv")
    num_df = pd.read_csv(TABLAS_DIR / "03_comparacion_numericas.csv")
    cat_df = pd.read_csv(TABLAS_DIR / "03_rotacion_por_categoria.csv")

    n_total = int(resumen["total_empleados"])
    n_yes = int(resumen["empleados_rotacion_si"])
    n_no = int(resumen["empleados_rotacion_no"])
    tasa_global = float(resumen["tasa_rotacion_global_pct"])
    med_edad = int(resumen["mediana_edad"])
    med_ingreso = int(resumen["mediana_ingreso_mensual"])
    med_antig = int(resumen["mediana_anos_empresa"])

    # Valores clave verificados para franja de indicadores y narrativa
    ot_yes = cat_df[(cat_df["variable"] == "OverTime") & (cat_df["categoria"] == "Yes")].iloc[0]
    ot_no = cat_df[(cat_df["variable"] == "OverTime") & (cat_df["categoria"] == "No")].iloc[0]
    role_top = cat_df[cat_df["variable"] == "JobRole"].sort_values("tasa_rotacion_pct", ascending=False).iloc[0]
    role_low = cat_df[cat_df["variable"] == "JobRole"].sort_values("tasa_rotacion_pct", ascending=True).iloc[0]
    inc_row = num_df[num_df["variable"] == "MonthlyIncome"].iloc[0]

    # Filas HTML: Chi-cuadrado (top 12)
    chi_rows_html = []
    for _, r in chi_df.head(12).iterrows():
        sig_badge = (
            '<span class="status status-sig">Significativa</span>'
            if bool(r["significativa_005"])
            else '<span class="status status-nosig">No sig.</span>'
        )
        chi_rows_html.append(
            f"<tr>"
            f'<th scope="row">{escape(str(r["variable"]))}</th>'
            f'<td class="num">{int(r["categorias"])}</td>'
            f'<td class="num">{float(r["chi2"]):.2f}</td>'
            f'<td class="num">{int(r["grados_libertad"])}</td>'
            f'<td class="num">{fmt_p(float(r["p_valor"]))}</td>'
            f'<td class="num">{float(r["cramers_v"]):.3f}</td>'
            f"<td>{sig_badge}</td>"
            f"</tr>"
        )

    # Filas HTML: Mann-Whitney U + Spearman (top 12)
    num_rows_html = []
    for _, r in num_df.head(12).iterrows():
        sig_badge = (
            '<span class="status status-sig">Significativa</span>'
            if bool(r["significativa_005"])
            else '<span class="status status-nosig">No sig.</span>'
        )
        num_rows_html.append(
            f"<tr>"
            f'<th scope="row">{escape(str(r["variable"]))}</th>'
            f'<td class="num">{float(r["mediana_si"]):,.1f}</td>'
            f'<td class="num">{float(r["mediana_no"]):,.1f}</td>'
            f'<td class="num">{float(r["dif_medianas_si_menos_no"]):+,.1f}</td>'
            f'<td class="num">{fmt_p(float(r["p_valor_mw"]))}</td>'
            f'<td class="num">{float(r["spearman_r"]):+.3f}</td>'
            f"<td>{sig_badge}</td>"
            f"</tr>"
        )

    html = f"""<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Factores asociados a la rotación de empleados | Reporte de Ciencia de Datos</title>
  <meta name="description" content="Análisis estadístico reproducible de los factores asociados a la rotación de empleados (IBM HR Analytics, n = 1,470).">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Newsreader:ital,opsz,wght@0,6..72,500;0,6..72,600;0,6..72,700;1,6..72,400&family=Source+Sans+3:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500;600&display=swap" rel="stylesheet">
  <style>
    :root {{
      --paper: #faf9f6;
      --surface: #ffffff;
      --surface-tint: #f3f1ec;
      --ink: #14191f;
      --ink-soft: #3f4a56;
      --muted: #5a6573;
      --rule: #e2dfd8;
      --rule-strong: #c9c4ba;
      --petrol: #1d4e6b;
      --petrol-soft: #edf4f8;
      --crimson: #c43b45;
      --crimson-soft: #fdf2f2;
      --teal: #115e59;
      --teal-soft: #ecfdf5;
      --font-serif: "Newsreader", Georgia, "Times New Roman", serif;
      --font-sans: "Source Sans 3", system-ui, -apple-system, "Segoe UI", sans-serif;
      --font-mono: "IBM Plex Mono", ui-monospace, SFMono-Regular, Menlo, monospace;
    }}

    * {{ box-sizing: border-box; }}

    html {{
      scroll-behavior: smooth;
      scrollbar-color: var(--rule-strong) var(--paper);
    }}

    ::selection {{
      background: #d5e6f0;
      color: var(--ink);
    }}

    body {{
      margin: 0;
      font-family: var(--font-sans);
      font-size: 16px;
      line-height: 1.65;
      color: var(--ink);
      background: var(--paper);
      -webkit-font-smoothing: antialiased;
    }}

    .skip-link {{
      position: absolute;
      left: -9999px;
      top: 0;
      background: var(--petrol);
      color: #ffffff;
      padding: 0.65rem 1.1rem;
      font-weight: 600;
      z-index: 100;
    }}
    .skip-link:focus {{
      left: 1rem;
      top: 1rem;
      border-radius: 4px;
    }}
    .skip-link:hover {{
      color: #ffffff;
      background: #14394f;
    }}

    a {{
      color: var(--petrol);
      text-underline-offset: 0.2em;
      text-decoration-thickness: 1px;
    }}
    a:hover {{ color: var(--crimson); }}
    a:focus-visible {{
      outline: 2px solid var(--petrol);
      outline-offset: 2px;
      border-radius: 2px;
    }}

    /* Editorial Masthead */
    header.masthead {{
      border-top: 4px solid var(--petrol);
      border-bottom: 1px solid var(--rule);
      background: var(--surface);
      padding: 3.25rem 1.5rem 2.5rem;
    }}

    .masthead-inner {{
      max-width: 1160px;
      margin: 0 auto;
    }}

    header.masthead h1 {{
      font-family: var(--font-serif);
      font-size: clamp(2rem, 4vw, 3.15rem);
      font-weight: 600;
      line-height: 1.14;
      letter-spacing: -0.02em;
      color: var(--ink);
      margin: 0 0 1rem;
      max-width: 24ch;
      text-wrap: balance;
    }}

    .lead {{
      font-size: 1.08rem;
      line-height: 1.6;
      color: var(--ink-soft);
      max-width: 66ch;
      margin: 0 0 1.5rem;
    }}

    .meta-bar {{
      display: flex;
      flex-wrap: wrap;
      gap: 0.65rem 1.75rem;
      padding-top: 1.1rem;
      border-top: 1px solid var(--rule);
      font-size: 0.86rem;
      color: var(--muted);
    }}

    .meta-bar strong {{
      color: var(--ink);
      font-weight: 600;
    }}

    .meta-bar code {{
      font-family: var(--font-mono);
      font-size: 0.82rem;
      background: var(--surface-tint);
      padding: 0.1rem 0.35rem;
      border-radius: 3px;
      color: var(--ink);
    }}

    /* Layout: Sticky Sidebar Rail + Calm Reading Column */
    .page-shell {{
      max-width: 1160px;
      margin: 0 auto;
      padding: 2.5rem 1.5rem 5rem;
      display: grid;
      grid-template-columns: 220px minmax(0, 1fr);
      gap: 3.25rem;
      align-items: start;
    }}

    nav.rail {{
      position: sticky;
      top: 2rem;
      padding-right: 1rem;
      border-right: 1px solid var(--rule);
    }}

    .rail-title {{
      font-family: var(--font-mono);
      font-size: 0.74rem;
      font-weight: 600;
      letter-spacing: 0.08em;
      text-transform: uppercase;
      color: var(--muted);
      margin: 0 0 0.85rem;
    }}

    nav.rail ul {{
      list-style: none;
      margin: 0;
      padding: 0;
      display: flex;
      flex-direction: column;
      gap: 0.45rem;
    }}

    nav.rail a {{
      display: block;
      padding: 0.25rem 0;
      font-size: 0.9rem;
      color: var(--ink-soft);
      text-decoration: none;
      transition: color 140ms ease-out;
    }}

    nav.rail a:hover,
    nav.rail a:focus-visible {{
      color: var(--petrol);
      text-decoration: underline;
    }}

    .rail-repo {{
      margin-top: 1.5rem;
      padding-top: 1rem;
      border-top: 1px solid var(--rule);
      font-size: 0.84rem;
      color: var(--muted);
    }}

    main {{
      min-width: 0;
    }}

    section {{
      margin-bottom: 4rem;
      scroll-margin-top: 2rem;
    }}

    section:last-child {{
      margin-bottom: 0;
    }}

    h2 {{
      font-family: var(--font-serif);
      font-size: clamp(1.45rem, 2.2vw, 1.85rem);
      font-weight: 600;
      line-height: 1.25;
      letter-spacing: -0.015em;
      color: var(--ink);
      margin: 0 0 1rem;
      padding-bottom: 0.55rem;
      border-bottom: 1px solid var(--rule-strong);
      text-wrap: balance;
    }}

    h3 {{
      font-family: var(--font-serif);
      font-size: 1.32rem;
      font-weight: 600;
      color: var(--ink);
      margin: 2.25rem 0 0.75rem;
    }}

    p {{
      margin: 0 0 1.05rem;
      max-width: 68ch;
      color: var(--ink-soft);
    }}

    code {{
      font-family: var(--font-mono);
      font-size: 0.86em;
      background: var(--surface-tint);
      padding: 0.1rem 0.35rem;
      border-radius: 3px;
      color: var(--ink);
    }}

    /* Editorial Stat Strip (no rounded accent borders, hairline divided) */
    .stat-strip {{
      display: grid;
      grid-template-columns: repeat(4, minmax(0, 1fr));
      border-top: 2px solid var(--ink);
      border-bottom: 1px solid var(--rule-strong);
      background: var(--surface);
      margin: 1.5rem 0 2.25rem;
    }}

    .stat-item {{
      padding: 1.2rem 1.25rem;
      border-right: 1px solid var(--rule);
    }}
    .stat-item:last-child {{ border-right: none; }}

    .stat-item.is-primary {{
      background: var(--crimson-soft);
    }}

    .stat-label {{
      font-size: 0.78rem;
      font-weight: 600;
      text-transform: uppercase;
      letter-spacing: 0.05em;
      color: var(--muted);
      margin-bottom: 0.35rem;
    }}

    .stat-value {{
      font-family: var(--font-serif);
      font-size: 2rem;
      font-weight: 700;
      line-height: 1.1;
      color: var(--ink);
      font-variant-numeric: tabular-nums;
      margin-bottom: 0.35rem;
    }}

    .stat-item.is-primary .stat-value {{
      color: var(--crimson);
    }}

    .stat-note {{
      font-size: 0.84rem;
      line-height: 1.4;
      color: var(--ink-soft);
    }}

    /* Editorial Findings Grid (flat hairline rules, no side-tab bars) */
    .findings-grid {{
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 1.5rem 2.25rem;
      margin-top: 1.25rem;
    }}

    .finding {{
      padding-top: 1rem;
      border-top: 1px solid var(--rule-strong);
    }}

    .finding-tag {{
      display: inline-block;
      font-family: var(--font-mono);
      font-size: 0.75rem;
      font-weight: 600;
      color: var(--petrol);
      margin-bottom: 0.35rem;
    }}

    .finding.is-alert .finding-tag {{
      color: var(--crimson);
    }}

    .finding h4 {{
      margin: 0 0 0.4rem;
      font-size: 1rem;
      font-weight: 700;
      color: var(--ink);
    }}

    .finding p {{
      margin: 0;
      font-size: 0.94rem;
      line-height: 1.55;
      color: var(--ink-soft);
    }}

    /* Clean Audit List */
    .audit-list {{
      list-style: none;
      margin: 1rem 0 0;
      padding: 0;
      border-top: 1px solid var(--rule);
      max-width: 68ch;
    }}

    .audit-list li {{
      padding: 0.8rem 0;
      border-bottom: 1px solid var(--rule);
      color: var(--ink-soft);
      font-size: 0.96rem;
    }}

    .audit-list strong {{
      color: var(--ink);
    }}

    /* Figures */
    figure {{
      margin: 1.5rem 0 2rem;
      padding: 1.1rem;
      background: var(--surface);
      border: 1px solid var(--rule);
      border-radius: 6px;
    }}

    figure img {{
      display: block;
      width: 100%;
      height: auto;
    }}

    figcaption {{
      margin-top: 0.85rem;
      padding-top: 0.7rem;
      border-top: 1px solid var(--rule);
      font-size: 0.88rem;
      line-height: 1.5;
      color: var(--muted);
      max-width: 78ch;
    }}

    figcaption strong {{
      color: var(--ink);
    }}

    /* Accessible Responsive Tables with Proper Inset Padding */
    .table-region {{
      overflow: auto;
      max-inline-size: 100%;
      margin: 1.5rem 0 2rem;
      padding: 1rem 1.15rem;
      background: var(--surface);
      border: 1px solid var(--rule);
      border-radius: 6px;
    }}

    .table-region:focus {{
      outline: 2px solid var(--petrol);
      outline-offset: 2px;
    }}

    table {{
      width: 100%;
      border-collapse: separate;
      border-spacing: 0;
      font-size: 0.9rem;
      min-width: 620px;
    }}

    caption {{
      text-align: left;
      font-family: var(--font-serif);
      font-size: 1.05rem;
      font-weight: 600;
      color: var(--ink);
      padding: 0 0 0.85rem;
    }}

    th, td {{
      padding: 0.65rem 0.85rem;
      border-bottom: 1px solid var(--rule);
      text-align: left;
    }}

    thead {{
      position: sticky;
      inset-block-start: 0;
      z-index: 2;
    }}

    thead th {{
      background: var(--surface-tint);
      border-top: 1px solid var(--rule-strong);
      border-bottom: 1px solid var(--rule-strong);
      font-size: 0.8rem;
      font-weight: 700;
      letter-spacing: 0.03em;
      text-transform: uppercase;
      color: var(--ink);
      white-space: nowrap;
    }}

    tbody th {{
      position: sticky;
      inset-inline-start: 0;
      background: var(--surface);
      font-weight: 600;
      color: var(--ink);
      z-index: 1;
    }}

    tbody tr:hover td,
    tbody tr:hover th {{
      background: var(--paper);
    }}

    td.num, th.num {{
      text-align: right;
      font-family: var(--font-mono);
      font-size: 0.84rem;
      font-variant-numeric: tabular-nums;
    }}

    .status {{
      display: inline-block;
      padding: 0.16rem 0.55rem;
      border-radius: 3px;
      font-size: 0.76rem;
      font-weight: 600;
      white-space: nowrap;
    }}

    .status-sig {{
      background: var(--teal-soft);
      color: var(--teal);
      border: 1px solid #a7f3d0;
    }}

    .status-nosig {{
      background: var(--surface-tint);
      color: var(--muted);
      border: 1px solid var(--rule);
    }}

    /* Methodology Callout */
    .method-note {{
      margin-top: 1.75rem;
      padding: 1.2rem 1.4rem;
      background: var(--petrol-soft);
      border: 1px solid #c5dbe8;
      border-radius: 6px;
      max-width: 68ch;
      font-size: 0.94rem;
      line-height: 1.6;
      color: #163a50;
    }}

    .method-note strong {{
      color: #0e2838;
    }}

    footer {{
      border-top: 1px solid var(--rule);
      background: var(--surface);
      padding: 2rem 1.5rem;
      font-size: 0.88rem;
      color: var(--muted);
    }}

    .footer-inner {{
      max-width: 1160px;
      margin: 0 auto;
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      gap: 0.75rem 2rem;
    }}

    @media (max-width: 960px) {{
      .page-shell {{
        grid-template-columns: 1fr;
        gap: 2rem;
        padding-top: 1.5rem;
      }}

      nav.rail {{
        position: static;
        border-right: none;
        border-bottom: 1px solid var(--rule);
        padding: 0 0 1rem;
      }}

      nav.rail ul {{
        flex-direction: row;
        flex-wrap: wrap;
        gap: 0.35rem 1.1rem;
      }}

      .rail-repo {{ display: none; }}

      .stat-strip {{
        grid-template-columns: repeat(2, minmax(0, 1fr));
      }}

      .stat-item:nth-child(2) {{ border-right: none; }}
      .stat-item:nth-child(1),
      .stat-item:nth-child(2) {{ border-bottom: 1px solid var(--rule); }}
    }}

    @media (max-width: 620px) {{
      .stat-strip,
      .findings-grid {{
        grid-template-columns: 1fr;
      }}

      .stat-item {{
        border-right: none;
        border-bottom: 1px solid var(--rule);
      }}
      .stat-item:last-child {{ border-bottom: none; }}
    }}
  </style>
</head>
<body>
  <a class="skip-link" href="#contenido">Saltar al contenido principal</a>

  <header class="masthead">
    <div class="masthead-inner">
      <h1>Factores asociados a la rotación de empleados</h1>
      <p class="lead">
        Estudio estadístico reproducible en Python sobre el dataset <em>IBM HR Analytics Employee Attrition</em>
        para identificar qué variables laborales, salariales, de trayectoria y de clima se relacionan
        con la decisión de un trabajador de abandonar la empresa.
      </p>
      <div class="meta-bar">
        <span><strong>Muestra:</strong> n = {fmt_int(n_total)} registros ({fmt_int(n_yes)} salidas · {tasa_global:.2f}%)</span>
        <span><strong>Fuente:</strong> <a href="https://www.kaggle.com/datasets/pavansubhasht/ibm-hr-analytics-attrition-dataset" target="_blank" rel="noopener noreferrer">IBM HR Analytics (Kaggle)</a></span>
        <span><strong>Herramientas:</strong> <code>pandas</code>, <code>scipy</code>, <code>matplotlib</code>, <code>seaborn</code></span>
        <span><strong>Código fuente:</strong> <a href="https://github.com/Francodc18/analisis-rotacion-empleados" target="_blank" rel="noopener noreferrer">GitHub</a></span>
      </div>
    </div>
  </header>

  <div class="page-shell">
    <nav class="rail" aria-label="Contenido del reporte">
      <p class="rail-title">Contenido</p>
      <ul>
        <li><a href="#resumen">Resumen ejecutivo</a></li>
        <li><a href="#calidad">Datos y limpieza</a></li>
        <li><a href="#p1">P1 · Área y puesto</a></li>
        <li><a href="#p2">P2 · Condiciones laborales</a></li>
        <li><a href="#p3">P3 · Compensación y trayectoria</a></li>
        <li><a href="#p4">P4 · Satisfacción y clima</a></li>
        <li><a href="#pruebas">Pruebas estadísticas</a></li>
        <li><a href="#implicaciones">Implicaciones y límites</a></li>
      </ul>
      <div class="rail-repo">
        Todas las cifras y gráficos se generan desde <code>outputs/</code>.
      </div>
    </nav>

    <main id="contenido">
      <section id="resumen">
        <h2>Resumen ejecutivo</h2>
        <p>
          De los <strong>{fmt_int(n_total)} empleados</strong> analizados, <strong>{fmt_int(n_yes)} ({tasa_global:.2f}%)</strong> registran rotación.
          Las pruebas bivariadas confirman que la salida no se distribuye al azar: se concentra de forma estadísticamente
          significativa en personal con horas extra, puestos comerciales o técnicos iniciales, menor compensación y puntajes bajos de clima laboral.
        </p>

        <div class="stat-strip" aria-label="Indicadores principales">
          <div class="stat-item is-primary">
            <div class="stat-label">Rotación global</div>
            <div class="stat-value">{tasa_global:.2f}%</div>
            <div class="stat-note">{fmt_int(n_yes)} de {fmt_int(n_total)} empleados</div>
          </div>
          <div class="stat-item">
            <div class="stat-label">Con horas extra</div>
            <div class="stat-value">{float(ot_yes['tasa_rotacion_pct']):.2f}%</div>
            <div class="stat-note">vs. {float(ot_no['tasa_rotacion_pct']):.2f}% sin horas extra (casi 3×)</div>
          </div>
          <div class="stat-item">
            <div class="stat-label">Puesto más crítico</div>
            <div class="stat-value">{float(role_top['tasa_rotacion_pct']):.2f}%</div>
            <div class="stat-note">{escape(str(role_top['categoria']))} ({int(role_top['salidas'])}/{int(role_top['n'])})</div>
          </div>
          <div class="stat-item">
            <div class="stat-label">Brecha salarial</div>
            <div class="stat-value">{float(inc_row['dif_medianas_si_menos_no']):+,.0f}</div>
            <div class="stat-note">Mediana {float(inc_row['mediana_si']):,.0f} (Sí) vs. {float(inc_row['mediana_no']):,.0f} (No) en unidades monetarias</div>
          </div>
        </div>

        <h3>Cuatro hallazgos prioritarios</h3>
        <div class="findings-grid">
          <article class="finding is-alert">
            <span class="finding-tag">FACTOR PRINCIPAL · V = 0.244</span>
            <h4>Sobrecarga laboral (horas extra y viajes)</h4>
            <p>
              <code>OverTime</code> presenta la asociación categórica más fuerte del estudio (p &lt; 0.0001).
              Los viajes frecuentes también elevan la rotación a 24.91% frente a 8.00% en quienes no viajan.
            </p>
          </article>
          <article class="finding is-alert">
            <span class="finding-tag">FOCALIZACIÓN · V = 0.242</span>
            <h4>Alta heterogeneidad por puesto</h4>
            <p>
              <em>Sales Representative</em> (39.76%) multiplica por casi 16× la tasa de <em>Research Director</em>
              ({float(role_low['tasa_rotacion_pct']):.2f}%). <em>Laboratory Technician</em> (23.94%) y <em>Human Resources</em> (23.08%) también superan el promedio.
            </p>
          </article>
          <article class="finding">
            <span class="finding-tag">COMPENSACIÓN Y ANTIGÜEDAD · p &lt; 0.0001</span>
            <h4>Menor ingreso, experiencia y acciones</h4>
            <p>
              Quienes abandonan tienen menor mediana de ingreso, menos años en la empresa (3 vs. 6), menor edad (32 vs. 36)
              y mayor concentración en <code>StockOptionLevel = 0</code> (24.41%).
            </p>
          </article>
          <article class="finding">
            <span class="finding-tag">CLIMA LABORAL · p &lt; 0.001</span>
            <h4>Riesgo concentrado en niveles mínimos</h4>
            <p>
              Los niveles más bajos de involucramiento (33.73%), balance vida-trabajo (31.25%), ambiente (25.35%)
              y satisfacción laboral (22.84%) muestran saltos marcados por encima del 16.12% global.
            </p>
          </article>
        </div>
      </section>

      <section id="calidad">
        <h2>Auditoría de datos y limpieza</h2>
        <p>
          El archivo original (<code>data/raw/WA_Fn-UseC_-HR-Employee-Attrition.csv</code>) se conservó intacto
          y se auditó mediante scripts reproducibles en Python antes del análisis estadístico:
        </p>
        <ul class="audit-list">
          <li><strong>Integridad y unicidad:</strong> {escape(str(limpieza['filas_antes']))} filas de entrada y {escape(str(limpieza['filas_despues']))} de salida; <strong>{escape(str(limpieza['nulos_despues']))}</strong> valores faltantes, <strong>{escape(str(limpieza['duplicados_exactos_despues']))}</strong> duplicados exactos y <strong>{escape(str(limpieza['duplicados_EmployeeNumber_despues']))}</strong> duplicados en <code>EmployeeNumber</code>.</li>
          <li><strong>Variables constantes descartadas:</strong> {escape(str(limpieza['columnas_eliminadas_constantes']))}.</li>
          <li><strong>Normalización y derivadas:</strong> limpieza de espacios en texto, estandarización de <code>BusinessTravel</code> y creación de 8 columnas derivadas (<code>AttritionFlag</code> y etiquetas ordinales).</li>
          <li><strong>Coherencia lógica:</strong> {escape(str(limpieza['errores_logicos_despues']))} inconsistencias en las reglas de edad, ingresos, experiencia y antigüedad. Perfil general: mediana de edad <strong>{med_edad} años</strong>, ingreso mensual <strong>{med_ingreso:,}</strong> y antigüedad <strong>{med_antig} años</strong>.</li>
        </ul>
      </section>

      <section id="p1">
        <h2>P1 · Rotación por departamento y puesto de trabajo</h2>
        <p>
          A nivel de departamento, <strong>Sales</strong> (20.63%) y <strong>Human Resources</strong> (19.05%)
          superan a <strong>Research &amp; Development</strong> (13.84%). Sin embargo, desagregar por puesto revela dónde
          se concentra realmente el riesgo: <strong>Sales Representative</strong> (39.76%), <strong>Laboratory Technician</strong> (23.94%)
          y <strong>Human Resources</strong> (23.08%), frente a tasas inferiores al 7% en cargos directivos.
        </p>
        <figure>
          <img src="assets/graficos/01_p1_departamento_y_puesto.png" alt="Gráfico de barras horizontales comparando tasa de rotación por departamento y puesto de trabajo frente al 16.12% global" width="2800" height="1200">
          <figcaption><strong>Figura 1.</strong> Tasa de rotación por departamento y puesto de trabajo. Las barras en rojo coral superan la línea de referencia global (16.12%).</figcaption>
        </figure>
      </section>

      <section id="p2">
        <h2>P2 · Condiciones laborales: horas extra, viajes y distancia</h2>
        <p>
          Las tres variables operativas muestran asociación significativa con la rotación. Quienes trabajan horas extra
          rotan al <strong>30.53%</strong> frente al <strong>10.44%</strong> de quienes no lo hacen; en viajes de negocio,
          la tasa pasa de <strong>8.00%</strong> (sin viajes) a <strong>24.91%</strong> (viajes frecuentes). La distancia del hogar
          al trabajo también es ligeramente mayor en quienes se van (mediana 9 vs. 7; Mann-Whitney p = 0.0024).
        </p>
        <figure>
          <img src="assets/graficos/02_p2_condiciones_laborales.png" alt="Panel de tres gráficos mostrando rotación por horas extra, frecuencia de viajes y boxplot de distancia al hogar" loading="lazy" width="3000" height="1080">
          <figcaption><strong>Figura 2.</strong> Relación de horas extra, frecuencia de viajes y distancia hogar-trabajo con la rotación de empleados.</figcaption>
        </figure>
      </section>

      <section id="p3">
        <h2>P3 · Compensación, trayectoria y correlaciones</h2>
        <p>
          Los trabajadores que abandonan la organización perciben un ingreso mensual menor (mediana 3,202 vs. 5,204),
          son más jóvenes (32 vs. 36 años), acumulan menor antigüedad (3 vs. 6 años) y en mayor proporción no cuentan
          con opciones sobre acciones (24.41% en Nivel 0 frente a 7.59% en Nivel 2).
        </p>
        <figure>
          <img src="assets/graficos/03_p3_compensacion_y_trayectoria.png" alt="Panel de cuatro gráficos: boxplots de ingreso mensual, edad y antigüedad por rotación, y barras de tasa de rotación por nivel de opciones sobre acciones" loading="lazy" width="2700" height="1900">
          <figcaption><strong>Figura 3.</strong> Distribuciones comparativas de ingreso mensual, edad y antigüedad (Mann-Whitney U), junto con la tasa de rotación por nivel de opciones sobre acciones.</figcaption>
        </figure>
        <figure>
          <img src="assets/graficos/04_p3_correlaciones_spearman.png" alt="Mapa de calor de la matriz de correlación de Spearman entre las 15 variables clave y AttritionFlag" loading="lazy" width="2400" height="1900">
          <figcaption><strong>Figura 4.</strong> Matriz de correlación de Spearman. Se observa alta colinealidad entre variables de trayectoria e ingreso (por ejemplo, <code>JobLevel</code> y <code>MonthlyIncome</code>, r<sub>s</sub> = 0.92) y asociaciones inversas moderadas con <code>AttritionFlag</code>.</figcaption>
        </figure>
      </section>

      <section id="p4">
        <h2>P4 · Satisfacción y clima laboral</h2>
        <p>
          Los cuatro indicadores de satisfacción y clima laboral muestran una relación significativa con la rotación (p &lt; 0.001).
          El cambio más brusco se produce al salir del nivel mínimo (nivel 1): en involucramiento laboral la tasa cae de
          <strong>33.73%</strong> a <strong>18.93%</strong>, y en balance vida-trabajo de <strong>31.25%</strong> a <strong>16.86%</strong>.
        </p>
        <figure>
          <img src="assets/graficos/05_p4_satisfaccion_y_clima.png" alt="Panel de cuatro gráficos de barras con tasa de rotación por nivel ordinal de involucramiento, satisfacción ambiental, satisfacción laboral y balance vida-trabajo" loading="lazy" width="2700" height="1840">
          <figcaption><strong>Figura 5.</strong> Tasa de rotación según niveles ordinales (1 a 4) de clima e involucramiento laboral frente al promedio global (16.12%).</figcaption>
        </figure>
      </section>

      <section id="pruebas">
        <h2>Resumen de pruebas estadísticas</h2>
        <p>
          Tablas generadas directamente desde <code>outputs/tablas/03_pruebas_chi_cuadrado.csv</code> y
          <code>outputs/tablas/03_comparacion_numericas.csv</code> con umbral de significancia &alpha; = 0.05.
        </p>

        <div class="table-region" tabindex="0" role="region" aria-labelledby="cap-chi">
          <table>
            <caption id="cap-chi">Tabla 1. Pruebas chi-cuadrado de independencia frente a Attrition (Top 12 por p-valor)</caption>
            <thead>
              <tr>
                <th scope="col">Variable</th>
                <th scope="col" class="num">Categorías</th>
                <th scope="col" class="num">&chi;&sup2;</th>
                <th scope="col" class="num">g.l.</th>
                <th scope="col" class="num">p-valor</th>
                <th scope="col" class="num">V de Cramér</th>
                <th scope="col">Resultado (&alpha;=0.05)</th>
              </tr>
            </thead>
            <tbody>
              {''.join(chi_rows_html)}
            </tbody>
          </table>
        </div>

        <div class="table-region" tabindex="0" role="region" aria-labelledby="cap-mw">
          <table>
            <caption id="cap-mw">Tabla 2. Comparación entre grupos (Mann-Whitney U y Spearman) para variables numéricas/ordinales (Top 12)</caption>
            <thead>
              <tr>
                <th scope="col">Variable</th>
                <th scope="col" class="num">Mediana (Sí)</th>
                <th scope="col" class="num">Mediana (No)</th>
                <th scope="col" class="num">Dif. medianas</th>
                <th scope="col" class="num">p-valor (MW)</th>
                <th scope="col" class="num">Spearman r<sub>s</sub></th>
                <th scope="col">Resultado (&alpha;=0.05)</th>
              </tr>
            </thead>
            <tbody>
              {''.join(num_rows_html)}
            </tbody>
          </table>
        </div>
      </section>

      <section id="implicaciones">
        <h2>Implicaciones prácticas y limitaciones</h2>
        <ul class="audit-list">
          <li><strong>Control de sobrecarga operativa:</strong> auditar la distribución de horas extra y viajes frecuentes en el área comercial, donde se concentra el mayor riesgo relativo.</li>
          <li><strong>Retención temprana y roles críticos:</strong> diseñar planes de acompañamiento y revisión salarial durante los primeros 3 años de antigüedad, priorizando puestos como <em>Sales Representative</em> y <em>Laboratory Technician</em>.</li>
          <li><strong>Alertas tempranas de clima:</strong> hacer seguimiento prioritario a equipos con puntajes en el nivel mínimo (nivel 1) de involucramiento, balance vida-trabajo o satisfacción ambiental.</li>
        </ul>

        <div class="method-note">
          <strong>Limitaciones metodológicas:</strong> este análisis utiliza el conjunto de datos educativo/sintético
          <em>IBM HR Analytics Employee Attrition</em> (n = {fmt_int(n_total)}; {fmt_int(n_no)} permanecen y {fmt_int(n_yes)} salen).
          Al tratarse de un corte transversal sin fechas, los hallazgos reflejan <strong>asociaciones estadísticas</strong> y no causalidad;
          adicionalmente, el ingreso mensual, el nivel jerárquico y los años de experiencia están fuertemente correlacionados entre sí,
          y las variables salariales se reportan en <strong>unidades monetarias</strong> al no confirmarse divisa en la fuente.
        </div>
      </section>
    </main>
  </div>

  <footer>
    <div class="footer-inner">
      <span>Proyecto reproducible en Python (<code>pandas</code>, <code>scipy</code>, <code>matplotlib</code>, <code>seaborn</code>).</span>
      <span><a href="https://github.com/Francodc18/analisis-rotacion-empleados">Ver repositorio en GitHub</a></span>
    </div>
  </footer>
</body>
</html>
"""

    out_html = DOCS_DIR / "index.html"
    out_html.write_text(html, encoding="utf-8")
    print(f"Sitio generado correctamente en: {out_html}")
    print(f"Gráficos copiados en {GRAFICOS_DST}: {len(pngs)}")


if __name__ == "__main__":
    main()
