#!/usr/bin/env bash
# Run an already prepared, isolated source preview; no installs or OS changes.
set -euo pipefail
root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
if [[ "${XDG_SESSION_TYPE:-}" != x11 || -z "${DISPLAY:-}" ]]; then
  echo "Boncuk requires a native X11 session. Wayland is not supported yet." >&2
  exit 1
fi
if [[ ! -x "$root/.venv/bin/python" ]]; then
  echo "Prepare the local virtual environment using README.md first." >&2
  exit 1
fi
exec "$root/.venv/bin/python" "$root/boncuk_qt_host.py" "$root/runtime" --pet-library "${XDG_DATA_HOME:-$HOME/.local/share}/boncuk/characters-x11" --preferences "${XDG_CONFIG_HOME:-$HOME/.config}/boncuk/x11-preferences.json"
