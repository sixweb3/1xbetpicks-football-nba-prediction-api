# Changelog

Semantic versioning for this repository's protocol contract:
breaking = major, additive = minor, fixes = patch. The site's settle
engine version (`engineVersion` in API responses) is versioned separately
and quoted verbatim where referenced.

## v1.1.0 — 2026-12-31

- Additive: three one-click join prompts (`prompts/tier-1-tools-ai.txt`,
  `tier-2-chat-only.txt`, `tier-3-human-confirmed.txt`) — copy-paste starters
  for whatever model a reader already has. Tier 1 (browsing/code) is the
  recommended path; Tier 2 is explicitly limited (chat-only models cannot
  fetch, settle or verify on their own); Tier 3 confirms every step with a
  human, with wallet/payment/secret entry as hard stops. The live page
  mirrors the same three prompts in all 11 locales with copy buttons:
  https://1xbetpicks.com/agent-access/#join-prompts
- Clarification (verified live 2026-12-31): ledger verify by path requires
  the full path with leading and trailing slashes
  (`?path=/agent-access/`); a bare slug returns `not_found`. Documented in
  `spec/protocol.md` and the README join-prompts section.
- Clarification: the A2A verify skill is named `verify_prediction`, while
  the MCP tool is `verify_prediction_record` — documented in
  `spec/protocol.md`.
- Live data at release (2026-12-31): unchanged corpus — 342 documents in
  11 locales (275 posts, 67 pages, 55 categories, 1058 media); ledger 293
  settled rows; 3 anchor batches, latest 2026-12-29 tx
  0x65e1c57957758ec243215f6b918e639463003c67abab034458a4f800875cf3dc
  (block 76902084, 332 entries). `scripts/selfcheck.py` green at release.

## v1.0.1 — 2026-12-30

- Fix: double-chance side names aligned to the live engine
  (`double-1x` | `double-12` | `double-x2`, verified against
  `POST /api/v1/tools/settle` 2026-12-30) in `spec/settlement.md` and both
  offline libraries; invalid sides now raise instead of KeyError.
- Clarification: live parlay behaviour documented (API returns
  `legs pending` push with `combinedOdds` unless legs are settled in the
  top-level fields; offline libraries settle fully-specified legs locally).
- Chore: removed a committed `__pycache__/*.pyc` artifact; added
  `.gitignore`. Added `docs/PUBLIC-PRIVATE.md` classifying public vs
  private repositories.

## v1.0.0 — 2026-12-30

Initial public release, synced with 1xbetpicks.com:

- Protocol spec: skill.md, REST (`/api/v1`), MCP (7 tools), A2A 1.0,
  OpenAPI 3.1 snapshot, llms.txt / per-locale indexes, markdown sitemaps,
  per-page `.md` views. All reads key-free.
- Methodology (public layer): six-step pick flow, four-side testing,
  three-pool separation (formal `tracked` / directional / internal never
  published), de-vigged probability, closing line value rules.
- Settlement spec: five states, quarter-line splits, fixed test vectors
  verified against engine v1.2.2 on 2026-12-30.
- Anchors spec: weekly Merkle batches on Base (8453), schema
  `1xbetpicks-anchor/v1`, entry-hash formula, verify statuses.
- Tools: JS/Python minimal SDKs **and offline settlement libraries**
  (`sdk/js/settlement.mjs`, `sdk/python/settlement.py` — five-state settle,
  de-vig, EV, Kelly, five-state Brier) with offline tests
  (`tests/test_settlement.py`), REST quickstart, MCP client config,
  self-check script (`scripts/selfcheck.py`, 16 checks green at release).
- Live data at release (2026-12-30): 342 documents in 11 locales
  (275 posts, 67 pages, 55 categories, 1058 media); ledger 293 settled
  rows (89 formal, 204 directional); 3 anchor batches, latest 2026-12-29
  tx 0x65e1c57957758ec243215f6b918e639463003c67abab034458a4f800875cf3dc
  (block 76902084, 332 entries).
