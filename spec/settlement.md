# Settlement rules — five states, quarter-line splits (engine contract)

Canonical implementation: `POST /api/v1/tools/settle` (engine **v1.2.2**) and
the human page [Odds calculator](https://1xbetpicks.com/tools/bet-odds-calculator/).
This spec is the contract both follow. Decimal odds only.

## The five states

| State | Meaning | Net units (stake 1) |
|---|---|---|
| `full-win` | Both halves (or the single line) win | `+(odds − 1)` |
| `half-win` | One half wins, one pushes | `+(odds − 1) / 2` |
| `push` | Both halves push (or single line pushes) | `0` |
| `half-loss` | One half pushes, one loses | `−0.5` |
| `full-loss` | Both halves lose | `−1` |

Quarter lines (x.25 / x.75) split into two half-stakes at the neighbouring
half lines. Each half settles independently; the response carries the split:

```json
{"market":"handicap","side":"away","line":0.25,"homeScore":1,"awayScore":1,"odds":1.88,"stake":1}
→ {"state":"half-win","payout":1.44,"profit":0.44,"netUnits":0.5,"engineVersion":"1.2.2",
   "split":{"lines":[0,0.5],"states":["push","full-win"]}}
```

Away +0.25 at 1:1 — the 0.0 half pushes, the +0.5 half wins: half-win.

## Markets

| Market | Sides | Notes |
|---|---|---|
| `handicap` | `home` / `away` + signed `line` from the bettor's perspective | NBA lines are points (e.g. -8.0); soccer lines are goals (e.g. -0.25). Sign convention: bettor side line, e.g. home -0.25 means home gives a quarter goal. |
| `totals` | `over` / `under` + `line` + `totalGoals` | 2.75 splits into 2.5 / 3.0. |
| `1x2` | `home-win` / `draw` / `away-win` | No line. |
| `draw-no-bet` | `home` / `away` | Draw = push. |
| `double-chance` | `double-1x` / `double-12` / `double-x2` | Two of three outcomes win. (These are the live engine's side names; verified 2026-12-30.) |
| `parlay` | `legs[]` (each leg a full ticket) | Combined odds multiply. **Live-engine behaviour (verified 2026-12-30):** the API settles a parlay only when every leg is entered with its result in the *top-level* fields — `legs[]` alone returns `{"state":"push","note":"legs pending: enter each leg result to settle"}` with `combinedOdds` still computed. The offline libraries in `sdk/` settle fully-settled legs locally (any loss sinks it unless a leg pushes, per the rule below); use the API when you need the live engine's exact response shape. |

## Fixed test vectors (verified against engine v1.2.2, 2026-12-30)

| Input | Expected |
|---|---|
| handicap, home -0.25, 1:0 @1.95 | `full-win`, payout 1.95, split lines [-0.5, 0] both full-win |
| handicap, away +0.25, 1:1 @1.88 | `half-win`, payout 1.44, profit 0.44 |
| totals, over 2.75, goals 3 @1.90 | `half-win`, payout 1.45, split [2.5 full-win, 3.0 push] |
| totals, under 2.5, goals 2 @1.95 | `full-win`, payout 1.95 (no split) |
| 1x2, home-win, 2:1 @2.10 | `full-win`, payout 2.10 |
| draw-no-bet, away, 1:1 @1.80 | `push`, payout 1.0 |

## Rules that never change silently

- Pushes are excluded from hit-rate denominators in every pool.
- Stakes in published returns are flat 1-unit equal-return assumptions —
  not cash profit or loss.
- Moneylines/spreads settle on the final score in regulation as published by
  the scoreboard source named at freeze time; overtime follows the market's
  own rule, stated at freeze time.
- Engine changes are versioned (`engineVersion` in every response) and
  recorded in this repo's CHANGELOG. Historical rows are never re-settled
  under a newer engine.

Deeper worked examples (human editions):
[Asian handicap 0.25/0.75](https://1xbetpicks.com/strategy/asian-handicap-quarter-lines-settle/),
[Over/Under 2.5](https://1xbetpicks.com/strategy/over-under-2-5-goals/),
[1X2 / DNB / double chance](https://1xbetpicks.com/strategy/1x2-dnb-double-chance-settled/),
[Parlays](https://1xbetpicks.com/strategy/parlay-odds-multiplication-legs/),
[Basketball spread & totals](https://1xbetpicks.com/strategy/basketball-spread-totals-settlement/).
