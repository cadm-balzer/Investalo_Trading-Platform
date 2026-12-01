import { amount, exactObject } from "./demo-account-contract.ts";
import { canonicalUuid } from "./credential-action-contracts.ts";
import { DEMO_SIGNAL_SYMBOLS } from "./demo-signals-contract.ts";

export type DemoBasket = {
  symbol: string; quantity: string; average_entry: string; price_tick: string;
  invested_margin: string; allocated_capital: string; margin_budget: string; cost_reserve: string;
  entries: number; next_buy_price: string | null;
  next_buy_state: "pending" | "protected" | "manual_only" | "waiting_rearm" | "waiting_rsi" | "price_and_rsi";
  stop_price: string | null; secured_profit_usdt: string | null; secured_profit_percent: string | null;
  activation_price?: string; broker_stop_price?: string | null; broker_stop_state?: "inactive" | "pending" | "confirmed";
};
export type DemoBaskets = {
  schema: "investalo-demo-h1-baskets/1"; tenant_id: string; account_id: string;
  connection_id: string; storage_version: number; auth_epoch: number; control_revision: number;
  observed_at: string; journal_revision: number; baskets: DemoBasket[];
};
const fail = () => new Error("DEMO_BASKETS_UNCONFIRMED");
export function parseDemoBaskets(value: unknown, tenant: string, account: string): DemoBaskets {
  const v = exactObject(value, ["schema", "tenant_id", "account_id", "connection_id", "storage_version",
    "auth_epoch", "control_revision", "observed_at", "journal_revision", "baskets"]);
  if (v.schema !== "investalo-demo-h1-baskets/1" || canonicalUuid(v.tenant_id) !== tenant ||
    canonicalUuid(v.account_id) !== account || !Array.isArray(v.baskets) || v.baskets.length > 7)
    throw fail();
  canonicalUuid(v.connection_id);
  for (const key of ["storage_version", "auth_epoch", "control_revision", "journal_revision"])
    if (!Number.isSafeInteger(v[key]) || (v[key] as number) < (key === "auth_epoch" ? 0 : 1)) throw fail();
  if (typeof v.observed_at !== "string" || !Number.isFinite(Date.parse(v.observed_at)) ||
    new Date(v.observed_at).toISOString() !== v.observed_at) throw fail();
  const seen = new Set<string>();
  for (const item of v.baskets) {
    const fields = ["symbol", "quantity", "average_entry", "price_tick", "invested_margin",
      "allocated_capital", "margin_budget", "cost_reserve", "entries", "next_buy_price", "next_buy_state",
      "stop_price", "secured_profit_usdt", "secured_profit_percent"];
    if (item && typeof item === "object" && "activation_price" in item)
      fields.push("activation_price","broker_stop_price","broker_stop_state");
    const b = exactObject(item, fields);
    if ("activation_price" in b && (Number(amount(b.activation_price,false))<=0 ||
      !["inactive","pending","confirmed"].includes(b.broker_stop_state as string) ||
      b.broker_stop_price!==null && Number(amount(b.broker_stop_price,false))<=0 ||
      b.broker_stop_state==="confirmed" && b.broker_stop_price===null)) throw fail();
    if (!DEMO_SIGNAL_SYMBOLS.includes(b.symbol as typeof DEMO_SIGNAL_SYMBOLS[number]) ||
      seen.has(b.symbol as string) || !Number.isSafeInteger(b.entries) ||
      (b.entries as number) < 1 || (b.entries as number) > 5 ||
      !["pending", "protected", "manual_only", "waiting_rearm", "waiting_rsi", "price_and_rsi"]
        .includes(b.next_buy_state as string)) throw fail();
    seen.add(b.symbol as string);
    for (const key of ["quantity", "average_entry", "price_tick", "invested_margin", "allocated_capital", "margin_budget"])
      if (Number(amount(b[key], false)) <= 0) throw fail();
    if (Number(amount(b.cost_reserve, false)) < 0 ||
      Number(b.allocated_capital) < Number(b.margin_budget)) throw fail();
    for (const key of ["next_buy_price", "stop_price"])
      if (b[key] !== null && Number(amount(b[key], false)) <= 0) throw fail();
    for (const key of ["secured_profit_usdt", "secured_profit_percent"]) amount(b[key]);
    if ((b.secured_profit_usdt === null) !== (b.secured_profit_percent === null) ||
      b.stop_price === null && b.secured_profit_usdt !== null ||
      ["protected", "manual_only"].includes(b.next_buy_state as string) && b.next_buy_price !== null ||
      b.next_buy_state === "manual_only" && b.entries !== 5) throw fail();
  }
  return v as DemoBaskets;
}
