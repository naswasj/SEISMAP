import subprocess
import tempfile
import math
from pathlib import Path

import pandas as pd


# =========================================================
# PENGATURAN DEFAULT PETA
# =========================================================

DEFAULT_REGION = {
    "longitude_min": 90.0,
    "longitude_max": 145.0,
    "latitude_min": -15.0,
    "latitude_max": 10.0,
}

PROJECTION = "-JM15c"


# =========================================================
# VALIDASI WILAYAH
# =========================================================

def validate_region(region):
    required_keys = [
        "longitude_min",
        "longitude_max",
        "latitude_min",
        "latitude_max",
    ]

    for key in required_keys:
        if key not in region:
            raise ValueError(
                f"Batas wilayah tidak memiliki nilai {key}."
            )

    lon_min = float(region["longitude_min"])
    lon_max = float(region["longitude_max"])
    lat_min = float(region["latitude_min"])
    lat_max = float(region["latitude_max"])

    if not (-180 <= lon_min <= 180 and -180 <= lon_max <= 180):
        raise ValueError(
            "Batas bujur harus berada antara -180 dan 180 derajat."
        )

    if not (-90 <= lat_min <= 90 and -90 <= lat_max <= 90):
        raise ValueError(
            "Batas lintang harus berada antara -90 dan 90 derajat."
        )

    if lon_min >= lon_max:
        raise ValueError(
            "Bujur maksimum harus lebih besar daripada minimum."
        )

    if lat_min >= lat_max:
        raise ValueError(
            "Lintang maksimum harus lebih besar daripada minimum."
        )

    return {
        "longitude_min": lon_min,
        "longitude_max": lon_max,
        "latitude_min": lat_min,
        "latitude_max": lat_max,
    }


# =========================================================
# INFORMASI KATALOG
# =========================================================

def get_map_information(df):
    period = "Periode tidak tersedia"

    if "origin_time" in df.columns:
        dates = pd.to_datetime(
            df["origin_time"],
            errors="coerce",
        ).dropna()

        if not dates.empty:
            start_date = dates.min().strftime("%d-%m-%Y")
            end_date = dates.max().strftime("%d-%m-%Y")

            period = (
                f"Periode: {start_date} s.d. {end_date}"
            )

    source = "Sumber tidak tersedia"

    if "source" in df.columns:
        sources = (
            df["source"]
            .dropna()
            .astype(str)
            .unique()
        )

        if len(sources) == 1:
            source = f"Sumber: {sources[0]}"

        elif len(sources) > 1:
            source = "Sumber: " + ", ".join(sources)

    return period, source


# =========================================================
# FILTER DATA BERDASARKAN WILAYAH
# =========================================================

def filter_region(df, region):
    region = validate_region(region)

    data = df.copy()

    data["longitude"] = pd.to_numeric(
        data["longitude"],
        errors="coerce",
    )

    data["latitude"] = pd.to_numeric(
        data["latitude"],
        errors="coerce",
    )

    # Menghilangkan koordinat yang tidak valid
    data = data.dropna(
        subset=["longitude", "latitude"]
    )

    inside = (
        (data["longitude"] >= region["longitude_min"])
        & (data["longitude"] <= region["longitude_max"])
        & (data["latitude"] >= region["latitude_min"])
        & (data["latitude"] <= region["latitude_max"])
    )

    filtered = data.loc[inside].copy()

    return filtered, len(data), len(filtered)


# =========================================================
# UTILITAS GMT
# =========================================================

def run_gmt(
    command,
    cwd=None,
    output_file=None,
    append=True,
):
    output_handle = None

    try:
        if output_file is not None:
            mode = "a" if append else "w"

            output_handle = open(
                output_file,
                mode,
                encoding="utf-8",
            )

        result = subprocess.run(
            command,
            cwd=cwd,
            stdout=(
                output_handle
                if output_handle
                else subprocess.PIPE
            ),
            stderr=subprocess.PIPE,
            text=True,
        )

        if result.returncode != 0:
            raise RuntimeError(
                "Terjadi kesalahan ketika menjalankan GMT:\n"
                + result.stderr
            )

        return result

    finally:
        if output_handle is not None:
            output_handle.close()


def get_region_argument(region):
    return (
        f"-R"
        f"{region['longitude_min']}/"
        f"{region['longitude_max']}/"
        f"{region['latitude_min']}/"
        f"{region['latitude_max']}"
    )


# =========================================================
# PENGATURAN SKALA JARAK
# =========================================================

