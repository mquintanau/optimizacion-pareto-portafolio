"""NSGA-II para el portafolio con cardinalidad (Integrante 2).

Interfaz que usa el resto del proyecto:

    resolver_nsga2(inst, tam_poblacion=100, generaciones=300, semilla=0) -> pd.DataFrame

Devuelve una fila por solución no dominada de la población final, con las
mismas columnas que ``exacto.epsilon_restriccion`` (metodo="nsga2", riesgo,
volatilidad, retorno, n_activos, tiempo_s, portafolio, w_<ticker>, ...), para
que ``scripts/04_comparacion.py`` lea todos los métodos igual.

Cómo se maneja la cardinalidad (idea de chang2000):
* Cada individuo es un vector real x en [0, 1]^N. Los objetivos son
  F = (riesgo, -retorno), los dos a minimizar.
* Antes de evaluar, un operador de reparación convierte cualquier vector en
  un portafolio factible: deja como máximo K activos, cada uno entre l y u, y
  pesos que suman 1 (ver ``reparar``). El vector reparado reemplaza al
  original en la población, así que los hijos heredan portafolios factibles.
* El algoritmo es el NSGA-II de pymoo (deb2002, blank2020) con cruce SBX y
  mutación polinomial.
"""
from __future__ import annotations

import time

import numpy as np
import pandas as pd
from pymoo.algorithms.moo.nsga2 import NSGA2
from pymoo.core.problem import Problem
from pymoo.core.repair import Repair
from pymoo.core.sampling import Sampling
from pymoo.operators.crossover.sbx import SBX
from pymoo.operators.mutation.pm import PM
from pymoo.optimize import minimize

from . import pareto
from .modelo import Instancia, describir, es_factible

TOL = 1e-9


def _ajustar_a_cotas(w: np.ndarray, l: float, u: float, iter_max: int = 100) -> np.ndarray:
    """Lleva w (positivo) a la caja [l, u] con suma 1. Se recorta en las cotas
    y lo que sobra (o falta) se reparte entre los pesos que todavía no están
    en la cota, según el espacio que les queda. Requiere len(w)*l <= 1 <= len(w)*u."""
    w = w / w.sum()
    for _ in range(iter_max):
        w = np.clip(w, l, u)
        resto = 1.0 - w.sum()
        if abs(resto) < TOL:
            break
        libres = w < u - TOL if resto > 0 else w > l + TOL
        if not libres.any():
            break
        espacio = (u - w[libres]) if resto > 0 else (w[libres] - l)
        w[libres] += resto * espacio / espacio.sum()
    return w


def reparar(x: np.ndarray, K: int, l: float, u: float) -> np.ndarray:
    """Convierte un vector cualquiera de [0, 1]^N en un portafolio factible.

    1. Se queda con los K valores más grandes y pone los demás en 0.
    2. Entre esos K, descarta los que pesen menos de l/2 después de
       normalizar. Así el algoritmo también puede proponer portafolios con
       menos de K acciones, que hacen falta en la zona de alto retorno
       (por ejemplo 40 %, 40 % y 20 %). Nunca se baja de ceil(1/u) activos,
       que es el mínimo para poder sumar 1.
    3. Lleva los pesos que quedan a [l, u] con suma 1 (``_ajustar_a_cotas``).
    """
    x = np.clip(np.asarray(x, float), 0.0, None)
    n = len(x)
    minimo = int(np.ceil(1.0 / u - TOL))
    maximo = min(K, int(np.floor(1.0 / l + TOL)) if l > 0 else K, n)

    orden = np.argsort(-x, kind="stable")
    elegidos = orden[:maximo]
    v = x[elegidos]
    if v.sum() <= TOL:  # vector nulo: pesos iguales
        v = np.ones(len(v))
    v = v / v.sum()

    # descartar los muy pequeños (v está ordenado de mayor a menor)
    cuantos = max(minimo, int(np.sum(v >= l / 2)))
    elegidos, v = elegidos[:cuantos], v[:cuantos]
    v = np.where(v > TOL, v, TOL)

    salida = np.zeros(n)
    salida[elegidos] = _ajustar_a_cotas(v, l, u)
    return salida


