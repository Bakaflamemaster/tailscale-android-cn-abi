#!/usr/bin/env bash
# Copyright (c) 2026 Tailscale Inc & AUTHORS All rights reserved.
# Use of this source code is governed by a BSD-style
# license that can be found in the LICENSE file.
#
# Collect per-ABI APKs produced by Gradle into dist/<variant>/ and,
# for release builds, sign unsigned APKs with the configured keystore.
set -euo pipefail

variant="${1:-debug}"
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
src="$root/android/build/outputs/apk/$variant"
dest="$root/dist/$variant"

mkdir -p "$dest"
shopt -s nullglob
apks=("$src"/*.apk)
if [ "${#apks[@]}" -eq 0 ]; then
  echo "No APKs found in $src" >&2
  exit 1
fi

for apk in "${apks[@]}"; do
  cp -f "$apk" "$dest/"
done

if [ "$variant" = "release" ] && [ -n "${JKS_PATH:-}" ] && [ -n "${JKS_PASSWORD:-}" ]; then
  # Prefer apksigner: it applies the v2/v3 signature schemes that Android
  # requires for targetSdk >= 30. jarsigner alone only produces a v1 (JAR)
  # signature, which apksigner rejects for such target SDKs.
  apksigner=""
  if [ -n "${ANDROID_HOME:-}" ]; then
    apksigner="$(ls -1d "$ANDROID_HOME"/build-tools/*/apksigner 2>/dev/null | sort -V | tail -n 1 || true)"
    [ -z "$apksigner" ] && apksigner="$(ls -1d "$ANDROID_HOME"/build-tools/*/apksigner.bat 2>/dev/null | sort -V | tail -n 1 || true)"
  fi

  for apk in "$dest"/*-unsigned.apk; do
    out="${apk%-unsigned.apk}.apk"
    if [ -n "$apksigner" ] && [ -f "$apksigner" ]; then
      "$apksigner" sign \
        --ks "$JKS_PATH" \
        --ks-key-alias "${JKS_KEY_ALIAS:-tailscale}" \
        --ks-pass "pass:$JKS_PASSWORD" \
        --key-pass "pass:$JKS_PASSWORD" \
        --out "$out" "$apk"
    else
      jarsigner -sigalg SHA256withRSA -digestalg SHA-256 \
        -keystore "$JKS_PATH" -storepass "$JKS_PASSWORD" "$apk" "${JKS_KEY_ALIAS:-tailscale}"
      mv -f "$apk" "$out"
    fi
    rm -f "$apk"
  done
fi

echo "Collected ${#apks[@]} APK(s) in $dest:"
ls -lh "$dest"
