from __future__ import annotations

from pathlib import Path

from docx import Document
from openpyxl import load_workbook
from pptx import Presentation

from app.models import Plan


class UnsupportedActionError(ValueError):
    pass


def apply_word_plan(path: Path, plan: Plan) -> None:
    doc = Document(path)
    for op in plan.operations:
        if op.action == "append_paragraph":
            doc.add_paragraph(op.params["text"])
        elif op.action == "replace_text":
            old = op.params["old"]
            new = op.params["new"]
            for p in doc.paragraphs:
                if old in p.text:
                    p.text = p.text.replace(old, new)
        else:
            raise UnsupportedActionError(op.action)
    doc.save(path)


def apply_excel_plan(path: Path, plan: Plan) -> None:
    wb = load_workbook(path)
    for op in plan.operations:
        if op.action == "set_cell":
            ws = wb[op.params["sheet"]]
            ws[op.params["cell"]] = op.params["value"]
        elif op.action == "append_row":
            ws = wb[op.params["sheet"]]
            ws.append(op.params["values"])
        else:
            raise UnsupportedActionError(op.action)
    wb.save(path)


def apply_powerpoint_plan(path: Path, plan: Plan) -> None:
    prs = Presentation(path)
    for op in plan.operations:
        if op.action == "add_slide_title_body":
            slide = prs.slides.add_slide(prs.slide_layouts[1])
            slide.shapes.title.text = op.params["title"]
            slide.placeholders[1].text = op.params["body"]
        elif op.action == "set_slide_title":
            idx = int(op.params["slide_index"])
            prs.slides[idx].shapes.title.text = op.params["text"]
        else:
            raise UnsupportedActionError(op.action)
    prs.save(path)
