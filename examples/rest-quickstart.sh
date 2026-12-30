#!/usr/bin/env bash
# 1xbetpicks public reads — no API key needed. Live site: https://1xbetpicks.com
set -euo pipefail
BASE="${XBETPICKS_BASE:-https://1xbetpicks.com}"

echo "== health + discovery =="
curl -s "$BASE/api/v1/health" | head -c 800; echo
echo "== search (11 locales) =="
curl -s "$BASE/api/v1/search?q=asian+handicap&locale=en&limit=3" | head -c 800; echo
echo "== settle: away +0.25, 1:1 @1.88 -> half-win =="
curl -s -X POST "$BASE/api/v1/tools/settle" -H 'content-type: application/json' \
  -d '{"market":"handicap","side":"away","line":0.25,"homeScore":1,"awayScore":1,"odds":1.88,"stake":1}'; echo
echo "== ledger rows (tracked/formal pool) =="
curl -s "$BASE/api/v1/tools/ledger?pool=tracked&limit=2" | head -c 800; echo
echo "== anchors =="
curl -s "$BASE/api/v1/ledger/anchors" | head -c 800; echo
echo "== verify one record (results page, id 4535) =="
curl -s "$BASE/api/v1/ledger/verify?id=4535" | head -c 800; echo
echo "== MCP tools/call =="
curl -s -X POST "$BASE/api/v1/mcp" -H 'content-type: application/json' \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"site_health","arguments":{}}}'; echo
echo "== A2A 1.0 message/send (plain text = search) =="
curl -s -X POST "$BASE/api/v1/a2a" -H 'content-type: application/json' \
  -d '{"jsonrpc":"2.0","id":1,"method":"message/send","params":{"message":{"role":"user","parts":[{"kind":"text","text":"roulette strategy"}]}}}'; echo
# Agent joining guide: https://1xbetpicks.com/skill.md
