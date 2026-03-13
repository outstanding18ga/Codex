# OneDrive Office Natural-Language Editor

This project provides a CLI tool that can take human-language instructions and update Word (`.docx`), Excel (`.xlsx`), and PowerPoint (`.pptx`) files stored in OneDrive.

## How it works

1. Downloads a target Office file from OneDrive using Microsoft Graph.
2. Sends your natural-language instruction to an LLM to create a structured edit plan.
3. Applies the edit plan locally:
   - Word via `python-docx`
   - Excel via `openpyxl`
   - PowerPoint via `python-pptx`
4. Uploads the updated file back to the same OneDrive path.

## Requirements

- Python 3.10+
- Azure AD app registration with Microsoft Graph application permissions
  - Typical minimum: `Files.ReadWrite.All`, `User.Read.All` (admin consent required)
- OpenAI API key

## Configuration

Set environment variables:

- `AZURE_TENANT_ID`
- `AZURE_CLIENT_ID`
- `AZURE_CLIENT_SECRET`
- `GRAPH_USER_ID` (user principal name or user id that owns the target OneDrive)
- `OPENAI_API_KEY`
- `OPENAI_MODEL` (optional, default: `gpt-4o-mini`)

## Install

```bash
pip install -e .
```

## Usage

```bash
onedrive-office-agent "Documents/Quarterly Report.docx" "Replace 'draft' with 'final' and add a paragraph thanking the team."
```

```bash
onedrive-office-agent "Documents/Budget.xlsx" "Set cell B2 in Sheet1 to 125000 and append a row with Q4, 33000, approved."
```

```bash
onedrive-office-agent "Documents/Sales Deck.pptx" "Set title on slide 1 to FY25 Sales Plan and add a new slide titled Risks with 3 bullet risks."
```

## Current supported operations

- Word: `append_paragraph`, `replace_text`
- Excel: `set_cell`, `append_row`
- PowerPoint: `add_slide_title_body`, `set_slide_title`

You can extend `app/nlp_planner.py` and `app/office_editors.py` to support more action types.

## Run tests

```bash
pip install pytest
pytest
```
