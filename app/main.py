from __future__ import annotations

import argparse
import tempfile
from pathlib import Path

from app.config import Settings
from app.graph_client import OneDriveGraphClient
from app.nlp_planner import Planner
from app.office_editors import apply_excel_plan, apply_powerpoint_plan, apply_word_plan


def infer_kind(onedrive_path: str) -> str:
    ext = Path(onedrive_path).suffix.lower()
    if ext == ".docx":
        return "word"
    if ext == ".xlsx":
        return "excel"
    if ext == ".pptx":
        return "powerpoint"
    raise ValueError("Supported extensions: .docx, .xlsx, .pptx")


def run(onedrive_path: str, instruction: str) -> None:
    settings = Settings.from_env()
    graph = OneDriveGraphClient(settings)
    planner = Planner(settings.openai_api_key, settings.openai_model)

    kind = infer_kind(onedrive_path)
    plan = planner.create_plan(kind, instruction)

    with tempfile.TemporaryDirectory() as tmp:
        local = Path(tmp) / Path(onedrive_path).name
        graph.download_file(onedrive_path, local)

        if kind == "word":
            apply_word_plan(local, plan)
        elif kind == "excel":
            apply_excel_plan(local, plan)
        else:
            apply_powerpoint_plan(local, plan)

        graph.upload_file(onedrive_path, local)


def main() -> None:
    parser = argparse.ArgumentParser(description="Natural language OneDrive Office editor")
    parser.add_argument("onedrive_path", help="Path in OneDrive, e.g. Docs/Report.docx")
    parser.add_argument("instruction", help="Natural language instruction")
    args = parser.parse_args()
    run(args.onedrive_path, args.instruction)
    print("Update complete.")


if __name__ == "__main__":
    main()
