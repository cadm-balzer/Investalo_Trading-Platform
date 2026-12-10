import "server-only";
import { assertAuthorizedSession, snapshotAuthorizedSession } from "./authorized-session.ts";
import { getBoundSession, type Session } from "./auth.ts";
import { apiRequest, BackendError } from "./backend.ts";
import { liveCapitalUpdate } from "./bitget-live-capital-contract.ts";
import { bitgetLiveRuntime } from "./bitget-live-read-runtime.ts";
import { BITGET_LIVE_SYMBOLS as symbols, type LiveStartPreview, type LiveStartStatus } from "./bitget-live-start-contract.ts";
import { getConfig } from "./config.ts";
import { canonicalUuid, credentialInteger } from "./credential-action-contracts.ts";
import { actionProofBinding } from "./passkey-action-proof-state.ts";
import { getPasskeyContext } from "./passkey-enrollment.ts";
import { canonicalBytes, exactObject, parseEnrollmentJson } from "./passkey-enrollment-state.ts";
import { generatePasskeyAuthenticationOptions, verifyPasskeyAssertion } from "./passkey-verifier.ts";
import { limitedBody, randomToken, requireCsrf, requireSameOrigin, sameSecret, sha256 } from "./security.ts";

const headers = { "Cache-Control": "no-store", "X-Content-Type-Options": "nosniff" };
const rejected = () => new Error("BITGET_LIVE_START_REJECTED");
const path = (account: string) => `/v1/bitget-live/control/${account}`;
export function bitgetLiveStartEnabled() { return process.env.COCKPIT_BITGET_LIVE_START === "1"; }

function strategy(selected: unknown, basketLimit: unknown) {
  const limit = credentialInteger(basketLimit, 3);
  if (!Array.isArray(selected) || !selected.length || selected.length > 7 || limit > 7 ||
      selected.some(candidate => !symbols.some(symbol => symbol === candidate)) ||
      new Set(selected).size !== selected.length) throw rejected();
  return { symbols: selected as readonly string[], basketLimit: limit };
}

function status(value: unknown): LiveStartStatus {
  const item = exactObject(value, ["state", "revision", "receipt_id", "symbols", "basket_limit"]);
  const configured = strategy(item.symbols, item.basket_limit);
  const fields = { symbols: configured.symbols, basket_limit: configured.basketLimit };
  const revision = credentialInteger(item.revision);
  if (revision > 2_147_483_647) throw rejected();
  if (item.state === "paused" && item.receipt_id === null) return { state: item.state, revision, receipt_id: null, ...fields };
  if ((item.state !== "start_confirmed" && item.state !== "stale" && item.state !== "pilot_confirmed") || revision === 0) throw rejected();
  return { state: item.state, revision, receipt_id: canonicalUuid(item.receipt_id), ...fields };
}

function terms(value: unknown, account: string) {
  const item = exactObject(value, ["purpose", "account_id", "account_name", "capital_usdt", "capital_revision",
    "connection_id", "credential_revision", "storage_version", "control_revision", "leverage", "basket_limit", "symbols"]);
  const capital = liveCapitalUpdate(item.capital_usdt, item.capital_revision);
  if (item.purpose !== "bitget-cbt-live-start/1" || item.account_id !== account ||
      typeof item.account_name !== "string" || !item.account_name.length || item.account_name.length > 120 ||
      /[\u0000-\u001f\u007f]/.test(item.account_name) || Number(capital.capital_usdt) <= 0 || capital.revision < 1 ||
      item.leverage !== 2) throw rejected();
  return {
    accountName: item.account_name, capital: capital.capital_usdt, capitalRevision: capital.revision,
    connectionId: canonicalUuid(item.connection_id), credentialRevision: credentialInteger(item.credential_revision, 1),
    storageVersion: credentialInteger(item.storage_version, 1), controlRevision: credentialInteger(item.control_revision),
    leverage: 2, ...strategy(item.symbols, item.basket_limit),
  };
}

export async function readBitgetLiveStartStatus(session: Session, account: string) {
  if (!bitgetLiveStartEnabled()) return null;
  return status(await apiRequest<unknown>(session, path(account)));
}

