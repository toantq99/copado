import io
import pandas as pd


EXPECTED_COLUMNS = [
    "STT_GOC",
    "STT_DUP",
    "TÊN HÀNG HÓA",
    "QUY CÁCH",
    "ĐVT",
    "XUẤT XỨ",
    "ĐƠN GIÁ (VNĐ)",
    "MÃ VT"
]


def parse_pasted_contract_text(raw_text: str):

    if not raw_text or not raw_text.strip():
        return pd.DataFrame()

    try:

        # ==========================================
        # Normalize line endings
        # ==========================================

        raw_text = raw_text.replace(
            "\r\n",
            "\n"
        )

        # ==========================================
        # Fix broken header
        # ==========================================

        raw_text = raw_text.replace(
            "ĐƠN GIÁ\n(VNĐ)",
            "ĐƠN GIÁ (VNĐ)"
        )

        # ==========================================
        # Split lines
        # ==========================================

        lines = raw_text.split("\n")

        lines = [
            line
            for line in lines
            if line.strip()
        ]

        # ==========================================
        # Skip ONLY header row
        # ==========================================

        data_lines = lines[1:]

        # ==========================================
        # Build clean text
        # ==========================================

        clean_text = "\n".join(data_lines)

        # ==========================================
        # Parse TSV
        # ==========================================

        text_data = io.StringIO(clean_text)

        df = pd.read_csv(
            text_data,
            sep="\t",
            names=EXPECTED_COLUMNS,
            engine="python"
        )

        # ==========================================
        # Cleanup
        # ==========================================

        for col in df.columns:

            df[col] = (
                df[col]
                .astype(str)
                .str.strip()
            )

        # ==========================================
        # Drop duplicate STT column
        # ==========================================

        df.drop(
            columns=["STT_DUP"],
            inplace=True,
            errors="ignore"
        )

        # ==========================================
        # Normalize money
        # ==========================================

        if "ĐƠN GIÁ (VNĐ)" in df.columns:

            df["ĐƠN GIÁ (VNĐ)"] = (
                df["ĐƠN GIÁ (VNĐ)"]
                .str.replace(",", "", regex=False)
                .str.strip()
            )

        # ==========================================
        # Rename STT
        # ==========================================

        df.rename(
            columns={
                "STT_GOC": "STT"
            },
            inplace=True
        )

        # ==========================================
        # Remove fully empty rows
        # ==========================================

        df = df[
            df["TÊN HÀNG HÓA"]
            .astype(str)
            .str.strip()
            != ""
        ]

        # ==========================================
        # Reset index
        # ==========================================

        df.reset_index(
            drop=True,
            inplace=True
        )

        return df

    except Exception as e:

        raise Exception(
            f"Failed to parse pasted table: {e}"
        )