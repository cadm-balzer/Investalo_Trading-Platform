import { exactObject } from "./passkey-enrollment-state.ts";

export const LIVE_CAPITAL_AMOUNT = /^(0|[1-9][0-9]{0,11})(\.[0-9]{1,8})?$(?![\s\S])/;
export type LiveCapital = Readonly<{ capital_usdt: string | null; revision: number }>;

export function liveCapitalUpdate(amount: unknown, version: unknown) {
  if (typeof amount !== "string" || !LIVE_CAPITAL_AMOUNT.test(amount) ||
      typeof version !== "number" || !Number.isInteger(version) || version < 0 || version >= 2_147_483_647) {
    throw new Error("BITGET_LIVE_CAPITAL_REJECTED");
  }
  return { capital_usdt: amount, revision: version };
}

export function parseLiveCapital(value: unknown, tenantId: string, accountId: string): LiveCapital {
  const item = exactObject(value, ["tenant_id", "account_id", "capital_usdt", "revision"]);
  if (item.tenant_id !== tenantId || item.account_id !== accountId) throw new Error("BITGET_LIVE_CAPITAL_REJECTED");
  if (item.revision === 0 && item.capital_usdt === null) return { capital_usdt: null, revision: 0 };
  if (item.revision === 2_147_483_647 && typeof item.capital_usdt === "string" &&
      LIVE_CAPITAL_AMOUNT.test(item.capital_usdt)) return { capital_usdt: item.capital_usdt, revision: item.revision };
  const result = liveCapitalUpdate(item.capital_usdt, item.revision);
  if (result.revision === 0) throw new Error("BITGET_LIVE_CAPITAL_REJECTED");
  return result;
}
