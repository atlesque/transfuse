#!/usr/bin/env bash
# Builds the browser version into dist/.
set -euo pipefail
cd "$(dirname "$0")/.."
export PATH="$HOME/.blood/bin:$PATH"
# LLVM 23 can't select one vectorised loop of the JPEG encoder for WebAssembly, so SIMD is off.
export BLOOD_CPU=-mno-simd128
mkdir -p dist build
blood build transfuse.web --target wasm32-unknown-unknown --emit cdylib --opt "${OPT:-3}" -o build/transfuse.wasm
find dist -mindepth 1 -delete
cp -R web/host/. dist/
cp build/transfuse.wasm dist/
build=$(find dist -type f ! -name sw.js -print0 | sort -z | xargs -0 cat | shasum -a 256 | cut -c1-12)
sed -i.bak "s/BUILD'/$build'/" dist/sw.js && rm dist/sw.js.bak
echo "dist/transfuse.wasm: $(wc -c < dist/transfuse.wasm) bytes, $(gzip -9c dist/transfuse.wasm | wc -c) gzipped (build $build)"
