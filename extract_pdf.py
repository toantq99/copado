import json
from google import genai
from google.genai import types
from dotenv import load_dotenv
import os
import pandas as pd

load_dotenv()

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

PROMPT = """
Extract the quotation table from this PDF.

Return ONLY valid JSON array.

Rules:
- Focus on the table content only
- Preserve text EXACTLY as seen.
- Do not normalize.
- Do not fix OCR.
- Do not infer missing values.
- Keep original casing.
- Keep original spaces.
- If unreadable, return '__UNREADABLE__'.
- Ignore handwritten notes
- No data prettification, focus on extracting the raw data as it appears

Expected columns may include (Column name might be different, but similar meaning):
- STT
- Mã VT
- Tên hàng
- Quy cách
- Đơn vị tính
- Xuất xứ
- Đơn giá
- Thành tiền
"""


def extract_quotation_table(pdf_path: str) -> pd.DataFrame:
    uploaded = client.files.upload(file=pdf_path)

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=[
            uploaded,
            PROMPT
        ],
        config=types.GenerateContentConfig(
            temperature=0,
            response_mime_type="application/json",
            thinking_config=types.ThinkingConfig(
                thinking_budget=0
            )
        )
    )

    data = json.loads(response.text)

    return pd.DataFrame(data)