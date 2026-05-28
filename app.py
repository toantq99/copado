import os
import json
import tempfile

from concurrent.futures import (
    ThreadPoolExecutor,
    as_completed
)

import pandas as pd
import streamlit as st

from google import genai
from google.genai import types
from dotenv import load_dotenv

from parse_pasted_table import (
    parse_pasted_contract_text
)

from extract_pdf import (
    extract_quotation_table
)

from extract_dmvt import (
    extract_dmvt
)

from export_excel import (
    export_result
)

from utils_excel import (
    dataframe_to_excel_bytes
)

# ==================================================
# ENV
# ==================================================

load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)

# ==================================================
# PAGE
# ==================================================

st.set_page_config(
    page_title="Kiểm tra chứng từ",
    layout="wide"
)

st.title(
    "Kiểm tra chứng từ"
)

# ==================================================
# SESSION
# ==================================================

DEFAULT_SESSION = {
    # data

    "contract_df": None,
    "quotation_df": None,
    "dmvt_df": None,

    # status

    "contract_status": "idle",
    "quotation_status": "idle",
    "dmvt_status": "idle",

    # error

    "contract_error": None,
    "quotation_error": None,
    "dmvt_error": None,

    # compare

    "compare_result_df": None,
    "compare_errors": None,
    "compare_done": False
}

for k, v in DEFAULT_SESSION.items():

    if k not in st.session_state:

        st.session_state[k] = v

# ==================================================
# INPUT
# ==================================================

st.header(
    "1. Trích xuất dữ liệu"
)

col1, col2, col3 = st.columns(3)

# ==================================================
# CONTRACT
# ==================================================

with col1:

    st.subheader(
        "Hợp đồng"
    )

    contract_text = st.text_area(
        "Paste bảng từ Word",
        height=250
    )

# ==================================================
# BG
# ==================================================

with col2:

    st.subheader(
        "Báo giá"
    )

    quotation_file = st.file_uploader(
        "Upload PDF",
        type=["pdf"]
    )

# ==================================================
# DMVT
# ==================================================

with col3:

    st.subheader(
        "DMVT"
    )

    dmvt_file = st.file_uploader(
        "Upload Excel",
        type=["xlsx", "xls", "csv"]
    )

# ==================================================
# EXTRACT BUTTON
# ==================================================

if st.button(
    "Trích xuất",
    type="primary",
    width='stretch'
):

    # reset old compare

    st.session_state.compare_result_df = None
    st.session_state.compare_errors = None
    st.session_state.compare_done = False

    # reset extract status

    st.session_state.contract_status = "running"
    st.session_state.quotation_status = "running"
    st.session_state.dmvt_status = "running"

    st.session_state.contract_error = None
    st.session_state.quotation_error = None
    st.session_state.dmvt_error = None

    # ==============================================
    # TASKS
    # ==============================================

    def extract_contract_task():

        return parse_pasted_contract_text(
            contract_text, 
            client
        )

    def extract_bg_task():

        with tempfile.NamedTemporaryFile(
            delete=False,
            suffix=".pdf"
        ) as tmp:

            tmp.write(
                quotation_file.read()
            )

            tmp_path = tmp.name

        try:

            return extract_quotation_table(
                tmp_path
            )

        finally:

            if os.path.exists(
                tmp_path
            ):

                os.remove(
                    tmp_path
                )

    def extract_dmvt_task():

        return extract_dmvt(
            dmvt_file
        )

    # ==============================================
    # PARALLEL
    # ==============================================

    with ThreadPoolExecutor(
        max_workers=3
    ) as executor:

        futures = {}

        # contract

        futures[
            executor.submit(
                extract_contract_task
            )
        ] = "contract"

        # bg

        if quotation_file is not None:

            futures[
                executor.submit(
                    extract_bg_task
                )
            ] = "quotation"

        # dmvt

        if dmvt_file is not None:

            futures[
                executor.submit(
                    extract_dmvt_task
                )
            ] = "dmvt"

        # ==========================================
        # HANDLE RESULT
        # ==========================================

        for future in as_completed(
            futures
        ):

            task_name = futures[
                future
            ]

            try:

                df = future.result()

                # ==================================
                # CONTRACT
                # ==================================

                if task_name == "contract":

                    st.session_state.contract_df = (
                        df
                    )

                    st.session_state.contract_status = (
                        "success"
                    )

                # ==================================
                # BG
                # ==================================

                elif task_name == "quotation":

                    st.session_state.quotation_df = (
                        df
                    )

                    st.session_state.quotation_status = (
                        "success"
                    )

                # ==================================
                # DMVT
                # ==================================

                elif task_name == "dmvt":

                    st.session_state.dmvt_df = (
                        df
                    )

                    st.session_state.dmvt_status = (
                        "success"
                    )

            except Exception as e:

                # ==================================
                # CONTRACT
                # ==================================

                if task_name == "contract":

                    st.session_state.contract_status = (
                        "error"
                    )

                    st.session_state.contract_error = (
                        str(e)
                    )

                # ==================================
                # BG
                # ==================================

                elif task_name == "quotation":

                    st.session_state.quotation_status = (
                        "error"
                    )

                    st.session_state.quotation_error = (
                        str(e)
                    )

                # ==================================
                # DMVT
                # ==================================

                elif task_name == "dmvt":

                    st.session_state.dmvt_status = (
                        "error"
                    )

                    st.session_state.dmvt_error = (
                        str(e)
                    )

