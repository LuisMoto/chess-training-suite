# config.py
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

STOCKFISH_PATH = BASE_DIR / "stockfish-windows-x86-64-avx2.exe"

IMAGES_DIR = BASE_DIR / "png merida"

DATA_FILE = BASE_DIR / "tarjetero_data.json"