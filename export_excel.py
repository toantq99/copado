import pandas as pd

from compare import (
    compare_tables
)


def export_result(
    contract_df,
    quotation_df,
    dmvt_df,
    quotation_mapping,
    dmvt_mapping,
    contract_key_col,
    output_path
):

    errors = compare_tables(
        contract_df=contract_df,
        quotation_df=quotation_df,
        dmvt_df=dmvt_df,
        quotation_mapping=quotation_mapping,
        dmvt_mapping=dmvt_mapping,
        contract_key_col=contract_key_col
    )

    with pd.ExcelWriter(
        output_path,
        engine="xlsxwriter"
    ) as writer:

        workbook = writer.book

        red_format = workbook.add_format({
            "bg_color": "#FFC7CE"
        })

        # ======================================
        # HD
        # ======================================

        contract_df.to_excel(
            writer,
            sheet_name="HD",
            index=False
        )

        contract_ws = writer.sheets[
            "HD"
        ]

        # ======================================
        # BG
        # ======================================

        quotation_df.to_excel(
            writer,
            sheet_name="BG",
            index=False
        )

        # ======================================
        # DMVT
        # ======================================

        dmvt_df.to_excel(
            writer,
            sheet_name="DMVT",
            index=False
        )

        # ======================================
        # HIGHLIGHT
        # ======================================

        for err in errors:

            row_idx = err["row"]

            col_name = err["column"]

            if (
                col_name
                not in contract_df.columns
            ):
                continue

            col_idx = (
                contract_df.columns
                .get_loc(col_name)
            )

            value = (
                contract_df.iloc[row_idx][
                    col_name
                ]
            )

            contract_ws.write(
                row_idx + 1,
                col_idx,
                value,
                red_format
            )

    return (
        contract_df,
        errors
    )