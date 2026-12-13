"""Estilo común de figuras para el artículo (todas las figuras usan esto).

Colores por rol, siempre en el mismo orden (no cambiar entre figuras):
  SERIE[0] azul    -> epsilon-restricción (frontera exacta)
  SERIE[1] naranja -> suma ponderada
  SERIE[2] aqua    -> NSGA-II
  GRIS             -> referencia (Markowitz sin cardinalidad, activos sueltos)
Además del color, cada método usa un marcador distinto (para impresión en
blanco y negro y lectores con daltonismo).
"""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

SERIE = ["#257de0", "#f47230", "#00b894"]
GRIS = "#9a9a9a"
TEXTO = "#191919"
TEXTO_2 = "#666666"
MARCADOR = {"epsilon": "o", "suma_ponderada": "s", "nsga2": "^"}
COLOR = {"epsilon": SERIE[0], "suma_ponderada": SERIE[1], "nsga2": SERIE[2]}
NOMBRE = {"epsilon": "ε-restricción (MIQP)", "suma_ponderada": "Suma ponderada (MIQP)",
          "nsga2": "NSGA-II"}

RAIZ = Path(__file__).resolve().parents[2]
CARPETA_FIGURAS = RAIZ / "figuras"


def estilo() -> None:
    plt.rcParams.update({
        "figure.figsize": (3.5, 2.6),  # una columna IEEE
        "figure.dpi": 150,
        "font.size": 8,
        "font.family": "serif",
        "axes.edgecolor": TEXTO_2,
        "axes.labelcolor": TEXTO,
        "axes.linewidth": 0.6,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "grid.color": "#e6e6e6",
        "grid.linewidth": 0.5,
        "xtick.color": TEXTO_2,
        "ytick.color": TEXTO_2,
        "legend.frameon": False,
        "legend.fontsize": 7,
        "lines.linewidth": 1.2,
        "savefig.bbox": "tight",
    })


def guardar(fig, nombre: str) -> None:
    CARPETA_FIGURAS.mkdir(exist_ok=True)
    fig.savefig(CARPETA_FIGURAS / f"{nombre}.pdf")
    fig.savefig(CARPETA_FIGURAS / f"{nombre}.png", dpi=200)
    plt.close(fig)


def ejes_porcentaje(ax) -> None:
    from matplotlib.ticker import PercentFormatter
    ax.xaxis.set_major_formatter(PercentFormatter(1.0, decimals=0))
    ax.yaxis.set_major_formatter(PercentFormatter(1.0, decimals=0))
    ax.set_xlabel("Volatilidad anual (riesgo)")
    ax.set_ylabel("Retorno esperado anual")
