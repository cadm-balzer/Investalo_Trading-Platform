import type { PublicKeyCredentialRequestOptionsJSON } from "@simplewebauthn/server";

export type LiveStartStatus = Readonly<{
  state: "paused" | "start_confirmed" | "stale";
  revision: number;
  receipt_id: string | null;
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
