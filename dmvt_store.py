import os
import json
import pandas as pd


DMVT_STORE_PATH = "static/dmvt_latest.json"


def save_dmvt(df):

    os.makedirs(
        "static",
        exist_ok=True
    )

    payload = {
        "columns": df.columns.tolist(),
        "data": df.to_dict(
            orient="records"
        )
    }

    with open(
        DMVT_STORE_PATH,
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            payload,
            f,
            ensure_ascii=False,
            indent=2
        )


def load_dmvt():

    if not os.path.exists(
        DMVT_STORE_PATH
    ):

        return None

    with open(
        DMVT_STORE_PATH,
        "r",
        encoding="utf-8"
    ) as f:

        payload = json.load(f)

    df = pd.DataFrame(
        payload["data"]
    )

    return df