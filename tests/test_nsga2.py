"""Pruebas del NSGA-II (Integrante 2). Correr con:  python -m pytest -q tests"""
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from pareto_portafolio import exacto, modelo, nsga2, pareto  # noqa: E402
from test_pareto import instancia_pequena  # noqa: E402


@pytest.mark.parametrize("K,l,u", [(5, 0.05, 0.40), (2, 0.10, 0.80), (3, 0.0, 1.0),
                                   (10, 0.05, 0.25), (4, 0.20, 0.30)])
def test_reparacion_siempre_factible(K, l, u):
    rng = np.random.default_rng(1)
    inst = modelo.Instancia(np.zeros(30), np.eye(30), tuple(map(str, range(30))), K=K, l=l, u=u)
    casos = [rng.random(30) for _ in range(300)]
    casos += [np.zeros(30), np.ones(30), rng.random(30) ** 8]  # casos extremos
    for x in casos:
        assert modelo.es_factible(inst, nsga2.reparar(x, K, l, u))


def test_reparacion_no_cambia_un_portafolio_factible():
    x = np.zeros(10)
    x[[1, 4, 7]] = [0.4, 0.35, 0.25]
    assert np.allclose(nsga2.reparar(x, 5, 0.05, 0.40), x)


def test_reparacion_permite_menos_de_K_activos():
    # tres pesos grandes y dos casi nulos: debe quedar con tres activos
    x = np.zeros(10)
    x[[0, 1, 2, 3, 4]] = [0.9, 0.8, 0.5, 0.01, 0.005]
    y = nsga2.reparar(x, 5, 0.05, 0.40)
    assert (y > 0).sum() == 3


def test_nsga2_factible_y_cerca_de_la_frontera_exacta():
    inst = instancia_pequena(K=2)
    df = nsga2.resolver_nsga2(inst, tam_poblacion=40, generaciones=60, semilla=3)
    W = df.filter(like="w_").to_numpy()
    assert all(modelo.es_factible(inst, w) for w in W)
    F = np.column_stack([df.riesgo, -df.retorno])
    assert pareto.no_dominados(F).all()

    # ningún punto de NSGA-II puede ser mejor que el óptimo exacto con el mismo retorno
    for r, ret in zip(df.riesgo, df.retorno):
        s = exacto.minimizar_riesgo(inst, ret - 1e-7, gap=1e-6)
        assert r >= s.riesgo * (1 - 1e-4)

    exacta = exacto.epsilon_restriccion(inst, 12)
    Fe = np.column_stack([exacta.riesgo, -exacta.retorno])
    U = np.vstack([F, Fe])
    z_id, z_na = pareto.ideal(U), pareto.nadir(U)
    distancia = pareto.igd(pareto.normalizar(F, z_id, z_na), pareto.normalizar(Fe, z_id, z_na))
    assert distancia < 0.05


def test_misma_semilla_mismo_resultado():
    inst = instancia_pequena(K=3)
    a = nsga2.resolver_nsga2(inst, 30, 20, semilla=5)
    b = nsga2.resolver_nsga2(inst, 30, 20, semilla=5)
    assert np.allclose(a.riesgo, b.riesgo) and np.allclose(a.retorno, b.retorno)
