import os
import tempfile
import streamlit as st

from extract_dmvt import extract_dmvt
from dmvt_store import (
    save_dmvt,
    load_dmvt
)


st.set_page_config(
    page_title="Quản lý DMVT",
    layout="wide"
)

st.title("Quản lý DMVT")


current_dmvt = load_dmvt()

if current_dmvt is not None:

    st.success(
        f"Đã tải DMVT hiện hành ({len(current_dmvt)} dòng)"
    )

    st.dataframe(
        current_dmvt,
        use_container_width=True
    )


st.divider()

st.header("Upload DMVT mới")


dmvt_file = st.file_uploader(
    "Chọn file DMVT",
    type=["xls", "xlsx"]
)


if dmvt_file is not None:

    if st.button("Trích xuất DMVT"):

        try:

            suffix = (
                ".xls"
                if dmvt_file.name.endswith(".xls")
                else ".xlsx"
            )

            with tempfile.NamedTemporaryFile(
                delete=False,
                suffix=suffix
            ) as tmp:

                tmp.write(
                    dmvt_file.read()
                )

                dmvt_path = tmp.name

            extracted_df = extract_dmvt(
                dmvt_path
            )

            os.remove(dmvt_path)

            st.session_state[
                "new_dmvt_df"
            ] = extracted_df

            st.success(
                "Trích xuất DMVT thành công"
            )

        except Exception as e:

            st.error(str(e))


if "new_dmvt_df" in st.session_state:

    st.subheader("Bảng DMVT")

    st.dataframe(
        st.session_state[
            "new_dmvt_df"
        ],
        use_container_width=True
    )

    if st.button("Lưu DMVT"):

        try:

            save_dmvt(
                st.session_state[
                    "new_dmvt_df"
                ]
            )

            st.success(
                "Đã lưu DMVT"
            )

        except Exception as e:

            st.error(str(e))