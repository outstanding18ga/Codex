from pathlib import Path

from docx import Document
from openpyxl import Workbook, load_workbook
from pptx import Presentation

from app.models import Operation, Plan
from app.office_editors import apply_excel_plan, apply_powerpoint_plan, apply_word_plan


def test_apply_word_plan(tmp_path: Path) -> None:
    path = tmp_path / "x.docx"
    doc = Document()
    doc.add_paragraph("Hello world")
    doc.save(path)

    plan = Plan(file_kind="word", operations=[Operation("replace_text", {"old": "world", "new": "team"})])
    apply_word_plan(path, plan)

    out = Document(path)
    assert out.paragraphs[0].text == "Hello team"


def test_apply_excel_plan(tmp_path: Path) -> None:
    path = tmp_path / "x.xlsx"
    wb = Workbook()
    ws = wb.active
    ws.title = "Sheet1"
    wb.save(path)

    plan = Plan(file_kind="excel", operations=[Operation("set_cell", {"sheet": "Sheet1", "cell": "A1", "value": "Done"})])
    apply_excel_plan(path, plan)

    wb2 = load_workbook(path)
    assert wb2["Sheet1"]["A1"].value == "Done"


def test_apply_powerpoint_plan(tmp_path: Path) -> None:
    path = tmp_path / "x.pptx"
    prs = Presentation()
    prs.slides.add_slide(prs.slide_layouts[0])
    prs.save(path)

    plan = Plan(file_kind="powerpoint", operations=[Operation("set_slide_title", {"slide_index": 0, "text": "Q4 Review"})])
    apply_powerpoint_plan(path, plan)

    prs2 = Presentation(path)
    assert prs2.slides[0].shapes.title.text == "Q4 Review"
