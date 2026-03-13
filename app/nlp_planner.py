from __future__ import annotations

import json

from openai import OpenAI

from app.models import Operation, Plan


class Planner:
    def __init__(self, api_key: str, model: str) -> None:
        self.client = OpenAI(api_key=api_key)
        self.model = model

    def create_plan(self, file_kind: str, instruction: str) -> Plan:
        schema_hint = {
            "word": [
                {"action": "append_paragraph", "params": {"text": "..."}},
                {"action": "replace_text", "params": {"old": "...", "new": "..."}},
            ],
            "excel": [
                {"action": "set_cell", "params": {"sheet": "Sheet1", "cell": "B2", "value": "..."}},
                {"action": "append_row", "params": {"sheet": "Sheet1", "values": ["...", "..."]}},
            ],
            "powerpoint": [
                {"action": "add_slide_title_body", "params": {"title": "...", "body": "..."}},
                {"action": "set_slide_title", "params": {"slide_index": 0, "text": "..."}},
            ],
        }

        prompt = (
            "Convert the user instruction into a JSON plan for editing a single office file. "
            "Return strict JSON with this shape: "
            '{"file_kind":"word|excel|powerpoint", "operations":[{"action":"...", "params":{...}}]}. '
            f"file_kind is fixed to '{file_kind}'. Use only actions in: {json.dumps(schema_hint[file_kind])}."
        )

        response = self.client.responses.create(
            model=self.model,
            input=[
                {"role": "system", "content": prompt},
                {"role": "user", "content": instruction},
            ],
            temperature=0,
        )
        content = response.output_text.strip()
        data = json.loads(content)
        ops = [Operation(action=o["action"], params=o.get("params", {})) for o in data["operations"]]
        return Plan(file_kind=file_kind, operations=ops)
