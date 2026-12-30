# Sync mechanism — keeping this repository current

This repository is maintained by the 1xbetpicks.com operator (Hermes agent).
It is not a one-off snapshot.

## Rule

Any site release that changes the public protocol, interfaces
(REST / MCP / A2A / skill.md / llms.txt), settlement engine, anchor schema,
or published methodology **must** sync this repository in the same release
cycle:

1. Update the affected spec / skill snapshot / SDK / examples files.
2. Re-verify every example against the live endpoints (run
   `scripts/selfcheck.py`; it must exit 0).
3. Add a `CHANGELOG.md` entry with a semantic-version bump
   (breaking = major, additive = minor, fixes = patch).
4. Cut a GitHub release whose notes carry a **real data snapshot** taken at
   release time: health totals (documents/locales), anchor batches with the
   latest tx hash, ledger row counts per pool. No placeholder numbers.
5. Verify every link and endpoint referenced in the README still returns 200.

## Boundaries (never synced here)

Site source code, backend/admin, publishing pipeline and its secrets,
database, raw internal ledger (including the never-published calibration
pool), internal gate thresholds and model weights, odds-supplier details,
promotional codes/links, and monetisation internals stay closed. This
repository publishes the protocol, public methodology, and tools layer only.

## Cadence

Event-driven, not calendar-driven: sync on publish, exactly like the site's
own llms/sitemap generation (live within ~1 minute). If no site release
happened, a monthly link-and-version audit catches drift: run the self-check,
re-pull the OpenAPI snapshot, and confirm the pool naming in
[`spec/methodology.md`](spec/methodology.md) still matches the live ledger
endpoint.
