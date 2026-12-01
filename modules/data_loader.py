import pandas as pd
from io import BytesIO


def read_catalog(file_bytes):
    """
    Membaca file CSV dengan beberapa pilihan encoding.
    Data asli tidak diubah.
    """

    encodings = ["utf-8-sig", "utf-8", "latin-1"]

    for encoding in encodings:
        try:
            df = pd.read_csv(
                BytesIO(file_bytes),
                sep=None,
                engine="python",
                encoding=encoding
            )

            if df.empty:
                raise ValueError("File CSV tidak memiliki data.")

            return df

        except UnicodeDecodeError:
            continue

    raise ValueError(
        "File tidak dapat dibaca. Periksa encoding CSV."
    )


