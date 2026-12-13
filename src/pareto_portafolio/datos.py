"""Carga y preparación de datos (Integrante 1).

Fuente: Kaggle, "S&P 500 stock data" (camnugent/sandp500), archivo
``all_stocks_5yr.csv``: precios diarios de 505 acciones del S&P 500 entre
2013-02-08 y 2018-02-07.

Decisiones (justificadas en la sección de datos del artículo):
* Solo acciones con historia completa (1259 sesiones) para que la matriz de
  covarianzas se estime con las mismas fechas para todos los activos.
* Universo de tamaño N: las N acciones más líquidas (mayor volumen medio en
  dólares, ``close * volume``) en la ventana de estimación. Es una regla
  reproducible y parecida a la que usa un gestor real (solo invierte en lo que
  puede comprar y vender sin mover el precio).
* Ventana de estimación (in-sample): 2013-02-08 a 2017-02-07 (4 años).
  Ventana de prueba (out-of-sample): 2017-02-08 a 2018-02-07 (1 año).
* Retornos simples diarios; mu y Sigma anualizados con 252 sesiones.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
RUTA_CRUDOS = RAIZ / "data" / "raw" / "all_stocks_5yr.csv"
RUTA_PROCESADOS = RAIZ / "data" / "processed"

FIN_ENTRENAMIENTO = "2017-02-07"
SESIONES_POR_ANIO = 252


@dataclass
class DatosMercado:
    tickers: list[str]
    mu: np.ndarray  # retorno esperado anualizado (N,)
    sigma: np.ndarray  # covarianza anualizada (N, N)
    retornos_entrenamiento: pd.DataFrame  # retornos diarios in-sample
    retornos_prueba: pd.DataFrame  # retornos diarios out-of-sample


def cargar_precios(ruta: Path = RUTA_CRUDOS) -> pd.DataFrame:
    """Devuelve una tabla ancha de precios de cierre (fechas x tickers)."""
    df = pd.read_csv(ruta, parse_dates=["date"])
    return df


def preparar_datos(n_activos: int = 30, ruta: Path = RUTA_CRUDOS,
                   fin_entrenamiento: str = FIN_ENTRENAMIENTO) -> DatosMercado:
    df = cargar_precios(ruta)
    n_sesiones = df["date"].nunique()
    completos = df.groupby("Name")["date"].count()
    completos = completos[completos == n_sesiones].index
    df = df[df["Name"].isin(completos)]

    cierre = df.pivot(index="date", columns="Name", values="close").sort_index()
    volumen = df.pivot(index="date", columns="Name", values="volume").sort_index()

    entrenamiento = cierre.index <= pd.Timestamp(fin_entrenamiento)
    dolares = (cierre[entrenamiento] * volumen[entrenamiento]).mean()
    tickers = list(dolares.sort_values(ascending=False).index[:n_activos])
    tickers.sort()

    retornos = cierre[tickers].pct_change().dropna()
    r_ent = retornos[retornos.index <= pd.Timestamp(fin_entrenamiento)]
    r_pru = retornos[retornos.index > pd.Timestamp(fin_entrenamiento)]

    mu = r_ent.mean().to_numpy() * SESIONES_POR_ANIO
    sigma = r_ent.cov().to_numpy() * SESIONES_POR_ANIO
    return DatosMercado(tickers, mu, sigma, r_ent, r_pru)


def guardar(datos: DatosMercado, carpeta: Path = RUTA_PROCESADOS) -> None:
    carpeta.mkdir(parents=True, exist_ok=True)
    n = len(datos.tickers)
    pd.Series(datos.mu, index=datos.tickers, name="mu_anual").to_csv(carpeta / f"mu_N{n}.csv")
    pd.DataFrame(datos.sigma, index=datos.tickers, columns=datos.tickers).to_csv(
        carpeta / f"sigma_N{n}.csv")
    datos.retornos_entrenamiento.to_csv(carpeta / f"retornos_entrenamiento_N{n}.csv")
    datos.retornos_prueba.to_csv(carpeta / f"retornos_prueba_N{n}.csv")


def cargar_procesados(n_activos: int = 30, carpeta: Path = RUTA_PROCESADOS) -> DatosMercado:
    """Lee los archivos que deja ``scripts/01_preparar_datos.py``."""
    mu = pd.read_csv(carpeta / f"mu_N{n_activos}.csv", index_col=0).iloc[:, 0]
    sigma = pd.read_csv(carpeta / f"sigma_N{n_activos}.csv", index_col=0)
    r_ent = pd.read_csv(carpeta / f"retornos_entrenamiento_N{n_activos}.csv",
                        index_col=0, parse_dates=True)
    r_pru = pd.read_csv(carpeta / f"retornos_prueba_N{n_activos}.csv",
                        index_col=0, parse_dates=True)
    return DatosMercado(list(mu.index), mu.to_numpy(), sigma.to_numpy(), r_ent, r_pru)
