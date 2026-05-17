import pandas as pd


SPECIAL_EQUAL = {
    ("VN", "Việt Nam"),
    ("Việt Nam", "VN")
}


def normalize(v):

    if pd.isna(v):
        return ""

    return str(v).strip()


def is_equal(a, b):

    a = normalize(a)
    b = normalize(b)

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

    quotation_key_col = (
        quotation_mapping[
            contract_key_col
        ]
    )

    dmvt_key_col = (
        dmvt_mapping[
            contract_key_col
        ]
    )

    quotation_lookup = build_lookup(
        quotation_df,
        quotation_key_col
    )

    dmvt_lookup = build_lookup(
        dmvt_df,
        dmvt_key_col
    )

    errors = []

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
                    "Không tìm thấy Mã VT trong báo giá"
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
                quotation_mapping[
                    contract_col
                ]
            )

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
                        f"Sai với báo giá | "
                        f"HĐ='{contract_value}' | "
                        f"BG='{quotation_value}'"
                    )
                })

        # ======================================
        # DMVT COMPARE
        # ======================================

        for contract_col in (
            dmvt_mapping
        ):

            dmvt_col = (
                dmvt_mapping[
                    contract_col
                ]
            )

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
                        f"Sai với DMVT | "
                        f"HĐ='{contract_value}' | "
                        f"DMVT='{dmvt_value}'"
                    )
                })

    return errors