import pandas as pd


# Pemetaan kolom dari setiap sumber katalog
COLUMN_MAPPING = {
    "BMKG": {
        "Origin Time": "origin_time",
        "Mag.": "magnitude",
        "Type": "magnitude_type",
        "Lat.": "latitude",
        "Long.": "longitude",
        "Depth": "depth",
        "Region": "region"
    },

    "USGS": {
        "time": "origin_time",
        "mag": "magnitude",
        "magType": "magnitude_type",
        "latitude": "latitude",
        "longitude": "longitude",
        "depth": "depth",
        "place": "region"
    }
}


def clean_catalog(df, source):
    """
    Membersihkan dan menyeragamkan katalog gempa BMKG atau USGS.
    Data asli tidak diubah.
    """

    if source not in COLUMN_MAPPING:
        raise ValueError("Sumber katalog tidak dikenali.")

    # Salin data asli
    data = df.copy()

    # Hapus spasi berlebih pada nama kolom
    data.columns = data.columns.astype(str).str.strip()

    # Pastikan kolom wajib tersedia
    mapping = COLUMN_MAPPING[source]

    required_columns = [
        "origin_time",
        "magnitude",
        "latitude",
        "longitude"
    ]

    available_mapping = {
        old: new
        for old, new in mapping.items()
        if old in data.columns
    }

    data = data.rename(columns=available_mapping)

    missing_columns = [
        col for col in required_columns
        if col not in data.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Kolom wajib tidak ditemukan: {missing_columns}"
        )

    # Tambahkan kolom opsional jika tidak tersedia
    optional_columns = [
        "magnitude_type",
        "depth",
        "region"
    ]

    for col in optional_columns:
        if col not in data.columns:
            data[col] = pd.NA

    # Ambil kolom yang diperlukan
    data = data[
        [
            "origin_time",
            "latitude",
            "longitude",
            "depth",
            "magnitude",
            "magnitude_type",
            "region"
        ]
    ].copy()

    # Konversi waktu menjadi datetime
    data["origin_time"] = pd.to_datetime(
        data["origin_time"],
        format="mixed",
        errors="coerce",
        utc=True
    )

    # Konversi kolom numerik
    numeric_columns = [
        "latitude",
        "longitude",
        "depth",
        "magnitude"
    ]

    for col in numeric_columns:
        data[col] = pd.to_numeric(
            data[col],
            errors="coerce"
        )

    # Rapikan kolom teks
    for col in ["magnitude_type", "region"]:
        data[col] = data[col].astype("string").str.strip()

    # Periksa data yang wajib tersedia
    data["quality_status"] = "Valid"
    data["quality_note"] = ""

    required_values = [
        "origin_time",
        "latitude",
        "longitude",
        "magnitude"
    ]

    for col in required_values:
        invalid = data[col].isna()

        data.loc[invalid, "quality_status"] = "Perlu diperiksa"
        data.loc[invalid, "quality_note"] += (
            f"{col} kosong atau tidak valid; "
        )

    # Periksa rentang koordinat
    invalid_lat = ~data["latitude"].between(-90, 90)
    invalid_lon = ~data["longitude"].between(-180, 180)

    for mask, message in [
        (invalid_lat, "Latitude di luar rentang"),
        (invalid_lon, "Longitude di luar rentang")
    ]:
        data.loc[mask, "quality_status"] = "Perlu diperiksa"
        data.loc[mask, "quality_note"] += message + "; "

    # Kedalaman negatif dianggap tidak valid untuk analisis kedalaman
    invalid_depth = data["depth"] < 0

    data.loc[invalid_depth, "quality_note"] += (
        "Kedalaman negatif; "
    )

    data.loc[invalid_depth, "depth"] = pd.NA

    # Catat sumber katalog
    data["source"] = source

    # Pisahkan data valid dan perlu diperiksa
    valid_data = data[
        data["quality_status"] == "Valid"
    ].copy()

    invalid_data = data[
        data["quality_status"] != "Valid"
    ].copy()

    report = {
        "total_data": len(data),
        "valid_data": len(valid_data),
        "invalid_data": len(invalid_data)
    }

    return valid_data, invalid_data, report
