#!/usr/bin/env bash
# Rebuild every file in docs/sample-output from the current code, so the published
# run records always match the qdraft version that produced them.
# Run from the repository root after `pip install -e ".[dev]"`.
#
#   scripts/regenerate-samples.sh [PREPARED_ON]   # default: today, Toronto time
set -euo pipefail

S=docs/sample-output
PREPARED_ON="${1:-$(TZ=America/Toronto date +%F)}"

qdraft draft --as-of 2026-12-01 --out "$S" > /dev/null
qdraft eval  --as-of 2026-12-01 > "$S/scorecard.md"
qdraft eval  --as-of 2026-12-01 --drafter chaos > "$S/chaos-scorecard.md"
qdraft audit --out "$S/audit" --preparer "Frank Akah" --prepared-on "$PREPARED_ON" | sed '/^Wrote /d' > "$S/audit/scorecard.md"
qdraft audit --drafter chaos > "$S/audit/chaos-scorecard.md"

echo "Regenerated $S with qdraft $(python -c 'import qdraft; print(qdraft.__version__)')"