def get_scale_length(region):
    """
    Menentukan panjang skala jarak secara dinamis
    berdasarkan lebar wilayah visualisasi.
    """

    lon_width = (
        region["longitude_max"] - region["longitude_min"]
    )

    center_lat = (
        region["latitude_min"] + region["latitude_max"]
    ) / 2

    approximate_width = (
        lon_width
        * 111.32
        * math.cos(math.radians(center_lat))
    )

    # Target panjang skala sekitar 1/6 lebar wilayah
    target = approximate_width / 6

    if target <= 0:
        return 1

    magnitude = 10 ** math.floor(math.log10(target))
    normalized = target / magnitude

    if normalized < 1.5:
        nice_value = 1

    elif normalized < 3.5:
        nice_value = 2

    elif normalized < 7.5:
        nice_value = 5

    else:
        nice_value = 10

    return max(
        1,
        int(nice_value * magnitude),
    )


# =========================================================
# PENGATURAN GRID KOORDINAT
# =========================================================

def get_grid_interval(region):
    lon_width = (
        region["longitude_max"]
        - region["longitude_min"]
    )

    lat_height = (
        region["latitude_max"]
        - region["latitude_min"]
    )

    largest_span = max(
        lon_width,
        lat_height,
    )

    if largest_span <= 2:
        return 0.25

    elif largest_span <= 5:
        return 0.5

    elif largest_span <= 10:
        return 1

    elif largest_span <= 20:
        return 2

    elif largest_span <= 40:
        return 5

    else:
        return 10


# =========================================================
# UKURAN SIMBOL EPISENTER
# =========================================================

def get_epicenter_symbol_size(region):
    """
    Ukuran simbol menyesuaikan rentang wilayah.
    """

    lon_width = (
        region["longitude_max"]
        - region["longitude_min"]
    )

    lat_height = (
        region["latitude_max"]
        - region["latitude_min"]
    )

    largest_span = max(
        lon_width,
        lat_height,
    )

    if largest_span <= 2:
        return 0.16

    elif largest_span <= 5:
        return 0.13

    elif largest_span <= 10:
        return 0.11

    elif largest_span <= 20:
        return 0.10

    else:
        return 0.09


# =========================================================
# MEMBUAT PETA DASAR
# =========================================================

def create_base_map(
    ps_file,
    region,
    title,
    period,
    source,
):
    region_arg = get_region_argument(region)
    grid_interval = get_grid_interval(region)

    # -----------------------------------------------------
    # UKURAN JUDUL MENYESUAIKAN PANJANG TEKS
    # -----------------------------------------------------

    title_length = len(title)

    if title_length <= 30:
        title_size = 15
    elif title_length <= 45:
        title_size = 13
    else:
        title_size = 11

    # -----------------------------------------------------
    # PETA DASAR
    # -----------------------------------------------------

    run_gmt(
        [
            "gmt",
            "psbasemap",
            region_arg,
            PROJECTION,

            (
                f"-Bxa{grid_interval:g}"
                f"f{grid_interval / 2:g}"
                f"g{grid_interval:g}"
            ),

            (
                f"-Bya{grid_interval:g}"
                f"f{grid_interval / 2:g}"
                f"g{grid_interval:g}"
            ),

            f"-BWSen+t{title}",

            "-P",
            "-K",

            "--MAP_FRAME_TYPE=plain",
            "--MAP_FRAME_PEN=0.8p,black",
            "--MAP_TICK_PEN_PRIMARY=0.5p,black",
            "--MAP_GRID_PEN_PRIMARY=0.25p,gray",

            f"--FONT_TITLE={title_size}p,Helvetica-Bold,black",

            # Ruang untuk judul dan informasi periode
            "--MAP_TITLE_OFFSET=0.85c",

            "--FONT_ANNOT_PRIMARY=8p,Helvetica,black",
            "--FONT_LABEL=8p,Helvetica,black",

            "-X2c",
            "-Y2c",
        ],
        output_file=ps_file,
        append=False,
    )

    # -----------------------------------------------------
    # GARIS PANTAI DAN DARATAN
    # -----------------------------------------------------

    run_gmt(
        [
            "gmt",
            "pscoast",
            region_arg,
            PROJECTION,

            # Resolusi garis pantai tinggi
            "-Dh",

            # Warna daratan dan lautan
            "-Glightgray",
            "-Slightblue",

            # Garis pantai
            "-W0.45p,black",

            # Batas negara
            "-N1/0.35p,gray",

            # Mempertahankan pulau-pulau kecil
            "-A0",

            "-O",
            "-K",
        ],
        output_file=ps_file,
    )

    # -----------------------------------------------------
    # PERIODE DATA
    # -----------------------------------------------------

    period_file = Path(ps_file).parent / "period.txt"

    period_file.write_text(
        period + "\n",
        encoding="utf-8",
    )

    run_gmt(
        [
            "gmt",
            "pstext",
            str(period_file),

            region_arg,
            PROJECTION,

            "-F+f9p,Helvetica-Bold,black+jTC+cTC",

            # Posisi relatif terhadap bagian atas peta
            "-D0c/0.79c",

            "-N",
            "-O",
            "-K",
        ],
        cwd=Path(ps_file).parent,
        output_file=ps_file,
    )

    # -----------------------------------------------------
    # SUMBER DATA
    # -----------------------------------------------------

    source_file = Path(ps_file).parent / "source.txt"

    source_file.write_text(
        source + "\n",
        encoding="utf-8",
    )

    run_gmt(
        [
            "gmt",
            "pstext",
            str(source_file),

            region_arg,
            PROJECTION,

            "-F+f7p,Helvetica,gray+jTC+cTC",

            # Baris sumber berada di bawah periode
            "-D0c/0.40c",

            "-N",
            "-O",
            "-K",
        ],
        cwd=Path(ps_file).parent,
        output_file=ps_file,
    )

