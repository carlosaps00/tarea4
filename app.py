from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from scipy import stats
import streamlit as st

st.set_page_config(
    page_title="Esperanza de Vida (OMS) · Dashboard EDA",
    page_icon="🌍",
    layout="wide",
)
sns.set_theme(style="whitegrid")


@st.cache_data
def cargar_datos() -> pd.DataFrame:
    candidatos = [
        Path("Life Expectancy Data.csv"),
        Path(__file__).resolve().parent / "Life Expectancy Data.csv",
    ]
    ruta = next((p for p in candidatos if p.exists()), None)
    if ruta is None:
        raise FileNotFoundError(
            "No se encontró 'Life Expectancy Data.csv'. Verifica que esté en la carpeta del proyecto."
        )

    df = pd.read_csv(ruta)
    df.columns = df.columns.str.strip().str.replace(r"\s+", " ", regex=True)

    bins_le = [-np.inf, 60.0, 70.0, 78.0, np.inf]
    labels_le = [
        "Baja (<60 años)",
        "Media-baja (60-70)",
        "Media-alta (70-78)",
        "Alta (>78 años)",
    ]
    df["Categoria_Esperanza_Vida"] = pd.cut(
        df["Life expectancy"], bins=bins_le, labels=labels_le
    )
    return df


try:
    df = cargar_datos()
except FileNotFoundError as exc:
    st.error(str(exc))
    st.stop()

st.title("🌍 Esperanza de Vida en el Mundo (OMS · 2000–2015)")
st.caption(
    "Dashboard interactivo basado en el Análisis Exploratorio de Datos (EDA) del dataset "
    "*Life Expectancy (WHO)* — Curso 203008069 (UNAD)."
)

# --- Sidebar: Filtros interactivos ---
with st.sidebar:
    st.header("Filtros interactivos")

    status_opciones = sorted(df["Status"].dropna().unique().tolist())
    status_sel = st.multiselect(
        "Nivel de desarrollo (Status):",
        options=status_opciones,
        default=status_opciones,
    )

    year_min, year_max = int(df["Year"].min()), int(df["Year"].max())
    rango_anos = st.slider(
        "Rango de años:",
        min_value=year_min,
        max_value=year_max,
        value=(year_min, year_max),
    )

    le_min_val = float(np.floor(df["Life expectancy"].min()))
    le_max_val = float(np.ceil(df["Life expectancy"].max()))
    rango_le = st.slider(
        "Esperanza de vida (años):",
        min_value=le_min_val,
        max_value=le_max_val,
        value=(le_min_val, le_max_val),
        step=0.5,
    )

    incluir_nulos_le = st.checkbox(
        "Incluir registros sin dato de esperanza de vida",
        value=False,
    )

# Aplicación de filtros
df_f = df[
    (df["Year"] >= rango_anos[0]) & (df["Year"] <= rango_anos[1])
].copy()

if status_sel:
    df_f = df_f[df_f["Status"].isin(status_sel)]
else:
    df_f = df_f.iloc[0:0]

cond_le = (df_f["Life expectancy"] >= rango_le[0]) & (
    df_f["Life expectancy"] <= rango_le[1]
)
if incluir_nulos_le:
    df_f = df_f[cond_le | df_f["Life expectancy"].isna()]
else:
    df_f = df_f[cond_le]

# --- Sección 1: Exploración de datos ---
st.header("1. Exploración de datos")

serie_le = df_f["Life expectancy"].dropna()
col1, col2, col3, col4 = st.columns(4)
col1.metric("Registros filtrados", f"{len(df_f):,}")
col2.metric(
    "Esperanza de vida media",
    f"{serie_le.mean():.2f} años" if len(serie_le) > 0 else "N/A",
)
col3.metric(
    "Desviación estándar",
    f"{serie_le.std():.2f} años" if len(serie_le) > 1 else "N/A",
)
col4.metric(
    "Países representados",
    f"{df_f['Country'].nunique()}" if len(df_f) > 0 else "0",
)

cols_tabla = [
    "Country",
    "Year",
    "Status",
    "Life expectancy",
    "Categoria_Esperanza_Vida",
    "Adult Mortality",
    "Schooling",
    "GDP",
]
st.dataframe(df_f[cols_tabla], use_container_width=True, height=300)

