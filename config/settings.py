
from pathlib import Path

# Direktori utama proyek
BASE_DIR = Path(__file__).resolve().parent.parent

# Direktori data
RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"

# Direktori hasil
OUTPUT_DIR = BASE_DIR / "outputs"
MAP_DIR = OUTPUT_DIR / "maps"
TABLE_DIR = OUTPUT_DIR / "tables"
REPORT_DIR = OUTPUT_DIR / "reports"

# Sumber katalog
SOURCES = ["BMKG", "USGS"]

# Periode penelitian
START_DATE = "2021-01-01"
END_DATE = "2025-12-31"

# Batas koordinat wilayah Indonesia
REGION = {
    "longitude_min": 90,
    "longitude_max": 145,
    "latitude_min": -15,
    "latitude_max": 10
}

# Klasifikasi kedalaman (km)
DEPTH_CLASSES = {
    "Dangkal": (0, 70),
    "Menengah": (70, 300),
    "Dalam": (300, float("inf"))
}

