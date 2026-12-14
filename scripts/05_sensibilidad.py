"""Paso 5 (Integrante 4): análisis de sensibilidad y evaluación fuera de muestra.

Todo con la ε-restricción exacta (exacto.epsilon_restriccion) sobre N = 30.
La pregunta no es solo cuánto cambia la frontera, sino cómo cambia la DECISIÓN:
qué acciones compra el gestor en la rodilla y con qué pesos.

1. Cardinalidad K en {2, 3, 4, 5, 8, 10, 30} con l = 0,05 y u = 0,40.
   K = 2 no es factible con u = 0,40 (K*u < 1): se reporta y se salta.
2. Peso máximo u en {0,25, 0,40, 0,60, 1,00} con K = 5 y l = 0,05.
3. Fuera de muestra (8-feb-2017 a 7-feb-2018): cada portafolio de la frontera
   base (K = 5, u = 0,40) y la rodilla de cada K se evalúan con los retornos
   diarios reales de ese año (pesos fijos, rebalanceo diario, como se estimó
   mu), frente a pesos iguales en las 30 acciones (1/N).

Para cada caso se guarda: puntos no dominados, puntos no soportados, número
de cambios de acciones a lo largo de la frontera, caídas del multiplicador,
rodilla (volatilidad, retorno, acciones, λ) y los dos extremos.

Uso:  python scripts/05_sensibilidad.py              (~5-10 min)
      python scripts/05_sensibilidad.py --puntos 30  (más rápido)
      python scripts/05_sensibilidad.py --escala     (además: N = 60 y 100 con 50 puntos,
                                                     para ver si los no soportados dependen
                                                     de la malla; ~10 min más)
Salidas:
  resultados/frontera_epsilon_N30_K{K}_u{u}.csv  (una por caso)
  resultados/sensibilidad_K_N30.csv, resultados/sensibilidad_u_N30.csv
  resultados/fuera_muestra_N30_K5.csv, resultados/fuera_muestra_rodillas_N30.csv
  resultados/resumen_sensibilidad_N30.json
  con --escala: resultados/frontera_epsilon_N{60,100}_K5_malla50.csv,
                resultados/resumen_malla50_K5.json
  figuras/sensibilidad_K_N30.pdf, figuras/sensibilidad_u_N30.pdf,
  figuras/fuera_muestra_N30_K5.pdf
"""
import argparse
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from pareto_portafolio import datos, exacto, graficas, modelo, pareto  # noqa: E402
from pareto_portafolio.datos import RAIZ, SESIONES_POR_ANIO  # noqa: E402

RES = RAIZ / "resultados"
VALORES_K = [2, 3, 4, 5, 8, 10, 30]
VALORES_U = [0.25, 0.40, 0.60, 1.00]
BASE = {"K": 5, "l": 0.05, "u": 0.40}
TOL = 1e-5


def F_de(df):
    return np.column_stack([df.riesgo.to_numpy(), -df.retorno.to_numpy()])


def pesos(df, tickers):
    return df[[f"w_{t}" for t in tickers]].to_numpy()


def soporte(x):
    return frozenset(np.flatnonzero(x > TOL))


def nombres(idx, tickers):
    return sorted(tickers[i] for i in idx)


def etiqueta(n, K, u):
    return f"N{n}_K{K}_u{int(round(u * 100)):03d}"


def frontera_caso(d, n, K, u, l, puntos, limite):
    """Corre la ε-restricción (o la lee si ya existe) y devuelve el DataFrame."""
    ruta = RES / f"frontera_epsilon_{etiqueta(n, K, u)}.csv"
    inst = modelo.desde_datos(d, K=K, l=l, u=u)
    if ruta.exists():
        df = pd.read_csv(ruta)
        if len(df) == puntos:
            print(f"  (leído {ruta.name})")
            return inst, df, float(df.tiempo_s.sum())
    t0 = time.perf_counter()
    df = exacto.epsilon_restriccion(inst, puntos, limite_tiempo=limite)
    t = time.perf_counter() - t0
    df.to_csv(ruta, index=False)
    return inst, df, t


