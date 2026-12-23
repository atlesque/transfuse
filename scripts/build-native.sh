#!/usr/bin/env bash
# Builds the command-line tool and the desktop app for this machine into build/.
set -euo pipefail
cd "$(dirname "$0")/.."
export PATH="$HOME/.blood/bin:$PATH"
mkdir -p build
blood build transfuse.cli.main -o build/transfuse
if [ "$(uname -s)" = Linux ]; then export BLOOD_CC="$PWD/scripts/linux-cc"; fi
blood build transfuse.desktop.main -o build/transfuse-studio
