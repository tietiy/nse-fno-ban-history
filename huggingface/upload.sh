#!/bin/bash
# Upload this dataset to Hugging Face as tietiy/nse-fno-ban-history (a dataset repo).
# Needs a Hugging Face account and a WRITE token. Run from the repository root:
#   bash huggingface/upload.sh
# It stages huggingface/README.md (the dataset card) + data/*.csv + LICENSE in a temporary
# folder and uploads that folder. Nothing else in this repository is uploaded.
set -euo pipefail
REPO_ID="${HF_REPO_ID:-tietiy/nse-fno-ban-history}"
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
STAGE="$(mktemp -d)"
trap 'rm -rf "$STAGE"' EXIT
mkdir -p "$STAGE/data"
cp "$ROOT/huggingface/README.md" "$STAGE/README.md"
cp "$ROOT/LICENSE" "$STAGE/LICENSE"
cp "$ROOT"/data/*.csv "$STAGE/data/"
if command -v hf >/dev/null; then CLI=hf; elif command -v huggingface-cli >/dev/null; then CLI=huggingface-cli; else echo "install first: pip install -U huggingface_hub"; exit 1; fi
"$CLI" upload "$REPO_ID" "$STAGE" . --repo-type dataset --commit-message "NSE F&O ban history: data up to the date in README"
echo "done: https://huggingface.co/datasets/$REPO_ID"
