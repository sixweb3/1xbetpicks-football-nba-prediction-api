"""Offline checks for sdk/python/settlement.py — run: python3 -m pytest
or simply: python3 tests/test_settlement.py  (stdlib only, no network).

Vectors mirror spec/settlement.md (verified against live engine v1.2.2).
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "sdk", "python"))
from settlement import (  # noqa: E402
    brier_five_state, devig, expected_value, kelly_fraction, settle,
    settle_handicap, settle_totals,
)


def test_vectors():
    # handicap home -0.25, 1:0 @1.95 -> full-win (splits -0.5 / 0.0)
    r = settle_handicap("home", -0.25, 1, 0, 1.95)
    assert r["state"] == "full-win" and r["payout"] == 1.95, r
    assert r["split"] == {"lines": [-0.5, 0.0], "states": ["full-win", "full-win"]}, r
    # handicap away +0.25, 1:1 @1.88 -> half-win (push + win)
    r = settle_handicap("away", 0.25, 1, 1, 1.88)
    assert r["state"] == "half-win" and r["payout"] == 1.44, r
    # totals over 2.75, 3 goals @1.90 -> half-win (win + push)
    r = settle_totals("over", 2.75, 3, 1.90)
    assert r["state"] == "half-win" and r["payout"] == 1.45, r
    # totals under 2.5, 2 goals @1.95 -> full-win, no split
    r = settle_totals("under", 2.5, 2, 1.95)
    assert r["state"] == "full-win" and "split" not in r, r
    # 1x2 home-win 2:1 @2.10
    r = settle("1x2", side="home-win", home_score=2, away_score=1, odds=2.10)
    assert r["state"] == "full-win" and r["payout"] == 2.1, r
    # draw-no-bet away 1:1 -> push
    r = settle("draw-no-bet", side="away", home_score=1, away_score=1, odds=1.80)
    assert r["state"] == "push" and r["payout"] == 1.0, r
    # double-chance live-engine side names (verified 2026-12-30)
    r = settle("double-chance", side="double-x2", home_score=0, away_score=0, odds=1.60)
    assert r["state"] == "full-win" and r["payout"] == 1.6, r
    r = settle("double-chance", side="double-12", home_score=1, away_score=0, odds=1.30)
    assert r["state"] == "full-win" and r["payout"] == 1.3, r


def test_half_loss_and_push_split():
    # home -0.25, draw -> half-loss (push on 0.0, loss on -0.5)
    r = settle_handicap("home", -0.25, 1, 1, 1.90)
    assert r["state"] == "half-loss" and r["payout"] == 0.5, r


def test_parlay():
    r = settle("parlay", legs=[
        {"market": "handicap", "side": "home", "line": -0.5,
         "home_score": 2, "away_score": 0, "odds": 1.90},
        {"market": "totals", "side": "over", "line": 2.5,
         "total_goals": 4, "odds": 1.85},
    ])
    assert r["state"] == "full-win" and abs(r["combinedOdds"] - 3.515) < 1e-9, r


def test_maths():
    assert devig([1.91, 1.91]) == [0.5, 0.5]
    assert abs(sum(devig([2.0, 3.0, 4.0])) - 1.0) < 1e-9
    assert expected_value(0.55, 2.0) == 0.1          # 0.55*1 - 0.45
    assert kelly_fraction(0.55, 2.0) == 0.1
    assert kelly_fraction(0.45, 2.0) == 0.0           # no edge -> no bet
    # spec/scoring.md worked example: (0.60-0.75)^2 = 0.0225
    assert brier_five_state([(0.60, "half-win")]) == 0.0225
    assert brier_five_state([(0.60, "push")]) is None  # pushes excluded


if __name__ == "__main__":
    test_vectors()
    test_half_loss_and_push_split()
    test_parlay()
    test_maths()
    print("ALL OFFLINE TESTS PASS")
