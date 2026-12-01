import streamlit as st
import pandas as pd

from pathlib import Path


# =========================================================
# 1. KONFIGURASI HALAMAN
# =========================================================

st.set_page_config(
    page_title="Download Results | SEISMAP",
    page_icon="📥",
    layout="wide",
)


# =========================================================
# 2. JUDUL HALAMAN
# =========================================================

st.title("Download Results")

st.write(
    """
    Pusat pengunduhan hasil pengolahan katalog gempa bumi.
    Unduh data, peta visualisasi, dan laporan dalam format
    yang telah disediakan oleh SEISMAP.
    """
)

st.divider()


# =========================================================
# 3. MEMERIKSA DATA HASIL PENGOLAHAN
# =========================================================

if "clean_df" not in st.session_state:

    st.warning(
        "Data hasil pengolahan belum tersedia. "
        "Silakan lakukan upload dan processing terlebih dahulu."
    )

    st.stop()


df = st.session_state.clean_df.copy()

if df.empty:

    st.warning(
        "Data hasil pengolahan masih kosong."
    )

    st.stop()


# =========================================================
# 4. INFORMASI KATALOG
# =========================================================

source = st.session_state.get(
    "selected_source",
    "Tidak diketahui",
)

total_data = len(df)

# Mengambil periode data
if "origin_time" in df.columns:

    dates = pd.to_datetime(
        df["origin_time"],
        errors="coerce",
    ).dropna()

    if not dates.empty:

        start_date = dates.min().strftime("%d %B %Y")
        end_date = dates.max().strftime("%d %B %Y")

        period = f"{start_date} - {end_date}"

    else:

        period = "Tidak tersedia"

else:

    period = "Tidak tersedia"


# Mengambil informasi peta
map_info = st.session_state.get(
    "map_result",
    None,
)

if map_info:

    region_name = map_info.get(
        "region_name",
        "Tidak diketahui",
    )

    map_title = map_info.get(
        "map_title",
        "Tidak diketahui",
    )

else:

    region_name = "Belum dibuat"
    map_title = "Belum dibuat"


# =========================================================
# 5. RINGKASAN HASIL PENGOLAHAN
# =========================================================

st.subheader("Ringkasan Hasil Pengolahan")

col1, col2, col3, col4 = st.columns(4)

with col1:

    st.metric(
        "Jumlah Data",
        f"{total_data:,}",
    )

with col2:

    st.metric(
        "Sumber Katalog",
        source,
    )

with col3:

    st.metric(
        "Wilayah Visualisasi",
        region_name,
    )

with col4:

    st.metric(
        "Status Peta",
        "Tersedia" if map_info else "Belum dibuat",
    )


st.caption(
    f"Periode katalog: {period}"
)

st.divider()


# =========================================================
# 6. DOWNLOAD DATA CSV
# =========================================================

st.subheader("📊 Processed Data")

st.write(
    """
    Unduh katalog gempa bumi yang telah melalui proses
    pemeriksaan, pembersihan, dan standardisasi data.
    """
)

with st.container(border=True):

    col1, col2 = st.columns([3, 1])

    with col1:

        st.markdown("### Data Katalog Gempa Bumi")

        st.caption(
            f"{total_data:,} kejadian gempa | Format CSV"
        )

    with col2:

        source_slug = str(source).lower().replace(
            " ",
            "_",
        )

        csv_data = df.to_csv(
            index=False,
        ).encode("utf-8-sig")

        st.download_button(
            label="Download CSV",
            data=csv_data,
            file_name=f"data_gempa_{source_slug}_bersih.csv",
            mime="text/csv",
            use_container_width=True,
            key="download_csv_results",
        )


st.divider()


# =========================================================
# 7. DOWNLOAD PETA PNG
# =========================================================

st.subheader("🗺️ Earthquake Map")

st.write(
    """
    Unduh hasil peta distribusi gempa bumi yang telah
    dibuat menggunakan Generic Mapping Tools (GMT).
    """
)

with st.container(border=True):

    if map_info:

        map_path = Path(
            map_info["output_path"]
        )

        if map_path.exists():

            col1, col2 = st.columns([3, 1])

            with col1:

                st.markdown("### Peta Hasil Visualisasi")

                st.caption(
                    f"{map_title} | Format PNG"
                )

            with col2:

                png_data = map_path.read_bytes()

                st.download_button(
                    label="Download PNG",
                    data=png_data,
                    file_name=map_path.name,
                    mime="image/png",
                    use_container_width=True,
                    key="download_png_results",
                )

            st.image(
                str(map_path),
                use_container_width=True,
            )

        else:

            st.warning(
                "File peta tidak ditemukan. "
                "Silakan buat ulang peta melalui halaman Visualization."
            )

    else:

        st.info(
            "Belum ada peta yang dibuat. "
            "Silakan buka halaman Visualization dan klik Generate Peta."
        )


st.divider()


# =========================================================
# 8. DOWNLOAD LAPORAN PDF
# =========================================================

st.subheader("📄 Processing Report")

st.write(
    """
    Unduh laporan hasil pengolahan yang berisi informasi
    katalog, statistik gempa, klasifikasi kedalaman,
    jumlah kejadian tahunan, dan peta visualisasi.
    """
)

with st.container(border=True):

    pdf_output_path = st.session_state.get(
        "pdf_output_path",
        None,
    )

    if pdf_output_path:

        pdf_path = Path(
            pdf_output_path
        )

        if pdf_path.exists():

            col1, col2 = st.columns([3, 1])

            with col1:

                st.markdown("### Laporan Hasil Pengolahan")

                st.caption(
                    f"{pdf_path.name} | Format PDF"
                )

            with col2:

                pdf_data = pdf_path.read_bytes()

                st.download_button(
                    label="Download PDF",
                    data=pdf_data,
                    file_name=pdf_path.name,
                    mime="application/pdf",
                    use_container_width=True,
                    key="download_pdf_results",
                )

        else:

            st.warning(
                "File laporan PDF tidak ditemukan. "
                "Silakan buat ulang laporan melalui halaman Visualization."
            )

    else:

        st.info(
            "Laporan PDF belum tersedia. "
            "Silakan buka halaman Visualization, "
            "kemudian klik Buat Laporan PDF."
        )


# =========================================================
# 9. INFORMASI FORMAT EKSPOR
# =========================================================

st.divider()

st.subheader("Informasi Format Ekspor")

col1, col2, col3 = st.columns(3)

with col1:

    st.markdown("### PNG")

    st.caption(
        "Format gambar untuk menyimpan dan mendokumentasikan "
        "hasil visualisasi peta gempa bumi."
    )

with col2:

    st.markdown("### CSV")

    st.caption(
        "Format data tabular untuk digunakan kembali "
        "dalam pengolahan dan analisis lanjutan."
    )

with col3:

    st.markdown("### PDF")

    st.caption(
        "Dokumen laporan yang berisi informasi "
        "dan ringkasan hasil pengolahan katalog gempa."
    )


# =========================================================
# 10. FOOTER
# =========================================================

st.divider()

st.caption(
    "SEISMAP | Seismicity Mapping Application",
    text_alignment="center",
)

st.caption(
    "Python • Streamlit • Generic Mapping Tools",
    text_alignment="center",
)
