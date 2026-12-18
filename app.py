"""App Streamlit para explorar el catálogo de books.toscrape.com.

Lanzar con:  streamlit run app.py
"""
from html import escape
from math import ceil
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

DATA_PATH = Path(__file__).parent / "data" / "processed" / "libros.csv"
SOSPECHOSAS = {"Default", "Add a comment"}
POR_PAGINA = 20

# Colores corporativos
MORADO = "#6e1a5e"
MORADO_CLARO = "#a5608f"
GRIS = "#8c8c8c"
FUENTE = "Verdana, Arial, Helvetica, sans-serif"

st.set_page_config(page_title="Catálogo de libros - Consulta", layout="wide")

CSS = f"""
<style>
.stApp *:not([data-testid="stIconMaterial"]):not(.material-symbols-rounded) {{
    font-family: {FUENTE} !important;
}}
.stApp {{ background: #dcdcdc; }}
[data-testid="stHeader"] {{ background: transparent; height: 0; }}
[data-testid="stToolbar"], [data-testid="stAppDeployButton"], [data-testid="stDecoration"],
#MainMenu, footer {{ display: none !important; }}

/* Contenedor central de ancho fijo */
[data-testid="stMainBlockContainer"], .block-container {{
    max-width: 980px !important;
    background: #ffffff;
    border: 1px solid #b5b5b5;
    border-top: none;
    box-shadow: 0 0 6px rgba(0, 0, 0, 0.25);
    padding: 0 22px 18px 22px !important;
    margin-top: 0;
}}
p, li, label, .stMarkdown {{ font-size: 12px; color: #333; }}
h1, h2, h3, h4 {{ font-family: {FUENTE} !important; color: {MORADO} !important; }}
a {{ color: {MORADO}; }}
a:hover {{ text-decoration: underline; }}

/* Cabecera */
.cab-sup {{
    margin: -1rem -22px 0 -22px; padding: 4px 22px; font-size: 10px; color: #555; text-align: right;
    background: #f2f2f2; border-bottom: 1px solid #d0d0d0;
}}
.cab-sup span {{ margin-left: 14px; }}
.cab-logo {{
    margin: 0 -22px; padding: 16px 22px 14px 22px;
    background: linear-gradient(to bottom, #ffffff 0%, #ececec 100%);
    border-bottom: 1px solid #cfcfcf;
}}
.cab-logo .marca {{ font-size: 26px; color: {MORADO}; letter-spacing: -1px; }}
.cab-logo .marca b {{ color: {GRIS}; font-weight: normal; }}
.cab-logo .lema {{ display: block; font-size: 11px; color: #666; margin-top: 2px; }}
.menu {{
    margin: 0 -22px; padding: 0 22px;
    background: linear-gradient(to bottom, #8a2a78 0%, {MORADO} 55%, #571349 100%);
    border-top: 1px solid #a24a90; border-bottom: 3px solid #3f0d35;
}}
.menu span {{
    display: inline-block; padding: 8px 14px; color: #fff; font-size: 11px; font-weight: bold;
    border-right: 1px solid #8f3f80;
}}
.menu span.activo {{ background: #4a1040; }}
.miga {{ font-size: 10px; color: #777; margin: 10px 0 4px 0; }}
.miga b {{ color: {MORADO}; }}
.titulo-pag {{
    font-size: 18px; color: {MORADO}; border-bottom: 1px solid #cfcfcf;
    padding-bottom: 6px; margin: 4px 0 12px 0;
}}

/* Cajas con barra de título */
.caja-tit {{
    background: linear-gradient(to bottom, #8a2a78, {MORADO}); color: #fff; font-size: 11px;
    font-weight: bold; padding: 5px 8px; border: 1px solid #571349; margin-top: 8px;
}}
.resumen {{ width: 100%; border-collapse: collapse; margin-bottom: 14px; }}
.resumen td {{
    width: 25%; border: 1px solid #c8c8c8; background: #f7f7f7; padding: 8px 10px; vertical-align: top;
}}
.resumen .et {{ font-size: 10px; color: #666; text-transform: uppercase; }}
.resumen .val {{ font-size: 20px; color: {MORADO}; font-weight: bold; }}

/* Tablas clásicas */
table.listado {{ width: 100%; border-collapse: collapse; font-size: 11px; margin: 6px 0; }}
table.listado th {{
    background: linear-gradient(to bottom, #f5f5f5, #dedede); color: #333; text-align: left;
    padding: 5px 6px; border: 1px solid #bdbdbd;
}}
table.listado td {{ padding: 4px 6px; border: 1px solid #d6d6d6; color: #333; }}
table.listado tr:nth-child(even) td {{ background: #f3edf2; }}
table.listado tr:hover td {{ background: #fff6d5; }}
table.listado td.num {{ text-align: right; white-space: nowrap; }}
.estrellas {{ color: #d49400; letter-spacing: 1px; }}
.aviso {{
    border: 1px solid #e0c36a; background: #fff8dc; color: #6b5500; padding: 8px 10px;
    font-size: 11px; margin: 8px 0;
}}
.nota, p.nota {{ font-size: 10px !important; color: #777 !important; }}

/* Pestañas */
.stTabs [role="tablist"] {{ gap: 2px !important; border-bottom: 1px solid #b5b5b5; }}
.stTabs [data-testid="stTab"] {{
    background: linear-gradient(to bottom, #fafafa, #e1e1e1); border: 1px solid #b5b5b5;
    border-bottom: none; padding: 6px 14px; margin-bottom: -1px;
}}
.stTabs [data-testid="stTab"] p {{ font-size: 11px !important; font-weight: bold; color: #555 !important; }}
.stTabs [data-testid="stTab"][aria-selected="true"] {{
    background: #ffffff; border-top: 3px solid {MORADO}; padding-top: 4px;
}}
.stTabs [data-testid="stTab"][aria-selected="true"] p {{ color: {MORADO} !important; }}
.stTabs .react-aria-SelectionIndicator {{ display: none !important; }}

/* Controles */
[data-testid="stWidgetLabel"] p, .stRadio label p, .stCheckbox label p {{ font-size: 11px !important; }}

/* Barra lateral: buscador */
[data-testid="stSidebar"] {{ background: #efefef; border-right: 1px solid #bdbdbd; }}
[data-testid="stSidebar"] label p {{ font-size: 11px; font-weight: bold; color: #444; }}
[data-testid="stSidebar"] input, [data-testid="stSidebar"] [data-testid="stTextInputRootElement"],
[data-testid="stSidebar"] [data-testid="stMultiSelect"] > div:last-child div, [data-testid="stSidebar"] [data-testid="stNumberInputContainer"],
[data-testid="stSidebar"] [data-testid="stNumberInputContainer"] button {{ background-color: #ffffff !important; }}

/* Pie */
.pie {{
    margin: 24px -22px -18px -22px; padding: 10px 22px; font-size: 10px; color: #666;
    background: #f2f2f2; border-top: 3px solid {MORADO}; text-align: center; line-height: 1.7;
}}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)


def precio_es(valor: float) -> str:
    """Formato español: 35,07 £"""
    return f"{valor:,.2f} £".replace(",", "X").replace(".", ",").replace("X", ".")


def entero_es(valor: float) -> str:
    return f"{int(valor):,}".replace(",", ".")


def estrellas(n: int) -> str:
    return f'<span class="estrellas">{"★" * n}{"☆" * (5 - n)}</span>'


def html(fragmento: str) -> None:
    st.markdown(fragmento, unsafe_allow_html=True)


def grafico(fig, alto: int = 320) -> None:
    """Estilo común para todos los gráficos: fondo blanco, rejilla gris y fuente Verdana."""
    fig.update_layout(
        template="simple_white", height=alto, font=dict(family=FUENTE, size=11, color="#333"),
        title=dict(font=dict(size=12, color=MORADO), x=0, xanchor="left"),
        margin=dict(l=10, r=10, t=40, b=10), plot_bgcolor="#ffffff", paper_bgcolor="#ffffff",
        showlegend=False,
    )
    fig.update_xaxes(showline=True, linecolor="#999", mirror=True, gridcolor="#e5e5e5", showgrid=False)
    fig.update_yaxes(showline=True, linecolor="#999", mirror=True, gridcolor="#e5e5e5", showgrid=True)
    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})


@st.cache_data
def cargar_datos(ruta: Path) -> pd.DataFrame:
    return pd.read_csv(ruta)


# ------------------------------------------------------------------ cabecera
html(
    '<div class="cab-sup"><span>Inicio</span><span>Mapa web</span><span>Ayuda</span>'
    "<span>Accesibilidad</span><span>Español</span></div>"
    '<div class="cab-logo"><span class="marca">Catálogo<b>Libros</b></span>'
    '<span class="lema">Servicio de consulta del catálogo de books.toscrape.com</span></div>'
    '<div class="menu"><span>Inicio</span><span class="activo">Consulta de libros</span>'
    "<span>Estadísticas</span><span>Información</span></div>"
    '<div class="miga">Está usted en: Inicio &gt; <b>Consulta de libros</b></div>'
    '<div class="titulo-pag">Consulta del catálogo de libros</div>'
)

if not DATA_PATH.exists():
    html(f'<div class="aviso">No se encuentra el fichero de datos ({escape(str(DATA_PATH))}). '
         "Ejecute antes el notebook para generarlo.</div>")
    st.stop()

libros = cargar_datos(DATA_PATH)

# ------------------------------------------------------------------ buscador (barra lateral)
with st.sidebar:
    html('<div class="caja-tit">Buscador de libros</div>')
    texto = st.text_input("Título contiene", placeholder="p. ej. love, history…")

    ocultar_sospechosas = st.checkbox("Excluir categorías 'Default' y 'Add a comment'", value=False,
                                      help="Son categorías que parecen un error de los datos de origen.")
    opciones_cat = sorted(c for c in libros["categoria"].unique()
                          if not (ocultar_sospechosas and c in SOSPECHOSAS))
    categorias = st.multiselect("Categorías", opciones_cat, placeholder="Todas")

    pmin, pmax = float(libros["precio"].min()), float(libros["precio"].max())
    rango_precio = st.slider("Precio (£)", pmin, pmax, (pmin, pmax), step=0.5)

    rango_val = st.select_slider("Valoración (estrellas)", options=[1, 2, 3, 4, 5], value=(1, 5))

    stock_min = st.number_input("Unidades mínimas en stock", 0, int(libros["unidades_stock"].max()), 0)

    html('<p class="nota">Los resultados se actualizan automáticamente al modificar los criterios.</p>')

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

# ------------------------------------------------------------------ resumen
hay_datos = not vista.empty
precio_medio = precio_es(vista["precio"].mean()) if hay_datos else "-"
valoracion_media = f"{vista['valoracion'].mean():.2f}".replace(".", ",") if hay_datos else "-"
html(
    '<div class="caja-tit">Resumen de la consulta</div><table class="resumen"><tr>'
    f'<td><div class="et">Libros encontrados</div><div class="val">{entero_es(len(vista))}</div>'
    f'<div class="nota">de {entero_es(len(libros))} en el catálogo</div></td>'
    f'<td><div class="et">Precio medio</div><div class="val">{precio_medio}</div></td>'
    f'<td><div class="et">Valoración media</div><div class="val">{valoracion_media}</div>'
    '<div class="nota">sobre 5 estrellas</div></td>'
    f'<td><div class="et">Unidades en stock</div><div class="val">{entero_es(vista["unidades_stock"].sum())}</div></td>'
    "</tr></table>"
)
if not hay_datos:
    html('<div class="aviso"><b>Atención:</b> ningún libro cumple los criterios de búsqueda. '
         "Pruebe a ampliar los filtros.</div>")
    st.stop()

# ------------------------------------------------------------------ pestañas
tab_listado, tab_estad, tab_relacion, tab_ficha = st.tabs(
    ["Listado de libros", "Estadísticas", "Precio y valoración", "Ficha del libro"])

with tab_listado:
    c1, c2, c3 = st.columns([2, 1.3, 1])
    campos = {"Precio": "precio", "Valoración": "valoracion", "Stock": "unidades_stock", "Título": "titulo"}
    orden = c1.selectbox("Ordenar por", list(campos))
    sentido = c2.radio("Sentido", ["Descendente", "Ascendente"], horizontal=True)
    tabla = vista.sort_values(campos[orden], ascending=sentido == "Ascendente")

    paginas = max(1, ceil(len(tabla) / POR_PAGINA))
    pagina = c3.number_input(f"Página (de {paginas})", 1, paginas, 1)
    trozo = tabla.iloc[(pagina - 1) * POR_PAGINA: pagina * POR_PAGINA]

    filas = "".join(
        f"<tr><td>{escape(r.titulo)}</td><td>{escape(r.categoria)}</td>"
        f'<td class="num">{precio_es(r.precio)}</td><td>{estrellas(int(r.valoracion))}</td>'
        f'<td class="num">{int(r.unidades_stock)}</td>'
        f'<td><a href="{escape(r.url)}" target="_blank">Ver ficha</a></td></tr>'
        for r in trozo.itertuples()
    )
    html(
        '<table class="listado"><tr><th>Título</th><th>Categoría</th><th>Precio</th>'
        f"<th>Valoración</th><th>Stock</th><th></th></tr>{filas}</table>"
        f'<p class="nota">Mostrando resultados {(pagina - 1) * POR_PAGINA + 1} a '
        f"{min(pagina * POR_PAGINA, len(tabla))} de {len(tabla)}.</p>"
    )
    st.download_button("Descargar resultados (CSV)",
                       tabla[["titulo", "categoria", "precio", "valoracion", "unidades_stock", "url"]]
                       .to_csv(index=False).encode("utf-8"),
                       file_name="libros_filtrados.csv", mime="text/csv")

with tab_estad:
    izq, der = st.columns(2)
    with izq:
        fig = px.histogram(vista, x="precio", nbins=25, title="Distribución del precio",
                           labels={"precio": "Precio (£)"}, color_discrete_sequence=[MORADO])
        fig.update_traces(marker_line_color="#ffffff", marker_line_width=1)
        fig.update_layout(yaxis_title="Nº de libros")
        grafico(fig)
    with der:
        conteo = vista["valoracion"].value_counts().sort_index().rename_axis("valoracion").reset_index(name="libros")
        fig = px.bar(conteo, x="valoracion", y="libros", title="Libros por valoración",
                     labels={"valoracion": "Estrellas", "libros": "Nº de libros"},
                     color_discrete_sequence=[MORADO_CLARO], text="libros")
        fig.update_traces(textposition="outside")
        grafico(fig)

    n_top = st.slider("Nº de categorías a mostrar", 5, 30, 15)
    por_cat = (vista.groupby("categoria")
               .agg(libros=("upc", "size"), precio_medio=("precio", "mean"))
               .nlargest(n_top, "libros").sort_values("libros").reset_index())
    por_cat["tipo"] = por_cat["categoria"].map(lambda c: "sospechosa" if c in SOSPECHOSAS else "normal")
    fig = px.bar(por_cat, x="libros", y="categoria", orientation="h", color="tipo",
                 color_discrete_map={"normal": MORADO, "sospechosa": "#e08a00"},
                 title=f"Las {len(por_cat)} categorías con más libros", text="libros",
                 labels={"libros": "Nº de libros", "categoria": ""})
    grafico(fig, alto=max(320, 24 * len(por_cat)))
    html('<p class="nota">En naranja, las categorías que parecen un error de los datos de origen.</p>')

with tab_relacion:
    fig = px.box(vista, x="valoracion", y="precio", points="all", title="Precio según la valoración",
                 labels={"valoracion": "Estrellas", "precio": "Precio (£)"}, hover_name="titulo",
                 color_discrete_sequence=[MORADO])
    grafico(fig, alto=380)
    if len(vista) > 2:
        corr = vista["precio"].rank().corr(vista["valoracion"].rank())  # Spearman sin scipy
        corr_txt = f"{corr:.3f}".replace(".", ",")
        html('<div class="aviso">Correlación de Spearman precio-valoración en la selección: '
             f"<b>{corr_txt}</b> (un valor cercano a 0 indica que no hay relación).</div>")

with tab_ficha:
    titulo = st.selectbox("Seleccione un libro", sorted(vista["titulo"].unique()))
    libro = vista[vista["titulo"] == titulo].iloc[0]
    col_img, col_info = st.columns([1, 3])
    col_img.image(libro["imagen_url"], width="stretch")
    with col_info:
        html(
            f'<div class="titulo-pag">{escape(libro["titulo"])}</div>'
            '<table class="listado">'
            f'<tr><th style="width:30%">Categoría</th><td>{escape(libro["categoria"])}</td></tr>'
            f'<tr><th>Precio</th><td>{precio_es(libro["precio"])}</td></tr>'
            f'<tr><th>Valoración</th><td>{estrellas(int(libro["valoracion"]))}</td></tr>'
            f'<tr><th>Unidades en stock</th><td>{int(libro["unidades_stock"])}</td></tr>'
            f'<tr><th>UPC</th><td>{escape(libro["upc"])}</td></tr>'
            f'<tr><th>Enlace</th><td><a href="{escape(libro["url"])}" target="_blank">Ver en la tienda</a></td></tr>'
            "</table>"
        )
        html('<div class="caja-tit">Descripción</div>')
        if isinstance(libro["descripcion"], str):
            st.write(libro["descripcion"])
        else:
            html('<p class="nota">Este libro no tiene descripción.</p>')

# ------------------------------------------------------------------ pie
html(
    '<div class="pie">Aviso legal &nbsp;|&nbsp; Política de privacidad &nbsp;|&nbsp; Accesibilidad '
    "&nbsp;|&nbsp; Mapa web<br>Laboratorio 1 - Programación Avanzada y Entornos de Desarrollo para la IA"
    " &nbsp;·&nbsp; Datos: books.toscrape.com<br>Esta web se visualiza mejor con una resolución de "
    "1024x768 o superior</div>"
)
