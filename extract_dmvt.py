import pandas as pd


def extract_dmvt(uploaded_file):

    filename = uploaded_file.name.lower()

    # ======================================
    # CSV
    # ======================================

    if filename.endswith(".csv"):

        try:

            df = pd.read_csv(
                uploaded_file,
                encoding="utf-8"
            )

        except Exception:

            uploaded_file.seek(0)

            df = pd.read_csv(
                uploaded_file,
                encoding="cp1252"
            )

    # ======================================
    # EXCEL
    # ======================================

    else:

        df = pd.read_excel(
            uploaded_file
        )

    # ======================================
    # CLEANUP
    # ======================================

    df = df.fillna("")

    for col in df.columns:

        df[col] = (
            df[col]
            .astype(str)
            .str.strip()
        )

    df.reset_index(
        drop=True,
        inplace=True
    )

    return df