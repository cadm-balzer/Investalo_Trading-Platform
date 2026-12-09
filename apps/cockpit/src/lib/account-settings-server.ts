import "server-only";
import { join } from "node:path";
import { getBoundSession, type Session } from "./auth.ts";
import { assertAuthorizedSession, snapshotAuthorizedSession } from "./authorized-session.ts";
import { apiRequest, BackendError } from "./backend.ts";
import { getConfig } from "./config.ts";
import { exactObject, parseEnrollmentJson } from "./passkey-enrollment-state.ts";
import { limitedBody, randomToken, requireCsrf, requireSameOrigin, sameSecret, sha256 } from "./security.ts";
import { EncryptedStore } from "./store.ts";
import { mailAddress } from "./admin-mail-state.ts";
import { sendUserManagementMail } from "./user-management-mail.ts";

type AccountProfile = { nickname: string | null };
type EmailChange = { email: string; expected: string; digest: string; requestedAt: number; expiresAt: number };
const FRESH_SECONDS = 900;
const TOKEN = /^[A-Za-z0-9_-]{43}$/;
const safeHeaders = { "Cache-Control": "no-store", "X-Content-Type-Options": "nosniff", "Referrer-Policy": "no-referrer" };
const reject = (status: number) => Response.json({ error: true }, { status, headers: safeHeaders });
const result = (body: object, status = 200) => Response.json(body, { status, headers: safeHeaders });
const pendingEmail = new Set<string>();

export function canChangeLogin(session: Session) {
  const age = Math.floor(Date.now() / 1000) - session.oidcAuthTime;
  return !!session.loginName && age >= 0 && age <= FRESH_SECONDS;
}

export function readAccountProfile(session: Session) {
  return apiRequest<AccountProfile>(session, "/v1/account/profile");
}

export async function readAccountLogin(session: Session) {
  if (!session.loginName) return null;
  const value = await apiRequest<{ email: string }>(session, "/v1/account/security", {
    method: "POST", body: JSON.stringify({ username: session.loginName }),
  });
  return mailAddress(value.email);
}

export async function changeAccountSettings(request: Request) {
  try {
    const config = await getConfig();
    requireSameOrigin(request, config.origin);
    const bound = await getBoundSession();
    if (!bound) return reject(401);
    const session = snapshotAuthorizedSession(bound.session);
    requireCsrf(session.csrf, request.headers.get("x-csrf-token"));
    if (!/^application\/json(?:;\s*charset=utf-8)?$/i.test(request.headers.get("content-type") ?? "") ||
      request.headers.has("content-encoding") || new URL(request.url).search) return reject(400);
    const input = parseEnrollmentJson(await limitedBody(request, 4096));
    async function guard() {
      const current = await getBoundSession();
      if (!current || current.handle !== bound!.handle || current.session.loginName !== session.loginName) {
        throw new BackendError(401);
      }
      assertAuthorizedSession(session, current.session);
    }
    const post = <T>(path: string, body: object) => apiRequest<T>(session, path, {
      method: "POST", body: JSON.stringify(body),
    }, config);

    await guard();
    if (input.action === "profile") {
      const { nickname } = exactObject(input, ["action", "nickname"]);
      return result(await post<AccountProfile>("/v1/account/profile", { nickname }));
    }
    if (process.env.COCKPIT_USER_MANAGEMENT !== "1") return reject(404);
    if (!canChangeLogin(session)) return reject(401);
    const username = session.loginName!;
    if (input.action === "password") {
      const { current_password, password } = exactObject(input, ["action", "current_password", "password"]);
      await post("/v1/account/security/password", { username, current_password, password });
      return result({ ok: true });
    }
    const store = new EncryptedStore(join(config.stateDir, "account-email-changes"), config.sessionSecret);
    const handle = bound.handle;
    if (input.action === "request_email") {
      const { email, current_password } = exactObject(input, ["action", "email", "current_password"]);
      const recipient = mailAddress(typeof email === "string" ? email.trim() : email);
      if (pendingEmail.has(handle)) return reject(429);
      pendingEmail.add(handle);
      try {
        const existing = await store.get<EmailChange>(handle);
        const now = Math.floor(Date.now() / 1000);
        if (existing && now - existing.requestedAt < 60) return reject(429);
        const expiresAt = Math.min(now + 600, session.expiresAt, session.oidcAuthTime + FRESH_SECONDS);
        if (expiresAt - now < 60) return reject(401);
        const { expected } = await post<{ expected: string }>("/v1/account/security/email/request",
          { username, email: recipient, current_password });
        if (!/^[a-f0-9]{64}$/.test(expected)) return reject(503);
        await guard();
        const token = randomToken();
        await store.put(handle, { email: recipient, expected, digest: sha256(token), requestedAt: now, expiresAt });
        const mail = await sendUserManagementMail("account_email", recipient, config.origin, token);
        return result({ mail });
      } finally { pendingEmail.delete(handle); }
    }
    if (input.action === "confirm_email") {
      const { token } = exactObject(input, ["action", "token"]);
      if (typeof token !== "string" || !TOKEN.test(token)) return reject(422);
      if (pendingEmail.has(handle)) return reject(429);
      pendingEmail.add(handle);
      try {
        const existing = await store.get<EmailChange>(handle);
        if (!existing || !sameSecret(existing.digest, sha256(token))) return reject(422);
        const change = await store.consume<EmailChange>(handle);
        if (!change || !sameSecret(change.digest, existing.digest)) return reject(422);
        await guard();
        return result(await post<{ email: string }>("/v1/account/security/email/confirm",
          { username, email: change.email, expected: change.expected }));
      } finally { pendingEmail.delete(handle); }
    }
    return reject(422);
  } catch (error) {
    return reject(error instanceof BackendError ? error.status : 400);
  }
}
