import "server-only";
import { argon2, randomBytes } from "node:crypto";
import { cache } from "react";
import { getBoundSession, type Session } from "./auth.ts";
import { apiRequest, BackendError } from "./backend.ts";
import { getConfig } from "./config.ts";
import { assertAuthorizedSession, snapshotAuthorizedSession } from "./authorized-session.ts";
import { exactObject, parseEnrollmentJson } from "./passkey-enrollment-state.ts";
import { canonicalUuid } from "./credential-action-contracts.ts";
import { limitedBody, requireCsrf, requireSameOrigin } from "./security.ts";
import { mailAddress } from "./admin-mail-state.ts";
import { sendUserManagementMail } from "./user-management-mail.ts";

export type Group = "admin" | "member";
export type UserManagement = {
  users: { id: string; group: Group; name: string | null; email: string | null; username: string | null;
    active: boolean; self: boolean }[];
  invitations: { id: string; group: Group; name: string; email: string; expires_at: string;
    username: string | null;
    status: "pending" | "expired" | "mfa_pending" }[];
};

export function userManagementEnabled() { return process.env.COCKPIT_USER_MANAGEMENT === "1"; }

export const adminAccess = cache(async (session: Session) => {
  if (!userManagementEnabled()) return false;
  try {
    const result = await apiRequest<{ allowed: boolean }>(session, "/v1/admin/access");
    return result.allowed === true;
  } catch { return false; }
});

export async function readUserManagement(session: Session) {
  return apiRequest<UserManagement>(session, "/v1/admin/users");
}

const headers = { "Cache-Control": "no-store", "Referrer-Policy": "no-referrer", "X-Content-Type-Options": "nosniff" };
const reject = (status: number) => Response.json({ error: true }, { status, headers });

async function readInput(request: Request, origin: string) {
  requireSameOrigin(request, origin);
  if (!/^application\/json(?:;\s*charset=utf-8)?$/i.test(request.headers.get("content-type") ?? "") ||
    request.headers.has("content-encoding") || new URL(request.url).search) throw new Error("REQUEST_REJECTED");
  return parseEnrollmentJson(await limitedBody(request, 4096));
}

export async function changeUserManagement(request: Request) {
  if (!userManagementEnabled()) return reject(404);
  try {
    const config = await getConfig();
    const bound = await getBoundSession();
    if (!bound) return reject(401);
    const session = snapshotAuthorizedSession(bound.session);
    requireCsrf(session.csrf, request.headers.get("x-csrf-token"));
    const input = await readInput(request, config.origin);
    const current = await getBoundSession();
    if (!current || current.handle !== bound.handle) return reject(401);
    assertAuthorizedSession(session, current.session);
    const post = <T>(path: string, data?: object) => apiRequest<T>(session, path,
      { method: "POST", ...(data ? { body: JSON.stringify(data) } : {}) }, config);
    if (input.action === "invite") {
      const { name, email, group } = exactObject(input, ["action", "name", "email", "group"]);
      const recipient = mailAddress(typeof email === "string" ? email.trim() : email);
      const { token } = await post<{ token: string }>("/v1/admin/invitations", { name, email: recipient, group });
      if (!/^[A-Za-z0-9_-]{43}$/.test(token)) return reject(503);
      const link = `${config.origin}/einladung#${token}`;
      const mail = await sendUserManagementMail("invitation", recipient, link);
      return Response.json({ link, mail }, { status: 201, headers });
    }
    if (input.action === "group") {
      const { id, group, expectedGroup } = exactObject(input, ["action", "id", "group", "expectedGroup"]);
      await post(`/v1/admin/users/${canonicalUuid(id)}/group`, { group, expected_group: expectedGroup });
    } else if (input.action === "revoke") {
      const { id } = exactObject(input, ["action", "id"]);
      await post(`/v1/admin/invitations/${canonicalUuid(id)}/revoke`);
    } else return reject(422);
    return Response.json({ ok: true }, { headers });
  } catch (error) {
    return reject(error instanceof BackendError ? error.status : 400);
  }
}

const enrollmentSlot = Symbol.for("investalo.invitation-password-hash");
const processState = globalThis as typeof globalThis & { [enrollmentSlot]?: boolean };

export async function acceptUserInvitation(request: Request) {
  if (!userManagementEnabled()) return reject(404);
  try {
    const config = await getConfig();
    const { token, password } = exactObject(await readInput(request, config.origin), ["token", "password"]);
    if (typeof token !== "string" || !/^[A-Za-z0-9_-]{43}$/.test(token)) return reject(404);
    if (typeof password !== "string" || [...password].length < 15 || Buffer.byteLength(password) > 512 ||
      !password.trim() || /[\u0000-\u001f\u007f]/.test(password)) return reject(422);
    const principal = { subject: "investalo:invitation-enrollment", issuer: config.issuer, oidcAuthTime: 0 };
    await apiRequest(principal, "/v1/user-invitations/check", { method: "POST", body: JSON.stringify({ token }) }, config);
    if (processState[enrollmentSlot]) return reject(429);
    processState[enrollmentSlot] = true;
    let email: string;
    try {
      const salt = randomBytes(16);
      const derived = await new Promise<Buffer>((resolve, rejectHash) => {
        argon2("argon2id", { message: password, nonce: salt, parallelism: 2, tagLength: 32,
          memory: 65536, passes: 3 }, (error, result) => error ? rejectHash(error) : resolve(result));
      });
      const encode = (bytes: Buffer) => bytes.toString("base64").replace(/=+$/, "");
      const password_hash = `$argon2id$v=19$m=65536,t=3,p=2$${encode(salt)}$${encode(derived)}`;
      const reply = await apiRequest<{ email: string }>(principal, "/v1/user-invitations/accept", {
        method: "POST", body: JSON.stringify({ token, password_hash }),
      }, config);
      if (typeof reply.email !== "string") return reject(503);
      email = reply.email;
    } finally { processState[enrollmentSlot] = false; }
    const mail = await sendUserManagementMail("welcome", email, config.origin);
    return Response.json({ email, mail }, { headers });
  } catch (error) {
    return reject(error instanceof BackendError ? error.status : 400);
  }
}
