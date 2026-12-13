"""Instancia del problema de portafolio media-varianza con cardinalidad (Integrante 1).

Problema biobjetivo (ver ``articulo/secciones/03_formulacion.tex``):

    min  f1(x) = x' Sigma x          (riesgo: varianza anual)
    max  f2(x) = mu' x               (retorno esperado anual)
    s.a. sum_i x_i = 1
         l z_i <= x_i <= u z_i        i = 1..N
         sum_i z_i <= K
         z_i en {0, 1}

Para trabajar siempre en minimización, los vectores de objetivos se
guardan como F = (riesgo, -retorno).
"""
from __future__ import annotations

from dataclasses import dataclass, replace

import numpy as np

TOL = 1e-6


@dataclass(frozen=True)
class Instancia:
    mu: np.ndarray
    sigma: np.ndarray
    tickers: tuple[str, ...]
    K: int = 5  # máximo número de activos en el portafolio
    l: float = 0.05  # peso mínimo de un activo comprado (buy-in)
    u: float = 0.40  # peso máximo por activo

    @property
    def n(self) -> int:
        return len(self.mu)

    def con(self, **cambios) -> "Instancia":
        """Copia con parámetros cambiados (útil para sensibilidad)."""
        return replace(self, **cambios)

    def validar(self) -> None:
        if self.K * self.u < 1 - TOL:
            raise ValueError(f"Infactible: K*u = {self.K * self.u:.2f} < 1")
        if not (0 <= self.l <= self.u <= 1):
            raise ValueError("Se requiere 0 <= l <= u <= 1")
        if self.K > self.n:
            raise ValueError("K no puede superar el número de activos")


def desde_datos(datos, **parametros) -> Instancia:
    inst = Instancia(np.asarray(datos.mu, float), np.asarray(datos.sigma, float),
                     tuple(datos.tickers), **parametros)
    inst.validar()
    return inst


def riesgo(inst: Instancia, x: np.ndarray) -> float:
    """Varianza anual del portafolio."""
    return float(x @ inst.sigma @ x)


def volatilidad(inst: Instancia, x: np.ndarray) -> float:
    return float(np.sqrt(max(riesgo(inst, x), 0.0)))


def retorno(inst: Instancia, x: np.ndarray) -> float:
    return float(inst.mu @ x)


def objetivos(inst: Instancia, x: np.ndarray) -> np.ndarray:
    """Vector a minimizar: (riesgo, -retorno)."""
    return np.array([riesgo(inst, x), -retorno(inst, x)])


def es_factible(inst: Instancia, x: np.ndarray, tol: float = 1e-5) -> bool:
    x = np.asarray(x, float)
    activos = x > tol
    return bool(
        abs(x.sum() - 1) <= tol
        and np.all(x >= -tol)
        and np.all(x <= inst.u + tol)
        and np.all(x[activos] >= inst.l - tol)
        and activos.sum() <= inst.K
    )


def describir(inst: Instancia, x: np.ndarray, tol: float = 1e-5) -> str:
    """Texto corto con los activos y pesos de un portafolio."""
    orden = np.argsort(-x)
    partes = [f"{inst.tickers[i]} {x[i]:.0%}" for i in orden if x[i] > tol]
    return ", ".join(partes)