def describir_caso(inst, df, t_total):
    """Resumen de una frontera: forma, rodilla y extremos."""
    tick = list(inst.tickers)
    F = F_de(df)
    nd = pareto.no_dominados(F)
    e = df[nd].sort_values("riesgo").reset_index(drop=True)
    Fe = F_de(e)
    sop = pareto.soportados(Fe)
    X = pesos(e, tick)
    soportes = [soporte(x) for x in X]
    cambios = sum(soportes[k] != soportes[k - 1] for k in range(1, len(soportes)))
    lam = e.multiplicador.to_numpy()
    caidas = int(np.sum(np.diff(lam) < -1e-6 * np.nanmax(np.abs(lam))))
    k = pareto.rodilla(Fe)
    rod = e.iloc[k]
    return {
        "puntos_no_dominados": int(nd.sum()),
        "no_soportados": int((~sop).sum()),
        "cambios_de_acciones": int(cambios),
        "caidas_lambda": caidas,
        "acciones_distintas_usadas": int(len(set().union(*soportes))),
        "vol_min": float(e.volatilidad.iloc[0]), "ret_vol_min": float(e.retorno.iloc[0]),
        "vol_ret_max": float(e.volatilidad.iloc[-1]), "ret_max": float(e.retorno.iloc[-1]),
        "rodilla_vol": float(rod.volatilidad), "rodilla_ret": float(rod.retorno),
        "rodilla_lambda": float(rod.multiplicador),
        "rodilla_n_activos": int(rod.n_activos),
        "rodilla_portafolio": rod.portafolio,
        "portafolio_vol_min": e.portafolio.iloc[0],
        "portafolio_ret_max": e.portafolio.iloc[-1],
        "tiempo_total_s": round(t_total, 2),
        "optimos": int(e.estado.isin(["optimal", "gaplimit"]).sum()),
        "gap_max": float(e.gap.max()),
        "_rodilla_x": X[k], "_frontera": e,
    }


def comparar_con_base(x, x_base, tickers):
    s, s0 = soporte(x), soporte(x_base)
    return {"entran": ", ".join(nombres(s - s0, tickers)),
            "salen": ", ".join(nombres(s0 - s, tickers))}


def barrido(d, n, nombre, valores, puntos, limite):
    filas, frentes = [], {}
    for v in valores:
        K = v if nombre == "K" else BASE["K"]
        u = v if nombre == "u" else BASE["u"]
        l = BASE["l"]
        if K * u < 1 - 1e-9:
            print(f"[{nombre}={v}] infactible: K*u = {K * u:.2f} < 1")
            filas.append({nombre: v, "K": K, "u": u, "l": l, "factible": False})
            continue
        print(f"[{nombre}={v}] K={K} u={u:.2f} l={l:.2f}, {puntos} puntos")
        inst, df, t = frontera_caso(d, n, K, u, l, puntos, limite)
        r = describir_caso(inst, df, t)
        frentes[v] = r
        print(f"  rodilla: vol {r['rodilla_vol']:.1%} ret {r['rodilla_ret']:.1%} "
              f"λ={r['rodilla_lambda']:.3f}  {r['rodilla_portafolio']}")
        print(f"  no soportados {r['no_soportados']}, cambios de acciones "
              f"{r['cambios_de_acciones']}, {t:.1f} s")
        filas.append({nombre: v, "K": K, "u": u, "l": l, "factible": True,
                      **{c: val for c, val in r.items() if not c.startswith("_")}})
    tickers = list(d.tickers)
    base_v = BASE[nombre]
    if base_v in frentes:
        for f in filas:
            if f.get("factible"):
                f.update(comparar_con_base(frentes[f[nombre]]["_rodilla_x"],
                                           frentes[base_v]["_rodilla_x"], tickers))
    return pd.DataFrame(filas), frentes


