#!/usr/bin/env python3
"""Edit/Write/MultiEdit の直後に、編集した .py ファイルだけを ruff で整形し、残った違反を返す。

ruff format、ruff check --fix のあと ruff check を動かす。
自動で直せない違反が残ると exit 2 で stderr に出し、Claude に直させる。
未使用の import と変数は自動では消さない。import を書いた直後の、まだ使っていない状態を
壊さないため。ruff はリポジトリ直下の .venv（`uv sync --extra dev` で入る）のものを使い、
入っていなければ何もしない。
"""

import json
import os
import subprocess
import sys
from pathlib import Path

MAX_OUTPUT_CHARS = 6000
TIMEOUT_SECONDS = 60


def run(cmd, cwd):
    return subprocess.run(  # noqa: S603
        cmd, cwd=cwd, capture_output=True, text=True, timeout=TIMEOUT_SECONDS, check=False
    )


def check_file(root: Path, path: Path):
    """整形と lint を行い、残った違反の出力を返す。対象外のファイルなら None を返す。"""
    parts = path.relative_to(root).parts
    if path.suffix != ".py" or ".venv" in parts:
        return None
    ruff = root / ".venv" / "bin" / "ruff"
    if not ruff.exists():
        return None
    rel = str(path.relative_to(root))
    run([str(ruff), "format", "--quiet", rel], root)
    run([str(ruff), "check", "--fix", "--quiet", "--unfixable", "F401,F841", rel], root)
    result = run([str(ruff), "check", "--output-format=concise", rel], root)
    if result.returncode == 0:
        return None
    return (result.stdout + result.stderr).strip()


def main():
    try:
        payload = json.load(sys.stdin)
    except json.JSONDecodeError:
        return 0

    file_path = (payload.get("tool_input") or {}).get("file_path") or ""
    root = Path(os.environ.get("CLAUDE_PROJECT_DIR") or payload.get("cwd") or ".").resolve()
    path = Path(file_path).resolve()
    if not file_path or not path.is_file() or not path.is_relative_to(root):
        return 0

    try:
        output = check_file(root, path)
    except subprocess.TimeoutExpired:
        return 0
    if not output:
        return 0

    if len(output) > MAX_OUTPUT_CHARS:
        output = output[:MAX_OUTPUT_CHARS] + "\n…（以下略）"
    sys.stderr.write(
        f"[lint-edited-file] {path.relative_to(root)} を整形しました。"
        "ファイルの中身が変わっていることがあるので、次に編集する前に読み直してください。"
        "自動で直せない違反が残っています:\n"
        f"{output}\n"
        "違反を直してください。import を書いた直後でまだ使っていないなど、"
        "編集の途中なら続けて構いません。"
        "抑止（noqa）は、理由を書ける正当な場合に限ります。\n"
    )
    return 2


if __name__ == "__main__":
    sys.exit(main())
