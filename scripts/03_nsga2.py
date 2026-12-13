"""Paso 3 (Integrante 2): NSGA-II sobre la misma instancia de los métodos exactos.

Uso:  python scripts/03_nsga2.py --n 30 60 100 --K 5 --semillas 10
Salidas: resultados/frontera_nsga2_N{n}_K{K}_s{semilla}.csv (una por semilla),
con las mismas columnas que la frontera de la ε-restricción.
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from pareto_portafolio import datos, modelo, nsga2  # noqa: E402
from pareto_portafolio.datos import RAIZ  # noqa: E402


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--n", type=int, nargs="+", default=[30])
    p.add_argument("--K", type=int, default=5)
    p.add_argument("--l", type=float, default=0.05)
    p.add_argument("--u", type=float, default=0.40)
    p.add_argument("--poblacion", type=int, default=100)
    p.add_argument("--generaciones", type=int, default=300)
    p.add_argument("--semillas", type=int, default=10)
    args = p.parse_args()

    salida = RAIZ / "resultados"
    salida.mkdir(exist_ok=True)
    for n in args.n:
        inst = modelo.desde_datos(datos.cargar_procesados(n), K=args.K, l=args.l, u=args.u)
        etiqueta = f"N{n}_K{args.K}"
        print(f"[NSGA-II] {etiqueta}, población {args.poblacion}, "
              f"{args.generaciones} generaciones, {args.semillas} semillas")
        for s in range(args.semillas):
            df = nsga2.resolver_nsga2(inst, args.poblacion, args.generaciones, semilla=s)
            df.to_csv(salida / f"frontera_nsga2_{etiqueta}_s{s}.csv", index=False)
            print(f"  semilla {s}: {len(df)} puntos no dominados en {df.tiempo_s.iloc[0]:.1f} s, "
                  f"retorno {df.retorno.min():.1%} a {df.retorno.max():.1%}")


if __name__ == "__main__":
    main()
