"""Métodos exactos (Integrante 1): epsilon-restricción y suma ponderada.

Cada punto de la frontera se obtiene resolviendo un problema cuadrático
entero-mixto (MIQP) con SCIP (Branch & Bound + relajaciones), vía PySCIPOpt.

El riesgo x' Sigma x se escribe con la factorización de Cholesky
Sigma = L L': se define y = L' x y se pide t >= sum_k y_k^2. Así la
restricción cuadrática es diagonal y convexa, y SCIP la maneja mejor.
"""
from __future__ import annotations

import time
from dataclasses import dataclass, field

import numpy as np
import pandas as pd
from pyscipopt import Model, quicksum

from .modelo import Instancia, describir, retorno, riesgo

LIMITE_TIEMPO = 60.0  # segundos por subproblema
GAP_RELATIVO = 1e-4


@dataclass
class Solucion:
    x: np.ndarray
    riesgo: float
    retorno: float
    estado: str
    gap: float
    tiempo: float
    nodos: int
    extra: dict = field(default_factory=dict)

    @property
    def volatilidad(self) -> float:
        return float(np.sqrt(max(self.riesgo, 0.0)))


def _construir(inst: Instancia, relajado: bool, limite_tiempo: float, gap: float):
    m = Model("portafolio_cardinalidad")
    m.hideOutput()
    m.setParam("limits/time", limite_tiempo)
    m.setParam("limits/gap", gap)
    m.setParam("parallel/maxnthreads", 1)
    n = inst.n
    x = [m.addVar(f"x_{i}", vtype="C", lb=0.0, ub=inst.u) for i in range(n)]
    z = [m.addVar(f"z_{i}", vtype="C" if relajado else "B", lb=0.0, ub=1.0) for i in range(n)]
    L = np.linalg.cholesky(inst.sigma + 1e-12 * np.eye(n))
    y = [m.addVar(f"y_{k}", vtype="C", lb=None, ub=None) for k in range(n)]
    t = m.addVar("t", vtype="C", lb=0.0)  # epígrafo del riesgo

    m.addCons(quicksum(x) == 1, "presupuesto")
    for i in range(n):
        m.addCons(x[i] <= inst.u * z[i], f"tope_{i}")
        m.addCons(x[i] >= inst.l * z[i], f"minimo_{i}")
    m.addCons(quicksum(z) <= inst.K, "cardinalidad")
    for k in range(n):  # y = L' x
        m.addCons(y[k] == quicksum(L[i, k] * x[i] for i in range(k, n) if L[i, k] != 0.0))
    m.addCons(quicksum(yk * yk for yk in y) <= t, "riesgo")
    retorno_expr = quicksum(inst.mu[i] * x[i] for i in range(n))
    return m, x, t, retorno_expr


def _resolver(inst, m, x, t0) -> Solucion:
    m.optimize()
    estado = m.getStatus()
    if m.getNSols() == 0:
        return Solucion(np.full(inst.n, np.nan), np.nan, np.nan, estado, np.inf,
                        time.perf_counter() - t0, int(m.getNNodes()))
    xs = np.array([m.getVal(v) for v in x])
    xs[np.abs(xs) < 1e-9] = 0.0
    return Solucion(xs, riesgo(inst, xs), retorno(inst, xs), estado, float(m.getGap()),
                    time.perf_counter() - t0, int(m.getNNodes()))


def minimizar_riesgo(inst: Instancia, retorno_minimo: float | None = None, *,
                     relajado: bool = False, limite_tiempo: float = LIMITE_TIEMPO,
                     gap: float = GAP_RELATIVO) -> Solucion:
    """min x'Sigma x  s.a. mu'x >= retorno_minimo (subproblema de la epsilon-restricción)."""
    t0 = time.perf_counter()
    m, x, t, ret = _construir(inst, relajado, limite_tiempo, gap)
    if retorno_minimo is not None:
        m.addCons(ret >= retorno_minimo, "epsilon")
    m.setObjective(t, "minimize")
    return _resolver(inst, m, x, t0)


def maximizar_retorno(inst: Instancia, *, relajado: bool = False,
                      limite_tiempo: float = LIMITE_TIEMPO) -> Solucion:
    """max mu'x (extremo de mayor retorno). Luego se minimiza el riesgo con ese
    retorno fijo para no devolver un punto débilmente dominado."""
    t0 = time.perf_counter()
    m, x, t, ret = _construir(inst, relajado, limite_tiempo, GAP_RELATIVO)
    m.setObjective(ret, "maximize")
    m.optimize()
    r_max = m.getObjVal()
    sol = minimizar_riesgo(inst, r_max - 1e-9, relajado=relajado, limite_tiempo=limite_tiempo)
    sol.tiempo = time.perf_counter() - t0
    return sol


def suma_ponderada(inst: Instancia, w: float, escala_riesgo: float, escala_retorno: float, *,
                   relajado: bool = False, limite_tiempo: float = LIMITE_TIEMPO) -> Solucion:
    """min  w * riesgo / escala_riesgo - (1 - w) * retorno / escala_retorno.

    Las escalas son los rangos (nadir - ideal) de cada objetivo, para que el
    peso w no dependa de las unidades.
    """
    t0 = time.perf_counter()
    m, x, t, ret = _construir(inst, relajado, limite_tiempo, GAP_RELATIVO)
    m.setObjective(w / escala_riesgo * t - (1 - w) / escala_retorno * ret, "minimize")
    return _resolver(inst, m, x, t0)


