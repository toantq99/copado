import pandas as pd
import os


def extract_dmvt(file_path):

    ext = os.path.splitext(
        file_path
    )[1].lower()

    # ==========================================
    # XLSX
    # ==========================================

    if ext == ".xlsx":

        df = pd.read_excel(
            file_path,
            dtype=str
        )

    # ==========================================
    # XLS
    # ==========================================

    elif ext == ".xls":

        df = pd.read_excel(
            file_path,
            dtype=str,
            engine="xlrd"
        )

    else:

        raise Exception(
            "Unsupported DMVT format"
        )

    # ==========================================
    # CLEAN
    # ==========================================

    df = df.fillna("")

    df = df.map(
        lambda x: (
            str(x).strip()
            if pd.notna(x)
            else ""
        )
    )

    return df