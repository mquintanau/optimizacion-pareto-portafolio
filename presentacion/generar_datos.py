"""Genera presentacion/datos.js con las cifras que usan las gráficas de la presentación.

Uso:  python presentacion/generar_datos.py
(antes correr los scripts 01 a 05; solo lee resultados/ y data/processed/)
"""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "src"))
from pareto_portafolio import pareto  # noqa: E402

RES = RAIZ / "resultados"
spec = importlib.util.spec_from_file_location("comp", RAIZ / "scripts" / "04_comparacion.py")
comp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(comp)


def r(x, d=6):
    return [round(float(v), d) for v in x]


def puntos(df):
    return [{"x": round(float(v), 4), "y": round(float(m), 4)} for v, m in zip(df.volatilidad, df.retorno)]


datos = {}

# Activos N = 30
act = pd.read_csv(RES / "tabla_activos_N30.csv")
datos["activos"] = [{"t": t, "x": round(v, 4), "y": round(m, 4)}
                    for t, v, m in zip(act.ticker, act.volatilidad_anual, act.retorno_anual)]

# Frontera exacta, suma ponderada, NSGA-II (semilla de HV mediano) y Markowitz
eps = pd.read_csv(RES / "frontera_epsilon_N30_K5.csv").sort_values("retorno").reset_index(drop=True)
F = comp.F_de(eps)
nd = pareto.no_dominados(F)
eps = eps[nd].reset_index(drop=True)
F = comp.F_de(eps)
sop = pareto.soportados(F)
k = pareto.rodilla(F)
datos["eps"] = [{"x": round(v, 4), "y": round(m, 4), "s": bool(s), "lam": round(float(l), 4),
                 "p": p, "n": int(n)}
                for v, m, s, l, p, n in zip(eps.volatilidad, eps.retorno, sop, eps.multiplicador,
                                            eps.portafolio, eps.n_activos)]
datos["rodilla"] = {"x": round(float(eps.volatilidad[k]), 4), "y": round(float(eps.retorno[k]), 4),
                    "p": eps.portafolio[k], "lam": round(float(eps.multiplicador[k]), 4)}
sp = pd.read_csv(RES / "frontera_suma_ponderada_N30_K5.csv")
datos["sp"] = puntos(sp.drop_duplicates(subset=["riesgo", "retorno"]))
ps = pd.read_csv(RES / "comparacion_por_semilla_K5.csv")
ps30 = ps[ps.N == 30].sort_values("hipervolumen")
s_med = int(ps30.iloc[len(ps30) // 2].semilla)
ga = [pd.read_csv(RES / f"frontera_nsga2_N30_K5_s{s}.csv") for s in range(10)]
datos["nsga"] = puntos(ga[s_med])
datos["nsga_semilla"] = s_med
mk = pd.read_csv(RES / "frontera_markowitz_N30.csv").sort_values("retorno")
datos["markowitz"] = puntos(mk)

# Cambios de acciones a lo largo de la frontera
conjuntos = [frozenset(t.split(" ")[0] for t in p.split(", ")) for p in eps.portafolio]
datos["cambios_acciones"] = int(sum(a != b for a, b in zip(conjuntos, conjuntos[1:])))

# Brecha de riesgo por punto exacto
b_sp = comp.brecha_riesgo(pareto.frontera(comp.F_de(sp)), F)
b_ga = np.array([comp.brecha_riesgo(comp.F_de(g), F) for g in ga])
datos["brecha"] = {"ret": r(eps.retorno), "sp": r(b_sp), "nsga": r(b_ga.mean(axis=0)),
                   "nsga_de": r(b_ga.std(axis=0, ddof=1)), "no_sop": [bool(not s) for s in sop]}

# Tabla de comparación
tab = pd.read_csv(RES / "comparacion_K5.csv")
datos["comparacion"] = [
    {k2: (None if pd.isna(v) else (round(float(v), 6) if isinstance(v, (float, np.floating)) else v))
     for k2, v in fila.items()}
    for fila in tab[["N", "metodo", "puntos", "hipervolumen", "igd", "brecha_media", "brecha_max",
                     "tiempo_s", "tiempo_por_punto_s"]].to_dict("records")]
datos["malla50"] = json.loads((RES / "resumen_malla50_K5.json").read_text())

# Sensibilidad en K y u
sk = pd.read_csv(RES / "sensibilidad_K_N30.csv")
datos["sensK"] = []
for K in [3, 4, 5, 8, 10, 30]:
    f = pd.read_csv(RES / f"frontera_epsilon_N30_K{K}_u040.csv").sort_values("retorno")
    fila = sk[sk.K == K].iloc[0]
    datos["sensK"].append({"K": K, "pts": puntos(f), "ns": int(fila.no_soportados),
                           "rod": {"x": round(fila.rodilla_vol, 4), "y": round(fila.rodilla_ret, 4)},
                           "rod_p": fila.rodilla_portafolio, "lam": round(float(fila.rodilla_lambda), 3)})
su = pd.read_csv(RES / "sensibilidad_u_N30.csv")
datos["sensu"] = []
for u in [0.25, 0.40, 0.60, 1.00]:
    f = pd.read_csv(RES / f"frontera_epsilon_N30_K5_u{int(round(u * 100)):03d}.csv").sort_values("retorno")
    fila = su[np.isclose(su.u, u)].iloc[0]
    datos["sensu"].append({"u": u, "pts": puntos(f), "ns": int(fila.no_soportados),
                           "rod": {"x": round(fila.rodilla_vol, 4), "y": round(fila.rodilla_ret, 4)},
                           "max": fila.portafolio_ret_max})

# Fuera de muestra
fm = pd.read_csv(RES / "fuera_muestra_N30_K5.csv")
datos["fuera"] = [{"ex": round(a, 4), "ey": round(b, 4), "rx": round(c, 4), "ry": round(d, 4),
                   "rod": bool(e)}
                  for a, b, c, d, e in zip(fm.vol_estimada, fm.ret_estimado, fm.vol_real, fm.ret_real,
                                           fm.es_rodilla)]
datos["fuera_corr"] = {"ret": round(float(np.corrcoef(fm.ret_estimado, fm.ret_real)[0, 1]), 2),
                       "vol": round(float(np.corrcoef(fm.vol_estimada, fm.vol_real)[0, 1]), 2)}
rod = pd.read_csv(RES / "fuera_muestra_rodillas_N30.csv")
eq = rod[rod.K == "1/N"].iloc[0]
datos["igual"] = {"x": round(float(eq.vol_real), 4), "y": round(float(eq.ret_real), 4)}

salida = Path(__file__).with_name("datos.js")
salida.write_text("window.DATOS = " + json.dumps(datos, ensure_ascii=False) + ";\n", encoding="utf-8")
print(f"{salida.relative_to(RAIZ)}: {len(datos['eps'])} puntos exactos, rodilla {datos['rodilla']['p']}, "
      f"{datos['cambios_acciones']} cambios de acciones, semilla NSGA-II {s_med}, "
      f"corr. fuera de muestra {datos['fuera_corr']}")
