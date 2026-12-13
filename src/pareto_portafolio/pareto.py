"""Herramientas de Pareto compartidas por todos los métodos (Integrante 1).

Convención: cada fila de ``F`` es un vector de objetivos a MINIMIZAR.
En el portafolio, F = (riesgo, -retorno).
"""
from __future__ import annotations

import numpy as np


def domina(a: np.ndarray, b: np.ndarray) -> bool:
    """a domina a b: no es peor en ningún objetivo y es mejor en al menos uno."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    return bool(np.all(a <= b) and np.any(a < b))


def no_dominados(F: np.ndarray) -> np.ndarray:
    """Máscara booleana de las filas no dominadas (frontera de Pareto)."""
    F = np.asarray(F, float)
    n = len(F)
    mascara = np.ones(n, dtype=bool)
    for i in range(n):
        if not mascara[i]:
            continue
        for j in range(n):
            if i != j and domina(F[j], F[i]):
                mascara[i] = False
                break
    # Duplicados exactos: se conserva solo el primero
    _, primeros = np.unique(F[mascara], axis=0, return_index=True)
    idx = np.flatnonzero(mascara)
    final = np.zeros(n, dtype=bool)
    final[idx[np.sort(primeros)]] = True
    return final


def frontera(F: np.ndarray) -> np.ndarray:
    """Puntos no dominados ordenados por el primer objetivo."""
    P = np.asarray(F, float)[no_dominados(F)]
    return P[np.argsort(P[:, 0])]


def ideal(F: np.ndarray) -> np.ndarray:
    return np.min(np.asarray(F, float), axis=0)


def nadir(F: np.ndarray) -> np.ndarray:
    """Peor valor de cada objetivo DENTRO de la frontera."""
    return np.max(frontera(F), axis=0)


def normalizar(F: np.ndarray, z_ideal: np.ndarray, z_nadir: np.ndarray) -> np.ndarray:
    """(f - ideal) / (nadir - ideal): deja cada objetivo entre 0 y 1."""
    return (np.asarray(F, float) - z_ideal) / (z_nadir - z_ideal)


def soportados(F: np.ndarray, tol: float = 1e-12) -> np.ndarray:
    """Máscara de los puntos de una frontera 2D que están en su envolvente convexa
    inferior. Solo esos puntos pueden salir de una suma ponderada; los demás
    (no soportados) están en partes no convexas de la frontera.

    ``F`` debe ser una frontera (no dominada) en 2D.
    """
    F = np.asarray(F, float)
    orden = np.argsort(F[:, 0])
    P = F[orden]
    casco: list[int] = []
    for k in range(len(P)):
        while len(casco) >= 2:
            o, a = P[casco[-2]], P[casco[-1]]
            cruz = (a[0] - o[0]) * (P[k][1] - o[1]) - (a[1] - o[1]) * (P[k][0] - o[0])
            if cruz <= tol * max(1.0, np.abs(P).max() ** 2):
                casco.pop()
            else:
                break
        casco.append(k)
    mascara = np.zeros(len(F), dtype=bool)
    mascara[orden[casco]] = True
    return mascara


def rodilla(F: np.ndarray) -> int:
    """Índice (en F) del punto de rodilla: el de mayor distancia a la recta que
    une los dos extremos de la frontera, con objetivos normalizados."""
    F = np.asarray(F, float)
    G = normalizar(F, ideal(F), nadir(F))
    a, b = G[np.argmin(G[:, 0])], G[np.argmin(G[:, 1])]
    d = b - a
    dist = np.abs(d[0] * (G[:, 1] - a[1]) - d[1] * (G[:, 0] - a[0])) / np.hypot(*d)
    dist[~no_dominados(F)] = -np.inf
    return int(np.argmax(dist))


def mas_cercano_al_ideal(F: np.ndarray) -> int:
    """Índice del punto con menor distancia euclídea al ideal (normalizado)."""
    F = np.asarray(F, float)
    G = normalizar(F, ideal(F), nadir(F))
    return int(np.argmin(np.linalg.norm(G, axis=1)))


def hipervolumen_2d(F: np.ndarray, referencia: np.ndarray) -> float:
    """Área dominada por la frontera y acotada por el punto de referencia
    (mayor es mejor). Usar la misma referencia y normalización para comparar."""
    P = frontera(F)
    P = P[np.all(P < referencia, axis=1)]
    area, y_prev = 0.0, referencia[1]
    for f1, f2 in P:  # ordenados por f1 creciente, f2 decreciente
        area += (referencia[0] - f1) * (y_prev - f2)
        y_prev = f2
    return float(area)


def igd(F_aprox: np.ndarray, F_ref: np.ndarray) -> float:
    """Distancia generacional invertida: promedio, sobre la frontera de
    referencia, de la distancia al punto más cercano de la aproximación
    (menor es mejor). Usar objetivos normalizados."""
    A, R = np.asarray(F_aprox, float), np.asarray(F_ref, float)
    d = np.linalg.norm(R[:, None, :] - A[None, :, :], axis=2)
    return float(d.min(axis=1).mean())
