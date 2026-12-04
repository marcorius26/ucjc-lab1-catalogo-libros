"""App Streamlit para explorar el catálogo de books.toscrape.com.

Lanzar con:  streamlit run app.py
"""
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

DATA_PATH = Path(__file__).parent / "data" / "processed" / "libros.csv"
SOSPECHOSAS = {"Default", "Add a comment"}
ESTRELLAS = {1: "★☆☆☆☆", 2: "★★☆☆☆", 3: "★★★☆☆", 4: "★★★★☆", 5: "★★★★★"}

st.set_page_config(page_title="Catálogo de libros", page_icon="📚", layout="wide")


@st.cache_data
def cargar_datos(ruta: Path) -> pd.DataFrame:
    return pd.read_csv(ruta)


if not DATA_PATH.exists():
    st.error(f"No se encuentra {DATA_PATH}. Ejecuta antes el notebook para generar los datos.")
    st.stop()

libros = cargar_datos(DATA_PATH)

st.title("📚 Catálogo de books.toscrape.com")
st.caption("Laboratorio 1 · Programación Avanzada y Entornos de Desarrollo para la IA · "
           "datos obtenidos por scraping de una tienda ficticia")

# ------------------------------------------------------------------ filtros
with st.sidebar:
    st.header("Filtros")
    texto = st.text_input("Buscar en el título", placeholder="p. ej. love, history…")

    ocultar_sospechosas = st.toggle("Ocultar categorías 'Default' y 'Add a comment'", value=False,
                                    help="Son categorías que parecen un error de los datos de origen.")
    opciones_cat = sorted(c for c in libros["categoria"].unique()
                          if not (ocultar_sospechosas and c in SOSPECHOSAS))
    categorias = st.multiselect("Categorías", opciones_cat, placeholder="Todas")

    pmin, pmax = float(libros["precio"].min()), float(libros["precio"].max())
    rango_precio = st.slider("Precio (£)", pmin, pmax, (pmin, pmax), step=0.5)

    rango_val = st.select_slider("Valoración (estrellas)", options=[1, 2, 3, 4, 5], value=(1, 5))

    stock_min = st.number_input("Unidades mínimas en stock", 0, int(libros["unidades_stock"].max()), 0)

filtro = (
    libros["precio"].between(*rango_precio)
    & libros["valoracion"].between(*rango_val)
    & (libros["unidades_stock"] >= stock_min)
)
if texto:
    filtro &= libros["titulo"].str.contains(texto, case=False, regex=False)
if categorias:
    filtro &= libros["categoria"].isin(categorias)
elif ocultar_sospechosas:
    filtro &= ~libros["categoria"].isin(SOSPECHOSAS)
vista = libros[filtro]

# ------------------------------------------------------------------ métricas
c1, c2, c3, c4 = st.columns(4)
c1.metric(f"Libros (de {len(libros):,})".replace(",", "."), f"{len(vista):,}".replace(",", "."))
c2.metric("Precio medio", f"£{vista['precio'].mean():.2f}" if len(vista) else "–")
c3.metric("Valoración media", f"{vista['valoracion'].mean():.2f} ★" if len(vista) else "–")
c4.metric("Unidades en stock", f"{int(vista['unidades_stock'].sum()):,}".replace(",", "."))

if vista.empty:
    st.warning("Ningún libro cumple los filtros. Prueba a ampliarlos.")
    st.stop()

# ------------------------------------------------------------------ gráficos
tab_resumen, tab_relacion, tab_tabla, tab_ficha = st.tabs(
    ["📊 Resumen", "🔍 Precio vs. valoración", "📋 Tabla", "📖 Ficha de un libro"])

with tab_resumen:
    izq, der = st.columns(2)
    with izq:
        fig = px.histogram(vista, x="precio", nbins=30, title="Distribución del precio",
                           labels={"precio": "Precio (£)"}, color_discrete_sequence=["#8c1d40"])
        fig.update_layout(yaxis_title="Nº de libros", bargap=0.05)
        st.plotly_chart(fig, width="stretch")
    with der:
        conteo = vista["valoracion"].value_counts().sort_index().rename_axis("valoracion").reset_index(name="libros")
        fig = px.bar(conteo, x="valoracion", y="libros", title="Libros por valoración",
                     labels={"valoracion": "Estrellas", "libros": "Nº de libros"},
                     color_discrete_sequence=["#d9a5b3"])
        st.plotly_chart(fig, width="stretch")

    n_top = st.slider("Nº de categorías a mostrar", 5, 30, 15)
    por_cat = (vista.groupby("categoria")
               .agg(libros=("upc", "size"), precio_medio=("precio", "mean"))
               .nlargest(n_top, "libros").sort_values("libros").reset_index())
    fig = px.bar(por_cat, x="libros", y="categoria", orientation="h", color="precio_medio",
                 color_continuous_scale="RdPu", title=f"Las {len(por_cat)} categorías con más libros",
                 labels={"libros": "Nº de libros", "categoria": "", "precio_medio": "Precio medio (£)"},
                 height=max(350, 28 * len(por_cat)))
    st.plotly_chart(fig, width="stretch")

with tab_relacion:
    fig = px.box(vista, x="valoracion", y="precio", points="all", title="Precio según la valoración",
                 labels={"valoracion": "Estrellas", "precio": "Precio (£)"}, hover_name="titulo",
                 color_discrete_sequence=["#8c1d40"])
    st.plotly_chart(fig, width="stretch")
    if len(vista) > 2:
        corr = vista["precio"].rank().corr(vista["valoracion"].rank())  # Spearman sin scipy
        st.info(f"Correlación de Spearman precio–valoración en la selección: **{corr:.3f}** "
                "(un valor cercano a 0 indica que no hay relación).")

with tab_tabla:
    orden = st.selectbox("Ordenar por", ["precio", "valoracion", "unidades_stock", "titulo"])
    descendente = st.checkbox("Orden descendente", value=True)
    tabla = vista.sort_values(orden, ascending=not descendente)[
        ["titulo", "categoria", "precio", "valoracion", "unidades_stock", "url"]]
    st.dataframe(
        tabla, width="stretch", hide_index=True,
        column_config={
            "titulo": "Título",
            "categoria": "Categoría",
            "precio": st.column_config.NumberColumn("Precio", format="£%.2f"),
            "valoracion": st.column_config.NumberColumn("Valoración", format="%d ★"),
            "unidades_stock": "Stock",
            "url": st.column_config.LinkColumn("Ficha", display_text="abrir"),
        },
    )
    st.download_button("⬇️ Descargar selección (CSV)", tabla.to_csv(index=False).encode("utf-8"),
                       file_name="libros_filtrados.csv", mime="text/csv")

with tab_ficha:
    titulo = st.selectbox("Elige un libro", sorted(vista["titulo"].unique()))
    libro = vista[vista["titulo"] == titulo].iloc[0]
    col_img, col_info = st.columns([1, 3])
    col_img.image(libro["imagen_url"], width="stretch")
    with col_info:
        st.subheader(libro["titulo"])
        st.markdown(
            f"**Categoría:** {libro['categoria']}  \n"
            f"**Precio:** £{libro['precio']:.2f}  \n"
            f"**Valoración:** {ESTRELLAS[int(libro['valoracion'])]}  \n"
            f"**Unidades en stock:** {int(libro['unidades_stock'])}  \n"
            f"**UPC:** `{libro['upc']}` · [Ver en la tienda]({libro['url']})"
        )
        if isinstance(libro["descripcion"], str):
            st.write(libro["descripcion"])
        else:
            st.caption("Este libro no tiene descripción.")
