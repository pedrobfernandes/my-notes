#!/bin/bash

APP_DIR="$HOME/.local/share/my-notes-app"

cd "$APP_DIR" || exit 1

python3 -B main.py
