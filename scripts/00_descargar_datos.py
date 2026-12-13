"""Descarga el dataset de Kaggle (camnugent/sandp500) a data/raw/.

Solo hace falta si data/raw/all_stocks_5yr.csv no está (no se sube a git: pesa 29 MB).
Uso:  python scripts/00_descargar_datos.py
"""
import shutil
from pathlib import Path

import kagglehub

destino = Path(__file__).resolve().parents[1] / "data" / "raw"
destino.mkdir(parents=True, exist_ok=True)
carpeta = Path(kagglehub.dataset_download("camnugent/sandp500"))
shutil.copy(carpeta / "all_stocks_5yr.csv", destino / "all_stocks_5yr.csv")
print("Listo:", destino / "all_stocks_5yr.csv")
