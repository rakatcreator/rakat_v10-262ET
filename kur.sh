#!/usr/bin/env bash
set -e
HEDEF="$HOME/.local/share/karat-v10"
KAYNAK_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
mkdir -p "$HEDEF"
cp -r "$KAYNAK_DIR"/* "$HEDEF"/
echo "Karat v10 kurulumu tamamlandi: $HEDEF"
