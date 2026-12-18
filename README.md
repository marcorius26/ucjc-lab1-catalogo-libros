<img src="https://iddigitalschool.com/wp-content/uploads/2024/03/UCJC-Horizontal_Granate.png" alt="Universidad Camilo José Cela" width="300">

# Laboratorio 1 · Catálogo de libros

Programación Avanzada y Entornos de Desarrollo para la IA · Tema 1 · Marcos Sánchez

Scraping de la tienda ficticia [books.toscrape.com](https://books.toscrape.com), procesamiento y análisis de los datos con pandas, y una app interactiva con Streamlit para explorarlos.

## Estructura

```
├── lab1_catalogo_libros.ipynb   # notebook ejecutado: scraping, procesamiento, análisis y reflexión
├── app.py                       # app de Streamlit (generada desde el notebook con %%writefile)
├── .streamlit/config.toml       # tema de la app (colores, fuente, bordes)
├── requirements.txt             # dependencias
├── data/
│   ├── raw/libros_raw.csv       # datos crudos tal como salen del scraping
│   └── processed/libros.csv     # datos limpios que lee la app
└── README.md
```

## Datos

- 1000 libros de las 50 categorías de la tienda, recorriendo todas las páginas de cada categoría.
- Del listado: título, categoría, precio, valoración (1-5) y disponibilidad.
- De la ficha de cada libro (reto): UPC, unidades en stock, nº de reseñas, impuestos y descripción.
- Scraping responsable: `User-Agent` identificativo, pausa de 0,2 s entre peticiones y caché en `data/raw/` para no repetir la descarga.

## Instalación

Con [uv](https://docs.astral.sh/uv/):

```bash
uv venv .venv --python 3.12
uv pip install -r requirements.txt
```

O con `venv` y `pip`:

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# Linux / macOS
source .venv/bin/activate
pip install -r requirements.txt
```

## Uso

Ejecutar el notebook (si `data/raw/libros_raw.csv` existe, no se repite el scraping; para forzarlo, pon `FORZAR_SCRAPING = True`):

```bash
jupyter nbconvert --to notebook --execute --inplace lab1_catalogo_libros.ipynb
```

Lanzar la app:

```bash
streamlit run app.py
```

Se abre en http://localhost:8501. La app tiene un diseño de portal web clásico (ancho fijo, cabecera con menú, ruta de navegación, cajas con barra de título y tablas con filas alternas) y permite:

- Buscar desde el panel lateral por texto en el título, categorías, rango de precio, valoración y stock mínimo, y excluir las categorías sospechosas (`Default`, `Add a comment`).
- Ver un resumen de la consulta (nº de libros, precio medio, valoración media, stock total).
- Consultar el listado de libros, ordenable y paginado, con enlace a cada ficha y descarga del resultado en CSV.
- Gráficos interactivos (Plotly): distribución del precio, libros por valoración, categorías con más libros y precio frente a valoración.
- Ver la ficha de un libro con su portada, sus datos y la descripción.

## Principales conclusiones

- No hay relación entre precio y valoración (correlación prácticamente nula).
- Las categorías `Default` y `Add a comment` son errores de la fuente: agrupan libros sin una categoría real.
- Varios campos no aportan información (tipo de producto, impuesto, nº de reseñas y disponibilidad son constantes).

El detalle está en el notebook.
