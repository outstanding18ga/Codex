from app.nlp_planner import Planner


def test_rule_based_word_plan() -> None:
    planner = Planner()
    plan = planner.create_plan("word", "Replace 'draft' with 'final' and add paragraph Great work team")
    assert plan.operations[0].action == "replace_text"
    assert plan.operations[0].params == {"old": "draft", "new": "final"}


def test_rule_based_excel_plan() -> None:
    planner = Planner()
    plan = planner.create_plan("excel", "Set cell B2 in Sheet1 to 125000")
    assert plan.operations[0].action == "set_cell"
    assert plan.operations[0].params["cell"] == "B2"
    assert plan.operations[0].params["sheet"] == "Sheet1"


def test_rule_based_powerpoint_plan() -> None:
    planner = Planner()
    plan = planner.create_plan("powerpoint", "Set title on slide 1 to FY25 Sales Plan")
    assert plan.operations[0].action == "set_slide_title"
    assert plan.operations[0].params["slide_index"] == 0