class ReparacionCardinalidad(Repair):
    def __init__(self, inst: Instancia):
        super().__init__()
        self.inst = inst

    def _do(self, problem, X, **kwargs):
        i = self.inst
        return np.array([reparar(x, i.K, i.l, i.u) for x in X])


class MuestreoDisperso(Sampling):
    """Población inicial: cada individuo escoge K acciones al azar con pesos
    aleatorios. Si se muestrea uniforme en [0, 1]^N, después de reparar casi
    todos quedan cerca de pesos iguales y se pierde diversidad."""

    def __init__(self, inst: Instancia, semilla: int = 0):
        super().__init__()
        self.inst = inst
        self.rng = np.random.default_rng(semilla)

    def _do(self, problem, n_samples, **kwargs):
        n, K = self.inst.n, self.inst.K
        X = np.zeros((n_samples, n))
        for fila in X:
            idx = self.rng.choice(n, size=K, replace=False)
            fila[idx] = self.rng.random(K)
        return X


class ProblemaPortafolio(Problem):
    """F = (x' Sigma x, -mu' x), evaluado para toda la población a la vez."""

    def __init__(self, inst: Instancia):
        super().__init__(n_var=inst.n, n_obj=2, xl=0.0, xu=1.0)
        self.inst = inst

    def _evaluate(self, X, out, *args, **kwargs):
        riesgo = np.einsum("ij,jk,ik->i", X, self.inst.sigma, X)
        out["F"] = np.column_stack([riesgo, -(X @ self.inst.mu)])


def _fila(inst: Instancia, x: np.ndarray, tiempo: float, semilla: int) -> dict:
    x = np.where(x > 1e-9, x, 0.0)
    r = float(x @ inst.sigma @ x)
    fila = {
        "metodo": "nsga2", "parametro": semilla, "riesgo": r,
        "volatilidad": float(np.sqrt(max(r, 0.0))), "retorno": float(inst.mu @ x),
        "n_activos": int((x > 1e-6).sum()), "estado": "heuristica", "gap": np.nan,
        "tiempo_s": tiempo, "nodos": 0, "portafolio": describir(inst, x),
        "multiplicador": np.nan,
    }
    fila.update({f"w_{t}": v for t, v in zip(inst.tickers, x)})
    return fila


def resolver_nsga2(inst: Instancia, tam_poblacion: int = 100, generaciones: int = 300,
                   semilla: int = 0, prob_cruce: float = 0.9, eta_cruce: float = 15,
                   eta_mutacion: float = 20, verbose: bool = False) -> pd.DataFrame:
    """Corre NSGA-II y devuelve los portafolios no dominados de la población final."""
    inst.validar()
    algoritmo = NSGA2(
        pop_size=tam_poblacion,
        sampling=MuestreoDisperso(inst, semilla),
        crossover=SBX(prob=prob_cruce, eta=eta_cruce),
        mutation=PM(prob=1.0, prob_var=1.0 / inst.n, eta=eta_mutacion),
        repair=ReparacionCardinalidad(inst),
        eliminate_duplicates=True,
    )
    t0 = time.perf_counter()
    res = minimize(ProblemaPortafolio(inst), algoritmo, ("n_gen", generaciones),
                   seed=semilla, verbose=verbose)
    tiempo = time.perf_counter() - t0

    X = np.atleast_2d(res.pop.get("X"))
    F = np.atleast_2d(res.pop.get("F"))
    nd = pareto.no_dominados(F)
    X, F = X[nd], F[nd]
    X = X[np.argsort(F[:, 0])]
    malos = [k for k, x in enumerate(X) if not es_factible(inst, x)]
    if malos:
        raise RuntimeError(f"NSGA-II devolvió {len(malos)} portafolios infactibles")
    return pd.DataFrame([_fila(inst, x, tiempo, semilla) for x in X])
