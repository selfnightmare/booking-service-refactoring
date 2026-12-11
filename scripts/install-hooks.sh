#!/usr/bin/env bash
set -euo pipefail

HOOK_PATH=".git/hooks/pre-commit"

cat <<'EOF' > "$HOOK_PATH"
#!/usr/bin/env bash
set -e

echo "Running Ruff lint check..."
ruff check .

echo "Running Ruff format check..."
ruff format --check .

echo "Running pytest..."
pytest
EOF

chmod +x "$HOOK_PATH"
echo "Pre-commit hook installed at $HOOK_PATH"