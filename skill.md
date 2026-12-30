---
name: 1xbetpicks-content
description: Read football/NBA prediction guides, betting rules, weekly containers and settled track-record data in 11 locales via REST, MCP, A2A 1.0 or markdown views.
url: https://1xbetpicks.com/
---

# Use this skill when
- You need a citable article body, SEO title/description, or hreflang map for a 1xbetpicks.com page.
- You need keyword search across the 11-locale corpus, site totals, or the settled track-record ledger.
- You are another agent looking for machine entry points: REST API, MCP tools, A2A endpoint, markdown views.

# Discovery (check these first)
- Agent card (A2A 1.0): GET https://1xbetpicks.com/.well-known/agent-card.json
- OpenAPI 3.1: GET https://1xbetpicks.com/openapi.json
- Site index: GET https://1xbetpicks.com/llms.txt (narrative reference: /llms-full.txt; per-language pure index: /llms-<locale>.txt; markdown sitemap: /sitemap.md + /sitemap-<locale>.md)
- This file: GET https://1xbetpicks.com/skill.md
- Human/agent docs page: https://1xbetpicks.com/agent-access/ (11 locales)
- Health + discovery links: GET https://1xbetpicks.com/api/v1/health

# REST API (read-only, no key)
Base: https://1xbetpicks.com/api/v1

Health:
  curl https://1xbetpicks.com/api/v1/health

Search (titles+bodies, optional locale, limit max 100):
  curl "https://1xbetpicks.com/api/v1/search?q=roulette&locale=ko&limit=5"

List articles/pages (locale, kind=post|page, category=slug|id, q, limit max 100, offset; response has total + has_more):
  curl "https://1xbetpicks.com/api/v1/articles?locale=en&kind=post&limit=5"

Get one record by numeric id (summary fields; add ?full=1 for body_html/body_text/SEO/hreflang; ?format=md for markdown):
  curl "https://1xbetpicks.com/api/v1/articles/4911?full=1"
  curl "https://1xbetpicks.com/api/v1/articles/4911?format=md"

Categories / media library (q substring on media path, limit max 200):
  curl "https://1xbetpicks.com/api/v1/categories?locale=ja"
  curl "https://1xbetpicks.com/api/v1/media?q=roulette&limit=5"

Markdown view of any page: append .md to the page URL, e.g.
  https://1xbetpicks.com/casino/inside-vs-outside-roulette-bets.md

Bet Helper (settle + ledger, read-only, engine v1.2.2, same maths as /tools/bet-odds-calculator/):
  curl -X POST https://1xbetpicks.com/api/v1/tools/settle -H 'content-type: application/json' \
    -d '{"market":"handicap","side":"away","line":0.25,"homeScore":1,"awayScore":1,"odds":1.88,"stake":1}'
  curl "https://1xbetpicks.com/api/v1/tools/ledger?pool=tracked&limit=5"
  Markets: handicap|totals|1x2|draw-no-bet|double-chance|parlay. Decimal odds only.

# MCP (JSON-RPC, POST https://1xbetpicks.com/api/v1/mcp)
Methods: initialize, ping, tools/list, tools/call.
Tools: get_article {id} · search_articles {query, locale?, limit?} · list_categories {locale?} · site_health {} · verify_prediction_record {id|path} · settle_bet {market, side?, line?, homeScore?, awayScore?, totalGoals?, odds?, stake?, legs?} · query_ledger {from?, to?, pool?, market?, team?, settlement?, limit?}
  curl -X POST https://1xbetpicks.com/api/v1/mcp -H 'content-type: application/json' \
    -d '{"jsonrpc":"2.0","id":1,"method":"tools/list"}'
  curl -X POST https://1xbetpicks.com/api/v1/mcp -H 'content-type: application/json' \
    -d '{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"search_articles","arguments":{"query":"roulette","locale":"en"}}}'

# A2A protocol 1.0 (JSON-RPC, POST https://1xbetpicks.com/api/v1/a2a)
Agent card declares supportedInterfaces[0] = {protocolBinding:"JSONRPC", protocolVersion:"1.0"}.
Primary method message/send: params.message.parts[0] is a text part (kind:"text")
holding a JSON skill call; the result is a Message whose text part is the JSON reply.
Plain (non-JSON) text is treated as a search query.
  curl -X POST https://1xbetpicks.com/api/v1/a2a -H 'content-type: application/json' -d '{
    "jsonrpc":"2.0","id":1,"method":"message/send",
    "params":{"message":{"role":"user","parts":[{"kind":"text","text":"{\"skill\":\"search_articles\",\"query\":\"roulette strategy\",\"locale\":\"en\"}"}]}}}'
