#!/usr/bin/env bash
set -euo pipefail

print_glint_banner() {
  local -a lines=(
    " ███████  ███  ██░  ▄█████▄         ▄█████▄  ██████▄   ▄██████░"
    " ███░░░░  ████ ██░ ███░░▀▀▀         ██░░░██░ ███░░███  ██░░░▀▀░"
    " █████▀   ██▀████░ ███ ████  ▀███░  ██░  ██░ ██████▀░  ██░████░"
    " ███▄▄▄   ██░▀███░ ███▄▄███         ██▄▄▄██░ ███ ███   ██▄▄▄██░"
    " ██████▀  ██░ ▀██░  ▀████▀░          ▀████▀░ ▀█▀  ██░   ▀████▀░"
  )
  local line
  if [[ -t 1 && -z "${NO_COLOR:-}" && "${TERM:-dumb}" != "dumb" ]]; then
    case "${COLORTERM:-}" in
      truecolor|24bit)
        local -a colors=("38;2;120;138;164" "38;2;86;184;208" "38;2;152;226;246" "38;2;176;196;218")
        local step i c
        for step in 0 1 2 3; do
          [[ "${step}" -gt 0 ]] && printf '\033[5A'
          for i in 0 1 2 3 4; do
            c="${colors[$(( (step + i) % 4 ))]}"
            [[ "${step}" -eq 3 ]] && c="38;2;166;182;204"
            printf '\033[%sm%s\033[0m\n' "${c}" "${lines[$i]}"
          done
          [[ "${step}" -lt 3 ]] && { sleep 0.06 2>/dev/null || true; }
        done
        ;;
      *)
        for line in "${lines[@]}"; do
          printf '%s\n' "${line}"
        done
        ;;
    esac
  else
    for line in "${lines[@]}"; do
      printf '%s\n' "${line}"
    done
  fi
  printf '\n'
}

print_glint_banner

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
