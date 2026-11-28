#!/usr/bin/env bash
set -euo pipefail
ARCHIVE=${1:?archive path required}
EXPECTED=6a93f1316ea794dec3027129fbc05f48b368184be25a8f993dd0301a6020a204
ROOT=${BLENDER_INSTALL_ROOT:-$HOME/.local/opt}
DEST=$ROOT/blender-5.2.5
BIN_DIR=${BLENDER_BIN_DIR:-$HOME/.local/bin}
BIN=$BIN_DIR/blender
ACTUAL=$(sha256sum "$ARCHIVE" | awk '{print $1}')
[[ "$ACTUAL" == "$EXPECTED" ]] || { echo "sha mismatch: $ACTUAL" >&2; exit 65; }
mkdir -p "$ROOT" "$BIN_DIR"
STAGE=$(mktemp -d "$ROOT/.blender-stage.XXXXXX")
trap 'rm -rf "$STAGE"' EXIT
tar -xJf "$ARCHIVE" -C "$STAGE" --no-same-owner --no-same-permissions
SRC=$(find "$STAGE" -mindepth 1 -maxdepth 1 -type d -name 'blender-5.2.5-linux-x64' -print -quit)
[[ -n "$SRC" && -x "$SRC/blender" ]] || { echo "unexpected archive layout" >&2; exit 66; }
rm -rf "$DEST"
mv "$SRC" "$DEST"
ln -sfn "$DEST/blender" "$BIN"
"$BIN" --version
