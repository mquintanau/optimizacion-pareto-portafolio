# Frontera de Pareto riesgo–retorno con cardinalidad

Proyecto Final de Optimización (U8: optimización multiobjetivo, dominancia y frontera de Pareto),
UNAL Bogotá, 2026. El planteamiento, el reparto de tareas y el cronograma están en
[PLAN_DE_TRABAJO.md](PLAN_DE_TRABAJO.md).

## Estructura
```
data/raw/              dataset de Kaggle (no se sube a git; ver paso 0)
data/processed/        μ, Σ y retornos por tamaño de universo N
src/pareto_portafolio/
  datos.py             carga y limpieza de datos, μ y Σ            (I1)
  modelo.py            instancia, objetivos, factibilidad          (I1)
  pareto.py            dominancia, frontera, ideal/nadir, rodilla,
                       soportados, hipervolumen, IGD               (I1)
  exacto.py            ε-restricción y suma ponderada (MIQP, SCIP),
                       multiplicador λ por KKT                     (I1)
  nsga2.py             NSGA-II con pymoo                           (I2)
  graficas.py          estilo común de figuras
scripts/               00 descarga · 01 datos · 02 exacto · 03 NSGA-II · 04 comparación · 05 sensibilidad
tests/                 pruebas (ejemplo A–I de clase, fuerza bruta, λ)
resultados/            CSV y JSON que producen los scripts
figuras/               PDF y PNG para el artículo
articulo/              main.tex (IEEEtran), secciones/, referencias.bib
literatura/            matriz de literatura
presentacion/          diapositivas de la exposición
```

## Cómo correrlo
Desde esta carpeta, con el entorno del repositorio (`../.venv`) o uno nuevo:
```bash
python -m pip install -r requirements.txt
python scripts/00_descargar_datos.py          # solo si falta data/raw/all_stocks_5yr.csv
python scripts/01_preparar_datos.py --n 30 60 100
python scripts/02_frontera_exacta.py --n 30 --K 5      # ~40 s
python -m pytest -q tests
cd articulo && latexmk -pdf main.tex
```

## Resultados que ya hay (Integrante 1)
Instancia N = 30, K = 5, l = 5 %, u = 40 % (`resultados/resumen_exacto_N30_K5.json`):
- ε-restricción: 50 puntos, todos no dominados y óptimos (brecha ≤ 1e-4), en 21,1 s (0,42 s por punto).
- **10 de los 50 puntos no son soportados**, así que la suma ponderada no los puede encontrar. Con 51 pesos dio 46 puntos distintos y dejó huecos.
- Rodilla: volatilidad 18,5 % y retorno 31,7 %, con CMCSA 29 %, FB 22 %, MSFT 19 %, AGN 16 % y NFLX 15 %.
