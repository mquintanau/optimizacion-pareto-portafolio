"""Paso 1 (Integrante 1): datos de Kaggle -> mu, Sigma y retornos.

Uso:  python scripts/01_preparar_datos.py --n 30
      python scripts/01_preparar_datos.py --n 30 60 100   (para la prueba de escala)
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from pareto_portafolio import datos, graficas  # noqa: E402
from pareto_portafolio.datos import RAIZ  # noqa: E402


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--n", type=int, nargs="+", default=[30])
    args = p.parse_args()

    for n in args.n:
        d = datos.preparar_datos(n)
        datos.guardar(d)
        tabla = pd.DataFrame({
            "ticker": d.tickers,
            "retorno_anual": d.mu,
            "volatilidad_anual": np.sqrt(np.diag(d.sigma)),
            "retorno_prueba": d.retornos_prueba.mean().to_numpy() * 252,
        })
        tabla["sharpe"] = tabla.retorno_anual / tabla.volatilidad_anual
        (RAIZ / "resultados").mkdir(exist_ok=True)
        tabla.round(4).to_csv(RAIZ / "resultados" / f"tabla_activos_N{n}.csv", index=False)
        corr = np.corrcoef(d.retornos_entrenamiento.to_numpy().T)
        print(f"N={n}: {len(d.retornos_entrenamiento)} días de entrenamiento, "
              f"{len(d.retornos_prueba)} de prueba; correlación media "
              f"{corr[np.triu_indices(n, 1)].mean():.2f}")

        if n == 30:
            graficas.estilo()
            import matplotlib.pyplot as plt
            fig, ax = plt.subplots()
            ax.scatter(tabla.volatilidad_anual, tabla.retorno_anual, s=14,
                       color=graficas.SERIE[0], edgecolor="white", linewidth=0.6, zorder=3)
            for _, f in tabla.iterrows():
                ax.annotate(f.ticker, (f.volatilidad_anual, f.retorno_anual), fontsize=5,
                            xytext=(2, 2), textcoords="offset points", color=graficas.TEXTO_2)
            graficas.ejes_porcentaje(ax)
            ax.set_title(f"Los {n} activos del universo (2013–2017)", fontsize=8)
            graficas.guardar(fig, f"activos_N{n}")


if __name__ == "__main__":
    main()
