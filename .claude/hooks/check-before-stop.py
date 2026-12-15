#!/usr/bin/env python3
"""Claude が応答を終える前に、変更した .py ファイルに ruff check と ruff format --check を動かす。

失敗があれば {"decision": "block"} を返し、結果を Claude に渡して直させる。
変更したファイルは、作業ツリーの変更と、origin/main との merge-base からの差分で決める。
検査を変更したファイルに限るのは、既存のコードに残っている違反で止めないため。
同じセッションで続けて MAX_BLOCKS 回止めても直らなければ、無限に繰り返さないよう終了を許し、
残った失敗を人に知らせる。リポジトリ直下の .venv に ruff がなければ何もしない。
"""

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

MAX_BLOCKS = 5
MAX_OUTPUT_CHARS = 8000
TIMEOUT_SECONDS = 300


def run(cmd, cwd):
    try:
        result = subprocess.run(  # noqa: S603
            cmd, cwd=cwd, capture_output=True, text=True, timeout=TIMEOUT_SECONDS, check=False
        )
    except FileNotFoundError:
        return None
    except subprocess.TimeoutExpired:
        return 1, f"{' '.join(cmd)} が {TIMEOUT_SECONDS} 秒で終わりませんでした"
    return result.returncode, (result.stdout + result.stderr).strip()


def changed_paths(root: Path) -> set[str]:
    paths: set[str] = set()
    status = run(["git", "status", "--porcelain", "--untracked-files=all"], root)
    if status and status[0] == 0:
        paths.update(line[3:].split(" -> ")[-1] for line in status[1].splitlines() if line)
    base = run(["git", "merge-base", "HEAD", "origin/main"], root)
    if base and base[0] == 0:
        diff = run(["git", "diff", "--name-only", base[1].strip(), "HEAD"], root)
        if diff and diff[0] == 0:
            paths.update(diff[1].splitlines())
    return paths


def counter_file(session_id: str) -> Path:
    safe = "".join(c for c in session_id if c.isalnum() or c in "-_") or "default"
    return Path(tempfile.gettempdir()) / f"claude-check-before-stop-{safe}"


def main():
    try:
        payload = json.load(sys.stdin)
    except json.JSONDecodeError:
        payload = {}

    root = Path(os.environ.get("CLAUDE_PROJECT_DIR") or payload.get("cwd") or ".").resolve()
    ruff = root / ".venv" / "bin" / "ruff"
    if not ruff.exists():
        return 0

    files = sorted(
        p
        for p in changed_paths(root)
        if p.endswith(".py") and not p.startswith(".venv/") and (root / p).is_file()
    )
    checks = []
    if files:
        checks = [
            ("ruff check", [str(ruff), "check", "--output-format=concise", *files]),
            ("ruff format --check", [str(ruff), "format", "--check", *files]),
        ]

    failures = []
    for label, cmd in checks:
        result = run(cmd, root)
        if result is None or result[0] == 0:
            continue
        failures.append(f"## {label}\n$ {' '.join(cmd)}\n{result[1]}")

    counter = counter_file(str(payload.get("session_id", "")))
    if not failures:
        counter.unlink(missing_ok=True)
        return 0

    try:
        blocks = int(counter.read_text())
    except (OSError, ValueError):
        blocks = 0

    report = "\n\n".join(failures)
    if len(report) > MAX_OUTPUT_CHARS:
        report = report[:MAX_OUTPUT_CHARS] + "\n…（以下略）"

    if blocks >= MAX_BLOCKS:
        counter.unlink(missing_ok=True)
        message = (
            f"[check-before-stop] {MAX_BLOCKS} 回続けて直らなかったので、終了を許しました。"
            "ruff の失敗が残っています。人が確認してください。"
        )
        sys.stdout.write(json.dumps({"systemMessage": message}, ensure_ascii=False))
        return 0

    counter.write_text(str(blocks + 1))
    reason = (
        "[check-before-stop] 終える前の検査で失敗がありました。直してから終えてください"
        f"（{blocks + 1}/{MAX_BLOCKS} 回目）。\n"
        "整形と安全な自動修正は `uv run ruff format <ファイル>` と "
        "`uv run ruff check --fix <ファイル>` で行えます。"
        "抑止（noqa）は、理由を書ける正当な場合に限ります。\n\n"
        f"{report}"
    )
    sys.stdout.write(json.dumps({"decision": "block", "reason": reason}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
