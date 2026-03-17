# OneDrive Office Natural-Language Assistant

This is local software you run on your machine. You type orders in plain human language, and it updates online Word (`.docx`), Excel (`.xlsx`), and PowerPoint (`.pptx`) files in OneDrive.

## What you get

- **Interactive local mode** (`chat`) where you keep typing orders.
- **One-shot mode** (`once`) for scripts/automation.
- Works with online OneDrive files by downloading, editing, and uploading through Microsoft Graph.
- Supports both:
  - **LLM planning** (if `OPENAI_API_KEY` is set)
  - **Built-in local parser fallback** (if no OpenAI key, for common instruction styles)

## How it works

1. You provide a OneDrive file path and plain-language instruction.
2. The app creates an edit plan (LLM or local parser).
3. It downloads the Office file from OneDrive.
4. It applies the plan locally.
5. It uploads the updated file back to the same OneDrive path.

## Requirements

- Python 3.10+
- Azure AD app registration with Microsoft Graph application permissions
  - Typical minimum: `Files.ReadWrite.All`, `User.Read.All` (admin consent required)

## Configuration

Set environment variables:

- `AZURE_TENANT_ID`
- `AZURE_CLIENT_ID`
- `AZURE_CLIENT_SECRET`
- `GRAPH_USER_ID` (UPN or user id owning the OneDrive files)
- `OPENAI_API_KEY` (optional)
- `OPENAI_MODEL` (optional, default `gpt-4o-mini`)

## Install

```bash
pip install -e .
```

## Run as local interactive software

```bash
onedrive-office-agent chat
```

Then type:

- `File path in OneDrive>` e.g. `Documents/Quarterly Report.docx`
- `Your order in plain language>` e.g. `Replace 'draft' with 'final' and add paragraph Great work team`

Type `quit` to exit.

## Run one command

```bash
onedrive-office-agent once "Documents/Budget.xlsx" "Set cell B2 in Sheet1 to 125000"
```

## Supported operations

- Word: `append_paragraph`, `replace_text`
- Excel: `set_cell`, `append_row`
- PowerPoint: `add_slide_title_body`, `set_slide_title`

## Tests

```bash
pytest -q
```
