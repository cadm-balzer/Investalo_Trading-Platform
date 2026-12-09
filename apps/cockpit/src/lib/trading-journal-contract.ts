import { canonicalUuid } from "./credential-action-contracts.ts";

export const tradeModes = { demo: "Demo", live: "Echtgeld" } as const;
export const tradeSources = { automatic: "Automatisch", manual: "Manuell" } as const;
export const tradeStatuses = { active: "Aktiv", closed: "Abgeschlossen" } as const;
export const tradeMarkets = { crypto: "Krypto", forex: "Forex", indices: "Indizes",
  commodities: "Rohstoffe", equities: "Aktien", other: "Sonstige" } as const;
export const tradeSides = { buy: "Kauf", sell: "Verkauf" } as const;

export type Trade = {
  id: string;
  source: keyof typeof tradeSources;
  mode: keyof typeof tradeModes;
  market: keyof typeof tradeMarkets;
  status: keyof typeof tradeStatuses;
  side: keyof typeof tradeSides;
  symbol: string;
  executed_at: string;
  quantity: string;
  price: string;
  currency: string;
  fee: string | null;
  realized_pnl: string | null;
  note: string | null;
};
export type TradePage = { tenant_id: string; entries: Trade[]; next: Pick<Trade, "executed_at" | "id"> | null };

const decimal = /^-?\d{1,31}(?:\.\d{1,48})?$/;
const symbol = /^[A-Z0-9][A-Z0-9._/-]{0,31}$/;
const dateOnly = /^\d{4}-\d{2}-\d{2}$/;
const timePoint = /^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d{1,6})?(?:Z|[+-]\d{2}:\d{2})$/;
const dateValid = (value: string) => timePoint.test(value) && Number.isFinite(Date.parse(value));

const options = { mode: tradeModes, source: tradeSources, market: tradeMarkets, side: tradeSides, status: tradeStatuses };
export function tradeQuery(input: Record<string, string | string[] | undefined>) {
  const query = new URLSearchParams();
  for (const name of [...Object.keys(options), "asset", "from_date", "until_date", "before_at", "before_id"]) {
    const raw = input[name];
    if (!raw) continue;
    if (typeof raw !== "string") throw new Error("Invalid filter");
    const choice = options[name as keyof typeof options];
    const value = name === "asset" ? raw.trim().toUpperCase() : raw;
    if (!value) continue;
    if (choice ? !Object.hasOwn(choice, value) :
      name === "asset" ? !symbol.test(value) :
        name === "before_at" ? !dateValid(value) :
          name === "before_id" ? canonicalUuid(value) !== value : !dateOnly.test(value)) throw new Error("Invalid filter");
    query.set(name, value);
  }
  if (query.has("before_at") !== query.has("before_id")) throw new Error("Invalid cursor");
  return query;
}

export function parseTradePage(value: unknown, tenant: string): TradePage {
  if (!value || typeof value !== "object") throw new Error("Invalid journal");
  const result = value as TradePage;
  if (result.tenant_id !== tenant || !Array.isArray(result.entries) || result.entries.length > 50) throw new Error("Invalid journal");
  for (const row of result.entries) {
    if (!row || !canonicalUuid(row.id) || !dateValid(row.executed_at) || !symbol.test(row.symbol) ||
      !Object.entries(options).every(([key, choices]) => Object.hasOwn(choices, row[key as keyof typeof options])) ||
      ![row.quantity, row.price].every(amount => typeof amount === "string" && decimal.test(amount)) ||
      !/^[A-Z0-9]{2,10}$/.test(row.currency) ||
      ![row.fee, row.realized_pnl].every(amount => amount === null || typeof amount === "string" && decimal.test(amount)) ||
      (row.note !== null && (typeof row.note !== "string" || row.note.length > 1000))) throw new Error("Invalid journal entry");
  }
  if (result.next !== null) {
    const last = result.entries.at(-1);
    if (!last || !result.next || last.id !== result.next.id || last.executed_at !== result.next.executed_at) {
      throw new Error("Invalid cursor");
    }
  }
  return result;
}