# =========================================================
# KOMPAS DAN SKALA JARAK
# =========================================================

def add_map_elements(ps_file, region):
    region_arg = get_region_argument(region)

    scale_length = get_scale_length(region)

    center_lat = (
        region["latitude_min"]
        + region["latitude_max"]
    ) / 2

    run_gmt(
        [
            "gmt",
            "psbasemap",
            region_arg,
            PROJECTION,

            # -------------------------------------------------
            # SKALA JARAK
            # -------------------------------------------------

            (
                f"-LjBL+w{scale_length}k"
                f"+c{center_lat}"
                f"+f+lJarak"
                f"+o0.45c/0.45c"
            ),

            # -------------------------------------------------
            # KOMPAS UTARA SEDERHANA
            # -------------------------------------------------

            "-Tdn0.96/0.88+w1.30c",

            "--FONT_ANNOT_PRIMARY=9p,Helvetica-Bold,black",
            "--FONT_LABEL=9p,Helvetica,black",

            "--MAP_SCALE_HEIGHT=0.10c",

            "-O",
            "-K",
        ],
        output_file=ps_file,
    )

# =========================================================
# LEGENDA
# =========================================================

def add_legend(
    ps_file,
    legend_file,
    region,
):
    region_arg = get_region_argument(region)

    run_gmt(
        [
            "gmt",
            "pslegend",
            str(legend_file),

            region_arg,
            PROJECTION,

            "-DjBR+w5.0c+o0.25c/0.25c",
            "-F+gwhite+p0.5p,gray",
            "-C0.15c/0.12c",

            "--FONT_ANNOT_PRIMARY=7p,Helvetica,black",

            "-O",
            "-K",
        ],
        cwd=Path(ps_file).parent,
        output_file=ps_file,
    )


# =========================================================
# EKSPOR PETA
# =========================================================

def export_map(ps_file, output_path):
    output_path = Path(output_path)

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    output_prefix = output_path.with_suffix("")

    # Menutup file PostScript
    run_gmt(
        [
            "gmt",
            "psxy",
            "-T",
            "-O",
        ],
        cwd=Path(ps_file).parent,
        output_file=ps_file,
    )

    # Mengubah PostScript menjadi PNG
    run_gmt(
        [
            "gmt",
            "psconvert",
            str(ps_file),
            "-Tg",
            "-A+m0.8c",
            f"-F{output_prefix}",
        ],
        cwd=Path(ps_file).parent,
    )

    generated_file = output_prefix.with_suffix(".png")

    if not generated_file.exists():
        raise RuntimeError(
            "File PNG hasil peta tidak ditemukan."
        )

    if generated_file != output_path:
        generated_file.replace(output_path)

    return output_path


# =========================================================
# MEMBUAT LEGENDA BERDASARKAN JENIS PETA
# =========================================================

