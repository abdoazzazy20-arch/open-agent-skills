#!/usr/bin/env bash
# One command on a fresh machine: install MarkItDown and check the Arabic fixer.
set -euo pipefail
cd "$(dirname "$0")"

echo "== python"
python3 -V

echo "== markitdown[all]"
python3 -m pip install --quiet --upgrade "markitdown[all]" || {
  echo "pip install failed: check that python3 -m pip works and the network is up" >&2
  exit 1
}
python3 - <<'PY'
from markitdown import MarkItDown
m = MarkItDown()
print("markitdown ok")
PY

echo "== ar_md.py"
python3 ar_md.py --help >/dev/null
echo "ar_md.py ok"

echo
echo "setup done. try:  python3 ar_md.py FILE.pdf -o FILE.md"
