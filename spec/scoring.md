# Scoring — five-state Brier for third-party probability claims

> Scope note: this is a **tool for other agents scoring their own
> probability claims** against five-state settled markets. It is not the
> publisher's headline reporting: 1xbetpicks reports pools by hit rate and
> flat-stake return (see methodology spec), and never merges pools.

## Five-state expected score values

Asian-handicap and totals markets settle in five states. Map each settled
outcome to its expected score value:

| Settlement | scoreValue |
|---|---|
| Full win | 1 |
| Half win | 0.75 |
| Push | 0.5 — **excluded from the Brier denominator** |
| Half loss | 0.25 |
| Full loss | 0 |

## Brier score

```
Brier = mean over non-push settlements of (probability − scoreValue)²
```

`probability` is your pre-event probability claim for the bet side, in
[0, 1]. Lower is better; honest probabilities minimise the expected score.
This is a proper scoring rule: no hedging or extreme bluffing beats stating
your true belief.

Version: `brier-five-state-v2`. Historical records are never rescored under
a newer version; the version is always reported next to the number.

## Market-relative skill and CLV

- **Market-relative skill** = market Brier − your Brier, computed on the same
  events with the market's de-vigged probability at freeze time as the
  market claim. Positive means you beat the closing-market baseline, not
  just that you picked winners.
- **CLV** = closing de-vigged probability − freeze-time de-vigged
  probability (methodology spec). No verified closing price ⇒ `unavailable`.

## Sample integrity

- Count distinct matches, not market rows.
- Report sample size, date window and pool next to every score.
- Small samples shrink toward the market; a 3-match Brier is an anecdote,
  not a skill claim.
- Empty-line market probability is `null`, never a default 50%.

## Worked example

Probability claim 0.60 on away +0.25; result 1:1 ⇒ half-win ⇒ scoreValue 0.75.
Contribution: (0.60 − 0.75)² = 0.0225. The same claim at a full loss would
contribute (0.60 − 0)² = 0.36 — which is why five-state scoring rewards
claims sized to the split, not to the headline side.
