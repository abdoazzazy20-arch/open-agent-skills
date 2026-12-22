#!/usr/bin/env bash
# AlphaCode installer, pinned to one release.
#
# Why this exists: the upstream installer is fetched from `main` and piped into
# bash, so the code that runs changes without warning. This script downloads a
# fixed release tarball, checks it against the SHA-256 recorded below (taken
# from the release's own SHA256SUMS file), and only then installs the binary.
# Nothing from the network is ever executed.
#
# Usage:
#   ./install.sh                 install into ~/.local (binary: ~/.local/bin/alphacode)
#   ALPHACODE_PREFIX=/opt/tools ./install.sh
#   ./install.sh --link          also symlink into /usr/local/bin (needs root)
#   ./install.sh --verify-only   download and verify, install nothing
#
# Exit codes: 0 ok, 1 unsupported platform, 2 checksum mismatch, 3 download failure.

set -euo pipefail

VERSION="v1.1.50"
BASE_URL="https://github.com/dragonked2/alphacode/releases/download/${VERSION}"

# From SHA256SUMS in the v1.1.50 release (published 2026-12-21).
SHA_LINUX_X86_64="028c1d27548fa510b60a7651fd1c5b9071626ec87e9fe19fdc1c9855fb51d30e"
SHA_LINUX_ARM64="9b00e89e38c39dfa7e5e1d47665ef587412da6ac13c1114f85c28f4308cb42c8"
SHA_MACOS_X86_64="3542a2f5fc2df5f54f9772c3d035a137f91cedd8a8b95bd7e24a02ef04f40780"
SHA_MACOS_ARM64="7ab057ccfc421649599c00a0e02dac04b6a7fbfa79a955efdc8f681b0f2437d6"

PREFIX="${ALPHACODE_PREFIX:-$HOME/.local}"
LINK=0
VERIFY_ONLY=0

for arg in "$@"; do
  case "$arg" in
    --link) LINK=1 ;;
    --verify-only) VERIFY_ONLY=1 ;;
    -h|--help) sed -n '2,18p' "$0"; exit 0 ;;
    *) echo "unknown option: $arg" >&2; exit 1 ;;
  esac
done

die() { echo "alphacode-install: $*" >&2; exit "${2:-1}"; }

os="$(uname -s)"
arch="$(uname -m)"
case "${os}/${arch}" in
  Linux/x86_64)               asset="alphacode-linux-x86_64.tar.gz";  want="$SHA_LINUX_X86_64" ;;
  Linux/aarch64|Linux/arm64)  asset="alphacode-linux-arm64.tar.gz";   want="$SHA_LINUX_ARM64" ;;
  Darwin/x86_64)              asset="alphacode-macos-x86_64.tar.gz";  want="$SHA_MACOS_X86_64" ;;
  Darwin/arm64)               asset="alphacode-macos-arm64.tar.gz";   want="$SHA_MACOS_ARM64" ;;
  *) die "unsupported platform ${os}/${arch}" 1 ;;
esac

tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT

echo "alphacode-install: ${VERSION} ${asset}"
curl -fsSL --retry 3 -o "${tmp}/${asset}" "${BASE_URL}/${asset}" \
  || die "download failed: ${BASE_URL}/${asset}" 3

if command -v sha256sum >/dev/null 2>&1; then
  got="$(sha256sum "${tmp}/${asset}" | awk '{print $1}')"
else
  got="$(shasum -a 256 "${tmp}/${asset}" | awk '{print $1}')"
fi

if [ "${got}" != "${want}" ]; then
  die "checksum mismatch: expected ${want}, got ${got}" 2
fi
echo "alphacode-install: checksum ok"

if [ "${VERIFY_ONLY}" -eq 1 ]; then
  echo "alphacode-install: verify-only, nothing installed"
  exit 0
fi

dest="${PREFIX}/alphacode/${VERSION}"
mkdir -p "${dest}" "${PREFIX}/bin"
tar -xzf "${tmp}/${asset}" -C "${dest}"
chmod +x "${dest}/alphacode"
ln -sf "${dest}/alphacode" "${PREFIX}/bin/alphacode"

if [ "${LINK}" -eq 1 ]; then
  ln -sf "${dest}/alphacode" "/usr/local/bin/alphacode"
  echo "alphacode-install: linked /usr/local/bin/alphacode"
fi

echo "alphacode-install: installed $("${PREFIX}/bin/alphacode" --version 2>/dev/null || echo "${VERSION}") at ${dest}/alphacode"
case ":${PATH}:" in
  *":${PREFIX}/bin:"*) ;;
  *) echo "alphacode-install: add ${PREFIX}/bin to PATH, e.g. export PATH=\"${PREFIX}/bin:\$PATH\"" ;;
esac
