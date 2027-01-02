#!/usr/bin/env bash
# Never rebuild or overwrite a version whose GitHub release already exists.
set -euo pipefail
[[ $# == 1 && "$1" =~ ^v[0-9]+\.[0-9]+\.[0-9]+$ ]] || exit 2
status="$(gh api --include "repos/$GITHUB_REPOSITORY/releases/tags/$1" 2>/dev/null | awk '$1 ~ /^HTTP\// && !found {print $2;found=1}' || true)"
case "$status" in
  404) echo "No existing release for $1";;
  200) echo "Release already exists for $1; refusing to overwrite published assets." >&2; exit 1;;
  *) echo "Unable to safely verify whether $1 was already published." >&2; exit 1;;
esac
