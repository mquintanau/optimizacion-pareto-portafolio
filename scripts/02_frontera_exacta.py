"""Paso 2 (Integrante 1): frontera de Pareto con los métodos exactos.

* epsilon-restricción: min riesgo s.a. retorno >= eps (MIQP, SCIP)
* suma ponderada:      min w*riesgo - (1-w)*retorno normalizados (MIQP, SCIP)
* referencia:          Markowitz sin cardinalidad (QP convexo)

Uso:  python scripts/02_frontera_exacta.py --n 30 --K 5 --l 0.05 --u 0.40
Salidas: resultados/frontera_{metodo}_N{n}_K{K}.csv, figuras/frontera_exacta_N{n}_K{K}.pdf
"""
import argparse
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import numpy as np  # noqa: E402

from pareto_portafolio import datos, exacto, graficas, modelo, pareto  # noqa: E402
from pareto_portafolio.datos import RAIZ  # noqa: E402


def F_de(df):
    return np.column_stack([df.riesgo.to_numpy(), -df.retorno.to_numpy()])


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--n", type=int, default=30)
    p.add_argument("--K", type=int, default=5)
    p.add_argument("--l", type=float, default=0.05)
    p.add_argument("--u", type=float, default=0.40)
    p.add_argument("--puntos", type=int, default=50, help="puntos de la malla epsilon")
    p.add_argument("--pesos", type=int, default=51, help="pesos de la suma ponderada")
    p.add_argument("--limite", type=float, default=60.0, help="segundos por subproblema")
    p.add_argument("--sin-figura", action="store_true")
    args = p.parse_args()

    d = datos.cargar_procesados(args.n)
    inst = modelo.desde_datos(d, K=args.K, l=args.l, u=args.u)
    etiqueta = f"N{args.n}_K{args.K}"
    salida = RAIZ / "resultados"
    salida.mkdir(exist_ok=True)

    print(f"[ε-restricción] {args.puntos} puntos, {etiqueta}")
    t0 = time.perf_counter()
    eps = exacto.epsilon_restriccion(inst, args.puntos, limite_tiempo=args.limite, verbose=True)
    t_eps = time.perf_counter() - t0
    eps.to_csv(salida / f"frontera_epsilon_{etiqueta}.csv", index=False)

    print(f"[suma ponderada] {args.pesos} pesos")
    t0 = time.perf_counter()
    sp = exacto.frontera_suma_ponderada(inst, args.pesos, limite_tiempo=args.limite, verbose=True)
    t_sp = time.perf_counter() - t0
    sp.to_csv(salida / f"frontera_suma_ponderada_{etiqueta}.csv", index=False)


    # --- Resumen ---------------------------------------------------------------
    F_eps = F_de(eps)
    nd_eps = pareto.no_dominados(F_eps)
    frente = F_eps[nd_eps]
    sop = pareto.soportados(frente)
    F_sp = F_de(sp)
    distintos_sp = len(np.unique(np.round(F_sp, 10), axis=0))
    z_id, z_na = pareto.ideal(frente), pareto.nadir(frente)
    ref = np.array([1.1, 1.1])
    hv = lambda F: pareto.hipervolumen_2d(pareto.normalizar(F, z_id, z_na), ref)  # noqa: E731
    k = pareto.rodilla(frente)
    resumen = {
        "instancia": etiqueta, "K": args.K, "l": args.l, "u": args.u,
        "epsilon": {"subproblemas": len(eps), "no_dominados": int(nd_eps.sum()),
                    "no_soportados": int((~sop).sum()), "tiempo_total_s": round(t_eps, 2),
                    "tiempo_medio_s": round(eps.tiempo_s.mean(), 3),
                    "gap_max": float(eps.gap.max()), "hipervolumen": round(hv(F_eps), 4),
                    "optimos": int((eps.estado.isin(["optimal", "gaplimit"])).sum())},
        "suma_ponderada": {"subproblemas": len(sp), "puntos_distintos": int(distintos_sp),
                           "tiempo_total_s": round(t_sp, 2), "hipervolumen": round(hv(F_sp), 4)},
        "rodilla": {"volatilidad": float(np.sqrt(frente[k, 0])), "retorno": float(-frente[k, 1]),
                    "portafolio": eps[nd_eps].iloc[k].portafolio},
    }
    (salida / f"resumen_exacto_{etiqueta}.json").write_text(
        json.dumps(resumen, indent=2, ensure_ascii=False))
    print(json.dumps(resumen, indent=2, ensure_ascii=False))

    if args.sin_figura:
        return
    # --- Figura -------------------------------------------------------------------
    print("[referencia] Markowitz sin cardinalidad (solo para la figura)")
    libre = inst.con(K=inst.n, l=0.0)
    mk = exacto.epsilon_restriccion(libre, 40, relajado=True, limite_tiempo=args.limite)
    mk.to_csv(salida / f"frontera_markowitz_N{args.n}.csv", index=False)
    graficas.estilo()
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(3.5, 2.8))
    ax.plot(mk.volatilidad, mk.retorno, color=graficas.GRIS, lw=1.0, ls="--",
            label="Markowitz sin cardinalidad", zorder=1)
    e = eps[nd_eps]
    vol, ret = np.sqrt(frente[:, 0]), -frente[:, 1]
    ax.scatter(vol[sop], ret[sop], s=16, marker="o", color=graficas.COLOR["epsilon"],
               edgecolor="white", linewidth=0.5, zorder=3,
               label="ε-restricción: soportado")
    ax.scatter(vol[~sop], ret[~sop], s=16, marker="o", facecolor="white",
               edgecolor=graficas.COLOR["epsilon"], linewidth=1.0, zorder=3,
               label="ε-restricción: no soportado")
    ax.scatter(sp.volatilidad, sp.retorno, s=34, marker="s", facecolor="none",
               edgecolor=graficas.COLOR["suma_ponderada"], linewidth=0.9, zorder=4,
               label="Suma ponderada")
    ax.annotate("rodilla", (vol[k], ret[k]), xytext=(12, -14), textcoords="offset points",
                fontsize=7, color=graficas.TEXTO,
                arrowprops=dict(arrowstyle="-", color=graficas.TEXTO_2, lw=0.6))
    graficas.ejes_porcentaje(ax)
    ax.legend(loc="lower right")
    graficas.guardar(fig, f"frontera_exacta_{etiqueta}")
    print(f"Figura: figuras/frontera_exacta_{etiqueta}.pdf ({len(e)} puntos)")


if __name__ == "__main__":
    main()
