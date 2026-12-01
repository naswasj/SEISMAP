import streamlit as st
import sys
import re

from pathlib import Path

import pandas as pd


# =========================================================
# PENGATURAN DIREKTORI
# =========================================================

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(BASE_DIR))


# =========================================================
# IMPORT MODUL
# =========================================================

from modules.map_generator import (
    generate_epicenter_map,
    generate_magnitude_map,
    generate_depth_map,
    DEFAULT_REGION,
)

from modules.report_generator import generate_pdf_report

from config.settings import MAP_DIR, REPORT_DIR


# =========================================================
# KONFIGURASI HALAMAN
# =========================================================

st.set_page_config(
    page_title="Visualization | SEISMAP",
    page_icon="🌏",
    layout="wide",
)


# =========================================================
# JUDUL HALAMAN
# =========================================================

st.title("Visualisasi Distribusi Gempa Bumi")

st.write(
    "Halaman ini digunakan untuk membuat peta distribusi "
    "episenter, magnitudo, dan kedalaman gempa bumi "
    "berdasarkan katalog yang telah melalui proses pengolahan."
)

st.divider()


# =========================================================
# MEMERIKSA DATA
# =========================================================

if "clean_df" not in st.session_state:
    st.warning(
        "Data belum tersedia. Silakan lakukan upload dan "
        "pengolahan data terlebih dahulu."
    )
    st.stop()

df = st.session_state.clean_df.copy()

if df.empty:
    st.warning(
        "Data hasil pengolahan masih kosong."
    )
    st.stop()


# =========================================================
# VALIDASI KOLOM KOORDINAT
# =========================================================

required_coordinates = [
    "longitude",
    "latitude",
]

for column in required_coordinates:

    if column not in df.columns:

        st.error(
            f"Kolom {column} tidak ditemukan dalam data."
        )

        st.stop()


df["longitude"] = pd.to_numeric(
    df["longitude"],
    errors="coerce",
)

df["latitude"] = pd.to_numeric(
    df["latitude"],
    errors="coerce",
)

df = df.dropna(
    subset=["longitude", "latitude"]
)

if df.empty:

    st.warning(
        "Tidak terdapat koordinat gempa yang valid."
    )

    st.stop()


# =========================================================
# INFORMASI KATALOG
# =========================================================

source = st.session_state.get(
    "selected_source",
    "Tidak diketahui",
)

col1, col2 = st.columns(2)

with col1:

    st.metric(
        "Jumlah Data Gempa",
        f"{len(df):,}",
    )

with col2:

    st.metric(
        "Sumber Katalog",
        source,
    )


# =========================================================
# EKSPOR DATA CSV
# =========================================================

st.subheader("Ekspor Data Hasil Pengolahan")

export_df = st.session_state.clean_df.copy()

csv_data = export_df.to_csv(
    index=False
).encode("utf-8-sig")

source_slug = re.sub(
    r"[^a-zA-Z0-9]+",
    "_",
    str(source).lower(),
).strip("_")

st.download_button(
    label="Download Data CSV",
    data=csv_data,
    file_name=f"data_gempa_{source_slug}_bersih.csv",
    mime="text/csv",
    use_container_width=True,
)

st.caption(
    f"Data yang diekspor: {len(export_df):,} kejadian gempa."
)

st.divider()


# =========================================================
# PILIH JENIS PETA
# =========================================================

st.subheader("Jenis Visualisasi")

map_options = {
    "Distribusi Episenter": "epicenter",
    "Distribusi Magnitudo": "magnitude",
    "Distribusi Kedalaman": "depth",
}

selected_map = st.selectbox(
    "Pilih jenis peta yang ingin dibuat",
    list(map_options.keys()),
)

map_type = map_options[selected_map]


# =========================================================
# PENGATURAN NAMA WILAYAH
# =========================================================

st.divider()

st.subheader("Nama Wilayah")

region_name = st.text_input(
    "Masukkan nama wilayah penelitian",
    value="Indonesia",
    placeholder="Contoh: Yogyakarta, Jawa Barat, Papua",
    help=(
        "Nama ini akan ditampilkan pada judul peta. "
        "Nama wilayah diisi secara manual."
    ),
)

if not region_name.strip():

    st.error(
        "Nama wilayah harus diisi."
    )

    st.stop()


