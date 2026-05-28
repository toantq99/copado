import io
import pandas as pd


def dataframe_to_excel_bytes(df):

    output = io.BytesIO()

    with pd.ExcelWriter(
        output,
        engine="xlsxwriter"
    ) as writer:

        df.to_excel(
            writer,
            index=False
        )

    output.seek(0)

    return output.getvalue()