"""Offline five-state betting settlement + odds maths (stdlib only).

The same rules as the live engine at https://1xbetpicks.com
(POST /api/v1/tools/settle, engine v1.2.2) — use this module to settle
tickets locally, in tests, or inside your own agent, with no network call.
Spec: spec/settlement.md. Decimal odds only.

Markets: handicap, totals, 1x2, draw-no-bet, double-chance, parlay.
Quarter lines (x.25 / x.75) split into two half-stakes automatically.
"""

__all__ = [
    "settle", "settle_handicap", "settle_totals", "settle_1x2",
    "settle_draw_no_bet", "settle_double_chance", "settle_parlay",
    "implied_probability", "devig", "expected_value", "kelly_fraction",
    "brier_five_state",
]

STATES = ("full-win", "half-win", "push", "half-loss", "full-loss")
_SCORE_VALUE = {"full-win": 1.0, "half-win": 0.75, "push": 0.5,
                "half-loss": 0.25, "full-loss": 0.0}


def _split_lines(line):
    """Quarter line -> two half lines; anything else stays single.
    -0.25 -> [-0.5, 0.0];  2.75 -> [2.5, 3.0];  away +0.25 -> [0.0, 0.5]."""
    frac = abs(line) % 1.0
    if abs(frac - 0.25) < 1e-9 or abs(frac - 0.75) < 1e-9:
        if line >= 0:
            return [round(line - 0.25, 10), round(line + 0.25, 10)]
        return [round(line - 0.25, 10), round(line + 0.25, 10)]
    return [line]


def _single_state(margin):
    if margin > 0:
        return "full-win"
    if margin < 0:
        return "full-loss"
    return "push"


def _combine(states):
    wins = states.count("full-win")
    losses = states.count("full-loss")
    pushes = states.count("push")
    if len(states) == 1:
        return states[0]
    if wins and not losses and not pushes:
        return "full-win"
    if wins and pushes and not losses:
        return "half-win"
    if wins and losses:
        # one half won, one lost -> net zero, reported as push
        return "push"
    if losses and pushes and not wins:
        return "half-loss"
    if losses and not wins and not pushes:
        return "full-loss"
    return "push"


def _result(state, odds, stake, split=None):
    net = _SCORE_VALUE[state]
    # net units on a half-win/half-loss are scaled by (odds-1)/2 or -0.5
    if state == "full-win":
        profit = stake * (odds - 1)
    elif state == "half-win":
        profit = stake * (odds - 1) / 2
    elif state == "half-loss":
        profit = -0.5 * stake
    elif state == "full-loss":
        profit = -stake
    else:
        profit = 0.0
    out = {
        "state": state,
        "payout": round(stake + profit, 10),
        "profit": round(profit, 10),
        "netUnits": round(profit / stake, 10) if stake else 0.0,
        "impliedProb": round(1.0 / odds, 10) if odds else None,
        "engine": "local-python (rules v1.2.2)",
    }
    if split is not None:
        out["split"] = split
    return out


def _handicap_margin(line, goals_for, goals_against):
    return goals_for - goals_against + line


def settle_handicap(side, line, home_score, away_score, odds, stake=1.0):
    halves = _split_lines(line)
    if side == "home":
        margins = [_handicap_margin(h, home_score, away_score) for h in halves]
    elif side == "away":
        margins = [_handicap_margin(h, away_score, home_score) for h in halves]
    else:
        raise ValueError("handicap side must be 'home' or 'away'")
    states = [_single_state(m) for m in margins]
    split = {"lines": halves, "states": states} if len(halves) > 1 else None
    return _result(_combine(states), odds, stake, split)


def settle_totals(side, line, total_goals, odds, stake=1.0):
    if side not in ("over", "under"):
        raise ValueError("totals side must be 'over' or 'under'")
    halves = _split_lines(line)
    states = []
    for h in halves:
        m = (total_goals - h) if side == "over" else (h - total_goals)
        states.append(_single_state(m))
    split = {"lines": halves, "states": states} if len(halves) > 1 else None
    return _result(_combine(states), odds, stake, split)


