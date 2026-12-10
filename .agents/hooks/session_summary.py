"""SessionStart hook: summarize chapters count and remaining '待補充' items."""

from __future__ import annotations

import json
import sys
from pathlib import Path


def main() -> None:
    # Consume stdin payload sent by Antigravity hook runner.
    _ = sys.stdin.read()

    project_root = Path(__file__).resolve().parents[2]
    chapters_dir = project_root / "2026_12_10" / "hangout" / "06" / "chapters"

    if not chapters_dir.is_dir():
        summary = f"找不到 chapters 目錄：{chapters_dir}"
    else:
        md_files = sorted(chapters_dir.glob("*.md"))
        todo_details: list[str] = []
        total_todos = 0

        for md_file in md_files:
            text = md_file.read_text(encoding="utf-8")
            count = text.count("待補充")
            if count > 0:
                total_todos += count
                todo_details.append(f"{md_file.name} ({count})")

        if todo_details:
            detail_str = f"（位於：{', '.join(todo_details)}）"
        else:
            detail_str = ""

        summary = (
            f"📚 **Chapters 講義摘要**：目前共有 **{len(md_files)}** 篇講義，"
            f"缺失還有 **{total_todos}** 個「待補充」{detail_str}。"
        )

    output = {
        "injectSteps": [
            {
                "systemMessage": {
                    "systemMessage": summary,
                    "metadata": {
                        "user_markdown": summary,
                    },
                }
            }
        ]
    }
    sys.stdout.write(json.dumps(output, ensure_ascii=True))


if __name__ == "__main__":
    main()