# ==================================================
# EXTRACT RESULT UI
# ==================================================

st.divider()

st.header(
    "2. Kết quả trích xuất"
)

col1, col2, col3 = st.columns(3)

# ==================================================
# CONTRACT RESULT
# ==================================================

with col1:

    st.subheader(
        "Hợp đồng"
    )

    # loading

    if (
        st.session_state.contract_status
        == "running"
    ):

        st.info(
            "Đang xử lý..."
        )

    # error

    elif (
        st.session_state.contract_status
        == "error"
    ):

        st.error(
            st.session_state.contract_error
        )

    # success

    elif (
        st.session_state.contract_status
        == "success"
    ):

        df = (
            st.session_state.contract_df
        )

        st.success(
            f"Thành công ({len(df)} dòng)"
        )

        with st.expander(
            "Preview"
        ):

            st.dataframe(
                df,
                width='stretch'
            )

        st.download_button(
            label="Tải Excel",
            data=dataframe_to_excel_bytes(
                df
            ),
            file_name="hop_dong_extract.xlsx",
            mime=(
                "application/vnd.openxmlformats-"
                "officedocument.spreadsheetml.sheet"
            ),
            width='stretch',
            on_click="ignore"
        )

# ==================================================
# BG RESULT
# ==================================================

with col2:

    st.subheader(
        "Báo giá"
    )

    # loading

    if (
        st.session_state.quotation_status
        == "running"
    ):

        st.info(
            "Đang xử lý..."
        )

    # error

    elif (
        st.session_state.quotation_status
        == "error"
    ):

        st.error(
            st.session_state.quotation_error
        )

    # success

    elif (
        st.session_state.quotation_status
        == "success"
    ):

        df = (
            st.session_state.quotation_df
        )

        st.success(
            f"Thành công ({len(df)} dòng)"
        )

        with st.expander(
            "Preview"
        ):

            st.dataframe(
                df,
                width='stretch'
            )

        st.download_button(
            label="Tải Excel",
            data=dataframe_to_excel_bytes(
                df
            ),
            file_name="bao_gia_extract.xlsx",
            mime=(
                "application/vnd.openxmlformats-"
                "officedocument.spreadsheetml.sheet"
            ),
            width='stretch',
            on_click="ignore"
        )

# ==================================================
# DMVT RESULT
# ==================================================

with col3:

    st.subheader(
        "DMVT"
    )

    # loading

    if (
        st.session_state.dmvt_status
        == "running"
    ):

        st.info(
            "Đang xử lý..."
        )

    # error

    elif (
        st.session_state.dmvt_status
        == "error"
    ):

        st.error(
            st.session_state.dmvt_error
        )

    # success

    elif (
        st.session_state.dmvt_status
        == "success"
    ):

        df = (
            st.session_state.dmvt_df
        )

        st.success(
            f"Thành công ({len(df)} dòng)"
        )

        with st.expander(
            "Preview"
        ):

            st.dataframe(
                df,
                width='stretch'
            )

        st.download_button(
            label="Tải Excel",
            data=dataframe_to_excel_bytes(
                df
            ),
            file_name="dmvt_extract.xlsx",
            mime=(
                "application/vnd.openxmlformats-"
                "officedocument.spreadsheetml.sheet"
            ),
            width='stretch',
            on_click="ignore"
        )

