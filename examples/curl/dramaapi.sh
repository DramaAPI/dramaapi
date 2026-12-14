#!/usr/bin/env bash
# DramaAPI example with cURL and jq.
# Run: DRAMAAPI_KEY=your_key ./dramaapi.sh dramabox love
set -euo pipefail
: "${DRAMAAPI_KEY:?Set DRAMAAPI_KEY. Get a free key at https://dramaapi.live/register or from @DramaAPIBot on Telegram.}"
BASE="https://dramaapi.live"
PROVIDER="${1:-dramawave}"
KEYWORD="${2:-love}"
api() { curl -fsS -H "X-API-Key: $DRAMAAPI_KEY" "$BASE$1"; }

# Providers and counts (no key needed)
curl -fsS "$BASE/api/status" | jq -r '.providers[] | "\(.name): \(.series) series"'

# Search, then take the first result
ID=$(api "/$PROVIDER/api/v1/search?keyword=$KEYWORD" | jq -r '.results[0].id')
echo "First result: $ID"

# Episodes and the stream URL of episode 1
api "/$PROVIDER/api/v1/episodes/$ID" | jq '.episodes | length'
api "/$PROVIDER/api/v1/play/$ID/1" | jq '{format, streamUrl, subtitles}'
