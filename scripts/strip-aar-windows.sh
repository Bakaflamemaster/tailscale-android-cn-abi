#!/usr/bin/env bash
# Copyright (c) 2026 Tailscale Inc & AUTHORS All rights reserved.
# Use of this source code is governed by a BSD-style
# license that can be found in the LICENSE file.
#
# Strip debug symbols from libgojni.so inside the AAR, like the upstream
# Makefile does with the NDK llvm-objcopy, and repack it as libtailscale.aar.
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$root"

export JAVA_HOME="${JAVA_HOME:-/c/tools/jdk/jdk-21.0.13.1+2}"
export PATH="$JAVA_HOME/bin:$PATH"
NDK="${NDK:-C:\\Android\\Sdk\\ndk\\23.1.7779620}"
OBJCOPY="$NDK/toolchains/llvm/prebuilt/windows-x86_64/bin/llvm-objcopy.exe"

src="android/libs/libtailscale_unstripped.aar"
dst="android/libs/libtailscale.aar"

if [ ! -f "$src" ]; then
  echo "missing $src; run scripts/build-aar-windows.sh first" >&2
  exit 1
fi

tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT

unzip -qo "$src" -d "$tmp"

for so in $(find "$tmp/jni" -name libgojni.so); do
  echo "stripping $so"
  "$OBJCOPY" --strip-debug "$so" "$so.stripped"
  mv -f "$so.stripped" "$so"
done

rm -f "$dst"
(cd "$tmp" && jar cMf "$root/$dst" .)

echo "repacked $dst:"
unzip -l "$dst" | grep -E "jni/|classes.jar"
