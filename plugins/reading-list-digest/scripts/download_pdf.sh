#!/usr/bin/env bash
# Download a PDF to a local path. Usage: download_pdf.sh <url> <out_path>
set -euo pipefail

url="$1"
out_path="$2"

curl -fsSL --retry 2 -A "Mozilla/5.0" -o "$out_path" "$url"
echo "$out_path"
