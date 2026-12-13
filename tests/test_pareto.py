"""Pruebas (Integrante 1). Correr con:  python -m pytest -q tests

El ejemplo de los planes de envío (A..I) es el de la clase de la U8: sirve para
comprobar dominancia, frontera, rodilla y que la suma ponderada no ve a I.
"""
import itertools
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from pareto_portafolio import exacto, modelo, pareto  # noqa: E402

PLANES = "ABCDEFGHI"
COSTO = [10, 12, 15, 20, 14, 18, 11, 25, 17.5]
TIEMPO = [9, 6, 4, 3, 8, 5, 10, 2.5, 3.8]
F_CLASE = np.column_stack([COSTO, TIEMPO])


def nombres(mascara):
    return {PLANES[i] for i in np.flatnonzero(mascara)}


def test_dominancia_ejemplo_clase():
    B, E, A = F_CLASE[1], F_CLASE[4], F_CLASE[0]
    assert pareto.domina(B, E)
    assert not pareto.domina(A, B) and not pareto.domina(B, A)
    assert not pareto.domina(A, A)


def test_frontera_ejemplo_clase():
    assert nombres(pareto.no_dominados(F_CLASE)) == set("ABCIDH")


def test_ideal_nadir_ejemplo_clase():
    assert np.allclose(pareto.ideal(F_CLASE), [10, 2.5])
    assert np.allclose(pareto.nadir(F_CLASE), [25, 9])


def test_suma_ponderada_no_ve_a_I():
    mascara = pareto.no_dominados(F_CLASE)
    frente = F_CLASE[mascara]
    sop = pareto.soportados(frente)
    no_sop = {PLANES[i] for i, s in zip(np.flatnonzero(mascara), sop) if not s}
    assert no_sop == {"I"}
    # y comprobación directa: ningún peso w en [0, 1] escoge a I
    for w in np.linspace(0, 1, 2001):
        g = pareto.normalizar(F_CLASE, pareto.ideal(F_CLASE), pareto.nadir(F_CLASE))
        assert PLANES[int(np.argmin(w * g[:, 0] + (1 - w) * g[:, 1]))] != "I"


def test_hipervolumen_e_igd():
    cuadrado = np.array([[0.0, 1.0], [1.0, 0.0]])
    assert pareto.hipervolumen_2d(cuadrado, np.array([2.0, 2.0])) == pytest.approx(3.0)
    assert pareto.igd(cuadrado, cuadrado) == 0.0


# --- Instancia pequeña de portafolio: el MIQP contra fuerza bruta ---------------

def instancia_pequena(K=2, l=0.1, u=0.8):
    rng = np.random.default_rng(7)
    n = 6
    A = rng.normal(size=(200, n)) * 0.01 + rng.normal(size=(200, 1)) * 0.005
    mu = np.array([0.05, 0.08, 0.12, 0.15, 0.20, 0.10])
    sigma = np.cov(A.T) * 252
    return modelo.Instancia(mu, sigma, tuple("ABCDEF"), K=K, l=l, u=u)


def fuerza_bruta(inst, eps):
    """Enumera todos los soportes de tamaño <= K y resuelve cada QP relajado."""
    mejor = np.inf
    for k in range(1, inst.K + 1):
        for S in itertools.combinations(range(inst.n), k):
            sub = modelo.Instancia(inst.mu[list(S)], inst.sigma[np.ix_(S, S)],
                                   tuple(inst.tickers[i] for i in S), K=k, l=inst.l, u=inst.u)
            if k * sub.u < 1 - 1e-9 or k * sub.l > 1 + 1e-9:
                continue
            s = exacto.minimizar_riesgo(sub, eps)
            if np.isfinite(s.riesgo):
                mejor = min(mejor, s.riesgo)
    return mejor


@pytest.mark.parametrize("eps", [0.08, 0.12, 0.16])
def test_miqp_igual_a_fuerza_bruta(eps):
    inst = instancia_pequena()
    s = exacto.minimizar_riesgo(inst, eps)
    assert modelo.es_factible(inst, s.x)
    assert s.retorno >= eps - 1e-6
    assert s.riesgo == pytest.approx(fuerza_bruta(inst, eps), rel=1e-3)


def test_multiplicador_es_la_tasa_de_intercambio():
    inst = instancia_pequena()
    eps, d = 0.15, 1e-4  # en 0.15 la restricción de retorno está activa
    s0 = exacto.minimizar_riesgo(inst, eps, gap=1e-9)
    s_menos = exacto.minimizar_riesgo(inst, eps - d, gap=1e-9)
    s_mas = exacto.minimizar_riesgo(inst, eps + d, gap=1e-9)
    lam = exacto.multiplicador_retorno(inst, s0.x, eps)
    assert lam > 0
    # diferencia central: d(varianza)/d(epsilon)
    assert (s_mas.riesgo - s_menos.riesgo) / (2 * d) == pytest.approx(lam, rel=1e-2)


def test_epsilon_entrega_frontera_no_dominada():
    inst = instancia_pequena(K=2)
    df = exacto.epsilon_restriccion(inst, 12)
    F = np.column_stack([df.riesgo, -df.retorno])
    assert pareto.no_dominados(F).sum() >= 10
    assert all(modelo.es_factible(inst, df.filter(like="w_").to_numpy()[i]) for i in range(len(df)))


def test_salto_por_cardinalidad():
    """Con K=2, pedir 17 % de retorno obliga a cambiar de activos y el óptimo
    rinde más de lo pedido: la frontera tiene un hueco (no convexidad)."""
    inst = instancia_pequena()
    s = exacto.minimizar_riesgo(inst, 0.17)
    assert s.retorno > 0.17 + 1e-3
    assert exacto.multiplicador_retorno(inst, s.x, 0.17) == 0.0
