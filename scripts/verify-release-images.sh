#!/usr/bin/env bash
# Verify registry references against the immutable digest from the build job.
set -euo pipefail
if [[ $# -lt 2 || $(($# % 2)) -ne 0 ]]; then
  echo "Expected image:tag/digest pairs" >&2
  exit 2
fi
while [[ $# -gt 0 ]]; do
  reference="$1"
  expected="$2"
  shift 2
  [[ "$reference" =~ ^ghcr\.io/[a-z0-9._/-]+:[0-9]+\.[0-9]+\.[0-9]+$ ]] || { echo "Invalid image tag" >&2; exit 1; }
  [[ "$expected" =~ ^sha256:[a-f0-9]{64}$ ]] || { echo "Missing/invalid build digest" >&2; exit 1; }
  actual="$(docker buildx imagetools inspect "$reference" | awk '$1=="Digest:" && !found {print $2;found=1}')"
  [[ "$actual" == "$expected" ]] || { echo "Registry digest does not match the build output for $reference" >&2; exit 1; }
  immutable="${reference%:*}@$expected"
  docker buildx imagetools inspect "$immutable" >/dev/null
  printf '%s\n' "$immutable"
done