# =========================================================
# PENGATURAN BATAS WILAYAH
# =========================================================

st.divider()

st.subheader("Pengaturan Batas Wilayah")

st.caption(
    "Tentukan batas koordinat geografis wilayah yang ingin "
    "ditampilkan. Batas koordinat dapat disesuaikan "
    "dengan wilayah penelitian."
)

st.info(
    "Batas default: 90°–145° BT dan 15° LS–10° LU. "
    "Kamu dapat mengubahnya sesuai wilayah penelitian."
)

col1, col2 = st.columns(2)

with col1:

    longitude_min = st.number_input(
        "Bujur minimum (°)",
        min_value=-180.0,
        max_value=180.0,
        value=float(DEFAULT_REGION["longitude_min"]),
        step=0.5,
        format="%.2f",
    )

    longitude_max = st.number_input(
        "Bujur maksimum (°)",
        min_value=-180.0,
        max_value=180.0,
        value=float(DEFAULT_REGION["longitude_max"]),
        step=0.5,
        format="%.2f",
    )

with col2:

    latitude_min = st.number_input(
        "Lintang minimum (°)",
        min_value=-90.0,
        max_value=90.0,
        value=float(DEFAULT_REGION["latitude_min"]),
        step=0.5,
        format="%.2f",
    )

    latitude_max = st.number_input(
        "Lintang maksimum (°)",
        min_value=-90.0,
        max_value=90.0,
        value=float(DEFAULT_REGION["latitude_max"]),
        step=0.5,
        format="%.2f",
    )


# =========================================================
# VALIDASI BATAS WILAYAH
# =========================================================

if longitude_min >= longitude_max:

    st.error(
        "Bujur maksimum harus lebih besar daripada bujur minimum."
    )

    st.stop()


if latitude_min >= latitude_max:

    st.error(
        "Lintang maksimum harus lebih besar daripada lintang minimum."
    )

    st.stop()


selected_region = {
    "longitude_min": longitude_min,
    "longitude_max": longitude_max,
    "latitude_min": latitude_min,
    "latitude_max": latitude_max,
}


st.success(
    f"Wilayah visualisasi: "
    f"{longitude_min}° sampai {longitude_max}° bujur, "
    f"{latitude_min}° sampai {latitude_max}° lintang."
)


# =========================================================
# INFORMASI FILTER DATA
# =========================================================

inside_region = (
    (df["longitude"] >= longitude_min)
    & (df["longitude"] <= longitude_max)
    & (df["latitude"] >= latitude_min)
    & (df["latitude"] <= latitude_max)
)

mapped_count = int(inside_region.sum())

outside_count = len(df) - mapped_count

col1, col2 = st.columns(2)

with col1:

    st.metric(
        "Data dalam Wilayah",
        f"{mapped_count:,}",
    )

with col2:

    st.metric(
        "Data di Luar Wilayah",
        f"{outside_count:,}",
    )


if mapped_count == 0:

    st.warning(
        "Tidak ada data gempa dalam batas koordinat yang dipilih. "
        "Silakan ubah batas wilayah."
    )

    st.stop()


# =========================================================
# TOMBOL GENERATE PETA
# =========================================================

st.divider()

st.subheader("Pembuatan Peta")

generate_button = st.button(
    "Generate Peta",
    type="primary",
    use_container_width=True,
)


# =========================================================
# PROSES PEMBUATAN PETA
# =========================================================

