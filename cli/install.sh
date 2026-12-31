#!/usr/bin/env bash
# Quick Bash wrapper for CodeBeauty CLI on macOS / Linux.
# Example: ./cli/install.sh --target ~/code/my-app --lang auto --tools agents,cursor --toolchain

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
exec python3 "${SCRIPT_DIR}/codebeauty.py" init "$@"
