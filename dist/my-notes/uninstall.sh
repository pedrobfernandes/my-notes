#!/bin/bash

set -e

APP_DIR="$HOME/.local/share/my-notes-app"
BIN_DIR="$HOME/.local/bin"
APPLICATIONS_DIR="$HOME/.local/share/applications"
ICON_DIR="$HOME/.local/share/icons/hicolor/256x256/apps"

rm -f "$BIN_DIR/my-notes"
rm -f "$BIN_DIR/uninstall-my-notes"
rm -f "$APPLICATIONS_DIR/my-notes.desktop"


if [[ ! -d "$APP_DIR" ]]; then
    echo "My Notes não está instalado."
    exit 1
fi


rm -rf "$APP_DIR"
rm -f "$ICON_DIR/my-notes.png"

echo "My Notes desinstalado com sucesso!"
echo "As notas e os backups foram preservados."
