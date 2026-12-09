import assert from "node:assert/strict";
import test from "node:test";
import { formatLiveCapital, liveCapitalUpdate, parseLiveCapital, parseLiveCapitalInput } from "../src/lib/bitget-live-capital-contract.ts";

test("Echtgeld capital remains exact and owned by the original account", () => {
  const scope = { tenant_id: "tenant", account_id: "account" };
  assert.deepEqual(parseLiveCapital({ ...scope, capital_usdt: null, revision: 0 }, "tenant", "account"),
    { capital_usdt: null, revision: 0 });
  assert.deepEqual(parseLiveCapital({ ...scope, capital_usdt: "5000.00000001", revision: 2 }, "tenant", "account"),
    { capital_usdt: "5000.00000001", revision: 2 });
  assert.throws(() => parseLiveCapital({ ...scope, capital_usdt: "5000", revision: 2 }, "tenant", "foreign"));
  assert.throws(() => parseLiveCapital({ ...scope, capital_usdt: null, revision: 2 }, "tenant", "account"));
  for (const invalid of [5000, "-5", "5e3", "5\n", "5.000000001", "1000000000000"]) {
    assert.throws(() => liveCapitalUpdate(invalid, 0));
  }
  assert.deepEqual(liveCapitalUpdate("0", 2), { capital_usdt: "0", revision: 2 });
});

test("German grouping preserves the intended USDT amount", () => {
  assert.equal(parseLiveCapitalInput("5.000"), "5000");
  assert.equal(parseLiveCapitalInput("5.000,00000001"), "5000.00000001");
  assert.equal(parseLiveCapitalInput("5000,25"), "5000.25");
  assert.equal(parseLiveCapitalInput("5000.25"), null);
  assert.equal(formatLiveCapital("123456789012.00000001"), "123.456.789.012,00000001");
});
