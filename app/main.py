from __future__ import annotations

import argparse
import tempfile
from pathlib import Path

from app.config import Settings
from app.nlp_planner import Planner


def infer_kind(onedrive_path: str) -> str:
    ext = Path(onedrive_path).suffix.lower()
    if ext == ".docx":
        return "word"
    if ext == ".xlsx":
        return "excel"
    if ext == ".pptx":
        return "powerpoint"
    raise ValueError("Supported extensions: .docx, .xlsx, .pptx")


def run_once(onedrive_path: str, instruction: str) -> None:
    from app.graph_client import OneDriveGraphClient
    from app.office_editors import apply_excel_plan, apply_powerpoint_plan, apply_word_plan

    settings = Settings.from_env()
    graph = OneDriveGraphClient(settings)
    planner = Planner(api_key=settings.openai_api_key, model=settings.openai_model)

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


def run_chat() -> None:
    print("OneDrive Office Assistant (local interactive mode)")
    print("Type 'quit' to exit.")
    print("Example path: Documents/Quarterly Report.docx")

    while True:
        path = input("\nFile path in OneDrive> ").strip()
        if path.lower() in {"quit", "exit"}:
            break
        if not path:
            print("Please provide a file path.")
            continue

        order = input("Your order in plain language> ").strip()
        if order.lower() in {"quit", "exit"}:
            break
        if not order:
            print("Please provide an instruction.")
            continue

        try:
            run_once(path, order)
            print("✅ Update complete.")
        except Exception as exc:
            print(f"❌ Failed to update '{path}': {exc}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Natural language OneDrive Office editor")
    subparsers = parser.add_subparsers(dest="mode")

    once = subparsers.add_parser("once", help="Run one update request")
    once.add_argument("onedrive_path", help="Path in OneDrive, e.g. Docs/Report.docx")
    once.add_argument("instruction", help="Natural language instruction")

    subparsers.add_parser("chat", help="Interactive local software mode")

    args = parser.parse_args()
    if args.mode == "once":
        run_once(args.onedrive_path, args.instruction)
        print("Update complete.")
        return
    run_chat()


if __name__ == "__main__":
    main()
