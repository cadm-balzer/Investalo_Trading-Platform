import assert from "node:assert/strict";
import test from "node:test";
import { parseTradePage, tradeQuery } from "../src/lib/trading-journal-contract.ts";

test("mode, origin, market and active status filter independently", () => {
  const query = tradeQuery({ mode: "live", source: "manual", status: "active",
    market: "forex", asset: "eur/usd", from_date: "2026-12-09" });
  assert.deepEqual(Object.fromEntries(query), { mode: "live", source: "manual", market: "forex",
    status: "active", asset: "EUR/USD", from_date: "2026-12-09" });
  assert.throws(() => tradeQuery({ status: ["active", "closed"] }));
  assert.throws(() => tradeQuery({ before_at: "2026-12-09T10:00:00Z" }));
});

test("journal projection retains exact prices and binds results and cursor to the requested tenant", () => {
  const tenant = "00000000-0000-0000-0000-000000000001";
  const entry = { id: "00000000-0000-0000-0000-000000000002", mode: "demo", source: "automatic",
    market: "crypto", status: "active", side: "buy", symbol: "BTCUSDT", executed_at: "2026-12-09T10:00:00Z",
    quantity: "0.19", price: "83422.77777777777777777777777777777", currency: "USDT", fee: "-0.11",
    realized_pnl: null, note: null };
  const result = { tenant_id: tenant, entries: [entry], next: { id: entry.id, executed_at: entry.executed_at } };
  assert.deepEqual(parseTradePage(result, tenant), result);
  assert.throws(() => parseTradePage(result, entry.id));
  assert.throws(() => parseTradePage({ ...result, next: { ...result.next, id: tenant } }, tenant));
});
