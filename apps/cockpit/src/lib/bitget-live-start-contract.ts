import type { PublicKeyCredentialRequestOptionsJSON } from "@simplewebauthn/server";

export const BITGET_LIVE_SYMBOLS = ["AVAXUSDT", "BNBUSDT", "BTCUSDT", "ETHUSDT", "LINKUSDT", "SOLUSDT", "XRPUSDT"] as const;

export type LiveStartStatus = Readonly<{
  state: "paused" | "start_confirmed" | "stale" | "pilot_confirmed";
  revision: number;
  receipt_id: string | null;
  basket_limit: number;
  symbols: readonly string[];
}>;

export type LiveStartPreview = Readonly<{
  attemptId: string;
  termsDigest: string;
  accountName: string;
  capital: string;
  leverage: number;
  basketLimit: number;
  symbols: readonly string[];
  options: PublicKeyCredentialRequestOptionsJSON;
}>;
