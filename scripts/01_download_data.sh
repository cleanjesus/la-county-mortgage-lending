#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p data/raw

for y in 2024 2025; do
  # Every loan/application record in LA County (FIPS 06037), all action types
  curl -L -o "data/raw/hmda_${y}_la_county.csv" \
    "https://ffiec.cfpb.gov/v2/data-browser-api/view/csv?counties=06037&years=${y}&actions_taken=1,2,3,4,5,6,7,8"
  # Lender names (HMDA rows only carry a Legal Entity Identifier, "lei")
  curl -L -o "data/raw/filers_${y}_la_county.json" \
    "https://ffiec.cfpb.gov/v2/data-browser-api/view/filers?years=${y}&counties=06037"
done
