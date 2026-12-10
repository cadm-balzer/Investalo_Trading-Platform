import "server-only";
import { getBoundSession, type Session } from "./auth.ts";
import { assertAuthorizedSession, snapshotAuthorizedSession } from "./authorized-session.ts";
import { apiRequest, BackendError } from "./backend.ts";
import { liveCapitalUpdate, parseLiveCapital } from "./bitget-live-capital-contract.ts";
import { bitgetLiveRuntime } from "./bitget-live-read-runtime.ts";
import { getConfig } from "./config.ts";
import { getCredentialMetadata } from "./credential-step-up.ts";
import { getPasskeyContext } from "./passkey-enrollment.ts";
import { exactObject, parseEnrollmentJson } from "./passkey-enrollment-state.ts";
import { limitedBody, requireCsrf, requireSameOrigin } from "./security.ts";

async function assigned(session: Session) {
  const installed = await bitgetLiveRuntime(session);
  if (!installed?.matches(session)) return null;
  const actor = await getPasskeyContext(session);
  if (actor.user_id !== installed.userId) return null;
  const hasPasskey = actor.credential?.status === "active" && actor.credential.enrollment_epoch === session.authEpoch;
  return { accountId: installed.accountId, egressIp: installed.egressIp, hasPasskey, keyMode: installed.keyMode };
}

const pathFor = (id: string) => `/v1/bitget-live/settings/${id}`;

export async function readBitgetLiveSettings(session: Session) {
  const target = await assigned(session);
  if (!target) return null;
  const [metadata, snapshot] = await Promise.all([
    getCredentialMetadata(session, target.accountId),
    apiRequest<unknown>(session, pathFor(target.accountId)),
  ]);
  return { ...target, metadata, capital: parseLiveCapital(snapshot, session.tenantId, target.accountId) };
}

const headers = { "Cache-Control": "no-store", "X-Content-Type-Options": "nosniff" };

export async function saveBitgetLiveCapital(request: Request) {
  try {
    const config = await getConfig();
    requireSameOrigin(request, config.origin);
    const bound = await getBoundSession();
    if (!bound) return Response.json({ error: true }, { status: 401, headers });
    const session = snapshotAuthorizedSession(bound.session);
    requireCsrf(session.csrf, request.headers.get("x-csrf-token"));
    if (!/^application\/json(?:;\s*charset=utf-8)?$/i.test(request.headers.get("content-type") ?? "") ||
        request.headers.has("content-encoding") || new URL(request.url).search) {
      return Response.json({ error: true }, { status: 400, headers });
    }
    const input = exactObject(parseEnrollmentJson(await limitedBody(request, 512)), ["capital_usdt", "revision"]);
    const body = liveCapitalUpdate(input.capital_usdt, input.revision);
    const target = await assigned(session);
    if (!target) return Response.json({ error: true }, { status: 404, headers });
    async function checkSession() {
      const current = await getBoundSession();
      if (!current || current.handle !== bound?.handle) throw new BackendError(401);
      assertAuthorizedSession(session, current.session);
    }
    await checkSession();
    const value = await apiRequest<unknown>(session, pathFor(target.accountId), {
      method: "POST", body: JSON.stringify(body),
    }, config);
    await checkSession();
    parseLiveCapital(value, session.tenantId, target.accountId);
    return Response.json(value, { headers });
  } catch (error) {
    return Response.json({ error: true }, { status: error instanceof BackendError ? error.status : 400, headers });
  }
}
