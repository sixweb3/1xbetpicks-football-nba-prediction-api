# Public / private classification — what lives where, and why

This repo is the **public** layer of 1xbetpicks.com. Everything that is
already published on the live site (or written new for this repo) may live
here; everything else stays in private repositories. When in doubt, the
question is: *is this already public on 1xbetpicks.com, or is it a
dependency-free tool anyone may reuse?* If neither — it stays private.

## Public (this repository, MIT)

| Class | Examples | Source of truth |
|---|---|---|
| Interface contracts | `skill.md` snapshot, `spec/openapi.snapshot.json`, `spec/protocol.md`, `examples/mcp.json` | Live endpoints on 1xbetpicks.com (already public, key-free) |
| Offline settlement libraries | `sdk/python/settlement.py`, `sdk/js/settlement.mjs` | NEW consumer code written for this repo; rules mirror the live engine, zero site internals |
| Read-only API clients | `sdk/python/client.py`, `sdk/js/index.mjs`, `examples/rest-quickstart.sh` | NEW consumer code; calls only public endpoints |
| Public methodology | `spec/methodology.md`, `spec/settlement.md`, `spec/scoring.md`, `spec/anchors.md`, `docs/glossary.md` | Distillation of already-published site pages (How we predict, settlement guides, results page) |
| Tests & self-check | `tests/test_settlement.py`, `scripts/selfcheck.py` | NEW; self-check probes only public URLs |
| Repo governance | `README.md`, `CHANGELOG.md`, `CITATION.cff`, `SYNC.md`, `SECURITY.md`, `CONTRIBUTING.md`, `LICENSE` | Written for this repo |

## Private (never in this repository)

| Class | Where it lives | Why |
|---|---|---|
| Site source code (Next.js app, routes, DB layer) | Private repo `sixweb3/1xbetpicks-next` | Website implementation; contains operator pipeline details |
| Deploy specs, server config, cron prompts, ops scripts | Private repo `sixweb3/hermes-ops`, host files | Operations internals |
| Publishing pipeline (`/api/v1/ingest` implementation) and its secret | Site server env only | Non-public write path; secret must never be documented beyond "operator only" |
| Raw internal ledger, incl. the never-published calibration pool | Operator knowledge base | Only the settled, checksummed public dataset (CC BY 4.0 on the site) is citable |
| Gate thresholds, model weights, review lesson IDs, calibration notes | Operator knowledge base | Internal method parameters; public spec states principles, not values |
| Odds-supplier identities, feed credentials, relay details | Operator knowledge base / env | Commercial and creds; public layer names only the layered-cross-check principle |
| Promotional codes, affiliate parameters, registration-route links | Site pages only (per site policy) | Never promoted from this repo; mechanical scan enforces absence |
| Accounts, wallets' private keys, API keys, personal data | Password store / env (0600) | Credentials |

## The sync rule in one line

Site → public contract: when the live site publishes a change to a public
interface or rule, this repo is synced in the same release cycle (see
`SYNC.md`). Private → public: **never.** A file enters this repo only if it
is already public on the site or is new, dependency-free consumer code.
