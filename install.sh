#!/usr/bin/env bash
set -euo pipefail

DEST="${HOME}/.gemini/config/plugins/eng-org"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

mkdir -p "${DEST}"
for item in plugin.json README.md LICENSE agents skills rules workflows resources scripts; do
  if [[ -e "${SCRIPT_DIR}/${item}" ]]; then
    rm -rf "${DEST:?}/${item}"
    cp -r "${SCRIPT_DIR}/${item}" "${DEST}/${item}"
  fi
done
chmod +x "${DEST}/scripts/init_repo_gates.py"

echo "Installed eng-org to ${DEST}"
echo "Verify with: agy plugin validate \"${DEST}\" --strict"
