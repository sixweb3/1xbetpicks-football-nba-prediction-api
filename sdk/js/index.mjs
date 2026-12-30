// Minimal 1xbetpicks client (Node 18+, no dependencies).
// Live site: https://1xbetpicks.com — joining guide: https://1xbetpicks.com/skill.md
// Public surface is read-only and key-free; settle is a POST calculator.
export class PicksClient {
  constructor(base = "https://1xbetpicks.com") {
    this.base = base.replace(/\/$/, "");
  }
  async get(path) {
    const r = await fetch(this.base + path);
    if (!r.ok) throw new Error(`${path} -> HTTP ${r.status}`);
    return r.json();
  }
  async post(path, body) {
    const r = await fetch(this.base + path, {
      method: "POST",
      headers: { "content-type": "application/json" },
      body: JSON.stringify(body),
    });
    if (!r.ok) throw new Error(`${path} -> HTTP ${r.status}`);
    return r.json();
  }
  health() { return this.get("/api/v1/health"); }
  search(q, locale = "en", limit = 5) {
    return this.get(`/api/v1/search?q=${encodeURIComponent(q)}&locale=${locale}&limit=${limit}`);
  }
  article(id, full = true) { return this.get(`/api/v1/articles/${id}${full ? "?full=1" : ""}`); }
  categories(locale = "en") { return this.get(`/api/v1/categories?locale=${locale}`); }
  ledger(pool = "tracked", limit = 5) { return this.get(`/api/v1/tools/ledger?pool=${pool}&limit=${limit}`); }
  anchors() { return this.get("/api/v1/ledger/anchors"); }
  verify(id) { return this.get(`/api/v1/ledger/verify?id=${id}`); }
  // Five-state settlement: handicap|totals|1x2|draw-no-bet|double-chance|parlay.
  // 1x2 sides: home-win|draw|away-win. Decimal odds only.
  settle(ticket) { return this.post("/api/v1/tools/settle", ticket); }
  async mcpCall(name, args = {}) {
    return this.post("/api/v1/mcp", {
      jsonrpc: "2.0", id: 1, method: "tools/call",
      params: { name, arguments: args },
    });
  }
}
if (import.meta.url === `file://${process.argv[1]}`) {
  const c = new PicksClient();
  console.log(JSON.stringify(await c.health(), null, 2).slice(0, 600));
  console.log(await c.settle({ market: "handicap", side: "away", line: 0.25, homeScore: 1, awayScore: 1, odds: 1.88, stake: 1 }));
}
