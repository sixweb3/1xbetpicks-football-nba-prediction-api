# Glossary

- **Five-state settlement** — full-win | half-win | push | half-loss |
  full-loss. Quarter lines split into two half-tickets. See
  [`spec/settlement.md`](../spec/settlement.md).
- **De-vigged probability** — market probability with the bookmaker margin
  removed: `(1/odds) / Σ(1/odds)` over the market's outcomes.
- **CLV (closing line value)** — closing de-vigged probability minus
  freeze-time de-vigged probability; `unavailable` without a verified close.
- **Formal pool (`tracked`)** — settled picks with a frozen line and decimal
  odds; the only pool with returns. Reported separately, forever.
- **Directional pool** — lean-only forecasts; hit rate only, no odds.
- **Internal calibration pool** — never published.
- **Anchor batch** — weekly Merkle root of published-page entry hashes on
  Base (chain 8453); schema `1xbetpicks-anchor/v1`.
- **Entry hash** — `sha256("v1|{id}|{path}|{published_gmt}|{modified_gmt}|{body_html_sha256}")`.
- **Weekly container** — a dated predictions page refreshed in place on the
  same URL; `published_gmt` / `modified_gmt` from the API are the freshness
  signal, not the slug date.
- **skill.md / llms.txt** — the agent joining guide and the machine index;
  generated on publish, live within ~1 minute.
- **Parlay** — combined ticket; odds multiply, one push leg pushes the
  parlay, one clear loss sinks it (when no leg pushes).
