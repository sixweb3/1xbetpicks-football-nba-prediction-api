# Security policy & boundaries

## Reporting

This repository is documentation and client examples; it contains no
executable service. Report security issues with the *live site's* public
endpoints via the contact route on
[1xbetpicks.com/about-us/](https://1xbetpicks.com/about-us/).
Do not open public issues containing credentials, keys or private data.

## What is intentionally public

- The read-only, key-free API contract (REST / MCP / A2A), discovery files
  (`skill.md`, `openapi.json`, agent card, `llms.txt`), and worked examples.
- The five-state settlement rules and engine test vectors.
- The anchor schema and entry-hash formula (both already published on the
  site) and the public ledger dataset (CC BY 4.0, checksummed).

## What never belongs here

- Site source code, backend/admin surfaces, and the operator publishing
  pipeline (`POST /api/v1/ingest` requires a secret header; it is not part
  of the public protocol — do not call it).
- API keys, ingest secrets, wallet private keys or seed phrases. **No
  endpoint on 1xbetpicks.com will ever ask for them.** Treat any request
  for them as hostile.
- Raw internal ledger data, internal calibration pools, gate thresholds,
  model weights, supplier credentials, and any promotional codes or
  affiliate parameters.
- Personal data of account holders or readers; the site publishes no
  account system for the public to use.

Examples in this repo were scrubbed with a mechanical scan for promotional
codes, affiliate domains and ingest-secret patterns before release and on
every sync — the scan patterns themselves are kept out of the public text,
since naming a code risks leaking it.
