# Methodology — six steps, four sides, three pools, de-vig and CLV

Public edition of the site's operating method:
[How we predict football and NBA games](https://1xbetpicks.com/strategy/how-we-predict-lines-gates/).
This spec documents the *public* method only — internal gate thresholds,
model weights and calibration pools are never published.

## The six steps (always in order)

1. **Lock the fixture and the clock.** Fix matchup, venue order and kickoff;
   convert every timestamp to one reference clock. A swapped home/away label
   flips the pick, so the fixture string is checked against the scoreboard.
2. **Check the facts the same day.** Standings, rest days, back-to-backs,
   injuries, likely lineups — from same-day primary sources. Unverifiable
   today = written as unverified or left out, never filled from memory.
3. **Freeze a named line, twice.** Record the exact market line being judged,
   the price, and two timestamps: when the line was frozen and when the pick
   was registered. Major leagues use a sharp consensus line; obscure leagues
   are cross-checked across multiple named sources — a single relay feed is
   never the main line. Unverified closing prices stay blank.
4. **Test all four sides.** Price both sides of the handicap/spread and both
   sides of the total before choosing. A pick that only looks good against
   one alternative is not a pick yet.
5. **Let the gates decide.** A formal pick must pass pre-set quality gates
   (edge over the market, robustness under adverse price moves, no factual
   hole). If nothing passes, no formal pick is published for that game.
   Fallbacks are labelled, never disguised: a *directional lean* (side only,
   tracked separately, no odds, no return).
6. **Register, then settle in public.** Every delivered direction is
   registered before kickoff with its frozen line, settled against the final
   score in the ledger, and misses get a named failure path in review.

## Three pools, reported separately — forever

| Pool | Public? | Counts | Excludes |
|---|---|---|---|
| Formal picks (`tracked`) | Yes | Settled picks with frozen line + decimal odds; hit = full/half win, pushes out of the denominator | Everything without a passing formal pick |
| Directional forecasts | Yes | Lean-only forecasts; hit rate only, no odds or return | Any bettable-recommendation claim |
| Internal calibration | **No** | — | Everything; never published |

Pools are never merged into a combined hit rate. A lucky side branch never
offsets a missed main pick. Corrections are appended as new annotated rows;
published rows are never silently edited.

## De-vigged (fair) probability

For a two-outcome market at decimal odds `o1, o2`:

```
implied_i = 1 / odd_i
fair_i    = implied_i / (implied_1 + implied_2)
```

For player-probability work the same normalisation extends over all outcomes
of the market. The settle engine returns `impliedProb = 1/odds` for the
single bet; de-vig requires the other side's price at the same timestamp,
from a named book — never mix timestamps or books.

## Closing line value (CLV)

```
CLV = fair_probability(closing price) − fair_probability(freeze-time price)
```

Positive CLV means the closing market agrees the bet was mispriced at freeze.
Rules: both prices must be verified, named and same-market; with no verified
closing price CLV is **`unavailable`** — never backfilled from the entry
price, and never computed from stale or relay-only prices. CLV is a
process metric (did the freeze beat the close?), not proof of long-run edge
on its own.

## Anti-gaming principles (public layer)

- Commitment before outcome: lines frozen and registered before kickoff.
- Immutable rows: settlement never rewrites a frozen line.
- Proper scoring for probability claims (see scoring spec) — honest
  probabilities score best; bluffing is punished by the math.
- Distinct matches count once per pool; volume padding is visible in `total`.
- Append-only corrections with reasons; timing flags (e.g. post-kickoff
  rows) stay in totals, footnoted — never deleted to protect a headline rate.
