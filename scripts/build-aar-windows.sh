#!/usr/bin/env bash
# Copyright (c) 2026 Tailscale Inc & AUTHORS All rights reserved.
# Use of this source code is governed by a BSD-style
# license that can be found in the LICENSE file.
#
# Local Windows build helper: builds libtailscale.aar for a single Android ABI
# using the stock Go toolchain (no tailscale/go fork required).
#
# Usage: scripts/build-aar-windows.sh [android/arm64] [android/armeabi-v7a] ...
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$root"

export PATH="/c/tools/go/bin:$PATH"
export JAVA_HOME="${JAVA_HOME:-/c/tools/jdk/jdk-21.0.13.1+2}"
export PATH="$JAVA_HOME/bin:$PATH"
export GOPROXY="${GOPROXY:-https://goproxy.io,direct}"
export GOSUMDB=off
export GOTOOLCHAIN=local
export GOFLAGS=-mod=mod
export TOOLCHAINDIR="${TOOLCHAINDIR:-/c/tools/go}"
# build-tags.sh keys off TOOLCHAIN_DIR: when it is set, the build does not use
# the tailscale/go fork, so the "tailscale_go" tag must not be applied.
export TOOLCHAIN_DIR="${TOOLCHAIN_DIR:-/c/tools/go}"
export ANDROID_HOME="${ANDROID_HOME:-C:\\Android\\Sdk}"
export ANDROID_NDK_HOME="${ANDROID_NDK_HOME:-C:\\Android\\Sdk\\ndk\\23.1.7779620}"
export GOBIN="$root/android/build/go/bin"
export PATH="$GOBIN:$PATH"

targets=("$@")
if [ "${#targets[@]}" -eq 0 ]; then
  targets=(android/arm64)
fi

for target in "${targets[@]}"; do
  echo "=== gomobile bind -target $target"
  mkdir -p android/libs
  rm -f android/libs/libtailscale_unstripped.aar android/libs/libtailscale.aar
  "$GOBIN/gomobile" bind -target "$target" -androidapi 26 \
    -tags "$(./build-tags.sh) ts_omit_cachenetmap" \
    -ldflags "-linkmode=external -extldflags=-Wl,-z,max-page-size=16384 $(./version-ldflags.sh)" \
    -o "$root/android/libs/libtailscale_unstripped.aar" ./libtailscale
  cp android/libs/libtailscale_unstripped.aar android/libs/libtailscale.aar
  echo "=== AAR built for $target:"
  unzip -l android/libs/libtailscale.aar | grep -E "jni/|classes" || true
done
