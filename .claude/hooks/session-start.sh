#!/bin/bash
set -euo pipefail

# CLAUDE_CODE_REMOTE はクラウドセッションでだけ "true" になる。ローカルでは依存を入れない
if [ "${CLAUDE_CODE_REMOTE:-}" != "true" ]; then
  exit 0
fi

cd "$CLAUDE_PROJECT_DIR"
uv sync --frozen --extra dev
