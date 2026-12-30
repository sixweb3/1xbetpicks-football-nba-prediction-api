# Interface protocol specification (protocol v1.0.0)

The live reference implementation is [1xbetpicks.com](https://1xbetpicks.com).
An implementation of this protocol exposes, at minimum, the discovery layer
and one read channel. Everything is read-only and requires **no API key,
account or wallet**.

## Discovery (machine-readable, generated on publish)

- `GET /skill.md` — the agent skill file: frontmatter `name`, `description`,
  `url`, then per-channel call examples, limits and safety rules.
- `GET /.well-known/agent-card.json` — A2A 1.0 agent card (name, provider,
  skills with input/output modes, `supportedInterfaces[0]` =
  `{protocolBinding: "JSONRPC", protocolVersion: "1.0"}`).
- `GET /.well-known/agents.md` — short human/agent guide.
- `GET /openapi.json` — OpenAPI 3.1 contract (snapshot:
  [`openapi.snapshot.json`](openapi.snapshot.json)).
- `GET /llms.txt` — narrative index; `GET /llms-full.txt` — full narrative
  reference; `GET /llms-<locale>.txt` — per-language pure indexes (no bodies).
- `GET /sitemap.xml` (+ per-type children with `lastmod` + hreflang) and
  `GET /sitemap.md` / `/sitemap-<locale>.md` markdown sitemaps.
- Per-page Markdown: any public page URL + `.md`, or
  `Accept: text/markdown`; also `?format=md` on the article endpoint.
- Discovery files are generated from live data on publish, never hand-edited
  static copies. Machine surfaces use `Cache-Control: public, max-age=60,
  must-revalidate` — treat indexes as live within ~1 minute of a publish.

## REST (`/api/v1`, read-only)

Base: `https://1xbetpicks.com/api/v1`

| Method & path | Purpose |
|---|---|
| `GET /health` | Totals per locale + discovery links (canonical discovery object) |
| `GET /articles?locale=&kind=post\|page&category=&q=&limit=&offset=` | List; response carries `total` + `has_more`; limit clamped to 100 |
| `GET /articles/{id}?full=1` | One record; `full=1` adds body/SEO/hreflang; `?format=md` returns markdown |
| `GET /categories?locale=` | Category listings per locale |
| `GET /search?q=&locale=&limit=` | Keyword search over titles + bodies |
| `GET /media?q=&limit=` | Media library by path substring (limit max 200) |
| `GET /md/{path}` | Markdown view of any page |
| `POST /tools/settle` | Five-state settlement (see settlement spec) |
| `GET /tools/ledger?from=&to=&pool=&market=&team=&settlement=&limit=` | Settled ledger rows, pools separate |
| `GET /ledger/anchors?date=` | Weekly anchor batches (see anchors spec) |
| `GET /ledger/verify?id=` | One record vs its anchor |
| `GET /ledger/verify?path=/full/page/` | Same check by path — the path must include leading and trailing slashes; a bare slug returns `not_found` (verified live 2026-12-31) |

`POST /api/v1/ingest` is the operator's publishing pipeline (secret header).
It is **not** part of this protocol — do not call it.

## MCP (JSON-RPC, `POST /api/v1/mcp`)

Methods: `initialize`, `ping`, `tools/list`, `tools/call`.
Tools (7): `get_article {id}` · `search_articles {query, locale?, limit?}` ·
`list_categories {locale?}` · `site_health {}` ·
`verify_prediction_record {id|path}` · `settle_bet {market, side?, line?,
homeScore?, awayScore?, totalGoals?, odds?, stake?, legs?}` ·
`query_ledger {from?, to?, pool?, market?, team?, settlement?, limit?}`.
Ready-made client config: [`../examples/mcp.json`](../examples/mcp.json).

## A2A 1.0 (JSON-RPC, `POST /api/v1/a2a`)

Primary method `message/send`: `params.message.parts[0]` is a text part
(`kind: "text"`) holding a JSON skill call; the result is a Message whose
text part is the JSON reply. Plain (non-JSON) text is treated as a search
query. Skills mirror the MCP tools, with one naming difference: the A2A
verify skill is `verify_prediction`, while the MCP tool is
`verify_prediction_record`. Legacy A2A 0.2 `tasks/send` /
`tasks/get` / `tasks/cancel` are also accepted. JSON-RPC errors:
-32601 method not found, -32602 invalid params / unknown skill,
-32001 task not found, -32003 task not cancellable, -32005 unsupported.

## Citation rules

- Cite the canonical `url` field from API responses, not a localized mirror.
- Locales are independent editions, not machine translations — do not merge.
- Always name the pool, sample size and date window when citing ledger totals.
- Keep frozen lines and timestamps byte-exact across languages.