# ==================================================
# COMPARE
# ==================================================

all_ready = (
    st.session_state.contract_df is not None
    and
    st.session_state.quotation_df is not None
    and
    st.session_state.dmvt_df is not None
)

if all_ready:

    st.divider()

    st.header(
        "3. Kiểm tra chứng từ"
    )

    if st.button(
        "Kiểm tra",
        type="primary",
        width='stretch'
    ):

        try:

            contract_df = (
                st.session_state.contract_df
            )

            quotation_df = (
                st.session_state.quotation_df
            )

            dmvt_df = (
                st.session_state.dmvt_df
            )

            prompt = f"""
You are mapping columns between
3 procurement tables.

Return JSON only.

Contract columns:
{json.dumps(contract_df.columns.tolist(), ensure_ascii=False)}

Quotation columns:
{json.dumps(quotation_df.columns.tolist(), ensure_ascii=False)}

DMVT columns:
{json.dumps(dmvt_df.columns.tolist(), ensure_ascii=False)}

Key column:
- Is something similar to "Mã VT", "MVT", or "MÃ VẬT TƯ", ...
- Might be different name in each table, but should be the same meaning.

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
Important rules: 
- MUST strictly use columns from the provided lists.
- Do NOT create new column names.
- If no suitable mapping exists, return null.
- The contract key column MUST also exist as a key inside quotation_mapping and dmvt_mapping.

No need to map column when:
- Column name = "Ghi chú" or similar
- In DMVT table, ignore "Đơn giá" column -> dmvt_mapping will not include this column

"""

            response = (
                client.models.generate_content(
                    model="gemini-2.5-flash",
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        temperature=0,
                        response_mime_type="application/json",
                        thinking_config=types.ThinkingConfig(
                            thinking_budget=0
                        )
                    )
                )
            )


            mapping = json.loads(
                response.text
            )

            st.subheader("Mapping result")

            st.json(mapping)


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
                    output_path="result.xlsx"
                )
            )

            st.session_state.compare_result_df = (
                compare_df
            )

            st.session_state.compare_errors = (
                compare_errors
            )

            st.session_state.compare_done = (
                True
            )

        except Exception as e:

            st.error(str(e))

# ==================================================
# RESULT
# ==================================================

if st.session_state.compare_done:

    st.divider()

    st.header(
        "4. Kết quả kiểm tra"
    )

    compare_df = (
        st.session_state.compare_result_df
    )

    compare_errors = (
        st.session_state.compare_errors
    )

    error_lookup = {}

    for err in compare_errors:

        key = (
            err["row"],
            err["column"]
        )

        if key not in error_lookup:

            error_lookup[key] = {
                "bg": False,
                "dmvt": False
            }

        if "BG" in err["message"]:

            error_lookup[key]["bg"] = True

        if "DMVT" in err["message"]:

            error_lookup[key]["dmvt"] = True

    # ==============================================
    # STYLE
    # ==============================================

    def highlight_row(row):

        styles = []

        row_idx = row.name

        for col in compare_df.columns:

            key = (
                row_idx,
                col
            )

            if key not in error_lookup:

                styles.append("")
                continue

            status = error_lookup[key]

            # sai cả 2

            if (
                status["bg"]
                and
                status["dmvt"]
            ):

                styles.append(
                    "background-color: #FCE5CD"
                )

            # sai bg

            elif status["bg"]:

                styles.append(
                    "background-color: #F4CCCC"
                )

            # sai dmvt

            elif status["dmvt"]:

                styles.append(
                    "background-color: #FFF2CC"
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
        width='stretch'
    )

    # ==============================================
    # DETAIL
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
            width='stretch'
        )

    # ==============================================
    # DOWNLOAD
    # ==============================================

    if os.path.exists(
        "result.xlsx"
    ):

        with open(
            "result.xlsx",
            "rb"
        ) as f:

            st.download_button(
                label="Tải kết quả kiểm tra",
                data=f,
                file_name="ket_qua_kiem_tra.xlsx",
                mime=(
                    "application/vnd.openxmlformats-"
                    "officedocument.spreadsheetml.sheet"
                ),
                width='stretch',
                on_click="ignore"
            )