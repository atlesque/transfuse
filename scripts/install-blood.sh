#!/usr/bin/env bash
# Puts Blood 0.0.19 and the packages Transfuse uses in ~/.blood on Linux x86-64 or an Apple Silicon Mac, after checking its checksum.
set -euo pipefail
version=0.0.19
case "$(uname -s)-$(uname -m)" in
  Linux-x86_64) build=linux-x86_64 sum=1ed9c1a22f26a5de04901a0cd2ac4e5dc86fc74dc1151231d30cc01f88a1b9c8 ;;
  Darwin-arm64) build=macos-arm64 sum=7cbb55dae59d7224e2d1fb1c6a204a4d360105c258f7a8a0e463637ced922128 ;;
  *) echo "No Blood $version build for this machine" >&2; exit 1 ;;
esac
work=$(mktemp -d)
name=blood-$version-$build.tar.gz
curl -fsSL -o "$work/$name" "https://github.com/anomalyco/blood/releases/download/v$version/$name"
echo "$sum  $name" > "$work/SHA256SUMS.txt"
(cd "$work" && shasum -a 256 -c SHA256SUMS.txt)
curl -fsSL -o "$work/install.sh" "https://raw.githubusercontent.com/anomalyco/blood/v$version/tools/install/install.sh"
sh "$work/install.sh" --version "$version" --archive "$work/$name" --checksums "$work/SHA256SUMS.txt"
cd "$(dirname "$0")/.."
"$HOME/.blood/bin/blood" pkg fetch