if generate_button:

    MAP_DIR = Path(MAP_DIR)

    MAP_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    region_slug = re.sub(
        r"[^a-zA-Z0-9]+",
        "_",
        region_name.strip().lower(),
    ).strip("_")

    source_slug = re.sub(
        r"[^a-zA-Z0-9]+",
        "_",
        str(source).lower(),
    ).strip("_")


    if map_type == "epicenter":

        output_path = (
            MAP_DIR
            / f"peta_episenter_{region_slug}_{source_slug}.png"
        )

        generator = generate_epicenter_map


    elif map_type == "magnitude":

        output_path = (
            MAP_DIR
            / f"peta_magnitudo_{region_slug}_{source_slug}.png"
        )

        generator = generate_magnitude_map


    else:

        output_path = (
            MAP_DIR
            / f"peta_kedalaman_{region_slug}_{source_slug}.png"
        )

        generator = generate_depth_map


    map_title = (
        f"{selected_map} - {region_name.strip()}"
    )


    try:

        with st.spinner(
            "Sedang membuat peta menggunakan GMT..."
        ):

            result = generator(
                df=df,
                output_path=output_path,
                region=selected_region,
                title=map_title,
            )


        # Menyimpan hasil peta
        st.session_state["map_result"] = {
            "output_path": str(result["output_path"]),
            "map_title": map_title,
            "region_name": region_name.strip(),
            "region": selected_region.copy(),
            "source": source,
            "source_slug": source_slug,
            "region_slug": region_slug,
            "result": result,
        }

        # Menghapus PDF lama
        st.session_state.pop(
            "pdf_output_path",
            None,
        )

        st.success(
            "Peta berhasil dibuat!"
        )


    except Exception as error:

        st.error(
            f"Gagal membuat peta: {error}"
        )


# =========================================================
# MENAMPILKAN HASIL VISUALISASI
# =========================================================

if "map_result" in st.session_state:

    map_info = st.session_state["map_result"]

    map_path = Path(
        map_info["output_path"]
    )

    if map_path.exists():

        st.divider()

        st.subheader("Hasil Visualisasi")

        st.image(
            str(map_path),
            use_container_width=True,
        )

        result = map_info["result"]


        # -------------------------------------------------
        # STATISTIK HASIL PEMETAAN
        # -------------------------------------------------

        col1, col2, col3 = st.columns(3)

        with col1:

            st.metric(
                "Total Data",
                f"{result['total_points']:,}",
            )

        with col2:

            st.metric(
                "Data Ditampilkan",
                f"{result['mapped_points']:,}",
            )

        with col3:

            st.metric(
                "Data di Luar Wilayah",
                f"{result['outside_region']:,}",
            )


        # -------------------------------------------------
        # INFORMASI WILAYAH
        # -------------------------------------------------

        st.caption(
            f"Peta: {map_info['map_title']} | "
            f"Sumber katalog: {map_info['source']}"
        )


        # -------------------------------------------------
        # DOWNLOAD PNG
        # -------------------------------------------------

        with open(map_path, "rb") as file:

            st.download_button(
                label="Download Peta PNG",
                data=file,
                file_name=map_path.name,
                mime="image/png",
                use_container_width=True,
            )


        # =================================================
        # GENERATE PDF
        # =================================================

        st.divider()

        st.subheader("Laporan Hasil Pengolahan")

        st.write(
            "Buat laporan PDF yang berisi informasi katalog, "
            "statistik gempa, jumlah kejadian tahunan, "
            "klasifikasi kedalaman, dan peta hasil visualisasi."
        )

        pdf_button = st.button(
            "Buat Laporan PDF",
            type="primary",
            use_container_width=True,
        )


        if pdf_button:

            try:

                REPORT_DIR = Path(REPORT_DIR)

                REPORT_DIR.mkdir(
                    parents=True,
                    exist_ok=True,
                )

                pdf_path = (
                    REPORT_DIR
                    / f"laporan_seismap_"
                    f"{map_info['region_slug']}_"
                    f"{map_info['source_slug']}.pdf"
                )


                with st.spinner(
                    "Sedang menyusun laporan PDF..."
                ):

                    generate_pdf_report(
                        df=st.session_state.clean_df.copy(),
                        source=map_info["source"],
                        region_name=map_info["region_name"],
                        region=map_info["region"],
                        map_title=map_info["map_title"],
                        map_path=map_path,
                        output_path=pdf_path,
                    )


                st.session_state["pdf_output_path"] = str(
                    pdf_path
                )

                st.success(
                    "Laporan PDF berhasil dibuat!"
                )


            except Exception as error:

                st.error(
                    f"Gagal membuat laporan PDF: {error}"
                )


        # =================================================
        # DOWNLOAD PDF
        # =================================================

        if "pdf_output_path" in st.session_state:

            pdf_path = Path(
                st.session_state["pdf_output_path"]
            )

            if pdf_path.exists():

                with open(pdf_path, "rb") as file:

                    st.download_button(
                        label="Download Laporan PDF",
                        data=file,
                        file_name=pdf_path.name,
                        mime="application/pdf",
                        use_container_width=True,
                    )
