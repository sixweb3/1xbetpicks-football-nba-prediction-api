# Contributing

This repository is maintained by the 1xbetpicks.com operator; the specs
mirror the live site. Contributions are welcome for:

- **Corrections** — a spec statement that disagrees with a live endpoint.
  Include the exact request and response (timestamped) in the issue.
- **New test vectors** — settlement cases with expected five-state outcomes,
  verified against the live engine (`POST /api/v1/tools/settle`).
- **Client examples** — additional SDKs or MCP/A2A client snippets for other
  languages, following the dependency-free style of `sdk/`.
- **Translations of the FAQ** — keep numbers, lines and pool names
  byte-identical to the English source.

Rules:

1. Never paste secrets, keys, unpublished ledger rows, or promotional codes.
2. Examples must be runnable against the live site with no key; verify with
   `python3 scripts/selfcheck.py` before submitting.
3. Site-side changes (new endpoints, engine versions) are made on the site
   first, then synced here per [`SYNC.md`](SYNC.md) — the live endpoints are
   the source of truth, this repo is their contract.
4. Keep the public/internal boundary in [`SECURITY.md`](SECURITY.md): if a
   detail is not already published on 1xbetpicks.com, it does not go here.
