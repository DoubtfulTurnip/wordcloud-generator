#!/usr/bin/env bash
set -euo pipefail
version="$(cat VERSION)"
[[ "$version" =~ ^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)$ ]] || { echo "VERSION must be stable SemVer" >&2; exit 1; }
[[ "$#" == 1 && "$1" == "v$version" ]] || { echo "Release tag and VERSION must match" >&2; exit 1; }
echo "Verified release version $version"
