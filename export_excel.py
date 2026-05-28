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

    # ======================================
    # BUILD STATUS LOOKUP
    # ======================================

    cell_status = {}

    for err in errors:

        row = err["row"]
        col = err["column"]

        key = (row, col)

        if key not in cell_status:

            cell_status[key] = {
                "bg": False,
                "dmvt": False,
                "messages": []
            }

        msg = err["message"]

        if "BG" in msg:

            cell_status[key]["bg"] = True

        if "DMVT" in msg:

            cell_status[key]["dmvt"] = True

        cell_status[key]["messages"].append(
            msg
        )

    # ======================================
    # EXPORT
    # ======================================

    with pd.ExcelWriter(
        output_path,
        engine="xlsxwriter"
    ) as writer:

        workbook = writer.book

        # ==================================
        # COLORS
        # ==================================

        # Sai BG
        bg_format = workbook.add_format({
            "bg_color": "#F4CCCC"
        })

        # Sai DMVT
        dmvt_format = workbook.add_format({
            "bg_color": "#FFF2CC"
        })

        # Sai cả 2
        both_format = workbook.add_format({
            "bg_color": "#FCE5CD"
        })

        # ==================================
        # HD
        # ==================================

        contract_df.to_excel(
            writer,
            sheet_name="HD",
            index=False
        )

        contract_ws = writer.sheets[
            "HD"
        ]

        contract_ws.freeze_panes(
            1,
            0
        )

        # ==================================
        # AUTO WIDTH
        # ==================================

        for idx, col in enumerate(
            contract_df.columns
        ):

            max_len = max(
    contract_df[col]
    .fillna("")
    .astype(str)
    .map(lambda x: len(str(x)))
    .max(),
    len(str(col))
)

            contract_ws.set_column(
                idx,
                idx,
                min(max_len + 5, 60)
            )

        # ==================================
        # BG
        # ==================================

        quotation_df.to_excel(
            writer,
            sheet_name="BG",
            index=False
        )

        quotation_ws = writer.sheets[
            "BG"
        ]

        quotation_ws.freeze_panes(
            1,
            0
        )

        for idx, col in enumerate(
            quotation_df.columns
        ):

            max_len = max(
    quotation_df[col]
    .fillna("")
    .astype(str)
    .map(lambda x: len(str(x)))
    .max(),
    len(str(col))
)

            quotation_ws.set_column(
                idx,
                idx,
                min(max_len + 5, 60)
            )

        # ==================================
        # DMVT
        # ==================================

        dmvt_df.to_excel(
            writer,
            sheet_name="DMVT",
            index=False
        )

        dmvt_ws = writer.sheets[
            "DMVT"
        ]

        dmvt_ws.freeze_panes(
            1,
            0
        )

        for idx, col in enumerate(
            dmvt_df.columns
        ):

            max_len = max(
    dmvt_df[col]
    .fillna("")
    .astype(str)
    .map(lambda x: len(str(x)))
    .max(),
    len(str(col))
)

            dmvt_ws.set_column(
                idx,
                idx,
                min(max_len + 5, 60)
            )

        # ==================================
        # HIGHLIGHT + COMMENT
        # ==================================

        for (
            row_idx,
            col_name
        ), status in cell_status.items():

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

            excel_row = row_idx + 1

            # ==============================
            # PICK FORMAT
            # ==============================

            if (
                status["bg"]
                and
                status["dmvt"]
            ):

                fmt = both_format

            elif status["bg"]:

                fmt = bg_format

            elif status["dmvt"]:

                fmt = dmvt_format

            else:

                continue

            # ==============================
            # WRITE CELL
            # ==============================

            contract_ws.write(
                excel_row,
                col_idx,
                value,
                fmt
            )

            # ==============================
            # COMMENT
            # ==============================

            comment_text = "\n\n".join(
                status["messages"]
            )

            contract_ws.write_comment(
                excel_row,
                col_idx,
                comment_text
            )

    return (
        contract_df,
        errors
    )