def multiplicador_retorno(inst: Instancia, x: np.ndarray, retorno_minimo: float,
                          tol: float = 1e-6) -> float:
    """Precio sombra de la restricción mu'x >= epsilon con el soporte fijo.

    Se resuelven las condiciones KKT del QP que queda al fijar qué activos se
    compran (z) y cuáles pesos están en su cota (l o u):
        2 Sigma_FF x_F + 2 Sigma_FB x_B = lambda mu_F + gamma 1
        mu_F' x_F = epsilon - mu_B' x_B ,   1' x_F = 1 - 1' x_B
    lambda = d(varianza)/d(epsilon): cuánta varianza cuesta pedir una unidad
    más de retorno. Si la restricción no está activa, lambda = 0.
    """
    x = np.asarray(x, float)
    if retorno(inst, x) - retorno_minimo > 1e-7:
        return 0.0
    S = np.flatnonzero(x > tol)
    en_cota = (np.abs(x[S] - inst.l) < tol) | (np.abs(x[S] - inst.u) < tol)
    F, B = S[~en_cota], S[en_cota]
    if len(F) == 0:
        return float("nan")
    s, mu = inst.sigma, inst.mu
    nF = len(F)
    A = np.zeros((nF + 2, nF + 2))
    A[:nF, :nF] = 2 * s[np.ix_(F, F)]
    A[:nF, nF] = -mu[F]
    A[:nF, nF + 1] = -1.0
    A[nF, :nF] = mu[F]
    A[nF + 1, :nF] = 1.0
    b = np.concatenate([-2 * s[np.ix_(F, B)] @ x[B],
                        [retorno_minimo - mu[B] @ x[B], 1 - x[B].sum()]])
    try:
        sol = np.linalg.solve(A, b)
    except np.linalg.LinAlgError:
        return float("nan")
    return float(sol[nF])


def _fila(inst: Instancia, metodo: str, parametro: float, s: Solucion, **extra) -> dict:
    fila = {
        "metodo": metodo, "parametro": parametro, "riesgo": s.riesgo,
        "volatilidad": s.volatilidad, "retorno": s.retorno,
        "n_activos": int((s.x > 1e-6).sum()) if np.all(np.isfinite(s.x)) else 0,
        "estado": s.estado, "gap": s.gap, "tiempo_s": s.tiempo, "nodos": s.nodos,
        "portafolio": describir(inst, s.x) if np.all(np.isfinite(s.x)) else "",
    }
    fila.update(extra)
    fila.update({f"w_{t}": v for t, v in zip(inst.tickers, s.x)})
    return fila


def extremos(inst: Instancia, relajado: bool = False,
             limite_tiempo: float = LIMITE_TIEMPO) -> tuple[Solucion, Solucion]:
    """(portafolio de mínimo riesgo, portafolio de máximo retorno)."""
    s_min = minimizar_riesgo(inst, relajado=relajado, limite_tiempo=limite_tiempo)
    s_max = maximizar_retorno(inst, relajado=relajado, limite_tiempo=limite_tiempo)
    return s_min, s_max


def epsilon_restriccion(inst: Instancia, n_puntos: int = 40, *, relajado: bool = False,
                        limite_tiempo: float = LIMITE_TIEMPO,
                        verbose: bool = False) -> pd.DataFrame:
    """Frontera por epsilon-restricción: min riesgo s.a. retorno >= epsilon,
    con epsilon en una malla uniforme entre los retornos de los dos extremos."""
    s_min, s_max = extremos(inst, relajado, limite_tiempo)
    malla = np.linspace(s_min.retorno, s_max.retorno - 1e-9, n_puntos)
    filas = []
    for k, eps in enumerate(malla):
        s = s_min if k == 0 else minimizar_riesgo(inst, eps, relajado=relajado,
                                                  limite_tiempo=limite_tiempo)
        lam = multiplicador_retorno(inst, s.x, eps) if np.all(np.isfinite(s.x)) else np.nan
        filas.append(_fila(inst, "epsilon", eps, s, multiplicador=lam))
        if verbose:
            print(f"  eps={eps:.4f}  vol={s.volatilidad:.4f}  ret={s.retorno:.4f}  "
                  f"{s.estado:9s} {s.tiempo:6.2f}s  {filas[-1]['portafolio']}")
    return pd.DataFrame(filas)


def frontera_suma_ponderada(inst: Instancia, n_pesos: int = 41, *, relajado: bool = False,
                            limite_tiempo: float = LIMITE_TIEMPO,
                            verbose: bool = False) -> pd.DataFrame:
    """Frontera por suma ponderada con objetivos normalizados por sus rangos."""
    s_min, s_max = extremos(inst, relajado, limite_tiempo)
    esc_r = s_max.riesgo - s_min.riesgo
    esc_R = s_max.retorno - s_min.retorno
    filas = []
    for w in np.linspace(0.0, 1.0, n_pesos):
        if w == 0.0:
            s = s_max  # solo retorno: se usa el extremo ya refinado
        elif w == 1.0:
            s = s_min
        else:
            s = suma_ponderada(inst, w, esc_r, esc_R, relajado=relajado,
                               limite_tiempo=limite_tiempo)
        filas.append(_fila(inst, "suma_ponderada", w, s))
        if verbose:
            print(f"  w={w:.3f}  vol={s.volatilidad:.4f}  ret={s.retorno:.4f}  "
                  f"{s.tiempo:6.2f}s  {filas[-1]['portafolio']}")
    return pd.DataFrame(filas)
