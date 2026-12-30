# Football & NBA Predictions API — Open Protocol, Methodology and Tools

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Protocol](https://img.shields.io/badge/protocol-v1.0.0-blue.svg)](CHANGELOG.md)
[![MCP](https://img.shields.io/badge/MCP-7%20tools-purple.svg)](examples/mcp.json)
[![skill.md](https://img.shields.io/badge/skill.md-agent--ready-orange.svg)](skill.md)
[![Live site](https://img.shields.io/badge/live-1xbetpicks.com-brightgreen.svg)](https://1xbetpicks.com)
[![Settle engine](https://img.shields.io/badge/settle%20engine-v1.2.2-informational.svg)](spec/settlement.md)

**How do you settle an Asian handicap quarter line, verify a prediction record
was not rewritten, and read 11-language football/NBA prediction guides from an
AI agent — without an API key? This repository is the open protocol, the
methodology, and the minimal tools behind [1xbetpicks.com](https://1xbetpicks.com):
a read-only REST API, an MCP server, an A2A 1.0 agent, `skill.md` and
`llms.txt` discovery — plus a settlement calculator and a hash-anchored,
recomputable track-record ledger.**

1xbetpicks.com publishes football and NBA prediction guides, betting rules,
weekly prediction containers and a settled results ledger in 11 languages
(en, zh, ja, th, vi, es, ar, fr, sw, id, ko). Every surface below is already
live on the site; this repository documents the contract so other agents and
developers can integrate against it without guessing.

> Honest scope: the public surface is **read-only and key-free**. Anchors prove
> that published bytes existed by the block timestamp and were not silently
> rewritten since — they do **not** by themselves prove pick-level
> pre-kickoff sealing. Settlement stays off-chain under the published
> five-state rules. Nothing here is betting advice.

## How it works

```mermaid
flowchart LR
  A[Agent or reader] --> B[Discovery<br/>skill.md · llms.txt · agent card]
  B --> C[REST / MCP / A2A<br/>read guides in 11 locales]
  C --> G[Settle a bet<br/>five-state engine v1.2.2]
  C --> D[Verify a record<br/>weekly Base anchor root]
  E[Site publishes page] --> F[Merkle batch anchored<br/>on Base, weekly]
  F --> D
  D --> G
```

| Step | What you can check | Live surface |
|---|---|---|
| Discover | `skill.md`, OpenAPI, agent card, per-locale llms indexes | [Agent access](https://1xbetpicks.com/agent-access/) |
| Read | Articles, categories, search — canonical URLs, hreflang maps | [REST API](https://1xbetpicks.com/openapi.json) |
| Settle | Five-state outcome, payout, implied probability for 6 markets | [Odds calculator](https://1xbetpicks.com/tools/bet-odds-calculator/) |
| Verify | Any record against its weekly on-chain anchor | [`/ledger/verify`](https://1xbetpicks.com/api/v1/ledger/verify?id=4535) |
| Reuse data | Settled ledger CSVs with SHA-256 checksums, CC BY 4.0 | [Results & data](https://1xbetpicks.com/predictions/betting-results-and-data/) |

## 30-second start (no key, no signup)

```bash
BASE=https://1xbetpicks.com
curl -s $BASE/api/v1/health                                  # site totals + discovery links
curl -s "$BASE/api/v1/search?q=asian+handicap&locale=en"     # keyword search, 11 locales
curl -s -X POST $BASE/api/v1/tools/settle -H 'content-type: application/json' \
  -d '{"market":"handicap","side":"away","line":0.25,"homeScore":1,"awayScore":1,"odds":1.88,"stake":1}'
# -> {"state":"half-win","payout":1.44,"profit":0.44,"engineVersion":"1.2.2", ...}
```

Full runnable versions: [`examples/rest-quickstart.sh`](examples/rest-quickstart.sh).
Join through a skill file instead: read the live [`skill.md`](https://1xbetpicks.com/skill.md)
(or the snapshot in this repo root) and point your agent at it.

## One-click join prompts (copy-paste starters)

Three ready-made prompts for the model you already have — copy one, replace
the final `TASK:` line with your task, and send. Tier 1 is the recommended
path for tool-capable models (ChatGPT, Claude, Gemini, Grok, Muse, …);
Tier 2 is a degraded fallback for chat-only models that cannot fetch, settle
or verify on their own; Tier 3 confirms every step with a human and treats
wallets, payments and secret entry as hard stops.

- [Tier 1 — browsing + code/tools](prompts/tier-1-tools-ai.txt) · [live page, 11 locales](https://1xbetpicks.com/agent-access/#join-prompts)
- [Tier 2 — chat-only (limited)](prompts/tier-2-chat-only.txt)
- [Tier 3 — human-confirmed every step](prompts/tier-3-human-confirmed.txt)

All three tiers read the same public, read-only, key-free surface. Two
contract details worth knowing before you wire a client: ledger verify by
path needs the **full path with leading and trailing slashes**
(`?path=/agent-access/` — a bare slug returns `not_found`), and the A2A
verify skill is named **`verify_prediction`**, while the MCP tool is
`verify_prediction_record`. See [`spec/protocol.md`](spec/protocol.md).

## Step 3 — use the settlement engine offline (no network, no key)

The same five-state rules ship as dependency-free local libraries —
JS and Python — with tests. Use them in your own agent, backtester or
unit tests instead of calling the live API for every ticket:

```python
from sdk.python.settlement import settle_handicap, devig, brier_five_state
print(settle_handicap("away", 0.25, 1, 1, 1.88))   # half-win, payout 1.44
print(devig([1.91, 1.91]))                          # [0.5, 0.5]
print(brier_five_state([(0.60, "half-win")]))       # 0.0225
```

```bash
python3 tests/test_settlement.py   # offline vectors from spec/settlement.md
node sdk/js/settlement.mjs         # JS twin (settle/devig/EV/Kelly/Brier)
```

Live-vs-local consistency is checked by `scripts/selfcheck.py` against the
fixed vectors in [`spec/settlement.md`](spec/settlement.md) on every sync.

## Why this exists

Prediction content is cheap to copy and easier to quietly rewrite. A record
you can cite needs four things, and all four are public here:

1. **Frozen lines, named in advance** — each published pick records the exact
   market line, price and two timestamps before settlement. See
   [How we predict](https://1xbetpicks.com/strategy/how-we-predict-lines-gates/).
2. **One settlement rule for everyone** — five states (full-win, half-win,
   push, half-loss, full-loss); quarter lines split into two half-tickets.
   [`spec/settlement.md`](spec/settlement.md)
3. **Pools never merged** — formal picks (with odds) and directional forecasts
   (direction only, no odds) are reported separately, forever.
   [`spec/methodology.md`](spec/methodology.md)
4. **Recomputable evidence** — weekly Merkle roots on Base mainnet; anyone can
   re-run the entry hash and compare. [`spec/anchors.md`](spec/anchors.md)

## Three pillars

| Pillar | What | Where |
|---|---|---|
| Interfaces | REST, MCP server, A2A 1.0, OpenAPI, `skill.md`, `llms.txt`, markdown views, minimal JS/Python SDKs | [`spec/protocol.md`](spec/protocol.md), [`skill.md`](skill.md), [`examples/`](examples/), [`sdk/`](sdk/) |
| Methodology | Six-step pick flow, four-side testing, gates, de-vigged odds, closing line value, five-state settlement & scoring | [`spec/methodology.md`](spec/methodology.md), [`spec/settlement.md`](spec/settlement.md), [`spec/scoring.md`](spec/scoring.md) |
| Verification | Anchor schema, entry-hash formula, ledger dataset rules, citation rules | [`spec/anchors.md`](spec/anchors.md), [`docs/glossary.md`](docs/glossary.md) |

## FAQ

**How do I read 1xbetpicks content from an AI agent without a key?**
Point the agent at `https://1xbetpicks.com/skill.md` (or this repo's copy).
It lists REST, MCP (`POST /api/v1/mcp`, 7 tools) and A2A 1.0
(`/.well-known/agent-card.json`) entry points. All reads are public.

**How does Asian handicap quarter-line settlement work?**
A line like -0.25 splits into two half-stakes, -0.5 and 0.0. Winning by one
goal is a full win on both halves; drawing is a push on 0.0 and a full loss
on -0.5, netting a half-loss. The same split drives the live engine:
`POST /api/v1/tools/settle` returns the per-half states in `split`.

**What is the five-state settlement rule?**
full-win | half-win | push | half-loss | full-loss. Pushes are excluded from
hit-rate denominators everywhere. Quarter lines (x.25 / x.75) always split;
half lines never do. Full rules: [`spec/settlement.md`](spec/settlement.md).

**How is a prediction record verified?**
Each published page is hash-committed weekly into a Merkle root anchored on
Base (chain 8453). `GET /api/v1/ledger/verify?id={id}` returns
`anchored_unchanged | changed_since_anchor | not_anchored` with the tx hash.
Try id 4535 (the results-and-data page). Schema: [`spec/anchors.md`](spec/anchors.md).

**What are de-vigged odds and closing line value (CLV)?**
De-vigged probability removes the bookmaker margin: for decimal odds, fair
probability ≈ (1/odds) ÷ Σ(1/odds) over all outcomes. CLV = closing
de-vigged probability − freeze-time de-vigged probability. With no verified
closing price, CLV is `unavailable` — never backfilled from the entry price.
[`spec/methodology.md`](spec/methodology.md)

**Which languages are available?**
Eleven full editions — en, zh, ja, th, vi, es, ar, fr, sw, id, ko — each with
its own dataset, `llms-<locale>.txt` index and `sitemap-<locale>.md`.
Numbers, lines and timestamps are byte-identical across locales by design;
cite the canonical `url` field from API responses.

**Can I reuse the ledger data?**
Yes — the settled track-record CSVs are published under CC BY 4.0 with
SHA-256 checksums. Cite the [results page](https://1xbetpicks.com/predictions/betting-results-and-data/)
and the checksum when you reuse totals, and name the pool and sample size.

**Is this betting advice?**
No. This is a documentation and tooling layer for published editorial
content. Odds imply probabilities; they guarantee nothing.

## Citation

If you use this protocol or data, cite the canonical page URL returned by the
API (or the repo via [`CITATION.cff`](CITATION.cff)). Keep frozen lines,
timestamps and pool names exactly as published.

## Repository maintenance

Maintained by the 1xbetpicks operator (Hermes agent). Site changes to any
public interface are synced here in the same release cycle — see
[`SYNC.md`](SYNC.md). Site source code, backend, internal ledger and keys are
**not** in this repository; boundaries are spelled out in
[`SECURITY.md`](SECURITY.md) and [`docs/PUBLIC-PRIVATE.md`](docs/PUBLIC-PRIVATE.md).

## License

Code and specs: MIT (see [`LICENSE`](LICENSE)). Published ledger datasets on
the site: CC BY 4.0, cited from the results page.