export async function handleBitgetLiveStart(request: Request, phase: "prepare" | "finish" | "pause") {
  if (!bitgetLiveStartEnabled()) return Response.json({ error: true }, { status: 404, headers });
  try {
    const config = await getConfig();
    requireSameOrigin(request, config.origin);
    const bound = await getBoundSession();
    if (!bound) return Response.json({ error: true }, { status: 401, headers });
    const session = snapshotAuthorizedSession(bound.session);
    const originalHandle = bound.handle;
    requireCsrf(session.csrf, request.headers.get("x-csrf-token"));
    if (request.headers.get("content-type") !== "application/json" || request.headers.has("content-encoding") ||
        new URL(request.url).pathname !== `/api/bitget-live/control/${phase}` || new URL(request.url).search) throw rejected();
    const input = parseEnrollmentJson(await limitedBody(request, phase === "finish" ? 18_432 : 512));
    const runtime = await bitgetLiveRuntime(session);
    if (!runtime?.keyMode || !runtime.matches(session)) throw rejected();
    const account = runtime.accountId, owner = runtime.userId;
    const rpId = new URL(config.origin).hostname;
    const sessionBinding = sha256(`bitget-cbt-live-continuous/1:${actionProofBinding({
      handle: originalHandle, session, origin: config.origin,
    })}`);
    async function guard() {
      const current = await getBoundSession();
      if (!current || !sameSecret(current.handle, originalHandle) || !bitgetLiveStartEnabled()) throw rejected();
      assertAuthorizedSession(session, current.session);
      await runtime!.check();
    }
    async function actor() {
      await guard();
      const value = await getPasskeyContext(session);
      if (value.user_id !== owner || value.rp_id !== rpId) throw rejected();
      await guard();
      return value.credential;
    }
    async function post(action: "prepare" | "claim" | "finish" | "pause", body: Record<string, unknown>) {
      await guard();
      const wire = await apiRequest<unknown>(session, `${path(account)}/${action}`, {
        method: "POST", body: JSON.stringify(body),
      }, config);
      await guard();
      return wire;
    }
    if (phase === "pause") {
      const value = exactObject(input, ["revision"]);
      await actor();
      const result = status(await post("pause", { revision: credentialInteger(value.revision) }));
      if (result.state !== "paused") throw rejected();
      return Response.json(result, { headers });
    }

    const factor = await actor();
    if (!factor || factor.status !== "active" || factor.enrollment_epoch !== session.authEpoch) throw rejected();
    const fields = ["attempt_id", "terms", "prepared_at", "expires_at", "passkey_id", "passkey_version"];
    const prepare = phase === "prepare";
    const value = exactObject(input, prepare ? ["capital_revision", "symbols", "basket_limit"] :
      ["attempt_id", "terms_digest", "response"]);
    const requested = prepare ? strategy(value.symbols, value.basket_limit) : null;
    const requestedAttempt = prepare ? null : canonicalUuid(value.attempt_id);
    const challenge = prepare ? randomToken() : null;
    const wire = prepare ? await post("prepare", {
      symbols: requested!.symbols, basket_limit: requested!.basketLimit,
      capital_revision: credentialInteger(value.capital_revision, 1), session_binding: sessionBinding, challenge,
      session_expires_at: session.expiresAt,
    }) : await post("claim", { attempt_id: requestedAttempt, session_binding: sessionBinding });
    const attempt = exactObject(wire, prepare ? fields : [...fields, "challenge"]);
    const attemptId = canonicalUuid(attempt.attempt_id), signedTerms = terms(attempt.terms, account);
    const expiresAt = credentialInteger(attempt.expires_at, 1);
    const termsDigest = sha256(JSON.stringify(["bitget-cbt-live-continuous/1", attemptId, signedTerms]));
    if (attempt.passkey_id !== factor.passkey_id || attempt.passkey_version !== factor.storage_version ||
        expiresAt > session.expiresAt ||
        (prepare ? signedTerms.capitalRevision !== value.capital_revision ||
          signedTerms.basketLimit !== requested!.basketLimit ||
          JSON.stringify(signedTerms.symbols) !== JSON.stringify(requested!.symbols) :
          attemptId !== requestedAttempt || typeof value.terms_digest !== "string" ||
          !sameSecret(termsDigest, value.terms_digest))) throw rejected();
    const expected = {
      tenantId: session.tenantId, userId: owner, rpId, origin: config.origin,
      challenge: challenge ?? canonicalBytes(attempt.challenge, 32, 32),
      startedAt: credentialInteger(attempt.prepared_at, 1), expiresAt,
      credential: { tenantId: session.tenantId, userId: owner, id: factor.credential_id,
        publicKey: Buffer.from(factor.public_key, "base64url"), counter: factor.sign_count, userHandle: factor.user_handle },
    };
    if (prepare) {
      const options = await generatePasskeyAuthenticationOptions(expected);
      await guard();
      const preview: LiveStartPreview = {
        attemptId, termsDigest, options, accountName: signedTerms.accountName, capital: signedTerms.capital,
        leverage: signedTerms.leverage, basketLimit: signedTerms.basketLimit, symbols: signedTerms.symbols,
      };
      return Response.json(preview, { headers });
    }
    const verified = await verifyPasskeyAssertion(value.response, expected);
    if ((verified.deviceType === "multiDevice") !== factor.backup_eligible) throw rejected();
    const result = status(await post("finish", { attempt_id: attemptId, session_binding: sessionBinding,
      counter: verified.newCounter, checked_at: verified.checkedAt, backed_up: verified.backedUp }));
    if (result.state !== "start_confirmed" || result.receipt_id !== attemptId ||
        result.revision !== signedTerms.controlRevision + 1 || result.basket_limit !== signedTerms.basketLimit ||
        JSON.stringify(result.symbols) !== JSON.stringify(signedTerms.symbols)) throw rejected();
    return Response.json(result, { headers });
  } catch (error) {
    return Response.json({ error: true }, { status: error instanceof BackendError ? error.status : 400, headers });
  }
}
