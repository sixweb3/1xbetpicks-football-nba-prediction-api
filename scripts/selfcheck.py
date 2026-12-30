#!/usr/bin/env python3
"""Self-check for the 1xbetpicks public protocol (stdlib only).

Probes every discovery endpoint, runs the fixed settle test vectors from
spec/settlement.md, lists MCP tools and verifies one anchored record.
Exit 0 = all checks pass. Run: python3 scripts/selfcheck.py
"""
import json
import sys
import urllib.request

BASE = "https://1xbetpicks.com"
UA = {"User-Agent": "1xbetpicks-selfcheck/1.0"}
fails = []


def req(method, path, body=None):
    data = json.dumps(body).encode() if body is not None else None
    r = urllib.request.Request(BASE + path, data=data, method=method,
                                 headers={**UA, **({"Content-Type": "application/json"} if data else {})})
    with urllib.request.urlopen(r, timeout=30) as resp:
        return resp.status, resp.headers.get_content_type(), resp.read().decode("utf-8", "ignore")


def check(name, fn):
    try:
        fn()
        print(f"PASS {name}")
    except Exception as e:  # noqa: BLE001
        fails.append(name)
        print(f"FAIL {name}: {e}")


def discovery(path, ctype):
    def _():
        s, ct, _ = req("GET", path)
        assert s == 200 and ctype in ct, f"{s} {ct}"
    return _


for path, ct in [("/skill.md", "markdown"), ("/openapi.json", "json"),
                 ("/.well-known/agent-card.json", "json"), ("/llms.txt", "text"),
                 ("/sitemap.md", "markdown"), ("/api/v1/health", "json")]:
    check(f"GET {path}", discovery(path, ct))


def health_totals():
    _, _, body = req("GET", "/api/v1/health")
    t = json.loads(body)["totals"]
    assert t["contents"] >= 300 and len(t["locales"]) == 11, t
check("health totals (11 locales)", health_totals)


# Fixed settle vectors (spec/settlement.md) — engine v1.2.2.
VECTORS = [
    ({"market": "handicap", "side": "home", "line": -0.25, "homeScore": 1, "awayScore": 0, "odds": 1.95, "stake": 1}, "full-win", 1.95),
    ({"market": "handicap", "side": "away", "line": 0.25, "homeScore": 1, "awayScore": 1, "odds": 1.88, "stake": 1}, "half-win", 1.44),
    ({"market": "totals", "side": "over", "line": 2.75, "totalGoals": 3, "odds": 1.90, "stake": 1}, "half-win", 1.45),
    ({"market": "1x2", "side": "home-win", "homeScore": 2, "awayScore": 1, "odds": 2.10, "stake": 1}, "full-win", 2.10),
    ({"market": "draw-no-bet", "side": "away", "homeScore": 1, "awayScore": 1, "odds": 1.80, "stake": 1}, "push", 1.0),
]
for i, (ticket, state, payout) in enumerate(VECTORS, 1):
    def _settle(ticket=ticket, state=state, payout=payout):
        _, _, body = req("POST", "/api/v1/tools/settle", ticket)
        d = json.loads(body)
        assert d["state"] == state and abs(d["payout"] - payout) < 1e-9, d
    check(f"settle vector {i} ({state})", _settle)


def mcp_tools():
    _, _, body = req("POST", "/api/v1/mcp",
                     {"jsonrpc": "2.0", "id": 1, "method": "tools/list"})
    names = [t["name"] for t in json.loads(body)["result"]["tools"]]
    assert len(names) == 7 and "settle_bet" in names, names
check("MCP tools/list (7 tools)", mcp_tools)


def a2a_card():
    _, _, body = req("GET", "/.well-known/agent-card.json")
    card = json.loads(body)
    iface = card["supportedInterfaces"][0]
    assert iface["protocolVersion"] == "1.0", iface
    assert len(card["skills"]) >= 7, len(card["skills"])
check("A2A agent card 1.0", a2a_card)


def anchor_verify():
    _, _, body = req("GET", "/api/v1/ledger/verify?id=4535")
    d = json.loads(body)
    assert d["status"] == "anchored_unchanged" and d["anchored"]["root_valid"] is True, d
check("anchor verify id=4535", anchor_verify)


def ledger_pools():
    _, _, body = req("GET", "/api/v1/tools/ledger?pool=tracked&limit=1")
    d = json.loads(body)
    assert d["total"] >= 89 and d["rows"][0]["odds"], d
check("ledger tracked pool", ledger_pools)


print(f"\n{'ALL PASS' if not fails else 'FAILURES: ' + ', '.join(fails)}")
sys.exit(1 if fails else 0)
