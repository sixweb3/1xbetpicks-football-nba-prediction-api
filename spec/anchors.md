# On-chain anchors — weekly Merkle hash commitments (schema 1xbetpicks-anchor/v1)

Live endpoints: `GET /api/v1/ledger/anchors` ·
`GET /api/v1/ledger/verify?id={id}` · MCP `verify_prediction_record` ·
A2A skill `verify_prediction`.

## What an anchor proves — and does not prove

An anchor proves the exact published bytes (body hash + timestamps) existed
by the block timestamp and were not silently rewritten since. It does **not**
by itself prove pick-level pre-kickoff sealing; settlement stays off-chain
under the published five-state rules.

## Construction

- Chain: Base mainnet (chain id 8453), weekly on Mondays ~08:30 Beijing time,
  from the operator wallet published in `skill.md`.
- Entry hash per record:
  `sha256("v1|{id}|{path}|{published_gmt}|{modified_gmt}|{body_html_sha256}")`
- Batch root: Merkle root over all entry hashes, ids sorted. The settled
  betting-log dataset joins as a pseudo-entry `id=9900001`
  (`dataset://betting-log`).
- The root is carried in the calldata of a zero-value self-transfer as a
  human-readable line:
  `1xbetpicks.com anchor v1 batch=YYYY-MM-DD root=0x… leaves=N created=ISO https://1xbetpicks.com/api/v1/ledger/anchors`
  (batches before 2026-12-30 stored the bare 32-byte root).
- Pre-2026-12-30 batches: 2026-12-25 tx
  `0xf71332664bdf7d2bc308a5ac7e817fbe6432d169f65f02bdcd4dca2214fc5a4d`
  (block 75230103, 299 entries); 2026-12-29 txs
  `0x7c429377db76486a1342ff58a90ea48db482c848d4eed2c1948961e09658c269`
  (block 76842212, 332 entries) and
  `0x65e1c57957758ec243215f6b918e639463003c67abab034458a4f800875cf3dc`
  (block 76902084, 332 entries).

## Verify statuses

| Status | Meaning |
|---|---|
| `anchored_unchanged` | Current entry hash equals the anchored snapshot; `root_valid: true` |
| `changed_since_anchor` | Content changed after anchoring (hashes shown both sides) |
| `not_anchored` | Record not in any batch snapshot yet |

Try it: `curl "https://1xbetpicks.com/api/v1/ledger/verify?id=4535"`
(the results-and-data page) or `?id=9900001` (the betting-log dataset).

## Ledger dataset

The settled betting-log dataset publishes CSV downloads with SHA-256
checksums under CC BY 4.0 on the
[results and data page](https://1xbetpicks.com/predictions/betting-results-and-data/).
Cite the page + checksum; name the pool (`tracked` formal /
`directional`) and sample size with any total. Internal calibration rows are
never part of the dataset.
