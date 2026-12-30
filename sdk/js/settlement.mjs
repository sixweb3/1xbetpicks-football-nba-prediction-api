// Offline five-state betting settlement + odds maths (Node 18+, no deps).
// Same rules as the live engine at https://1xbetpicks.com
// (POST /api/v1/tools/settle, engine v1.2.2). Spec: spec/settlement.md.
// Markets: handicap, totals, 1x2, draw-no-bet, double-chance, parlay.

const SCORE_VALUE = { "full-win": 1, "half-win": 0.75, push: 0.5, "half-loss": 0.25, "full-loss": 0 };

export function splitLines(line) {
  const frac = Math.abs(line) % 1;
  if (Math.abs(frac - 0.25) < 1e-9 || Math.abs(frac - 0.75) < 1e-9) {
    return [round(line - 0.25), round(line + 0.25)]; // -0.25 -> [-0.5, 0]; 2.75 -> [2.5, 3]
  }
  return [line];
}
const round = (x) => Math.round(x * 1e10) / 1e10;
const single = (m) => (m > 0 ? "full-win" : m < 0 ? "full-loss" : "push");

function combine(states) {
  if (states.length === 1) return states[0];
  const w = states.includes("full-win"), l = states.includes("full-loss"), p = states.includes("push");
  if (w && !l && !p) return "full-win";
  if (w && p && !l) return "half-win";
  if (w && l) return "push";
  if (l && p && !w) return "half-loss";
  if (l && !w && !p) return "full-loss";
  return "push";
}

function result(state, odds, stake = 1, split = null) {
  let profit = 0;
  if (state === "full-win") profit = stake * (odds - 1);
  else if (state === "half-win") profit = (stake * (odds - 1)) / 2;
  else if (state === "half-loss") profit = -0.5 * stake;
  else if (state === "full-loss") profit = -stake;
  const out = {
    state, payout: round(stake + profit), profit: round(profit),
    netUnits: stake ? round(profit / stake) : 0,
    impliedProb: odds ? round(1 / odds) : null,
    engine: "local-js (rules v1.2.2)",
  };
  if (split) out.split = split;
  return out;
}

export function settleHandicap(side, line, homeScore, awayScore, odds, stake = 1) {
  const halves = splitLines(line);
  const margins = halves.map((h) =>
    side === "home" ? homeScore - awayScore + h : awayScore - homeScore + h);
  const states = margins.map(single);
  return result(combine(states), odds, stake,
    halves.length > 1 ? { lines: halves, states } : null);
}

export function settleTotals(side, line, totalGoals, odds, stake = 1) {
  const halves = splitLines(line);
  const states = halves.map((h) => single(side === "over" ? totalGoals - h : h - totalGoals));
  return result(combine(states), odds, stake,
    halves.length > 1 ? { lines: halves, states } : null);
}

export function settle1X2(side, homeScore, awayScore, odds, stake = 1) {
  const outcome = homeScore > awayScore ? "home-win" : homeScore === awayScore ? "draw" : "away-win";
  return result(side === outcome ? "full-win" : "full-loss", odds, stake);
}

export function settleDrawNoBet(side, homeScore, awayScore, odds, stake = 1) {
  if (homeScore === awayScore) return result("push", odds, stake);
  const win = (side === "home" && homeScore > awayScore) || (side === "away" && awayScore > homeScore);
  return result(win ? "full-win" : "full-loss", odds, stake);
}

export function settleDoubleChance(side, homeScore, awayScore, odds, stake = 1) {
  // Live-engine side names (verified 2026-12-30): double-1x | double-12 | double-x2
  const o = homeScore > awayScore ? "home" : homeScore === awayScore ? "draw" : "away";
  const covered = { "double-1x": ["home", "draw"], "double-x2": ["draw", "away"], "double-12": ["home", "away"] }[side];
  if (!covered) throw new Error(`invalid double-chance side: ${side} (use double-1x|double-12|double-x2)`);
  return result(covered.includes(o) ? "full-win" : "full-loss", odds, stake);
}

export function settle(ticket) {
  switch (ticket.market) {
    case "handicap": return settleHandicap(ticket.side, ticket.line, ticket.homeScore, ticket.awayScore, ticket.odds, ticket.stake ?? 1);
    case "totals": return settleTotals(ticket.side, ticket.line, ticket.totalGoals, ticket.odds, ticket.stake ?? 1);
    case "1x2": return settle1X2(ticket.side, ticket.homeScore, ticket.awayScore, ticket.odds, ticket.stake ?? 1);
    case "draw-no-bet": return settleDrawNoBet(ticket.side, ticket.homeScore, ticket.awayScore, ticket.odds, ticket.stake ?? 1);
    case "double-chance": return settleDoubleChance(ticket.side, ticket.homeScore, ticket.awayScore, ticket.odds, ticket.stake ?? 1);
    case "parlay": return settleParlay(ticket.legs, ticket.stake ?? 1);
    default: throw new Error(`unknown market: ${ticket.market}`);
  }
}

export function settleParlay(legs, stake = 1) {
  let combined = 1;
  const states = legs.map((leg) => { combined *= leg.odds; return settle(leg).state; });
  let state = "full-win";
  if (states.includes("full-loss") && !states.includes("push")) state = "full-loss";
  else if (states.includes("full-loss") || states.includes("push")) state = "push";
  else if (states.includes("half-loss")) state = "half-loss";
  else if (states.includes("half-win")) state = "half-win";
  const out = result(state, combined, stake);
  out.combinedOdds = round(combined);
  out.legs = states;
  return out;
}

// ---- odds maths -----------------------------------------------------------

export const impliedProbability = (odds) => round(1 / odds);

export function devig(oddsList) {
  const inv = oddsList.map((o) => 1 / o);
  const total = inv.reduce((a, b) => a + b, 0);
  return inv.map((x) => round(x / total));
}

export const expectedValue = (probability, odds, stake = 1) =>
  round(stake * (probability * (odds - 1) - (1 - probability)));

export function kellyFraction(probability, odds) {
  const b = odds - 1;
  return b > 0 ? round(Math.max(0, (b * probability - (1 - probability)) / b)) : 0;
}

export function brierFiveState(claims) {
  const terms = claims.filter(([, s]) => s !== "push");
  if (!terms.length) return null;
  return round(terms.reduce((a, [p, s]) => a + (p - SCORE_VALUE[s]) ** 2, 0) / terms.length);
}

if (import.meta.url === `file://${process.argv[1]}`) {
  console.log(settle({ market: "handicap", side: "away", line: 0.25, homeScore: 1, awayScore: 1, odds: 1.88 }));
  console.log(devig([1.91, 1.91]), brierFiveState([[0.6, "half-win"]]));
}