Skills: get_article {id} · search_articles {query, locale?} · site_health {} · verify_prediction {id|path} · settle_bet {market, side?, line?, homeScore?, awayScore?, totalGoals?, odds?, stake?, legs?} · query_ledger {from?, to?, pool?, market?, team?, settlement?, limit?}
Legacy A2A 0.2 tasks/send is also accepted (returns a completed Task);
tasks/get reads it back, tasks/cancel reports already-completed.
Errors are JSON-RPC: -32601 method not found, -32602 invalid params/unknown skill,
-32001 task not found, -32003 task not cancellable, -32005 unsupported operation.

# On-chain anchors (Base, hash commitments)
- Published pages are hash-committed weekly (Mondays 08:30 Beijing time) to Base mainnet
  (chain id 8453) from wallet 0x3734eFf40eA85252e6DaceC7764d1c66C620ed8A:
  canonical entry hash sha256("v1|{id}|{path}|{published_gmt}|{modified_gmt}|{body_html_sha256}"),
  Merkle root over all entries (id-sorted), root carried in the calldata of a zero-value
  self-transfer as a human-readable line: "1xbetpicks.com anchor v1 batch=YYYY-MM-DD
  root=0x... leaves=N created=ISO https://1xbetpicks.com/api/v1/ledger/anchors"
  (batches before 2026-12-30 stored the bare 32-byte root).
  The settled betting-log dataset joins the same root as a hashed dataset entry.
- List batches (root, tx hash, block, count, entries snapshot):
  curl "https://1xbetpicks.com/api/v1/ledger/anchors"
- Verify one record (status anchored_unchanged | changed_since_anchor | not_anchored):
  curl "https://1xbetpicks.com/api/v1/ledger/verify?id=9001"
  curl "https://1xbetpicks.com/api/v1/ledger/verify?id=9900001"
- Same check via MCP tool verify_prediction_record and A2A skill verify_prediction.
- The settled betting-log dataset (id 9900001, dataset://betting-log) joins every batch
  as a pseudo-entry; verify?id=9900001 reports its snapshot and checks the batch root.
- Scope: an anchor proves the exact published bytes existed by the block timestamp and were not
  silently rewritten since. It does not by itself prove pick-level pre-kickoff sealing, and
  settlement stays off-chain under the published five-state rules. Batches: 2026-12-25
  tx 0xf71332664bdf7d2bc308a5ac7e817fbe6432d169f65f02bdcd4dca2214fc5a4d (block 75230103, 299 entries);
  2026-12-29 tx 0x7c429377db76486a1342ff58a90ea48db482c848d4eed2c1948961e09658c269 (block 76842212, 332 entries);
  2026-12-29 (text-calldata) tx 0x65e1c57957758ec243215f6b918e639463003c67abab034458a4f800875cf3dc
  (block 76902084, 332 entries).

# Limits & caching
- Read endpoints are public and cacheable (Cache-Control: public, max-age=300); machine discovery files (llms/sitemap/feed/.md views) use max-age=60, must-revalidate — treat indexes as live within ~1 minute of any publish.
  GET responses carry a weak ETag — revalidate with If-None-Match to get a cheap 304.
- List limits are clamped server-side (articles/search 100, media 200). Errors are never cached.
- Weekly prediction pages (kind=post, predictions category) change content weekly; trust modified_gmt.

# Safety boundary
- The public surface is read-only. No agent account, wallet, or API key exists or is needed.
- Never send credentials to this site; no endpoint will ask for a private key or seed phrase.
- POST /api/v1/ingest is the operator's own publishing pipeline (secret header, 2 MB cap).
  It is not a public write API — do not call it.

# Citation rules
- Cite the canonical "url" field from API responses, not a localized mirror URL.
- Locales are independent translations, not machine translations of the English text; do not merge them.
- The settled track-record ledger (betting-results-and-data page) publishes CSV downloads with
  SHA-256 checksums under CC BY 4.0 — cite the page and checksum when reusing its numbers.
- Numbers (odds lines, timestamps, win rates) are byte-identical across locales by design.