def desempeno(r_diarios, X):
    """Retorno y volatilidad anualizados de cada fila de pesos X, con los
    retornos diarios reales (pesos fijos, rebalanceo diario)."""
    R = r_diarios.to_numpy() @ X.T  # (días, portafolios)
    ret = R.mean(axis=0) * SESIONES_POR_ANIO
    vol = R.std(axis=0, ddof=1) * np.sqrt(SESIONES_POR_ANIO)
    acumulado = np.prod(1 + R, axis=0) - 1
    return ret, vol, acumulado


def fuera_de_muestra(d, frentes_K):
    tickers = list(d.tickers)
    base = frentes_K[BASE["K"]]
    e = base["_frontera"]
    X = pesos(e, tickers)
    ret_r, vol_r, acum = desempeno(d.retornos_prueba, X)
    k_rod = int(np.flatnonzero(np.isclose(e.retorno, base["rodilla_ret"]))[0])
    df = pd.DataFrame({
        "ret_estimado": e.retorno, "vol_estimada": e.volatilidad,
        "ret_real": ret_r, "vol_real": vol_r, "acumulado_real": acum,
        "es_rodilla": np.arange(len(e)) == k_rod, "portafolio": e.portafolio,
    })
    # Pesos iguales en las N acciones (1/N), como referencia sencilla
    x_ig = np.full((1, len(tickers)), 1 / len(tickers))
    r_ig, v_ig, a_ig = desempeno(d.retornos_prueba, x_ig)
    # ¿Qué puntos de la frontera estimada siguen siendo no dominados con los datos reales?
    F_real = np.column_stack([vol_r ** 2, -ret_r])
    nd_real = pareto.no_dominados(F_real)
    df["no_dominado_real"] = nd_real
    df.to_csv(RES / "fuera_muestra_N30_K5.csv", index=False)

    # Rodilla de cada K, fuera de muestra
    filas = []
    for K, r in frentes_K.items():
        x = r["_rodilla_x"][None, :]
        rr, vv, aa = desempeno(d.retornos_prueba, x)
        filas.append({"K": K, "ret_estimado": r["rodilla_ret"], "vol_estimada": r["rodilla_vol"],
                      "ret_real": float(rr[0]), "vol_real": float(vv[0]),
                      "acumulado_real": float(aa[0]),
                      "portafolio": r["rodilla_portafolio"]})
    filas.append({"K": "1/N", "ret_estimado": float(d.mu.mean()),
                  "vol_estimada": float(np.sqrt(x_ig @ d.sigma @ x_ig.T)[0, 0]),
                  "ret_real": float(r_ig[0]), "vol_real": float(v_ig[0]),
                  "acumulado_real": float(a_ig[0]), "portafolio": "pesos iguales (30)"})
    rod = pd.DataFrame(filas)
    rod.to_csv(RES / "fuera_muestra_rodillas_N30.csv", index=False)

    corr_ret = float(np.corrcoef(e.retorno, ret_r)[0, 1])
    corr_vol = float(np.corrcoef(e.volatilidad, vol_r)[0, 1])
    resumen = {
        "periodo_prueba": [str(d.retornos_prueba.index.min().date()),
                           str(d.retornos_prueba.index.max().date())],
        "sesiones_prueba": int(len(d.retornos_prueba)),
        "rodilla": {"ret_estimado": float(e.retorno.iloc[k_rod]),
                    "vol_estimada": float(e.volatilidad.iloc[k_rod]),
                    "ret_real": float(ret_r[k_rod]), "vol_real": float(vol_r[k_rod]),
                    "acumulado_real": float(acum[k_rod]),
                    "puesto_ret_real": int((ret_r > ret_r[k_rod]).sum()) + 1,
                    "puesto_ret_sobre_vol_real": int(((ret_r / vol_r) > ret_r[k_rod] / vol_r[k_rod]).sum()) + 1,
                    "no_dominada_real": bool(nd_real[k_rod])},
        "pesos_iguales": {"ret_real": float(r_ig[0]), "vol_real": float(v_ig[0]),
                          "acumulado_real": float(a_ig[0])},
        "frontera": {"puntos": int(len(e)),
                     "no_dominados_reales": int(nd_real.sum()),
                     "vol_real_menor_que_estimada": int((vol_r < e.volatilidad).sum()),
                     "ret_real_mayor_que_estimado": int((ret_r > e.retorno).sum()),
                     "corr_ret_estimado_real": corr_ret,
                     "corr_vol_estimada_real": corr_vol,
                     "superan_1N_en_ret": int((ret_r > r_ig[0]).sum()),
                     "superan_1N_en_ret_sobre_vol": int(((ret_r / vol_r) > r_ig[0] / v_ig[0]).sum()),
                     "ret_real_min": float(ret_r.min()), "ret_real_max": float(ret_r.max()),
                     "vol_real_min": float(vol_r.min()), "vol_real_max": float(vol_r.max())},
    }
    return df, rod, resumen


