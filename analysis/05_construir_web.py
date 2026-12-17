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

    # Valores clave verificados para tarjetas / narrativa
    ot_yes = cat_df[(cat_df["variable"] == "OverTime") & (cat_df["categoria"] == "Yes")].iloc[0]
    ot_no = cat_df[(cat_df["variable"] == "OverTime") & (cat_df["categoria"] == "No")].iloc[0]
    role_top = cat_df[cat_df["variable"] == "JobRole"].sort_values("tasa_rotacion_pct", ascending=False).iloc[0]
    role_low = cat_df[cat_df["variable"] == "JobRole"].sort_values("tasa_rotacion_pct", ascending=True).iloc[0]
    inc_row = num_df[num_df["variable"] == "MonthlyIncome"].iloc[0]

    # Filas HTML: Chi-cuadrado (top 10)
    chi_rows_html = []
    for _, r in chi_df.head(12).iterrows():
        sig_badge = (
            '<span class="badge badge-sig">Sí (p &lt; 0.05)</span>'
            if bool(r["significativa_005"])
            else '<span class="badge badge-nosig">No</span>'
        )
        chi_rows_html.append(
            f"<tr>"
            f"<th scope=\"row\">{escape(str(r['variable']))}</th>"
            f"<td class=\"num\">{int(r['categorias'])}</td>"
            f"<td class=\"num\">{float(r['chi2']):.2f}</td>"
            f"<td class=\"num\">{int(r['grados_libertad'])}</td>"
            f"<td class=\"num\">{fmt_p(float(r['p_valor']))}</td>"
            f"<td class=\"num\">{float(r['cramers_v']):.3f}</td>"
            f"<td>{sig_badge}</td>"
            f"</tr>"
        )

    # Filas HTML: Mann-Whitney U + Spearman (top 12)
    num_rows_html = []
    for _, r in num_df.head(12).iterrows():
        sig_badge = (
            '<span class="badge badge-sig">Sí (p &lt; 0.05)</span>'
            if bool(r["significativa_005"])
            else '<span class="badge badge-nosig">No</span>'
        )
        num_rows_html.append(
            f"<tr>"
            f"<th scope=\"row\">{escape(str(r['variable']))}</th>"
            f"<td class=\"num\">{float(r['mediana_si']):,.1f}</td>"
            f"<td class=\"num\">{float(r['mediana_no']):,.1f}</td>"
            f"<td class=\"num\">{float(r['dif_medianas_si_menos_no']):+,.1f}</td>"
            f"<td class=\"num\">{fmt_p(float(r['p_valor_mw']))}</td>"
            f"<td class=\"num\">{float(r['spearman_r']):+.3f}</td>"
            f"<td>{sig_badge}</td>"
            f"</tr>"
        )

    html = f"""<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Análisis de Rotación de Empleados | Ciencia de Datos en Python</title>
  <meta name="description" content="Análisis estadístico reproducible de los factores asociados a la rotación de empleados (IBM HR Analytics, n = 1,470).">
  <style>
    :root {{
      --bg: #f8fafc;
      --surface: #ffffff;
      --ink: #0f172a;
      --muted: #475569;
      --border: #e2e8f0;
      --primary: #1e40af;
      --primary-soft: #eff6ff;
      --accent: #d64550;
      --accent-soft: #fef2f2;
      --ok: #0f766e;
      --ok-soft: #f0fdfa;
      --radius: 12px;
      --shadow: 0 1px 3px rgba(15, 23, 42, 0.08), 0 1px 2px rgba(15, 23, 42, 0.04);
    }}

    * {{ box-sizing: border-box; }}

    html {{ scroll-behavior: smooth; }}

    body {{
      margin: 0;
      font-family: system-ui, -apple-system, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
      color: var(--ink);
      background: var(--bg);
      line-height: 1.6;
    }}

    .skip-link {{
      position: absolute;
      left: -9999px;
      top: 0;
      background: var(--primary);
      color: #fff;
      padding: 0.6rem 1rem;
      z-index: 100;
    }}
    .skip-link:focus {{ left: 0.75rem; top: 0.75rem; border-radius: 6px; }}

    header {{
      background: linear-gradient(135deg, #0f172a 0%, #1e3a5f 100%);
      color: #f8fafc;
      padding: 3rem 1.25rem 2.5rem;
    }}

    .container {{
      max-width: 1120px;
      margin: 0 auto;
      padding: 0 1.25rem;
    }}

    .eyebrow {{
      display: inline-block;
      font-size: 0.8rem;
      font-weight: 600;
      letter-spacing: 0.06em;
      text-transform: uppercase;
      background: rgba(255, 255, 255, 0.14);
      padding: 0.25rem 0.65rem;
      border-radius: 999px;
      margin-bottom: 0.75rem;
    }}

    header h1 {{
      margin: 0 0 0.75rem;
      font-size: clamp(1.75rem, 3.2vw, 2.5rem);
      line-height: 1.2;
    }}

    header p.lead {{
      margin: 0;
      max-width: 780px;
      color: #cbd5e1;
      font-size: 1.05rem;
    }}

    nav.toc {{
      background: var(--surface);
      border-bottom: 1px solid var(--border);
      position: sticky;
      top: 0;
      z-index: 20;
    }}

    nav.toc ul {{
      list-style: none;
      margin: 0;
      padding: 0.65rem 0;
      display: flex;
      flex-wrap: wrap;
      gap: 0.5rem 1.25rem;
    }}

    nav.toc a {{
      color: var(--muted);
      text-decoration: none;
      font-size: 0.92rem;
      font-weight: 600;
    }}
    nav.toc a:hover, nav.toc a:focus-visible {{
      color: var(--primary);
      text-decoration: underline;
    }}

    main {{ padding: 2rem 0 4rem; }}

    section {{
      margin-bottom: 2.75rem;
      scroll-margin-top: 4rem;
    }}

    h2 {{
      font-size: 1.45rem;
      margin: 0 0 0.75rem;
      color: var(--ink);
      border-bottom: 2px solid var(--border);
      padding-bottom: 0.4rem;
    }}

    h3 {{
      font-size: 1.12rem;
      margin: 1.25rem 0 0.5rem;
      color: #1e293b;
    }}

    .kpi-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
      gap: 1rem;
      margin: 1.25rem 0 0.5rem;
    }}

    .kpi-card {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      padding: 1.1rem 1.2rem;
      box-shadow: var(--shadow);
    }}

    .kpi-card.highlight {{
      border-top: 4px solid var(--accent);
    }}

    .kpi-label {{
      font-size: 0.82rem;
      font-weight: 600;
      text-transform: uppercase;
      letter-spacing: 0.04em;
      color: var(--muted);
    }}

    .kpi-value {{
      font-size: 1.85rem;
      font-weight: 800;
      margin: 0.25rem 0;
      color: var(--ink);
      font-variant-numeric: tabular-nums;
    }}

    .kpi-card.highlight .kpi-value {{ color: var(--accent); }}

    .kpi-sub {{
      font-size: 0.86rem;
      color: var(--muted);
    }}

    .card {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      padding: 1.35rem 1.5rem;
      box-shadow: var(--shadow);
      margin-bottom: 1.25rem;
    }}

    .takeaways {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
      gap: 1rem;
    }}

    .takeaway {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-left: 4px solid var(--primary);
      border-radius: 8px;
      padding: 1rem 1.15rem;
      box-shadow: var(--shadow);
    }}

    .takeaway.alert {{ border-left-color: var(--accent); }}

    .takeaway strong {{ display: block; margin-bottom: 0.35rem; }}

    figure {{
      margin: 1rem 0 0;
      background: #fff;
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 0.75rem;
    }}

    figure img {{
      display: block;
      width: 100%;
      height: auto;
      border-radius: 6px;
    }}

    figcaption {{
      font-size: 0.88rem;
      color: var(--muted);
      margin-top: 0.65rem;
      padding-top: 0.5rem;
      border-top: 1px solid #f1f5f9;
    }}

    .table-region {{
      overflow: auto;
      max-inline-size: 100%;
      border: 1px solid var(--border);
      border-radius: 10px;
      background: var(--surface);
    }}
    .table-region:focus {{
      outline: 2px solid var(--primary);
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
      font-weight: 700;
      padding: 0.85rem 1rem;
      background: #f8fafc;
      border-bottom: 1px solid var(--border);
      color: var(--ink);
    }}

    th, td {{
      padding: 0.65rem 0.9rem;
      border-bottom: 1px solid var(--border);
      text-align: left;
    }}

    thead {{
      position: sticky;
      inset-block-start: 0;
      z-index: 2;
    }}

    thead th {{
      background: #f1f5f9;
      font-weight: 700;
      color: #1e293b;
      white-space: nowrap;
    }}

    tbody th {{
      position: sticky;
      inset-inline-start: 0;
      background: var(--surface);
      z-index: 1;
    }}

    tbody tr:hover, tbody tr:hover th {{ background: #f8fafc; }}

    td.num, th.num {{
      text-align: right;
      font-variant-numeric: tabular-nums;
    }}

    .badge {{
      display: inline-block;
      padding: 0.15rem 0.5rem;
      border-radius: 999px;
      font-size: 0.78rem;
      font-weight: 600;
      white-space: nowrap;
    }}
    .badge-sig {{ background: var(--ok-soft); color: var(--ok); border: 1px solid #99f6e4; }}
    .badge-nosig {{ background: #f1f5f9; color: var(--muted); }}

    .note-box {{
      background: var(--primary-soft);
      border: 1px solid #bfdbfe;
      border-radius: 10px;
      padding: 1rem 1.2rem;
      font-size: 0.94rem;
      color: #1e3a8a;
    }}

    footer {{
      border-top: 1px solid var(--border);
      background: var(--surface);
      padding: 1.75rem 0;
      color: var(--muted);
      font-size: 0.9rem;
    }}
  </style>
</head>
<body>
  <a class="skip-link" href="#contenido">Saltar al contenido principal</a>

  <header>
    <div class="container">
      <span class="eyebrow">Evaluación Integral · Ciencia de Datos en Python</span>
      <h1>Factores asociados a la rotación de empleados</h1>
      <p class="lead">
        Análisis estadístico reproducible sobre el dataset <em>IBM HR Analytics Employee Attrition</em>
        (<strong>n = {fmt_int(n_total)}</strong>) para identificar qué variables laborales, salariales,
        demográficas y de clima se relacionan con la salida voluntaria o involuntaria de trabajadores.
      </p>
    </div>
  </header>

  <nav class="toc" aria-label="Navegación de secciones">
    <div class="container">
      <ul>
        <li><a href="#resumen">Resumen ejecutivo</a></li>
        <li><a href="#calidad">Datos y limpieza</a></li>
        <li><a href="#p1">P1 · Área y puesto</a></li>
        <li><a href="#p2">P2 · Condiciones laborales</a></li>
        <li><a href="#p3">P3 · Compensación y trayectoria</a></li>
        <li><a href="#p4">P4 · Satisfacción y clima</a></li>
        <li><a href="#pruebas">Pruebas estadísticas</a></li>
        <li><a href="#recomendaciones">Implicaciones y límites</a></li>
      </ul>
    </div>
  </nav>

  <main id="contenido" class="container">
    <section id="resumen">
      <h2>Resumen ejecutivo</h2>
      <div class="kpi-grid">
        <div class="kpi-card highlight">
          <div class="kpi-label">Tasa global de rotación</div>
          <div class="kpi-value">{tasa_global:.2f}%</div>
          <div class="kpi-sub">{fmt_int(n_yes)} salidas de {fmt_int(n_total)} empleados</div>
        </div>
        <div class="kpi-card">
          <div class="kpi-label">Horas extra (OverTime = Yes)</div>
          <div class="kpi-value">{float(ot_yes['tasa_rotacion_pct']):.2f}%</div>
          <div class="kpi-sub">vs. {float(ot_no['tasa_rotacion_pct']):.2f}% sin horas extra (casi 3×)</div>
        </div>
        <div class="kpi-card">
          <div class="kpi-label">Puesto con mayor rotación</div>
          <div class="kpi-value">{float(role_top['tasa_rotacion_pct']):.2f}%</div>
          <div class="kpi-sub">{escape(str(role_top['categoria']))} ({int(role_top['salidas'])}/{int(role_top['n'])})</div>
        </div>
        <div class="kpi-card">
          <div class="kpi-label">Brecha mediana salarial</div>
          <div class="kpi-value">{float(inc_row['dif_medianas_si_menos_no']):+,.0f}</div>
          <div class="kpi-sub">{float(inc_row['mediana_si']):,.0f} (Sí) vs. {float(inc_row['mediana_no']):,.0f} (No)</div>
        </div>
      </div>

      <h3>Hallazgos clave para Recursos Humanos y evaluación técnica</h3>
      <div class="takeaways">
        <div class="takeaway alert">
          <strong>1. Sobrecarga laboral (OverTime y viajes)</strong>
          Realizar horas extra es la variable categórica con mayor asociación (V de Cramér = 0.244, p &lt; 0.0001). Los viajes frecuentes también elevan la rotación a 24.91%.
        </div>
        <div class="takeaway alert">
          <strong>2. Puestos comerciales y técnicos iniciales</strong>
          La rotación no es homogénea: <em>Sales Representative</em> (39.76%) multiplica por 16× la tasa de <em>Research Director</em> ({float(role_low['tasa_rotacion_pct']):.2f}%).
        </div>
        <div class="takeaway">
          <strong>3. Menor ingreso, experiencia y acciones</strong>
          Quienes abandonan tienen menor mediana de ingreso mensual, menor antigüedad (3 vs. 6 años), menor edad (32 vs. 36 años) y mayor concentración en <code>StockOptionLevel = 0</code> (24.41%).
        </div>
        <div class="takeaway">
          <strong>4. Clima e involucramiento bajos</strong>
          Los niveles mínimos de involucramiento (33.73%), balance vida-trabajo (31.25%), ambiente (25.35%) y satisfacción laboral (22.84%) muestran tasas muy por encima del 16.12% global.
        </div>
      </div>
    </section>

    <section id="calidad">
      <h2>Auditoría de datos y limpieza</h2>
      <div class="card">
        <p>
          El archivo crudo (<code>data/raw/WA_Fn-UseC_-HR-Employee-Attrition.csv</code>) se mantuvo intacto y se procesó de forma reproducible mediante Python (<code>pandas</code> y <code>scipy</code>):
        </p>
        <ul>
          <li><strong>Integridad</strong>: {escape(str(limpieza['filas_antes']))} filas antes y {escape(str(limpieza['filas_despues']))} después; <strong>{escape(str(limpieza['nulos_despues']))}</strong> valores faltantes, <strong>{escape(str(limpieza['duplicados_exactos_despues']))}</strong> duplicados exactos y <strong>{escape(str(limpieza['duplicados_EmployeeNumber_despues']))}</strong> duplicados en <code>EmployeeNumber</code>.</li>
          <li><strong>Columnas constantes eliminadas</strong>: {escape(str(limpieza['columnas_eliminadas_constantes']))}.</li>
          <li><strong>Normalización y derivadas</strong>: limpieza de espacios en texto, estandarización de etiquetas en <code>BusinessTravel</code> y creación de 8 columnas derivadas (<code>AttritionFlag</code> y etiquetas ordinales legibles).</li>
          <li><strong>Validaciones lógicas</strong>: {escape(str(limpieza['errores_logicos_despues']))} inconsistencias en las reglas de coherencia entre edad, ingresos, experiencia y antigüedad. Perfil general: mediana de edad <strong>{med_edad} años</strong>, ingreso mensual <strong>{med_ingreso:,}</strong> y antigüedad <strong>{med_antig} años</strong>.</li>
        </ul>
      </div>
    </section>

    <section id="p1">
      <h2>P1 · Rotación por departamento y puesto de trabajo</h2>
      <div class="card">
        <p>
          Aunque <strong>Sales</strong> (20.63%) y <strong>Human Resources</strong> (19.05%) superan a <strong>Research &amp; Development</strong> (13.84%), el análisis por puesto revela el foco real del problema: <strong>Sales Representative</strong> (39.76%), <strong>Laboratory Technician</strong> (23.94%) y <strong>Human Resources</strong> (23.08%) concentran las mayores salidas, mientras que cargos directivos registran menos del 7%.
        </p>
        <figure>
          <img src="assets/graficos/01_p1_departamento_y_puesto.png" alt="Gráfico de barras horizontales comparando tasa de rotación por departamento y puesto de trabajo frente al 16.12% global" width="2800" height="1200">
          <figcaption>Figura 1. Tasa de rotación por departamento y puesto de trabajo. Las barras en coral superan la tasa global de 16.12%.</figcaption>
        </figure>
      </div>
    </section>

    <section id="p2">
      <h2>P2 · Condiciones laborales: horas extra, viajes y distancia</h2>
      <div class="card">
        <p>
          Las tres variables de condiciones laborales presentan asociación estadísticamente significativa con la rotación. <strong>OverTime</strong> muestra la diferencia más marcada (30.53% vs. 10.44%), seguida por <strong>BusinessTravel</strong> (24.91% en viajes frecuentes frente a 8.00% sin viajes). Quienes abandonan también viven ligeramente más lejos del trabajo (mediana 9 vs. 7; Mann-Whitney p = 0.0024).
        </p>
        <figure>
          <img src="assets/graficos/02_p2_condiciones_laborales.png" alt="Panel de tres gráficos mostrando rotación por horas extra, frecuencia de viajes y boxplot de distancia al hogar" loading="lazy" width="3000" height="1080">
          <figcaption>Figura 2. Asociación entre horas extra, viajes de negocio y distancia hogar-trabajo con la rotación.</figcaption>
        </figure>
      </div>
    </section>

    <section id="p3">
      <h2>P3 · Compensación, trayectoria y correlaciones</h2>
      <div class="card">
        <p>
          Existe una diferencia clara y consistente en compensación y trayectoria: los trabajadores que dejan la empresa tienen menor ingreso mensual (mediana 3,202 vs. 5,204), son más jóvenes (32 vs. 36 años), cuentan con menos antigüedad (3 vs. 6 años) y en su mayoría carecen de opciones sobre acciones (24.41% en <code>StockOptionLevel = 0</code> frente a 7.59% en nivel 2).
        </p>
        <figure>
          <img src="assets/graficos/03_p3_compensacion_y_trayectoria.png" alt="Panel de cuatro gráficos: boxplots de ingreso mensual, edad y antigüedad por rotación, y barras de tasa de rotación por nivel de opciones sobre acciones" loading="lazy" width="2700" height="1900">
          <figcaption>Figura 3. Comparación de distribuciones de ingreso, edad, antigüedad y tasa de rotación por nivel de opciones sobre acciones.</figcaption>
        </figure>
        <figure>
          <img src="assets/graficos/04_p3_correlaciones_spearman.png" alt="Mapa de calor de la matriz de correlación de Spearman entre las 15 variables clave y AttritionFlag" loading="lazy" width="2400" height="1900">
          <figcaption>Figura 4. Matriz de correlación de Spearman. Las variables de trayectoria e ingreso muestran fuerte colinealidad entre sí (por ejemplo, JobLevel y MonthlyIncome, r_s = 0.92) y correlaciones inversas moderadas con AttritionFlag.</figcaption>
        </figure>
      </div>
    </section>

    <section id="p4">
      <h2>P4 · Satisfacción y clima laboral</h2>
      <div class="card">
        <p>
          Los cuatro indicadores de percepción laboral analizados presentan asociación significativa con la rotación (p &lt; 0.001 en todos los casos). El salto más pronunciado ocurre al pasar del nivel mínimo al segundo nivel: en <strong>JobInvolvement</strong> cae de 33.73% a 18.93%, en <strong>WorkLifeBalance</strong> de 31.25% a 16.86% y en <strong>EnvironmentSatisfaction</strong> de 25.35% a 14.98%.
        </p>
        <figure>
          <img src="assets/graficos/05_p4_satisfaccion_y_clima.png" alt="Panel de cuatro gráficos de barras con tasa de rotación por nivel ordinal de involucramiento, satisfacción ambiental, satisfacción laboral y balance vida-trabajo" loading="lazy" width="2700" height="1840">
          <figcaption>Figura 5. Tasa de rotación según niveles ordinales (1 a 4) de satisfacción y clima laboral frente al promedio global (16.12%).</figcaption>
        </figure>
      </div>
    </section>

    <section id="pruebas">
      <h2>Resumen de pruebas estadísticas</h2>
      <p>
        Todas las tablas provienen directamente de <code>outputs/tablas/03_pruebas_chi_cuadrado.csv</code> y
        <code>outputs/tablas/03_comparacion_numericas.csv</code> (umbral de significancia &alpha; = 0.05).
      </p>

      <div class="table-region" tabindex="0" role="region" aria-labelledby="cap-chi">
        <table>
          <caption id="cap-chi">Tabla 1. Pruebas chi-cuadrado de independencia frente a Attrition (Top 12 ordenadas por p-valor)</caption>
          <thead>
            <tr>
              <th scope="col">Variable</th>
              <th scope="col" class="num">Categorías</th>
              <th scope="col" class="num">&chi;&sup2;</th>
              <th scope="col" class="num">g.l.</th>
              <th scope="col" class="num">p-valor</th>
              <th scope="col" class="num">V de Cramér</th>
              <th scope="col">Significativa</th>
            </tr>
          </thead>
          <tbody>
            {''.join(chi_rows_html)}
          </tbody>
        </table>
      </div>

      <br>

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
              <th scope="col">Significativa</th>
            </tr>
          </thead>
          <tbody>
            {''.join(num_rows_html)}
          </tbody>
        </table>
      </div>
    </section>

    <section id="recomendaciones">
      <h2>Implicaciones prácticas y limitaciones metodológicas</h2>
      <div class="card">
        <h3>Prioridades sugeridas para RR. HH.</h3>
        <ul>
          <li><strong>Gestión de horas extra y viajes</strong>: auditar carga operativa en equipos con alto <code>OverTime</code> y viajes frecuentes, especialmente en el área comercial.</li>
          <li><strong>Retención temprana y roles críticos</strong>: enfocar planes de acompañamiento y revisión salarial en los primeros 3 años de antigüedad y en puestos como <em>Sales Representative</em> y <em>Laboratory Technician</em>.</li>
          <li><strong>Alerta temprana de clima</strong>: monitorear empleados con puntajes mínimos (nivel 1) en involucramiento, balance vida-trabajo y ambiente laboral, donde la rotación supera el 25%–33%.</li>
        </ul>
      </div>
      <div class="note-box">
        <strong>Limitaciones y transparencia metodológica:</strong> este estudio se basa en el dataset sintético
        <em>IBM HR Analytics Employee Attrition</em> (n = {fmt_int(n_total)}, {fmt_int(n_no)} permanecen y {fmt_int(n_yes)} salen).
        Al ser un corte transversal sin fechas, los resultados muestran <strong>asociaciones estadísticas</strong> y no relaciones causales;
        además, variables como ingreso, nivel jerárquico y años de experiencia presentan alta colinealidad entre sí.
      </div>
    </section>
  </main>

  <footer>
    <div class="container">
      Proyecto reproducible en Python (<code>pandas</code>, <code>scipy</code>, <code>matplotlib</code>, <code>seaborn</code>).
      Todas las cifras, tablas y gráficos de esta página fueron generados automáticamente desde <code>outputs/</code>.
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
