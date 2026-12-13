"""Paso 4 (Integrante 2): comparación de métodos en la misma instancia.

Uso:  python scripts/04_comparacion.py --n 30 60 100 --K 5 --semillas 10
(antes correr 02_frontera_exacta.py y 03_nsga2.py)

Para cada N compara ε-restricción, suma ponderada y NSGA-II con:
  puntos no dominados | hipervolumen | IGD frente a la ε-restricción |
  tiempo total | tiempo por punto | brecha de riesgo frente a la ε-restricción
NSGA-II se reporta con media y desviación sobre las semillas.

Todos los métodos se normalizan con el MISMO ideal y nadir (los de la unión de
todas las fronteras de esa N) y el hipervolumen usa la referencia (1.1, 1.1).

Salidas: resultados/comparacion_K{K}.csv, resultados/comparacion_por_semilla_K{K}.csv,
figuras/comparacion_fronteras_N30_K{K}.pdf, figuras/brecha_riesgo_N30_K{K}.pdf,
figuras/tiempo_vs_N_K{K}.pdf
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from pareto_portafolio import graficas, pareto  # noqa: E402
from pareto_portafolio.datos import RAIZ  # noqa: E402

RES = RAIZ / "resultados"
REF = np.array([1.1, 1.1])


def F_de(df):
    return np.column_stack([df.riesgo.to_numpy(), -df.retorno.to_numpy()])


def brecha_riesgo(F_aprox, F_exacta):
    """Para cada punto exacto (riesgo r*, retorno R*), el menor riesgo que logra
    el método aproximado con retorno >= R*, comparado con r*: (r - r*) / r*.
    Si el método no tiene ningún punto con ese retorno la brecha es infinita.
    Devuelve el vector de brechas (una por punto exacto)."""
    brechas = []
    for r_ex, menos_ret in F_exacta:
        cumplen = F_aprox[F_aprox[:, 1] <= menos_ret + 1e-7]
        if len(cumplen) == 0:
            brechas.append(np.inf)
        else:
            brechas.append(max(cumplen[:, 0].min() / r_ex - 1, 0.0))
    return np.array(brechas)


def metricas(F, z_id, z_na, F_ref):
    nd = pareto.no_dominados(F)
    G = pareto.normalizar(F, z_id, z_na)
    G_ref = pareto.normalizar(F_ref, z_id, z_na)
    b = brecha_riesgo(F[nd], F_ref)
    return {
        "puntos": int(len(np.unique(np.round(F[nd], 10), axis=0))),
        "hipervolumen": pareto.hipervolumen_2d(G, REF),
        "igd": pareto.igd(G[nd], G_ref),
        "brecha_media": float(np.mean(b[np.isfinite(b)])),
        "brecha_max": float(np.max(b)),
    }


def comparar(n, K, semillas):
    etiqueta = f"N{n}_K{K}"
    eps = pd.read_csv(RES / f"frontera_epsilon_{etiqueta}.csv")
    sp = pd.read_csv(RES / f"frontera_suma_ponderada_{etiqueta}.csv")
    resumen = json.loads((RES / f"resumen_exacto_{etiqueta}.json").read_text())
    ga = [pd.read_csv(RES / f"frontera_nsga2_{etiqueta}_s{s}.csv") for s in range(semillas)]

    F_eps, F_sp = F_de(eps), F_de(sp)
    F_eps = pareto.frontera(F_eps)
    union = np.vstack([F_eps, F_sp] + [F_de(g) for g in ga])
    z_id, z_na = pareto.ideal(union), pareto.nadir(union)

    # puntos no soportados de la frontera exacta y cuántos "ve" cada método
    no_sop = ~pareto.soportados(F_eps)

    filas = []
    t = resumen["epsilon"]["tiempo_total_s"]
    m = metricas(F_eps, z_id, z_na, F_eps)
    filas.append({"N": n, "metodo": "epsilon", **m, "tiempo_s": t,
                  "tiempo_por_punto_s": t / m["puntos"], "brecha_solver": resumen["epsilon"]["gap_max"],
                  "no_soportados_vistos": int(no_sop.sum()), "no_soportados": int(no_sop.sum())})
    t = resumen["suma_ponderada"]["tiempo_total_s"]
    m = metricas(F_sp, z_id, z_na, F_eps)
    b = brecha_riesgo(pareto.frontera(F_sp), F_eps)
    filas.append({"N": n, "metodo": "suma_ponderada", **m, "tiempo_s": t,
                  "tiempo_por_punto_s": t / m["puntos"], "brecha_solver": float(sp.gap.max()),
                  "no_soportados_vistos": int((b[no_sop] < 0.01).sum()),
                  "no_soportados": int(no_sop.sum())})
    por_semilla = []
    for s, g in enumerate(ga):
        F = F_de(g)
        m = metricas(F, z_id, z_na, F_eps)
        b = brecha_riesgo(F, F_eps)
        t = float(g.tiempo_s.iloc[0])
        por_semilla.append({"N": n, "metodo": "nsga2", "semilla": s, **m, "tiempo_s": t,
                            "tiempo_por_punto_s": t / m["puntos"],
                            "no_soportados_vistos": int((b[no_sop] < 0.01).sum()),
                            "no_soportados": int(no_sop.sum())})
    ps = pd.DataFrame(por_semilla)
    fila = {"N": n, "metodo": "nsga2"}
    for c in ["puntos", "hipervolumen", "igd", "brecha_media", "brecha_max", "tiempo_s",
              "tiempo_por_punto_s", "no_soportados_vistos"]:
        fila[c] = ps[c].mean()
        fila[c + "_de"] = ps[c].std(ddof=1)
    fila["no_soportados"] = int(no_sop.sum())
    filas.append(fila)
    return pd.DataFrame(filas), ps, (eps, sp, ga, ps)


def figura_fronteras(eps, sp, ga, ps, etiqueta):
    import matplotlib.pyplot as plt
    graficas.estilo()
    F_eps = pareto.frontera(F_de(eps))
    sop = pareto.soportados(F_eps)
    vol, ret = np.sqrt(F_eps[:, 0]), -F_eps[:, 1]
    # semilla mediana en hipervolumen: la corrida "típica" de NSGA-II
    s_med = int(ps.sort_values("hipervolumen").iloc[len(ps) // 2].semilla)
    g = ga[s_med]

    fig, ax = plt.subplots(figsize=(3.5, 2.8))
    ax.scatter(g.volatilidad, g.retorno, s=10, marker=graficas.MARCADOR["nsga2"],
               color=graficas.COLOR["nsga2"], linewidth=0, zorder=5,
               label=f"{graficas.NOMBRE['nsga2']} (semilla {s_med})")
    ax.scatter(vol[sop], ret[sop], s=16, marker="o", color=graficas.COLOR["epsilon"],
               edgecolor="white", linewidth=0.5, zorder=3, label="ε-restricción: soportado")
    ax.scatter(vol[~sop], ret[~sop], s=16, marker="o", facecolor="white",
               edgecolor=graficas.COLOR["epsilon"], linewidth=1.0, zorder=3,
               label="ε-restricción: no soportado")
    ax.scatter(sp.volatilidad, sp.retorno, s=34, marker="s", facecolor="none",
               edgecolor=graficas.COLOR["suma_ponderada"], linewidth=0.9, zorder=4,
               label=graficas.NOMBRE["suma_ponderada"])
    graficas.ejes_porcentaje(ax)
    ax.legend(loc="lower right")
    graficas.guardar(fig, f"comparacion_fronteras_{etiqueta}")

    # brecha de riesgo en cada punto de la frontera exacta
    fig, ax = plt.subplots(figsize=(3.5, 2.4))
    b_sp = brecha_riesgo(pareto.frontera(F_de(sp)), F_eps)
    b_ga = np.array([brecha_riesgo(F_de(x), F_eps) for x in ga])
    for k in np.flatnonzero(~sop):
        ax.axvline(ret[k], color=graficas.GRIS, lw=0.5, ls=":", zorder=1)
    ax.plot(ret, b_sp, marker=graficas.MARCADOR["suma_ponderada"], ms=3,
            color=graficas.COLOR["suma_ponderada"], label=graficas.NOMBRE["suma_ponderada"])
    media, de = b_ga.mean(axis=0), b_ga.std(axis=0, ddof=1)
    ax.fill_between(ret, media - de, media + de, color=graficas.COLOR["nsga2"], alpha=0.25,
                    linewidth=0)
    ax.plot(ret, media, marker=graficas.MARCADOR["nsga2"], ms=3,
            color=graficas.COLOR["nsga2"], label="NSGA-II (media ± desv., 10 semillas)")
    from matplotlib.ticker import PercentFormatter
    ax.xaxis.set_major_formatter(PercentFormatter(1.0, decimals=0))
    ax.yaxis.set_major_formatter(PercentFormatter(1.0, decimals=0))
    ax.set_xlabel("Retorno pedido (punto de la ε-restricción)")
    ax.set_ylabel("Riesgo extra frente al óptimo")
    ax.legend(loc="upper left")
    graficas.guardar(fig, f"brecha_riesgo_{etiqueta}")


def figura_tiempos(tabla, K):
    import matplotlib.pyplot as plt
    graficas.estilo()
    fig, ax = plt.subplots(figsize=(3.5, 2.4))
    for metodo in ["epsilon", "suma_ponderada", "nsga2"]:
        d = tabla[tabla.metodo == metodo].sort_values("N")
        ax.plot(d.N, d.tiempo_por_punto_s, marker=graficas.MARCADOR[metodo],
                color=graficas.COLOR[metodo], label=graficas.NOMBRE[metodo], ms=4)
        if metodo == "nsga2":
            ax.errorbar(d.N, d.tiempo_por_punto_s, yerr=d.tiempo_por_punto_s_de, fmt="none",
                        color=graficas.COLOR[metodo], capsize=2, lw=0.8)
    ax.set_yscale("log")
    ax.set_xticks(sorted(tabla.N.unique()))
    ax.set_xlabel("Número de acciones $N$")
    ax.set_ylabel("Tiempo por punto de la frontera (s)")
    ax.legend(loc="center right")
    graficas.guardar(fig, f"tiempo_vs_N_K{K}")


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--n", type=int, nargs="+", default=[30, 60, 100])
    p.add_argument("--K", type=int, default=5)
    p.add_argument("--semillas", type=int, default=10)
    args = p.parse_args()

    tablas, semillas = [], []
    for n in args.n:
        tabla, ps, datos_fig = comparar(n, args.K, args.semillas)
        tablas.append(tabla)
        semillas.append(ps)
        if n == 30:
            figura_fronteras(*datos_fig, f"N{n}_K{args.K}")
    tabla = pd.concat(tablas, ignore_index=True)
    tabla.to_csv(RES / f"comparacion_K{args.K}.csv", index=False)
    pd.concat(semillas, ignore_index=True).to_csv(
        RES / f"comparacion_por_semilla_K{args.K}.csv", index=False)
    figura_tiempos(tabla, args.K)

    cols = ["N", "metodo", "puntos", "hipervolumen", "hipervolumen_de", "igd", "igd_de",
            "brecha_media", "brecha_max", "tiempo_s", "tiempo_por_punto_s",
            "no_soportados_vistos", "no_soportados"]
    with pd.option_context("display.width", 200, "display.max_columns", 20):
        print(tabla[cols].round(4).to_string(index=False))


if __name__ == "__main__":
    main()
