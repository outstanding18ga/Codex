from __future__ import annotations

import json
import re
from dataclasses import dataclass

from app.models import Operation, Plan


@dataclass(slots=True)
class Planner:
    api_key: str = ""
    model: str = "gpt-4o-mini"

    def create_plan(self, file_kind: str, instruction: str) -> Plan:
        if self.api_key:
            try:
                return self._llm_plan(file_kind, instruction)
            except Exception:
                # Gracefully degrade to local parsing if the LLM path fails.
                pass
        return self._rule_based_plan(file_kind, instruction)

    def _llm_plan(self, file_kind: str, instruction: str) -> Plan:
        from openai import OpenAI

        client = OpenAI(api_key=self.api_key)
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
            "Convert the user instruction into strict JSON. "
            '{"file_kind":"word|excel|powerpoint","operations":[{"action":"...","params":{...}}]}. '
            f"file_kind must be '{file_kind}'. Only use actions in {json.dumps(schema_hint[file_kind])}."
        )
        response = client.responses.create(
            model=self.model,
            input=[
                {"role": "system", "content": prompt},
                {"role": "user", "content": instruction},
            ],
            temperature=0,
        )
        data = json.loads(response.output_text.strip())
        ops = [Operation(action=o["action"], params=o.get("params", {})) for o in data["operations"]]
        return Plan(file_kind=file_kind, operations=ops)

    def _rule_based_plan(self, file_kind: str, instruction: str) -> Plan:
        text = instruction.strip()
        if file_kind == "word":
            return self._word_plan(text)
        if file_kind == "excel":
            return self._excel_plan(text)
        return self._powerpoint_plan(text)

    def _word_plan(self, text: str) -> Plan:
        ops: list[Operation] = []
        replace_match = re.search(r"replace\s+'([^']+)'\s+with\s+'([^']+)'", text, re.IGNORECASE)
        if replace_match:
            ops.append(Operation("replace_text", {"old": replace_match.group(1), "new": replace_match.group(2)}))

        append_match = re.search(r"add (?:a )?paragraph(?: saying| with)?\s+(.+)$", text, re.IGNORECASE)
        if append_match:
            paragraph = append_match.group(1).strip().strip('"')
            ops.append(Operation("append_paragraph", {"text": paragraph}))

        if not ops:
            ops.append(Operation("append_paragraph", {"text": text}))
        return Plan(file_kind="word", operations=ops)

    def _excel_plan(self, text: str) -> Plan:
        ops: list[Operation] = []
        set_match = re.search(
            r"set cell\s+([A-Za-z]+\d+)\s+(?:in|on)\s+([A-Za-z0-9_ ]+)\s+to\s+([^,.;]+)",
            text,
            re.IGNORECASE,
        )
        if set_match:
            ops.append(
                Operation(
                    "set_cell",
                    {
                        "cell": set_match.group(1).upper(),
                        "sheet": set_match.group(2).strip(),
                        "value": set_match.group(3).strip(),
                    },
                )
            )

        row_match = re.search(r"append (?:a )?row(?: in| on)?\s+([A-Za-z0-9_ ]+)?\s*(?:with)?\s+(.+)$", text, re.IGNORECASE)
        if row_match:
            sheet = (row_match.group(1) or "Sheet1").strip()
            values = [v.strip() for v in row_match.group(2).split(",")]
            ops.append(Operation("append_row", {"sheet": sheet, "values": values}))

        if not ops:
            raise ValueError("Could not parse Excel instruction. Try phrases like 'Set cell B2 in Sheet1 to 10'.")
        return Plan(file_kind="excel", operations=ops)

    def _powerpoint_plan(self, text: str) -> Plan:
        ops: list[Operation] = []
        title_match = re.search(r"set title on slide\s+(\d+)\s+to\s+(.+)$", text, re.IGNORECASE)
        if title_match:
            ops.append(
                Operation(
                    "set_slide_title",
                    {"slide_index": int(title_match.group(1)) - 1, "text": title_match.group(2).strip().strip('"')},
                )
            )

        add_match = re.search(r"add (?:a )?new slide titled\s+([^,]+)\s+with\s+(.+)$", text, re.IGNORECASE)
        if add_match:
            ops.append(
                Operation(
                    "add_slide_title_body",
                    {"title": add_match.group(1).strip().strip('"'), "body": add_match.group(2).strip().strip('"')},
                )
            )

        if not ops:
            raise ValueError("Could not parse PowerPoint instruction.")
        return Plan(file_kind="powerpoint", operations=ops)