def create_legend(map_type):

    if map_type == "epicenter":
        return (
            "H 8p,Helvetica-Bold Simbol Peta\n"
            "S 0.25c c 0.12c red 0.25p,black "
            "0.45c Episenter gempa\n"
        )

    elif map_type == "magnitude":
        return (
            "H 8p,Helvetica-Bold Kategori Magnitudo\n"
            "S 0.25c c 0.12c green 0.25p,black "
            "0.45c Kecil (M < 4)\n"
            "S 0.25c c 0.12c yellow 0.25p,black "
            "0.45c Menengah (4 <= M < 5)\n"
            "S 0.25c c 0.12c orange 0.25p,black "
            "0.45c Besar (5 <= M < 6)\n"
            "S 0.25c c 0.12c red 0.25p,black "
            "0.45c Sangat besar (M >= 6)\n"
        )

    elif map_type == "depth":
        return (
            "H 8p,Helvetica-Bold Kategori Kedalaman\n"
            "S 0.25c c 0.12c green 0.25p,black "
            "0.45c Dangkal (<= 70 km)\n"
            "S 0.25c c 0.12c yellow 0.25p,black "
            "0.45c Menengah (> 70 - 300 km)\n"
            "S 0.25c c 0.12c red 0.25p,black "
            "0.45c Dalam (> 300 km)\n"
        )

    raise ValueError(
        "Jenis peta tidak dikenali."
    )


# =========================================================
# FUNGSI UMUM PEMBUATAN PETA
# =========================================================

def generate_map(
    df,
    output_path,
    region,
    title,
    map_type,
):
    if df.empty:
        raise ValueError(
            "Data tidak tersedia untuk dibuat peta."
        )

    region = validate_region(region)

    # -----------------------------------------------------
    # Filter koordinat berdasarkan wilayah
    # -----------------------------------------------------

    filtered, total_points, points_in_region = filter_region(
        df,
        region,
    )

    if filtered.empty:
        raise ValueError(
            "Tidak ada data gempa dalam batas wilayah yang dipilih."
        )

    period, source = get_map_information(filtered)

    output_path = Path(output_path)

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    with tempfile.TemporaryDirectory() as temp_dir:

        temp_dir = Path(temp_dir)

        ps_file = temp_dir / "map.ps"
        legend_file = temp_dir / "legend.txt"

        # -------------------------------------------------
        # Membuat peta dasar
        # -------------------------------------------------

        create_base_map(
            ps_file,
            region,
            title,
            period,
            source,
        )

        # -------------------------------------------------
        # Pengaturan simbol episenter
        # -------------------------------------------------

        if map_type == "epicenter":

            filtered["plot_size"] = (
                get_epicenter_symbol_size(region)
            )

            filtered["plot_color"] = "red"

        # -------------------------------------------------
        # Pengaturan simbol magnitudo
        # -------------------------------------------------

        elif map_type == "magnitude":

            filtered["magnitude"] = pd.to_numeric(
                filtered["magnitude"],
                errors="coerce",
            )

            filtered = filtered.dropna(
                subset=["magnitude"]
            )

            if filtered.empty:
                raise ValueError(
                    "Tidak ada nilai magnitudo yang valid."
                )

            filtered["category"] = pd.cut(
                filtered["magnitude"],
                bins=[
                    float("-inf"),
                    4,
                    5,
                    6,
                    float("inf"),
                ],
                labels=[
                    "Kecil",
                    "Menengah",
                    "Besar",
                    "Sangat besar",
                ],
                right=False,
            )

            colors = {
                "Kecil": "green",
                "Menengah": "yellow",
                "Besar": "orange",
                "Sangat besar": "red",
            }

            filtered["plot_color"] = (
                filtered["category"].map(colors)
            )

            filtered["plot_size"] = (
                0.05
                + filtered["magnitude"].clip(lower=0) * 0.025
            )

        # -------------------------------------------------
        # Pengaturan simbol kedalaman
        # -------------------------------------------------

        elif map_type == "depth":

            filtered["depth"] = pd.to_numeric(
                filtered["depth"],
                errors="coerce",
            )

            filtered = filtered.dropna(
                subset=["depth"]
            )

            filtered = filtered[
                filtered["depth"] >= 0
            ].copy()

            if filtered.empty:
                raise ValueError(
                    "Tidak ada nilai kedalaman yang valid."
                )

            filtered["category"] = pd.cut(
                filtered["depth"],
                bins=[
                    0,
                    70,
                    300,
                    float("inf"),
                ],
                labels=[
                    "Dangkal",
                    "Menengah",
                    "Dalam",
                ],
                include_lowest=True,
            )

            colors = {
                "Dangkal": "green",
                "Menengah": "yellow",
                "Dalam": "red",
            }

            filtered["plot_color"] = (
                filtered["category"].map(colors)
            )

            filtered["plot_size"] = 0.09

        else:
            raise ValueError(
                "Jenis peta tidak dikenali."
            )

        # -------------------------------------------------
        # Validasi data sebelum diplot
        # -------------------------------------------------

        filtered = filtered.dropna(
            subset=[
                "longitude",
                "latitude",
                "plot_size",
                "plot_color",
            ]
        ).copy()

        if filtered.empty:
            raise ValueError(
                "Tidak ada data valid untuk ditampilkan."
            )

        region_arg = get_region_argument(region)

        # -------------------------------------------------
        # Plot titik berdasarkan warna kategori
        # -------------------------------------------------

        categories = filtered["plot_color"].unique()

        for index, color in enumerate(categories):

            category_data = filtered[
                filtered["plot_color"] == color
            ]

            category_file = (
                temp_dir / f"points_{index}.txt"
            )

            category_data[
                [
                    "longitude",
                    "latitude",
                    "plot_size",
                ]
            ].to_csv(
                category_file,
                sep="\t",
                header=False,
                index=False,
            )

            run_gmt(
                [
                    "gmt",
                    "psxy",
                    str(category_file),

                    region_arg,
                    PROJECTION,

                    # Ukuran simbol dibaca dari kolom ketiga
                    "-Sc",

                    f"-G{color}",
                    "-W0.25p,black",

                    "-O",
                    "-K",
                ],
                cwd=temp_dir,
                output_file=ps_file,
            )

        # -------------------------------------------------
        # Membuat file legenda
        # -------------------------------------------------

        legend_file.write_text(
            create_legend(map_type),
            encoding="utf-8",
        )

        # -------------------------------------------------
        # Menambahkan kompas dan skala jarak
        # -------------------------------------------------

        add_map_elements(
            ps_file,
            region,
        )

        # -------------------------------------------------
        # Menambahkan legenda
        # -------------------------------------------------

        add_legend(
            ps_file,
            legend_file,
            region,
        )

        # -------------------------------------------------
        # Ekspor peta
        # -------------------------------------------------

        export_map(
            ps_file,
            output_path,
        )

    # -----------------------------------------------------
    # Informasi jumlah data
    # -----------------------------------------------------

    return {
        "output_path": str(output_path),

        # Jumlah data dengan koordinat valid
        "total_points": total_points,

        # Jumlah data yang berada dalam wilayah
        "points_in_region": points_in_region,

        # Jumlah data yang benar-benar berhasil diplot
        "mapped_points": len(filtered),

        # Jumlah data di luar batas wilayah
        "outside_region": total_points - points_in_region,

        # Data di dalam wilayah yang tidak berhasil diplot
        "invalid_plot_points": points_in_region - len(filtered),
    }


