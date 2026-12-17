#!/usr/bin/env bash
set -euo pipefail

SKILL_NAME="cn-doc-typeset"
skipped=0
SRC_DIR="$(cd "$(dirname "$0")" && pwd -P)"

echo "Installing skill '${SKILL_NAME}' from: ${SRC_DIR}"

link_into() {
  local target_parent="$1"
  local label="$2"
  local target="${target_parent}/${SKILL_NAME}"
  if [[ -d "$target" && "$target" -ef "$SRC_DIR" ]]; then
    echo "  [OK] ${label}: canonical location (${target})"
    return
  fi
  mkdir -p "${target_parent}"
  if [ -L "${target}" ] || [ -e "${target}" ]; then
    echo "  [SKIP] ${label}: preserving existing path (${target})" >&2
    skipped=1
    return
  fi
  ln -s "${SRC_DIR}" "${target}"
  echo "  [LINKED] ${label}: ${target} -> ${SRC_DIR}"
}

# Link into every harness present on this machine (always ensure Antigravity global skills)
link_into "${HOME}/.gemini/config/skills" "Antigravity"

for pair in \
  "${HOME}/.codex:Codex" \
  "${HOME}/.claude:Claude Code" \
  "${HOME}/.cursor:Cursor" \
  "${HOME}/.agents:Generic .agents"; do
  root="${pair%%:*}"
  label="${pair##*:}"
  if [ -d "${root}" ]; then
    link_into "${root}/skills" "${label}"
  fi
done

echo ""
echo "Dependency check:"
command -v uv >/dev/null 2>&1 || [ -x "${HOME}/.local/bin/uv" ] \
  && echo "  [OK] uv found" \
  || echo "  [WARN] uv not found — install from https://docs.astral.sh/uv/"
command -v pandoc >/dev/null 2>&1 || [ -x "${HOME}/.local/bin/pandoc" ] \
  && echo "  [OK] pandoc found" \
  || echo "  [WARN] pandoc not found — install via 'brew install pandoc' or place binary at ~/.local/bin/pandoc"

if [ "$skipped" -ne 0 ]; then
  echo "Existing installations were left untouched. Review the skipped paths above." >&2
  exit 1
fi
echo "Done! Start a new session in your harness to use '${SKILL_NAME}'."
