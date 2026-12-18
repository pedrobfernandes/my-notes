#!/bin/bash

set -e

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"

APP_SOURCE="$SCRIPT_DIR/my-notes"
APP_DIR="$HOME/.local/share/my-notes-app"
BIN_DIR="$HOME/.local/bin"
APPLICATIONS_DIR="$HOME/.local/share/applications"
ICON_DIR="$HOME/.local/share/icons/hicolor/256x256/apps"

if [[ ! -d "$APP_SOURCE" ]]; then
    echo "Erro: pasta da aplicação não encontrada."
    exit 1
fi

mkdir -p "$APP_DIR"
mkdir -p "$BIN_DIR"
mkdir -p "$APPLICATIONS_DIR"
mkdir -p "$ICON_DIR"

cp -a "$APP_SOURCE/." "$APP_DIR/"
cp "$APP_SOURCE/my-notes.png" "$ICON_DIR/my-notes.png"

find "$APP_DIR" -type d -name "__pycache__" -prune -exec rm -rf {} +

chmod +x "$APP_DIR/launch.sh"
chmod +x "$APP_DIR/uninstall.sh"

ln -sfn "$APP_DIR/launch.sh" "$BIN_DIR/my-notes"
ln -sfn "$APP_DIR/uninstall.sh" "$BIN_DIR/uninstall-my-notes"

sed "s|^Exec=.*|Exec=\"$BIN_DIR/my-notes\"|" \
    "$SCRIPT_DIR/my-notes.desktop" \
    > "$APPLICATIONS_DIR/my-notes.desktop"

echo "My Notes instalado com sucesso!"
