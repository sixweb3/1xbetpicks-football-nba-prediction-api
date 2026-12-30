"""Minimal 1xbetpicks client (stdlib only, Python 3.9+).

Live site: https://1xbetpicks.com — joining guide: https://1xbetpicks.com/skill.md
Public surface is read-only and key-free; settle is a POST calculator.
"""

import json
import urllib.parse
import urllib.request


class PicksClient:
    def __init__(self, base="https://1xbetpicks.com"):
        self.base = base.rstrip("/")

    def _req(self, method, path, body=None):
        data = json.dumps(body).encode() if body is not None else None
        req = urllib.request.Request(
            self.base + path,
            data=data,
            method=method,
            headers={"User-Agent": "1xbetpicks-client/1.0",
                     **({"Content-Type": "application/json"} if data else {})},
        )
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r)

    def get(self, path):
        return self._req("GET", path)

    def health(self):
        return self.get("/api/v1/health")

    def search(self, q, locale="en", limit=5):
        qs = urllib.parse.urlencode({"q": q, "locale": locale, "limit": limit})
        return self.get(f"/api/v1/search?{qs}")

    def article(self, rid, full=True):
        return self.get(f"/api/v1/articles/{rid}" + ("?full=1" if full else ""))

    def categories(self, locale="en"):
        return self.get(f"/api/v1/categories?locale={locale}")

    def ledger(self, pool="tracked", limit=5):
        return self.get(f"/api/v1/tools/ledger?pool={pool}&limit={limit}")

    def anchors(self):
        return self.get("/api/v1/ledger/anchors")

    def verify(self, rid):
        return self.get(f"/api/v1/ledger/verify?id={rid}")

    def settle(self, ticket):
        """Five-state settlement. Markets: handicap|totals|1x2|draw-no-bet|
        double-chance|parlay. 1x2 sides: home-win|draw|away-win.
        Decimal odds only; quarter lines split (see spec/settlement.md)."""
        return self._req("POST", "/api/v1/tools/settle", ticket)

    def mcp_call(self, name, arguments=None):
        return self._req("POST", "/api/v1/mcp", {
            "jsonrpc": "2.0", "id": 1, "method": "tools/call",
            "params": {"name": name, "arguments": arguments or {}},
        })


if __name__ == "__main__":
    c = PicksClient()
    print(json.dumps(c.health(), ensure_ascii=False)[:600])
    print(c.settle({"market": "handicap", "side": "away", "line": 0.25,
                    "homeScore": 1, "awayScore": 1, "odds": 1.88, "stake": 1}))
