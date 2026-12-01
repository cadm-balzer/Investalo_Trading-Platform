import test from "node:test";
import assert from "node:assert/strict";
import { mkdtemp, writeFile, chown, rm, symlink } from "node:fs/promises";
import { readFileSync } from "node:fs";
import { createHmac } from "node:crypto";
import { createRequire } from "node:module";
import ts from "typescript";
import React from "react";
import { renderToStaticMarkup } from "react-dom/server";
import * as baskets from "../src/lib/demo-basket-contract.ts";
import * as controls from "../src/lib/demo-control-contract.ts";
import { readDemoBaskets } from "../src/lib/demo-basket-state.ts";

const id = (n: number) => `00000000-0000-0000-0000-${String(n).padStart(12, "0")}`;
const key = Buffer.alloc(32, 7);
const binding = { tenant_id: id(1), account_id: id(2), connection_id: id(3), auth_epoch: 1,
  storage_version: 1, credential_revision: 1 as const, user_id: id(4), subject: "synthetic" };
function view(): baskets.DemoBaskets {
  return { schema: "investalo-demo-h1-baskets/1", tenant_id: id(1), account_id: id(2),
    connection_id: id(3), storage_version: 1, auth_epoch: 1, control_revision: 1,
    observed_at: new Date().toISOString(), journal_revision: 20,
    baskets: [{ symbol: "BTCUSDT", quantity: "1", average_entry: "100", price_tick: "0.1",
      invested_margin: "50", allocated_capital: "1000", margin_budget: "990", cost_reserve: "10",
      entries: 1, next_buy_price: "95", next_buy_state: "waiting_rearm", stop_price: null,
      secured_profit_usdt: null, secured_profit_percent: null }] };
}
function seal(v: unknown) {
  const payload = JSON.stringify(v);
  return JSON.stringify({ payload, mac: createHmac("sha256", key)
    .update("investalo-demo-h1-baskets/1\0"+payload).digest("hex") });
}
test("basket parser binds exact public native projection and refuses private/foreign/invalid values", () => {
  const original = view();
  assert.deepEqual(baskets.parseDemoBaskets(original, id(1), id(2)), original);
  for (const mutate of [
    (v: any) => v.tenant_id = id(9), (v: any) => v.broker_uid = "private",
    (v: any) => v.baskets[0].invested_margin = "-5", (v: any) => v.baskets[0].entries = 6,
    (v: any) => v.baskets[0].secured_profit_usdt = "2",
    (v: any) => v.baskets.push(v.baskets[0]),
  ]) {
    const v = view(); mutate(v);
    assert.throws(() => baskets.parseDemoBaskets(v, id(1), id(2)));
  }
});
test("signed private projection rejects tampering, stale/rebound credentials and symlinks", async t => {
  const root = await mkdtemp("/tmp/investalo-baskets-"), path = root+"/baskets.json";
  t.after(() => rm(root, { recursive: true, force: true }));
  const v = view();
  await writeFile(path, seal(v), { mode: 0o640 }); await chown(path, 10003, 10002);
  assert.deepEqual(await readDemoBaskets(root, key, binding, 1), v);
  assert.equal(await readDemoBaskets(root, key, { ...binding, storage_version: 2 }, 1), null);
  assert.equal(await readDemoBaskets(root, key, binding, 2), null);
  await writeFile(path, seal({ ...v, observed_at: new Date(Date.now()-31000).toISOString() }));
  assert.equal(await readDemoBaskets(root, key, binding, 1), null);
  await writeFile(path, seal(v).replace('"mac":"', '"mac":"0'));
  assert.equal(await readDemoBaskets(root, key, binding, 1), null);
  await rm(path); await symlink(root+"/missing", path);
  assert.equal(await readDemoBaskets(root, key, binding, 1), null);
});
const require = createRequire(import.meta.url);
const compiled = ts.transpileModule(readFileSync(new URL("../src/components/demo-positions.tsx", import.meta.url), "utf8"), {
  compilerOptions: { module: ts.ModuleKind.CommonJS, jsx: ts.JsxEmit.ReactJSX },
}).outputText;
const module = { exports: {} as any };
new Function("require", "module", "exports", compiled)((name: string) =>
  name === "../lib/demo-control-contract" ? controls : require(name), module, module.exports);
const position = { symbol: "BTCUSDT", side: "long", quantity: "1.00", entry_price: "100",
  mark_price: "110", unrealized_pnl: "10", leverage: "2", margin_mode: "isolated", liquidation_price: "50" };
const html = (v: baskets.DemoBaskets, stale = false, p = position) =>
  renderToStaticMarkup(React.createElement(module.exports.DemoPositionCards, { positions: [p], view: v, stale }));
test("mobile position card distinguishes margin/budget and a conditional last-fill price ceiling", () => {
  const s = html(view());
  assert.match(s, /50 USDT/); assert.match(s, /1\.000 USDT/); assert.match(s, /95 USDT/);
  assert.match(s, /Zuerst muss der RSI wieder über 30/); assert.match(s, /Noch nicht aktiv/);
  assert.doesNotMatch(s, /<table/);
});
test("active stop shows estimated net cycle profit with explicit margin percentage and market caveat", () => {
  const v = view();
  Object.assign(v.baskets[0], { next_buy_price: null, next_buy_state: "protected", stop_price: "105",
    secured_profit_usdt: "4.8", secured_profit_percent: "9.6" });
  const s = html(v);
  assert.match(s, /105 USDT/); assert.match(s, /4,8 USDT/); assert.match(s, /9,6 %/);
  assert.match(s, /Netto-Schätzung/); assert.match(s, /Stufenmargin/);
});
test("activation price and current unlevered market gain are visible; only native confirmation claims broker protection", () => {
  const v = view();
  Object.assign(v.baskets[0], {activation_price:"105",broker_stop_price:null,broker_stop_state:"inactive"});
  baskets.parseDemoBaskets(v,id(1),id(2));
  const s=html(v);
  assert.match(s,/ab 105 USDT/);assert.match(s,/\+10 % Kursgewinn/);assert.match(s,/ohne Hebel/);
  assert.match(s,/erst bei Aktivierung/);assert.doesNotMatch(s,/Bei Bitget bestätigt/);
  Object.assign(v.baskets[0],{stop_price:"106",broker_stop_price:"106",broker_stop_state:"confirmed"});
  assert.match(html(v),/Bei Bitget bestätigt: 106 USDT/);
});
test("stale or mismatched native position never displays an old bucket budget or stop", () => {
  const v = view();
  for (const s of [html(v, true), html(v, false, { ...position, quantity: "2" }),
    html(v, false, { ...position, entry_price: "90" }), html(v, false, { ...position, side: "short" })]) {
    assert.match(s, /Basketdaten werden abgeglichen/); assert.doesNotMatch(s, /1\.000 USDT|95 USDT/);
  }
});
