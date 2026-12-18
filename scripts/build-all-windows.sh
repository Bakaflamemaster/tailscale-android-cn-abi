#!/usr/bin/env bash
# Copyright (c) 2026 Tailscale Inc & AUTHORS All rights reserved.
# Use of this source code is governed by a BSD-style
# license that can be found in the LICENSE file.
#
# One-shot Windows build for a single ABI (default arm64-v8a):
#   1. gomobile bind -> libtailscale_unstripped.aar
#   2. strip debug symbols -> libtailscale.aar
#   3. gradle assembleDebug / assembleRelease
#   4. collect + sign APKs into dist/
#
# Usage: scripts/build-all-windows.sh [abi] [armeabi-v7a|arm64-v8a|x86|x86_64]
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$root"

abi="${1:-arm64-v8a}"
case "$abi" in
  armeabi-v7a) target="android/arm" ;;
  arm64-v8a) target="android/arm64" ;;
  x86) target="android/386" ;;
  x86_64) target="android/amd64" ;;
  *) echo "unknown ABI: $abi" >&2; exit 1 ;;
esac

export JAVA_HOME="${JAVA_HOME:-/c/tools/jdk/jdk-21.0.13.1+2}"
export ANDROID_HOME="${ANDROID_HOME:-C:\\Android\\Sdk}"
export ANDROID_SDK_ROOT="$ANDROID_HOME"
export PATH="$JAVA_HOME/bin:$PATH"

echo "### 1/4 building Go core for $target"
bash scripts/build-aar-windows.sh "$target"

echo "### 2/4 stripping debug symbols"
bash scripts/strip-aar-windows.sh

echo "### 3/4 building APKs"
printf 'sdk.dir=C:/Android/Sdk\n' >android/local.properties
(cd android && ./gradlew assembleDebug assembleRelease -PsplitAbis="$abi" --console=plain)

echo "### 4/4 collecting APKs"
bash scripts/collect-split-apks.sh debug
bash scripts/collect-split-apks.sh release
