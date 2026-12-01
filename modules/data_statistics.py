import pandas as pd


def calculate_statistics(df):

    if df is None or df.empty:
        raise ValueError("Data katalog kosong.")

    total_events = len(df)

    magnitude = df["magnitude"].dropna()
    depth = df["depth"].dropna()

    statistics = {
        "total_events": total_events,
        "average_magnitude": magnitude.mean(),
        "maximum_magnitude": magnitude.max(),
        "minimum_magnitude": magnitude.min(),
        "average_depth": depth.mean(),
        "maximum_depth": depth.max(),
        "minimum_depth": depth.min()
    }

    # Klasifikasi kedalaman
    statistics["shallow"] = (depth <= 70).sum()

    statistics["intermediate"] = (
        (depth > 70) & (depth <= 300)
    ).sum()

    statistics["deep"] = (depth > 300).sum()

    # Statistik berdasarkan tahun
    yearly = (
        df.dropna(subset=["origin_time"])
        .assign(
            year=lambda x: x["origin_time"].dt.year
        )
        .groupby("year")
        .size()
        .reset_index(name="jumlah_gempa")
    )

    return statistics, yearly
