import streamlit as st
import sys
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(BASE_DIR))

from modules.data_cleaning import clean_catalog
from modules.data_statistics import calculate_statistics

st.set_page_config(
    page_title="Data Processing | SEISMAP",
    layout="wide"
)

st.title("Data Processing")
st.write(
    "Pembersihan dan standardisasi katalog gempa bumi "
    "dari BMKG maupun USGS."
)

st.divider()

# Periksa ketersediaan data
if st.session_state.get("raw_df") is None:
    st.warning(
        "Belum ada data katalog. Silakan unggah CSV "
        "terlebih dahulu melalui halaman Upload Data."
    )
    st.stop()

# Ambil data dari session
raw_df = st.session_state.raw_df
source = st.session_state.get("selected_source", "BMKG")

st.subheader("Informasi Katalog")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Sumber Data", source)

with col2:
    st.metric("Jumlah Data Awal", f"{len(raw_df):,}")

with col3:
    st.metric("Jumlah Kolom", len(raw_df.columns))

st.divider()

# Preview data awal
st.subheader("Preview Data Awal")
st.dataframe(
    raw_df.head(10),
    use_container_width=True
)

st.divider()

# Tombol pengolahan
st.subheader("Pembersihan dan Standardisasi")

st.write(
    "Klik tombol berikut untuk memulai proses "
    "pembersihan dan standardisasi katalog gempa."
)

if st.button("Mulai Pengolahan Data", type="primary"):

    try:
        with st.spinner("Sedang memproses katalog gempa..."):

            valid_df, invalid_df, report = clean_catalog(
                raw_df,
                source
            )

            st.session_state.clean_df = valid_df
            st.session_state.invalid_df = invalid_df
            st.session_state.processing_report = report

        st.success("Pengolahan data berhasil!")

    except Exception as error:
        st.error(f"Pengolahan gagal: {error}")

# Tampilkan hasil jika sudah diproses
if st.session_state.get("clean_df") is not None:

    valid_df = st.session_state.clean_df
    invalid_df = st.session_state.invalid_df
    report = st.session_state.processing_report

    st.divider()
    st.subheader("Hasil Pengolahan Data")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "Total Data",
            f"{report['total_data']:,}"
        )

    with col2:
        st.metric(
            "Data Valid",
            f"{report['valid_data']:,}"
        )

    with col3:
        st.metric(
            "Perlu Diperiksa",
            f"{report['invalid_data']:,}"
        )

    st.subheader("Data Hasil Standardisasi")

    st.dataframe(
        valid_df.head(20),
        use_container_width=True
    )

    st.subheader("Data yang Perlu Diperiksa")

    if len(invalid_df) > 0:
        st.dataframe(
            invalid_df,
            use_container_width=True
        )
    else:
        st.success("Tidak ditemukan data yang perlu diperiksa.")

    # Unduh data valid
    csv = valid_df.to_csv(
        index=False
    ).encode("utf-8-sig")

    st.download_button(
        label="Download Hasil Standardisasi (CSV)",
        data=csv,
        file_name=f"katalog_{source.lower()}_processed.csv",
        mime="text/csv"
    )
    
# =====================================
# STATISTIK GEMPA BUMI
# =====================================

if st.session_state.get("clean_df") is not None:

    st.divider()
    st.title("Statistik Gempa Bumi")

    valid_df = st.session_state.clean_df

    try:
        statistics, yearly = calculate_statistics(valid_df)

        # Statistik utama
        st.subheader("Ringkasan Statistik")

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric(
                "Jumlah Gempa",
                f"{statistics['total_events']:,}"
            )

        with col2:
            value = statistics["average_magnitude"]
            st.metric(
                "Magnitudo Rata-rata",
                f"{value:.2f}" if pd.notna(value) else "-"
            )

        with col3:
            value = statistics["maximum_magnitude"]
            st.metric(
                "Magnitudo Maksimum",
                f"{value:.2f}" if pd.notna(value) else "-"
            )

        col1, col2, col3 = st.columns(3)

        with col1:
            value = statistics["average_depth"]
            st.metric(
                "Kedalaman Rata-rata",
                f"{value:.2f} km" if pd.notna(value) else "-"
            )

        with col2:
            value = statistics["maximum_depth"]
            st.metric(
                "Kedalaman Maksimum",
                f"{value:.2f} km" if pd.notna(value) else "-"
            )

        with col3:
            value = statistics["minimum_depth"]
            st.metric(
                "Kedalaman Minimum",
                f"{value:.2f} km" if pd.notna(value) else "-"
            )

        # Klasifikasi kedalaman
        st.divider()
        st.subheader("Distribusi Kedalaman")

        depth_data = pd.DataFrame({
            "Klasifikasi": [
                "Dangkal (≤70 km)",
                "Menengah (>70–300 km)",
                "Dalam (>300 km)"
            ],
            "Jumlah Gempa": [
                statistics["shallow"],
                statistics["intermediate"],
                statistics["deep"]
            ]
        })

        st.bar_chart(
            depth_data.set_index("Klasifikasi")
        )

        st.dataframe(
            depth_data,
            use_container_width=True,
            hide_index=True
        )

        # Distribusi tahunan
        st.divider()
        st.subheader("Jumlah Gempa Berdasarkan Tahun")

        if not yearly.empty:
            st.bar_chart(
                yearly.set_index("year")
            )

            st.dataframe(
                yearly,
                use_container_width=True,
                hide_index=True
            )
        else:
            st.info("Data waktu kejadian belum tersedia.")

    except Exception as error:
        st.error(f"Gagal menghitung statistik: {error}")
