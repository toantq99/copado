import json
import pandas as pd

from google import genai
from google.genai import types


PROMPT = """
You are extracting a table copied from Microsoft Word.

The input is TAB-separated text.

STRICT RULES:

- TAB characters are the ONLY cell separators.
- DO NOT infer extra columns.
- DO NOT merge columns.
- DO NOT split columns.
- Preserve exact row structure.
- Preserve original text exactly.
- Preserve commas in numbers.
- Preserve spaces.
- Preserve casing.
- Preserve duplicate columns if they exist.
- DO NOT normalize.
- DO NOT fix OCR.
- DO NOT translate.
- DO NOT rename columns.
- DO NOT clean values.
- Return ONLY valid JSON.

Instructions:

1. First line is the header row.
2. Split columns STRICTLY by TAB.
3. Every next line is a data row.
4. Convert to JSON array.
5. Keys must EXACTLY match header names.
6. Never modify or infer data, preserve formatting.

If a row has missing columns:
- keep empty string.

If a row has extra columns:
- preserve them by appending:
  EXTRA_COL_1
  EXTRA_COL_2
  ...

Return format:

[
  {
    "COLUMN A": "...",
    "COLUMN B": "..."
  }
]
"""


def parse_pasted_contract_text(
    raw_text: str,
    client: genai.Client
):

    if not raw_text or not raw_text.strip():

        return pd.DataFrame()

    try:

        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=[
                PROMPT,
                raw_text
            ],
            config=types.GenerateContentConfig(
                temperature=0,
                response_mime_type="application/json",
                thinking_config=types.ThinkingConfig(
                    thinking_budget=0
                )
            )
        )

        data = json.loads(
            response.text
        )

        return pd.DataFrame(data)

    except Exception as e:

        raise Exception(
            f"Failed to parse pasted table: {e}"
        )