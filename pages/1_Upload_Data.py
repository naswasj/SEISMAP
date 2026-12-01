import streamlit as st
import sys
from pathlib import Path

# Mengenali direktori utama proyek
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(BASE_DIR))

from modules.data_loader import read_catalog


# Konfigurasi halaman
st.set_page_config(
    page_title="Upload Data | SEISMAP",
    layout="wide"
)


# Judul halaman
st.title("Upload Earthquake Catalog")

st.write(
    "Unggah katalog gempa bumi dari BMKG atau USGS "
    "dalam format CSV."
)

st.divider()


# Memilih sumber katalog
source = st.selectbox(
    "Pilih sumber katalog",
    ["BMKG", "USGS"]
)


# Reset data jika sumber katalog berubah
if st.session_state.get("selected_source") != source:

    st.session_state.selected_source = source
    st.session_state.raw_df = None
    st.session_state.raw_filename = None
    st.session_state.raw_file_bytes = None


# Informasi sumber
st.info(
    f"Sumber katalog yang dipilih: {source}"
)


# Upload file
uploaded_file = st.file_uploader(
    "Pilih file katalog gempa",
    type=["csv"],
    key=f"upload_{source}",
    help="Unggah file CSV dari katalog BMKG atau USGS."
)

if uploaded_file is not None:

    file_bytes = uploaded_file.getvalue()

    st.write("### Informasi File")

    col1, col2 = st.columns(2)

    with col1:
        st.metric(
            "Nama File",
            uploaded_file.name
        )

    with col2:
        file_size = len(file_bytes) / 1024

        st.metric(
            "Ukuran File",
            f"{file_size:.2f} KB"
        )

    try:

        # Membaca katalog
        df = read_catalog(file_bytes)

        # Menyimpan hasil ke session state
        st.session_state.raw_df = df
        st.session_state.raw_filename = uploaded_file.name
        st.session_state.raw_file_bytes = file_bytes
        st.session_state.selected_source = source

        st.success(
            "File berhasil dibaca oleh SEISMAP."
        )

        st.divider()

        # Informasi jumlah data
        st.subheader("Ringkasan Katalog")

        col1, col2 = st.columns(2)

        with col1:
            st.metric(
                "Jumlah Baris",
                f"{len(df):,}"
            )

        with col2:
            st.metric(
                "Jumlah Kolom",
                len(df.columns)
            )

        # Pratinjau data
        st.subheader("Preview Data")

        st.dataframe(
            df.head(10),
            use_container_width=True
        )

        # Nama kolom asli
        st.subheader("Nama Kolom Katalog")

        st.write(list(df.columns))

    except Exception as error:

        st.error(
            f"Terjadi kesalahan saat membaca file: {error}"
        )


else:

    st.warning(
        "Silakan unggah file CSV untuk memulai."
    )


# Informasi katalog yang sudah tersimpan
if st.session_state.get("raw_df") is not None:

    st.divider()

    st.caption(
        "Data katalog tersimpan sementara dalam session "
        "aplikasi dan siap digunakan pada tahap berikutnya."
    )