if df_f.empty:
    st.warning("No hay registros que cumplan con los filtros seleccionados. Ajusta los controles del panel lateral.")
    st.stop()

# --- Sección 2: Visualizaciones ---
st.header("2. Visualizaciones interactivas")

tab1, tab2, tab3 = st.tabs([
    "Distribución por tramos",
    "Comparación por Status",
    "Tendencia temporal y escolaridad",
])

with tab1:
    fig, ax = plt.subplots(figsize=(8, 4))
    orden_cat = [
        "Baja (<60 años)",
        "Media-baja (60-70)",
        "Media-alta (70-78)",
        "Alta (>78 años)",
    ]
    conteos_cat = (
        df_f["Categoria_Esperanza_Vida"]
        .value_counts()
        .reindex(orden_cat, fill_value=0)
    )
    sns.barplot(x=conteos_cat.index, y=conteos_cat.values, ax=ax, palette="Blues_d")
    ax.set_title("Frecuencia de registros según rango de esperanza de vida")
    ax.set_xlabel("Tramo de esperanza de vida")
    ax.set_ylabel("Número de registros país-año")
    plt.xticks(rotation=15)
    plt.tight_layout()
    st.pyplot(fig)
    plt.close(fig)

with tab2:
    fig, ax = plt.subplots(figsize=(8, 4))
    df_box = df_f.dropna(subset=["Status", "Life expectancy"])
    if not df_box.empty:
        sns.boxplot(
            data=df_box,
            x="Status",
            y="Life expectancy",
            ax=ax,
            palette=["#DD8452", "#4C72B0"],
        )
        ax.set_title("Distribución de la esperanza de vida según nivel de desarrollo")
        ax.set_xlabel("Nivel de desarrollo (Status)")
        ax.set_ylabel("Esperanza de vida (años)")
    else:
        ax.text(0.5, 0.5, "Sin datos suficientes para mostrar", ha="center", va="center")
    plt.tight_layout()
    st.pyplot(fig)
    plt.close(fig)

with tab3:
    c_izq, c_der = st.columns(2)
    with c_izq:
        fig, ax = plt.subplots(figsize=(6, 4))
        tendencia = (
            df_f.groupby(["Year", "Status"], dropna=False)["Life expectancy"]
            .mean()
            .reset_index()
        )
        sns.lineplot(
            data=tendencia,
            x="Year",
            y="Life expectancy",
            hue="Status",
            marker="o",
            ax=ax,
        )
        ax.set_title("Evolución anual de la esperanza de vida promedio")
        ax.set_xlabel("Año")
        ax.set_ylabel("Esperanza de vida media (años)")
        plt.tight_layout()
        st.pyplot(fig)
        plt.close(fig)

    with c_der:
        fig, ax = plt.subplots(figsize=(6, 4))
        df_esc = df_f.dropna(subset=["Schooling", "Life expectancy"])
        if not df_esc.empty:
            sns.scatterplot(
                data=df_esc,
                x="Schooling",
                y="Life expectancy",
                hue="Status",
                alpha=0.55,
                ax=ax,
            )
            ax.set_title("Años de escolaridad vs. Esperanza de vida")
            ax.set_xlabel("Años promedio de escolaridad (Schooling)")
            ax.set_ylabel("Esperanza de vida (años)")
        else:
            ax.text(0.5, 0.5, "Sin datos de escolaridad en el filtro actual", ha="center", va="center")
        plt.tight_layout()
        st.pyplot(fig)
        plt.close(fig)

# --- Sección 3: Validación estadística ---
st.header("3. Validación estadística")

dev = df[df["Status"] == "Developed"]["Life expectancy"].dropna()
devg = df[df["Status"] == "Developing"]["Life expectancy"].dropna()
t_stat, p_val = stats.ttest_ind(dev, devg, equal_var=False)

m1, m2, m3 = st.columns(3)
m1.metric("Media Developed (global)", f"{dev.mean():.2f} años")
m2.metric("Media Developing (global)", f"{devg.mean():.2f} años")
m3.metric("Diferencia promedio", f"+{dev.mean() - devg.mean():.2f} años")

