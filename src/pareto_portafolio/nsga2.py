"""NSGA-II para el portafolio con cardinalidad (RESPONSABLE: Integrante 2).

Interfaz que espera el resto del proyecto (no cambiarla sin avisar):

    resolver_nsga2(inst, tam_poblacion=100, generaciones=300, semilla=0) -> pd.DataFrame

con una fila por solución no dominada final y las MISMAS columnas que
``exacto.epsilon_restriccion``: metodo="nsga2", riesgo, volatilidad, retorno,
n_activos, tiempo_s (tiempo total de la corrida en todas las filas),
portafolio, w_<ticker>. Así ``scripts/04_comparacion.py`` lee todo igual.

Sugerencias (ver chang2000 y deb2002 en la matriz de literatura):
* Usar pymoo (``pymoo.algorithms.moo.nsga2.NSGA2``), ya instalado.
* Codificación: vector real x en [0, 1]^N. Objetivos F = (riesgo, -retorno).
* Reparación (clase ``pymoo.core.repair.Repair``), que es lo que hace
  factible cada individuo:
    1. quedarse con los K pesos más grandes y poner el resto en 0;
    2. llevar cada peso conservado a por lo menos l;
    3. normalizar para que sumen 1 respetando l <= x_i <= u
       (iterar: recortar en u, repartir el exceso entre los que no están en
       la cota).
  Comprobar SIEMPRE con ``modelo.es_factible``.
* Reportar promedio y desviación sobre al menos 10 semillas.
* Parámetros a justificar: tamaño de población, generaciones, cruce SBX y
  mutación polinomial (valores por defecto de pymoo como punto de partida).
"""
from __future__ import annotations

import pandas as pd

from .modelo import Instancia


def resolver_nsga2(inst: Instancia, tam_poblacion: int = 100, generaciones: int = 300,
                   semilla: int = 0) -> pd.DataFrame:
    raise NotImplementedError("Integrante 2: implementar NSGA-II (ver docstring del módulo)")
