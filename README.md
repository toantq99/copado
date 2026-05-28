# Copado Procurement Compare Tool

AI-powered procurement comparison tool built with Streamlit and Gemini.

This application helps procurement and operation teams compare:

- Contract tables (HĐ)
- Supplier quotation PDFs (BG)
- Internal material master data (DMVT)

The tool automatically:
- extracts tables
- maps columns semantically
- compares rows and values
- highlights mismatches
- exports Excel reports

---

# Features

## Contract Extraction
- Paste table directly from Microsoft Word
- Preserve table structure using tab-separated parsing
- Instant preview

## Quotation PDF Extraction
- Upload supplier quotation PDF
- Extract tables using Gemini Vision API
- Supports complex Vietnamese procurement documents

## DMVT Management
- Separate DMVT management page
- Upload and save latest DMVT locally
- Acts like lightweight local database

## AI Column Mapping
Gemini automatically:
- detects key columns
- maps semantic columns between:
  - Contract
  - Quotation
  - DMVT

No manual column mapping UI required.

## Compare Engine
- Compare row-by-row using business key
- Highlight mismatched cells
- Explain mismatch details
- Detect missing material codes

## Excel Export
Generate Excel output with:
- HD sheet
- BG sheet
- DMVT sheet
- highlighted mismatch cells

---

# Tech Stack

- Streamlit
- pandas
- Gemini API
- xlsxwriter

---

# Project Structure

```text
copado/
│
├── app.py
│
├── compare.py
├── export_excel.py
├── extract_pdf.py
├── extract_dmvt.py
├── parse_pasted_table.py
├── dmvt_store.py
│
├── pages/
│   ├── 1_dmvt.py
│   └── 2_compare.py
│
├── static/
│   └── dmvt_latest.json
│
├── requirements.txt
└── README.md