def figura_barrido(frentes, nombre, valores, archivo, markowitz=None):
    import matplotlib.pyplot as plt
    from matplotlib import colormaps

    graficas.estilo()
    fig, ax = plt.subplots(figsize=(3.5, 2.8))
    if markowitz is not None:
        ax.plot(markowitz.volatilidad, markowitz.retorno, color=graficas.GRIS, lw=1.0,
                ls="--", label="Markowitz sin cardinalidad", zorder=1)
    vals = [v for v in valores if v in frentes]
    cmap = colormaps["Blues"]
    for j, v in enumerate(vals):
        e = frentes[v]["_frontera"]
        c = cmap(0.35 + 0.65 * j / max(len(vals) - 1, 1))
        txt = f"K = {v}" if nombre == "K" else f"u = {v:.2f}".replace(".", ",")
        ax.plot(e.volatilidad, e.retorno, color=c, lw=1.1, marker="o", ms=2, label=txt,
                zorder=2 + j)
        r = frentes[v]
        ax.scatter([r["rodilla_vol"]], [r["rodilla_ret"]], s=26, marker="D",
                   facecolor="white", edgecolor=c, linewidth=1.1, zorder=10)
    graficas.ejes_porcentaje(ax)
    ax.legend(loc="lower right", ncol=1)
    graficas.guardar(fig, archivo)


def figura_fuera_muestra(df, resumen):
    import matplotlib.pyplot as plt

    graficas.estilo()
    fig, ax = plt.subplots(figsize=(3.5, 2.8))
    for i in range(len(df)):
        ax.plot([df.vol_estimada[i], df.vol_real[i]], [df.ret_estimado[i], df.ret_real[i]],
                color="#d0d0d0", lw=0.5, zorder=1)
    ax.plot(df.vol_estimada, df.ret_estimado, "o-", ms=2.5, lw=1.0,
            color=graficas.COLOR["epsilon"], label="Estimado (2013–2017)", zorder=3)
    ax.scatter(df.vol_real, df.ret_real, s=12, marker="o", facecolor="white",
               edgecolor=graficas.COLOR["epsilon"], linewidth=0.8, zorder=3,
               label="Real (2017–2018)")
    k = df.index[df.es_rodilla][0]
    ax.scatter([df.vol_estimada[k], df.vol_real[k]], [df.ret_estimado[k], df.ret_real[k]],
               s=34, marker="D", color=graficas.TEXTO, zorder=5, label="Rodilla")
    ig = resumen["pesos_iguales"]
    ax.scatter([ig["vol_real"]], [ig["ret_real"]], s=34, marker="X", color=graficas.GRIS,
               zorder=5, label="Pesos iguales 1/N (real)")
    graficas.ejes_porcentaje(ax)
    ax.legend(loc="lower right")
    graficas.guardar(fig, "fuera_muestra_N30_K5")


