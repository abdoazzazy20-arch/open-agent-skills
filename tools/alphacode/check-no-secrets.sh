#!/usr/bin/env bash
# Fail if the repository carries something that looks like a credential.
# Run from the repository root. Exit 1 on any hit.
#
# This is a coarse check, not a security product: it catches the mistakes that
# actually happen (a .env committed by accident, a token pasted into a config).
# It does not prove the absence of secrets.

set -uo pipefail
fail=0

echo "alphacode-guard: scanning tracked files for secret-shaped content"

# 1. Files that should never be tracked at all.
while IFS= read -r f; do
  case "$f" in
    *.example|*.sample|*.md) continue ;;
  esac
  echo "  tracked secret file: $f"
  fail=1
done < <(git ls-files | grep -E '(^|/)\.env($|\.)|(^|/)\.npmrc$|\.pem$|\.p12$|(^|/)id_rsa|(^|/)id_ed25519|(^|/)credentials\.json$' || true)

# 2. Token-shaped strings inside tracked text files.
pattern='(sk-[A-Za-z0-9]{20,}|ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|AKIA[0-9A-Z]{16}|xox[baprs]-[A-Za-z0-9-]{10,}|AIza[0-9A-Za-z_-]{35}|-----BEGIN [A-Z ]*PRIVATE KEY-----)'
hits="$(git grep -nIE "$pattern" -- . 2>/dev/null || true)"
if [ -n "$hits" ]; then
  echo "  secret-shaped string:"
  echo "$hits" | sed 's/^/    /'
  fail=1
fi

if [ "$fail" -ne 0 ]; then
  echo "alphacode-guard: FAILED - remove the items above before running AlphaCode here"
  exit 1
fi
echo "alphacode-guard: clean"
