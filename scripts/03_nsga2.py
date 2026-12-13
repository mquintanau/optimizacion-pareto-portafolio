"""Paso 3 (RESPONSABLE: Integrante 2): corre NSGA-II sobre la misma instancia.

Uso esperado:  python scripts/03_nsga2.py --n 30 --K 5 --semillas 10
Debe guardar resultados/frontera_nsga2_N{n}_K{K}_s{semilla}.csv (una por semilla)
con las columnas descritas en src/pareto_portafolio/nsga2.py.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

# TODO Integrante 2: argparse (--n --K --l --u --poblacion --generaciones --semillas),
# cargar datos con datos.cargar_procesados(n), crear la instancia con
# modelo.desde_datos(d, K=..., l=..., u=...) y llamar nsga2.resolver_nsga2 por semilla.
raise SystemExit("Pendiente (Integrante 2)")
