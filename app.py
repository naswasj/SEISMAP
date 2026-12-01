import streamlit as st
import sys
from pathlib import Path


# =========================================================
# 1. PENGATURAN DIREKTORI
# =========================================================

BASE_DIR = Path(__file__).resolve().parent
sys.path.append(str(BASE_DIR))


# =========================================================
# 2. KONFIGURASI HALAMAN
# =========================================================

st.set_page_config(
    page_title="SEISMAP | Earthquake Data Explorer",
    page_icon="🌏",
    layout="wide",
    initial_sidebar_state="expanded"
)


# =========================================================
# 3. TEMA DAN CSS
# =========================================================

st.markdown("""
<style>

.stApp {
    background-color: #F5F8FA;
}

.block-container {
    max-width: 1400px;
    padding-top: 2rem;
    padding-bottom: 2rem;
}

[data-testid="stSidebarNav"] {
    display: none;
}

[data-testid="stSidebar"] {
    background-color: #174A6E;
}

[data-testid="stSidebar"] * {
    color: white;
}

[data-testid="stSidebar"] hr {
    border-color: rgba(255,255,255,0.2);
}

h1, h2, h3 {
    color: #174A6E;
}

p {
    color: #526579;
}

[data-testid="stMetric"] {
    background-color: white;
    padding: 18px;
    border: 1px solid #E2EAF0;
    border-radius: 10px;
}

[data-testid="stMetricLabel"] {
    color: #64748B;
}

[data-testid="stMetricValue"] {
    color: #174A6E;
    font-weight: 750;
}

.stButton > button {
    background-color: #239B70;
    color: white;
    border: none;
    border-radius: 7px;
    font-weight: 650;
}

.stButton > button:hover {
    background-color: #197D59;
    color: white;
}

[data-testid="stVerticalBlockBorderWrapper"] {
    background-color: white;
    border: 1px solid #E2EAF0;
    border-radius: 12px;
}

</style>
""", unsafe_allow_html=True)


# =========================================================
# 4. SIDEBAR
# =========================================================

with st.sidebar:

    st.title("🌏 SEISMAP")

    st.caption("Seismicity Mapping Application")

    st.divider()

    st.markdown("**MENU NAVIGASI**")

    st.page_link(
        "app.py",
        label="Dashboard",
        icon="🏠"
    )

    st.page_link(
        "pages/1_Upload_Data.py",
        label="Upload Data",
        icon="📂"
    )

    st.page_link(
        "pages/2_Data_Processing.py",
        label="Data Processing",
        icon="⚙️"
    )

    st.page_link(
        "pages/3_Visualization.py",
        label="Visualization",
        icon="🗺️"
    )

    st.page_link(
        "pages/4_Download_Results.py",
        label="Download Results",
        icon="📥"
    )

    st.divider()

    st.caption("SEISMAP | Research Prototype")


# =========================================================
# 5. HEADER
# =========================================================

st.caption("EARTHQUAKE DATA PROCESSING & MAPPING")

st.title("🌏 SEISMAP")

st.markdown(
    """
    Platform pengolahan dan visualisasi katalog gempa bumi
    di Indonesia menggunakan Python dan Generic Mapping Tools.
    """
)

st.divider()


# =========================================================
# 6. TENTANG SEISMAP
# =========================================================

st.subheader("Tentang SEISMAP")

st.write(
    """
    SEISMAP merupakan aplikasi berbasis web yang dikembangkan
    untuk melakukan pengolahan dan visualisasi katalog gempa bumi
    di Indonesia.

    Aplikasi ini mengintegrasikan Python untuk pengolahan data,
    Streamlit sebagai antarmuka aplikasi, serta Generic Mapping
    Tools (GMT) untuk menghasilkan peta distribusi episenter,
    magnitudo, dan kedalaman gempa bumi.
    """
)


# =========================================================
# 7. RINGKASAN APLIKASI
# =========================================================

st.divider()

st.subheader("Ringkasan Aplikasi")

st.caption(
    "Informasi umum mengenai cakupan dan sumber data SEISMAP."
)

col1, col2 = st.columns(2)

with col1:
    st.metric(
        label="Wilayah Pengamatan",
        value="Indonesia"
    )

with col2:
    st.metric(
        label="Sumber Katalog",
        value="BMKG & USGS"
    )


# =========================================================
# 8. FITUR UTAMA
# =========================================================

st.divider()

st.subheader("Fitur Utama")

st.caption(
    "Fasilitas pengolahan dan visualisasi katalog gempa bumi."
)

col1, col2 = st.columns(2)

with col1:

    with st.container(border=True):

        st.markdown("### 📂 Upload Data")

        st.write(
            """
            Mengunggah katalog gempa bumi dari BMKG
            maupun USGS dalam format CSV.
            """
        )

    with st.container(border=True):

        st.markdown("### 📊 Data Processing")

        st.write(
            """
            Pemeriksaan, pembersihan, standardisasi,
            dan penyaringan data katalog gempa bumi.
            """
        )


with col2:

    with st.container(border=True):

        st.markdown("### 🗺️ Earthquake Mapping")

        st.write(
            """
            Visualisasi distribusi episenter,
            magnitudo, dan kedalaman menggunakan GMT.
            """
        )

    with st.container(border=True):

        st.markdown("### 📥 Export Results")

        st.write(
            """
            Mengunduh hasil pengolahan dalam format
            PNG, CSV, dan PDF.
            """
        )


# =========================================================
# 9. ALUR PENGGUNAAN
# =========================================================

st.divider()

st.subheader("Alur Penggunaan SEISMAP")

st.caption(
    "Empat tahapan untuk menghasilkan visualisasi katalog gempa bumi."
)

steps = [
    ("01", "Upload Data", "Unggah katalog BMKG atau USGS."),
    ("02", "Processing", "Periksa dan olah data katalog."),
    ("03", "Visualization", "Buat peta distribusi gempa."),
    ("04", "Download", "Unduh hasil pengolahan.")
]

columns = st.columns(4)

for column, step in zip(columns, steps):

    with column:

        with st.container(border=True):

            st.markdown(f"### :green[{step[0]}]")

            st.markdown(f"**{step[1]}**")

            st.caption(step[2])


# =========================================================
# 10. MULAI PENGOLAHAN
# =========================================================

st.divider()

st.subheader("Mulai Pengolahan Data")

st.write(
    """
    Unggah katalog gempa bumi untuk memulai proses pengolahan
    dan visualisasi menggunakan SEISMAP.
    """
)

st.page_link(
    "pages/1_Upload_Data.py",
    label="Mulai Upload Data →",
    icon="📂"
)


# =========================================================
# 11. FOOTER
# =========================================================

st.divider()

st.markdown(
    "**SEISMAP**",
    text_alignment="center"
)

st.caption(
    "Seismicity Mapping Application | Research Prototype",
    text_alignment="center"
)

st.caption(
    "Python • Streamlit • Generic Mapping Tools",
    text_alignment="center"
)