# =========================================================
# PETA DISTRIBUSI EPISENTER
# =========================================================

def generate_epicenter_map(
    df,
    output_path,
    region=None,
    title="Distribusi Episenter Gempa Bumi",
):
    if region is None:
        region = DEFAULT_REGION.copy()

    required_columns = [
        "longitude",
        "latitude",
    ]

    for column in required_columns:
        if column not in df.columns:
            raise ValueError(
                f"Kolom {column} tidak ditemukan dalam data."
            )

    return generate_map(
        df=df,
        output_path=output_path,
        region=region,
        title=title,
        map_type="epicenter",
    )


# =========================================================
# PETA DISTRIBUSI MAGNITUDO
# =========================================================

def generate_magnitude_map(
    df,
    output_path,
    region=None,
    title="Distribusi Magnitudo Gempa Bumi",
):
    if region is None:
        region = DEFAULT_REGION.copy()

    required_columns = [
        "longitude",
        "latitude",
        "magnitude",
    ]

    for column in required_columns:
        if column not in df.columns:
            raise ValueError(
                f"Kolom {column} tidak ditemukan dalam data."
            )

    return generate_map(
        df=df,
        output_path=output_path,
        region=region,
        title=title,
        map_type="magnitude",
    )


# =========================================================
# PETA DISTRIBUSI KEDALAMAN
# =========================================================

def generate_depth_map(
    df,
    output_path,
    region=None,
    title="Distribusi Kedalaman Gempa Bumi",
):
    if region is None:
        region = DEFAULT_REGION.copy()

    required_columns = [
        "longitude",
        "latitude",
        "depth",
    ]

    for column in required_columns:
        if column not in df.columns:
            raise ValueError(
                f"Kolom {column} tidak ditemukan dalam data."
            )

    return generate_map(
        df=df,
        output_path=output_path,
        region=region,
        title=title,
        map_type="depth",
    )