def settle_1x2(side, home_score, away_score, odds, stake=1.0):
    outcome = "home-win" if home_score > away_score else (
        "draw" if home_score == away_score else "away-win")
    return _result("full-win" if side == outcome else "full-loss", odds, stake)


def settle_draw_no_bet(side, home_score, away_score, odds, stake=1.0):
    if home_score == away_score:
        return _result("push", odds, stake)
    win = (side == "home" and home_score > away_score) or \
          (side == "away" and away_score > home_score)
    return _result("full-win" if win else "full-loss", odds, stake)


def settle_double_chance(side, home_score, away_score, odds, stake=1.0):
    # Live-engine side names (verified 2026-12-30): double-1x | double-12 | double-x2
    o = "home" if home_score > away_score else (
        "draw" if home_score == away_score else "away")
    covered = {"double-1x": {"home", "draw"}, "double-x2": {"draw", "away"},
               "double-12": {"home", "away"}}
    if side not in covered:
        raise ValueError(
            f"double-chance side must be double-1x, double-12 or double-x2 (got {side!r})")
    return _result("full-win" if o in covered[side] else "full-loss", odds, stake)


def settle_parlay(legs, stake=1.0):
    """legs: list of dicts with settled results, e.g.
    {"market":"handicap","side":"home","line":-0.5,"homeScore":2,"awayScore":0,"odds":1.90}
    Combined odds multiply; a push leg pushes the parlay; any loss sinks it
    (unless a leg pushes, per the live engine's rule)."""
    combined = 1.0
    states = []
    for leg in legs:
        r = settle(**{k: v for k, v in leg.items() if k != "stake"})
        states.append(r["state"])
        combined *= leg["odds"]
    if "full-loss" in states and "push" not in states:
        state = "full-loss"
    elif "full-loss" in states or "push" in states:
        state = "push"
    elif "half-loss" in states:
        state = "half-loss"
    elif "half-win" in states and len(states) > 1:
        state = "half-win"
    else:
        state = "full-win"
    out = _result(state, combined, stake)
    out["combinedOdds"] = round(combined, 10)
    out["legs"] = states
    return out


def settle(market, stake=1.0, legs=None, **kw):
    if market == "parlay":
        return settle_parlay(legs, stake)
    fn = {"handicap": settle_handicap, "totals": settle_totals,
          "1x2": settle_1x2, "draw-no-bet": settle_draw_no_bet,
          "double-chance": settle_double_chance}[market]
    return fn(stake=stake, **kw)


# ---- odds maths -----------------------------------------------------------

def implied_probability(odds):
    return 1.0 / odds


def devig(odds_list):
    """Fair probabilities from decimal odds: (1/o) / sum(1/o)."""
    inv = [1.0 / o for o in odds_list]
    total = sum(inv)
    return [round(x / total, 10) for x in inv]


def expected_value(probability, odds, stake=1.0):
    """EV per stake unit: p*(odds-1) - (1-p). Negative = no edge."""
    return round(stake * (probability * (odds - 1) - (1 - probability)), 10)


def kelly_fraction(probability, odds):
    """Full-Kelly fraction of bankroll; 0 when there is no edge."""
    b = odds - 1
    f = (b * probability - (1 - probability)) / b if b > 0 else 0.0
    return round(max(0.0, f), 10)


def brier_five_state(claims):
    """claims: iterable of (probability, settlement_state). Pushes excluded
    from the denominator (see spec/scoring.md, brier-five-state-v2)."""
    terms = [(p, s) for p, s in claims if s != "push"]
    if not terms:
        return None
    return round(sum((p - _SCORE_VALUE[s]) ** 2 for p, s in terms) / len(terms), 10)


if __name__ == "__main__":
    print(settle_handicap("away", 0.25, 1, 1, 1.88))          # half-win, payout 1.44
    print(settle_totals("over", 2.75, 3, 1.90))                # half-win, payout 1.45
    print(settle_1x2("home-win", 2, 1, 2.10))                  # full-win
    print(devig([1.91, 1.91]))                                 # [0.5, 0.5]
    print(round(brier_five_state([(0.60, "half-win"), (0.55, "full-loss")]), 4))
