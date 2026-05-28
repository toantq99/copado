import re
import pandas as pd


SPECIAL_EQUAL = {
    ("Cái", "P"),
    ("P", "Cái"),

    ("Mét", "M"),
    ("M", "Mét"),

    ("bộ", "S"),
    ("S", "bộ"),

    ("Tấm", "P"),
    ("P", "Tấm"),
}


def normalize(v):

    if pd.isna(v):
        return ""

    return str(v).strip()


def normalize_phi(v):

    v = normalize(v)

    # ======================================
    # f16 -> φ16
    # F16 -> φ16
    # f90x6000 -> φ90x6000
    # f34 giảm f21 -> φ34 giảm φ21
    # ======================================

    v = re.sub(
        r"\b[fF](\d+)",
        r"φ\1",
        v
    )

    v = v.replace(
        "Φ",
        "φ"
    )

    return v


def is_equal(a, b):

    a = normalize_phi(a)
    b = normalize_phi(b)

    if a == b:
        return True

    if (a, b) in SPECIAL_EQUAL:
        return True

    return False


def build_lookup(df, key_col):

    lookup = {}

    for _, row in df.iterrows():

        key = normalize(
            row[key_col]
        )

        lookup[key] = row.to_dict()

    return lookup


def compare_tables(
    contract_df,
    quotation_df,
    dmvt_df,
    quotation_mapping,
    dmvt_mapping,
    contract_key_col
):

    # ======================================
    # VALIDATE KEY MAPPING
    # ======================================

    quotation_key_col = (
        quotation_mapping.get(
            contract_key_col
        )
    )

    dmvt_key_col = (
        dmvt_mapping.get(
            contract_key_col
        )
    )

    if (
        not quotation_key_col
        or
        quotation_key_col
        not in quotation_df.columns
    ):

        raise Exception(
            f"Không tìm thấy key mapping hợp lệ cho BG: '{contract_key_col}'"
        )

    if (
        not dmvt_key_col
        or
        dmvt_key_col
        not in dmvt_df.columns
    ):

        raise Exception(
            f"Không tìm thấy key mapping hợp lệ cho DMVT: '{contract_key_col}'"
        )

    # ======================================
    # BUILD LOOKUP
    # ======================================

    quotation_lookup = build_lookup(
        quotation_df,
        quotation_key_col
    )

    dmvt_lookup = build_lookup(
        dmvt_df,
        dmvt_key_col
    )

    errors = []

    # ======================================
    # LOOP CONTRACT
    # ======================================

    for idx, contract_row in (
        contract_df.iterrows()
    ):

        contract_key = normalize(
            contract_row[
                contract_key_col
            ]
        )

        quotation_row = (
            quotation_lookup.get(
                contract_key
            )
        )

        dmvt_row = (
            dmvt_lookup.get(
                contract_key
            )
        )

        # ======================================
        # KEY NOT FOUND
        # ======================================

        if not quotation_row:

            errors.append({
                "row": idx,
                "column": contract_key_col,
                "message":
                    "Không tìm thấy Mã VT trong BG"
            })

            continue

        if not dmvt_row:

            errors.append({
                "row": idx,
                "column": contract_key_col,
                "message":
                    "Không tìm thấy Mã VT trong DMVT"
            })

            continue

        # ======================================
        # QUOTATION COMPARE
        # ======================================

        for contract_col in (
            quotation_mapping
        ):

            quotation_col = (
                quotation_mapping.get(
                    contract_col
                )
            )

            # ==============================
            # INVALID MAPPING
            # ==============================

            if (
                not quotation_col
                or
                quotation_col
                not in quotation_df.columns
            ):

                continue

            contract_value = (
                contract_row.get(
                    contract_col,
                    ""
                )
            )

            quotation_value = (
                quotation_row.get(
                    quotation_col,
                    ""
                )
            )

            if not is_equal(
                contract_value,
                quotation_value
            ):

                errors.append({
                    "row": idx,
                    "column": contract_col,
                    "message": (
                        f'Sai với BG: "{quotation_value}"'
                    )
                })

        # ======================================
        # DMVT COMPARE
        # ======================================

        for contract_col in (
            dmvt_mapping
        ):

            dmvt_col = (
                dmvt_mapping.get(
                    contract_col
                )
            )

            # ==============================
            # INVALID MAPPING
            # ==============================

            if (
                not dmvt_col
                or
                dmvt_col
                not in dmvt_df.columns
            ):

                continue

            contract_value = (
                contract_row.get(
                    contract_col,
                    ""
                )
            )

            dmvt_value = (
                dmvt_row.get(
                    dmvt_col,
                    ""
                )
            )

            if not is_equal(
                contract_value,
                dmvt_value
            ):

                errors.append({
                    "row": idx,
                    "column": contract_col,
                    "message": (
                        f'Sai với DMVT: "{dmvt_value}"'
                    )
                })

    return errors