st.markdown(
    f"""
    **Prueba aplicada:** Prueba $t$ de Welch para muestras independientes (comparando *Developed* vs. *Developing* en el conjunto completo: estadístico $t = {t_stat:.2f}$, $p < 0.0001$).

    **Lectura en lenguaje claro:** Existe una brecha muy marcada y consistente entre ambos grupos de países. En promedio, los países clasificados como *Developed* alcanzan unos **79.2 años** de vida, frente a unos **67.1 años** en los países *Developing* —una diferencia cercana a **12 años**. Esto no significa que el rótulo de desarrollo por sí solo cause esa diferencia, sino que suele ir acompañado de mejores condiciones de salud, ingresos y acceso a educación.
    """
)

# --- Sección 4: Hallazgos y narrativa para audiencia no técnica (Componente 2) ---
st.header("4. Hallazgos y narrativa para audiencia no técnica")

st.markdown(
    """
    ### ¿Qué analicé?
    Revisé un conjunto de datos de la Organización Mundial de la Salud con **2,938 registros** de **193 países** entre los años **2000 y 2015**, enfocado en cuántos años se espera que viva una persona al nacer y en factores asociados como el nivel de desarrollo del país, los años de escolaridad, la mortalidad adulta y la situación económica.

    ### ¿Qué encontré?
    En el conjunto analizado, la esperanza de vida promedio es de **69.2 años** (con una mitad de los registros por encima de **72.1 años**). Entre 2000 y 2015 el promedio global subió de **66.8** a **71.6 años**, lo que refleja un avance general. Sin embargo, los países catalogados como *Developed* alcanzan un promedio de **79.2 años**, frente a **67.1 años** en los países *Developing*. También se observa que los países con mayor promedio de años de estudio suelen tener mayor esperanza de vida, mientras que una mayor mortalidad en adultos va de la mano con menor esperanza de vida.

    ### ¿Qué significa?
    Aunque el mundo avanzó en longevidad durante esos 16 años, persiste una brecha cercana a **12 años** entre países con distinto nivel de desarrollo. Esta diferencia no depende de una sola causa aislada: suele reflejar desigualdades acumuladas en acceso a servicios de salud, prevención de enfermedades, ingresos y oportunidades educativas.

    ### ¿Qué se recomendaría?
    Al diseñar políticas públicas, programas de cooperación o iniciativas sociales, conviene priorizar acciones integrales en los países o territorios con menor esperanza de vida: fortalecer la atención preventiva en salud para reducir la mortalidad adulta y apoyar la permanencia escolar. Al leer estos resultados, es útil tomarlos como una guía de dónde enfocar esfuerzos y recursos, complementándolos con análisis locales más detallados antes de tomar decisiones definitivas.
    """
)

st.subheader("Gráficos clave de la narrativa")
v1, v2 = st.columns(2)

with v1:
    fig, ax = plt.subplots(figsize=(6, 3.8))
    prom_status = (
        df.dropna(subset=["Status", "Life expectancy"])
        .groupby("Status")["Life expectancy"]
        .mean()
        .reindex(["Developing", "Developed"])
    )
    ax.bar(
        ["Países en desarrollo\n(Developing)", "Países desarrollados\n(Developed)"],
        prom_status.values,
        color=["#DD8452", "#4C72B0"],
    )
    ax.set_title("Promedio de años de vida según nivel de desarrollo")
    ax.set_xlabel("Grupo de países")
    ax.set_ylabel("Años de vida en promedio")
    ax.set_ylim(0, 90)
    for i, v in enumerate(prom_status.values):
        ax.text(i, v + 1.5, f"{v:.1f} años", ha="center", fontweight="bold")
    plt.tight_layout()
    st.pyplot(fig)
    plt.close(fig)

with v2:
    fig, ax = plt.subplots(figsize=(6, 3.8))
    evol_global = df.groupby("Year")["Life expectancy"].mean().dropna()
    ax.plot(
        evol_global.index,
        evol_global.values,
        marker="o",
        color="#2E7D32",
        linewidth=2,
    )
    ax.set_title("Avance del promedio mundial de años de vida (2000–2015)")
    ax.set_xlabel("Año")
    ax.set_ylabel("Años de vida en promedio")
    ax.grid(True, linestyle="--", alpha=0.5)
    plt.tight_layout()
    st.pyplot(fig)
    plt.close(fig)