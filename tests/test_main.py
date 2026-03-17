from app.main import infer_kind


def test_infer_kind() -> None:
    assert infer_kind("a.docx") == "word"
    assert infer_kind("a.xlsx") == "excel"
    assert infer_kind("a.pptx") == "powerpoint"
