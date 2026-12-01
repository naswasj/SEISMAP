from pathlib import Path

import pandas as pd

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    Image,
    PageBreak,
)

from modules.data_statistics import calculate_statistics


# =========================================================
# FORMAT ANGKA
# =========================================================

def format_number(value, decimals=2):

    if pd.isna(value):
        return "-"

    return f"{value:,.{decimals}f}"


# =========================================================
# MEMBUAT LAPORAN PDF
# =========================================================

def generate_pdf_report(
    df,
    source,
    region_name,
    region,
    map_title,
    map_path,
    output_path,
):

    if df is None or df.empty:
        raise ValueError("Data katalog kosong.")

    df = df.copy()

    # Memastikan kolom waktu bertipe datetime
    if "origin_time" in df.columns:
        df["origin_time"] = pd.to_datetime(
            df["origin_time"],
            errors="coerce",
        )

    # Menghitung statistik
    statistics, yearly = calculate_statistics(df)

    # Membuat direktori laporan
    output_path = Path(output_path)
    output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    # =====================================================
    # KONFIGURASI DOKUMEN
    # =====================================================

    document = SimpleDocTemplate(
        str(output_path),
        pagesize=A4,
        rightMargin=2 * cm,
        leftMargin=2 * cm,
        topMargin=2 * cm,
        bottomMargin=2 * cm,
        title=f"Laporan SEISMAP - {region_name}",
        author="SEISMAP",
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Title"],
        fontName="Helvetica-Bold",
        fontSize=18,
        leading=23,
        alignment=TA_CENTER,
        textColor=colors.HexColor("#172554"),
        spaceAfter=10,
    )

    subtitle_style = ParagraphStyle(
        "ReportSubtitle",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=10,
        alignment=TA_CENTER,
        textColor=colors.HexColor("#64748b"),
        spaceAfter=20,
    )

    heading_style = ParagraphStyle(
        "SectionHeading",
        parent=styles["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=12,
        textColor=colors.HexColor("#1e3a8a"),
        spaceBefore=14,
        spaceAfter=8,
    )

    normal_style = styles["BodyText"]

    story = []

    # =====================================================
    # JUDUL LAPORAN
    # =====================================================

    story.append(
        Paragraph(
            "LAPORAN HASIL PENGOLAHAN DATA GEMPA BUMI",
            title_style,
        )
    )

    story.append(
        Paragraph(
            f"SEISMAP - {region_name}",
            subtitle_style,
        )
    )

    # =====================================================
    # INFORMASI PENGOLAHAN
    # =====================================================

    story.append(
        Paragraph(
            "1. Informasi Pengolahan",
            heading_style,
        )
    )

    if "origin_time" in df.columns:
        valid_dates = df["origin_time"].dropna()

        if not valid_dates.empty:
            start_date = valid_dates.min().strftime("%d-%m-%Y")
            end_date = valid_dates.max().strftime("%d-%m-%Y")
        else:
            start_date = "-"
            end_date = "-"
    else:
        start_date = "-"
        end_date = "-"

    info_data = [
        ["Informasi", "Keterangan"],
        ["Sumber katalog", str(source)],
        ["Wilayah penelitian", str(region_name)],
        ["Periode data", f"{start_date} sampai {end_date}"],
        ["Jumlah data", f"{len(df):,} kejadian"],
        [
            "Bujur",
            f"{region['longitude_min']}° sampai "
            f"{region['longitude_max']}° BT",
        ],
        [
            "Lintang",
            f"{region['latitude_min']}° sampai "
            f"{region['latitude_max']}°",
        ],
    ]

    info_table = Table(
        info_data,
        colWidths=[5 * cm, 11 * cm],
    )

    info_table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0),
             colors.HexColor("#1e3a8a")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("PADDING", (0, 0), (-1, -1), 7),
        ])
    )

    story.append(info_table)

    # =====================================================
    # STATISTIK GEMPA
    # =====================================================

    story.append(
        Paragraph(
            "2. Statistik Gempa Bumi",
            heading_style,
        )
    )

    statistics_data = [
        ["Parameter", "Nilai"],
        ["Jumlah kejadian", f"{statistics['total_events']:,}"],
        [
            "Magnitudo rata-rata",
            format_number(statistics["average_magnitude"]),
        ],
        [
            "Magnitudo minimum",
            format_number(statistics["minimum_magnitude"]),
        ],
        [
            "Magnitudo maksimum",
            format_number(statistics["maximum_magnitude"]),
        ],
        [
            "Kedalaman rata-rata (km)",
            format_number(statistics["average_depth"]),
        ],
        [
            "Kedalaman minimum (km)",
            format_number(statistics["minimum_depth"]),
        ],
        [
            "Kedalaman maksimum (km)",
            format_number(statistics["maximum_depth"]),
        ],
    ]

    statistics_table = Table(
        statistics_data,
        colWidths=[8 * cm, 8 * cm],
    )

    statistics_table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0),
             colors.HexColor("#1e3a8a")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("PADDING", (0, 0), (-1, -1), 7),
        ])
    )

    story.append(statistics_table)

    # =====================================================
    # KLASIFIKASI KEDALAMAN
    # =====================================================

    story.append(
        Paragraph(
            "3. Klasifikasi Kedalaman Gempa",
            heading_style,
        )
    )

    depth_data = [
        ["Klasifikasi", "Rentang Kedalaman", "Jumlah"],
        ["Dangkal", "≤ 70 km", f"{statistics['shallow']:,}"],
        [
            "Menengah",
            "> 70 sampai 300 km",
            f"{statistics['intermediate']:,}",
        ],
        ["Dalam", "> 300 km", f"{statistics['deep']:,}"],
    ]

    depth_table = Table(
        depth_data,
        colWidths=[5 * cm, 6 * cm, 5 * cm],
    )

    depth_table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0),
             colors.HexColor("#1e3a8a")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("PADDING", (0, 0), (-1, -1), 7),
        ])
    )

    story.append(depth_table)

    # =====================================================
    # STATISTIK TAHUNAN
    # =====================================================

    story.append(
        Paragraph(
            "4. Jumlah Kejadian Gempa Berdasarkan Tahun",
            heading_style,
        )
    )

    yearly_data = [
        ["Tahun", "Jumlah Kejadian"],
    ]

    for _, row in yearly.iterrows():
        yearly_data.append([
            str(int(row["year"])),
            f"{int(row['jumlah_gempa']):,}",
        ])

    if len(yearly_data) == 1:
        yearly_data.append(["-", "Tidak tersedia"])

    yearly_table = Table(
        yearly_data,
        colWidths=[8 * cm, 8 * cm],
    )

    yearly_table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0),
             colors.HexColor("#1e3a8a")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("PADDING", (0, 0), (-1, -1), 7),
        ])
    )

    story.append(yearly_table)

    # =====================================================
    # PETA HASIL VISUALISASI
    # =====================================================

    story.append(
        Paragraph(
            "5. Hasil Visualisasi",
            heading_style,
        )
    )

    story.append(
        Paragraph(
            map_title,
            normal_style,
        )
    )

    story.append(Spacer(1, 10))

    map_path = Path(map_path)

    if map_path.exists():

        map_image = Image(str(map_path))

        max_width = 16 * cm
        max_height = 13 * cm

        scale = min(
            max_width / map_image.imageWidth,
            max_height / map_image.imageHeight,
        )

        map_image.drawWidth = map_image.imageWidth * scale
        map_image.drawHeight = map_image.imageHeight * scale

        story.append(map_image)

    else:
        story.append(
            Paragraph(
                "File peta tidak ditemukan.",
                normal_style,
            )
        )

    # =====================================================
    # FOOTER
    # =====================================================

    def add_footer(canvas, document):

        canvas.saveState()

        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(colors.grey)

        canvas.drawString(
            2 * cm,
            1 * cm,
            "SEISMAP - Pengolahan dan Pemetaan Data Gempa Bumi",
        )

        canvas.drawRightString(
            A4[0] - 2 * cm,
            1 * cm,
            f"Halaman {document.page}",
        )

        canvas.restoreState()

    # =====================================================
    # GENERATE PDF
    # =====================================================

    document.build(
        story,
        onFirstPage=add_footer,
        onLaterPages=add_footer,
    )

    return output_path