def escala_malla50(puntos=50, limite=60.0):
    """Repite la ε-restricción base (K = 5) en N = 60 y 100 con la misma malla
    que N = 30, porque con 20 puntos se ven menos saltos."""
    out = {}
    for n in (60, 100):
        d = datos.cargar_procesados(n)
        inst = modelo.desde_datos(d, **BASE)
        t0 = time.perf_counter()
        df = exacto.epsilon_restriccion(inst, puntos, limite_tiempo=limite)
        t = time.perf_counter() - t0
        df.to_csv(RES / f"frontera_epsilon_N{n}_K5_malla{puntos}.csv", index=False)
        F = F_de(df)
        nd = pareto.no_dominados(F)
        out[n] = {"no_dominados": int(nd.sum()),
                  "no_soportados": int((~pareto.soportados(F[nd])).sum()),
                  "tiempo_total_s": round(t, 1), "s_por_punto": round(float(df.tiempo_s.mean()), 2),
                  "gap_max": float(df.gap.max()), "estados": df.estado.value_counts().to_dict()}
        print(n, out[n])
    (RES / f"resumen_malla{puntos}_K5.json").write_text(json.dumps(out, indent=2))


def limpiar(r):
    return {c: v for c, v in r.items() if not c.startswith("_")}


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--n", type=int, default=30)
    p.add_argument("--puntos", type=int, default=50, help="puntos de la malla epsilon por caso")
    p.add_argument("--limite", type=float, default=60.0, help="segundos por subproblema")
    p.add_argument("--sin-figuras", action="store_true")
    p.add_argument("--escala", action="store_true", help="también N = 60 y 100 con 50 puntos")
    args = p.parse_args()
    RES.mkdir(exist_ok=True)

    d = datos.cargar_procesados(args.n)
    print("=== Sensibilidad en K ===")
    tabla_K, frentes_K = barrido(d, args.n, "K", VALORES_K, args.puntos, args.limite)
    tabla_K.to_csv(RES / f"sensibilidad_K_N{args.n}.csv", index=False)
    print("=== Sensibilidad en u ===")
    tabla_u, frentes_u = barrido(d, args.n, "u", VALORES_U, args.puntos, args.limite)
    tabla_u.to_csv(RES / f"sensibilidad_u_N{args.n}.csv", index=False)
    print("=== Fuera de muestra ===")
    df_fm, rod_fm, res_fm = fuera_de_muestra(d, frentes_K)
    print(json.dumps(res_fm, indent=2, ensure_ascii=False))
    print(rod_fm.to_string(index=False))

    resumen = {
        "N": args.n, "puntos_por_caso": args.puntos, "base": BASE,
        "K": {str(k): limpiar(r) for k, r in frentes_K.items()},
        "u": {f"{u:.2f}": limpiar(r) for u, r in frentes_u.items()},
        "infactibles": [{"K": k, "u": BASE["u"]} for k in VALORES_K if k * BASE["u"] < 1 - 1e-9],
        "fuera_de_muestra": res_fm,
    }
    (RES / f"resumen_sensibilidad_N{args.n}.json").write_text(
        json.dumps(resumen, indent=2, ensure_ascii=False))

    if args.escala:
        print("=== N = 60 y 100 con 50 puntos ===")
        escala_malla50(limite=args.limite)
    if args.sin_figuras:
        return
    ruta_mk = RES / f"frontera_markowitz_N{args.n}.csv"
    mk = pd.read_csv(ruta_mk) if ruta_mk.exists() else None
    figura_barrido(frentes_K, "K", VALORES_K, f"sensibilidad_K_N{args.n}", mk)
    figura_barrido(frentes_u, "u", VALORES_U, f"sensibilidad_u_N{args.n}")
    figura_fuera_muestra(df_fm, res_fm)
    print("Figuras en figuras/: sensibilidad_K, sensibilidad_u, fuera_muestra")


if __name__ == "__main__":
    main()
