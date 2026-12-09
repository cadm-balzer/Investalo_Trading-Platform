import assert from "node:assert/strict";
import test from "node:test";
import { liveCapitalUpdate, parseLiveCapital } from "../src/lib/bitget-live-capital-contract.ts";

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
