import os
import json
import tempfile
import pandas as pd
import streamlit as st

from google import genai

from parse_pasted_table import parse_pasted_contract_text
from extract_pdf import extract_quotation_table
from export_excel import export_result
from dmvt_store import load_dmvt


client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)


# ==================================================
# CONFIG
# ==================================================

st.set_page_config(
    page_title="Đối soát HĐ",
    layout="wide"
)

st.title(
    "Đối soát Hợp đồng / Báo giá"
)


# ==================================================
# SESSION
# ==================================================

if "contract_df" not in st.session_state:
    st.session_state.contract_df = None

if "quotation_df" not in st.session_state:
    st.session_state.quotation_df = None

if "compare_result_df" not in st.session_state:
    st.session_state.compare_result_df = None

if "compare_errors" not in st.session_state:
    st.session_state.compare_errors = None

if "mapping" not in st.session_state:
    st.session_state.mapping = None


# ==================================================
# LOAD DMVT
# ==================================================

dmvt_df = load_dmvt()

if dmvt_df is None:

    st.error(
        "Chưa có DMVT. Vui lòng upload DMVT trước."
    )

    st.stop()

st.success(
    f"Đang dùng DMVT hiện hành ({len(dmvt_df)} dòng)"
)


# ==================================================
# CONTRACT
# ==================================================

st.header("1. Hợp đồng")

contract_text = st.text_area(
    "Paste bảng từ Word",
    height=350
)

if st.button("Trích xuất Hợp đồng"):

    try:

        contract_df = (
            parse_pasted_contract_text(
                contract_text
            )
        )

        st.session_state.contract_df = (
            contract_df
        )

        st.success(
            "Trích xuất Hợp đồng thành công"
        )

    except Exception as e:

        st.error(str(e))


if st.session_state.contract_df is not None:

    st.subheader(
        "Bảng Hợp đồng"
    )

    st.dataframe(
        st.session_state.contract_df,
        use_container_width=True
    )


# ==================================================
# QUOTATION
# ==================================================

st.divider()

st.header("2. Báo giá PDF")

quotation_file = st.file_uploader(
    "Upload file báo giá PDF",
    type=["pdf"]
)

if quotation_file is not None:

    if st.button("Trích xuất Báo giá"):

        try:

            with tempfile.NamedTemporaryFile(
                delete=False,
                suffix=".pdf"
            ) as tmp:

                tmp.write(
                    quotation_file.read()
                )

                quotation_path = tmp.name

            quotation_df = (
                extract_quotation_table(
                    quotation_path
                )
            )

            os.remove(
                quotation_path
            )

            st.session_state.quotation_df = (
                quotation_df
            )

            st.success(
                "Trích xuất Báo giá thành công"
            )

        except Exception as e:

            st.error(str(e))


if st.session_state.quotation_df is not None:

    st.subheader(
        "Bảng Báo giá"
    )

    st.dataframe(
        st.session_state.quotation_df,
        use_container_width=True
    )


# ==================================================
# COMPARE
# ==================================================

if (
    st.session_state.contract_df is not None
    and
    st.session_state.quotation_df is not None
):

    st.divider()

    if st.button("Đối soát"):

        try:

            contract_df = (
                st.session_state.contract_df
            )

            quotation_df = (
                st.session_state.quotation_df
            )

            contract_columns = (
                contract_df.columns.tolist()
            )

            quotation_columns = (
                quotation_df.columns.tolist()
            )

            dmvt_columns = (
                dmvt_df.columns.tolist()
            )

            # ======================================
            # AUTO MAPPING
            # ======================================

            prompt = f"""
You are mapping columns between 3 procurement tables.

Rules:
- Return JSON only
- No explanation
- Detect business key column automatically
- Match columns semantically
- Only map if confidence is high
- Never invent columns

Contract columns:
{json.dumps(contract_columns, ensure_ascii=False)}

Quotation columns:
{json.dumps(quotation_columns, ensure_ascii=False)}

DMVT columns:
{json.dumps(dmvt_columns, ensure_ascii=False)}

Return format:

{{
  "key_column": {{
    "contract": "...",
    "quotation": "...",
    "dmvt": "..."
  }},

  "quotation_mapping": {{
    "contract_col": "quotation_col"
  }},

  "dmvt_mapping": {{
    "contract_col": "dmvt_col"
  }}
}}
"""

            response = (
                client.models.generate_content(
                    model="gemini-2.5-flash",
                    contents=prompt,
                    config={
                        "thinking_config": {
                            "thinking_budget": 0
                        }
                    }
                )
            )

            text = (
                response.text.strip()
            )

            if text.startswith(
                "```json"
            ):

                text = text.replace(
                    "```json",
                    ""
                )

                text = text.replace(
                    "```",
                    ""
                )

            mapping = json.loads(
                text
            )

            st.session_state.mapping = (
                mapping
            )

            # ======================================
            # EXPORT RESULT
            # ======================================

            output_path = (
                "result.xlsx"
            )

            compare_df, compare_errors = (
                export_result(
                    contract_df=contract_df,
                    quotation_df=quotation_df,
                    dmvt_df=dmvt_df,
                    quotation_mapping=mapping[
                        "quotation_mapping"
                    ],
                    dmvt_mapping=mapping[
                        "dmvt_mapping"
                    ],
                    contract_key_col=mapping[
                        "key_column"
                    ]["contract"],
                    output_path=output_path
                )
            )

            st.session_state.compare_result_df = (
                compare_df
            )

            st.session_state.compare_errors = (
                compare_errors
            )

            st.success(
                "Đối soát hoàn tất"
            )

        except Exception as e:

            st.error(str(e))

# ==================================================
# SHOW RESULT
# ==================================================

if (
    st.session_state.compare_result_df
    is not None
):

    st.divider()

    st.header("Kết quả đối soát")

    compare_df = (
        st.session_state.compare_result_df
    )

    compare_errors = (
        st.session_state.compare_errors
    )

    error_lookup = set()

    for err in compare_errors:

        error_lookup.add(
            (
                err["row"],
                err["column"]
            )
        )

    def highlight_row(row):

        styles = []

        row_idx = row.name

        for col in compare_df.columns:

            if (
                row_idx,
                col
            ) in error_lookup:

                styles.append(
                    "background-color: #ffc7ce"
                )

            else:

                styles.append("")

        return styles

    styled_df = (
        compare_df.style.apply(
            highlight_row,
            axis=1
        )
    )

    st.dataframe(
        styled_df,
        use_container_width=True
    )

    # ==============================================
    # ERROR EXPLANATION
    # ==============================================

    st.subheader(
        "Chi tiết sai lệch"
    )

    error_rows = []

    for err in compare_errors:

        row_idx = err["row"]

        col_name = err["column"]

        value = compare_df.iloc[
            row_idx
        ][col_name]

        error_rows.append({
            "Dòng": row_idx + 1,
            "Cột": col_name,
            "Giá trị HĐ": value,
            "Chi tiết": err["message"]
        })

    if len(error_rows) > 0:

        st.dataframe(
            pd.DataFrame(error_rows),
            use_container_width=True
        )

    else:

        st.success(
            "Không phát hiện sai lệch"
        )