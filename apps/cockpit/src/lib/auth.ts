import "server-only";
import { cookies } from "next/headers";
import { getConfig, type Config } from "./config.ts";
import { EncryptedStore } from "./store.ts";
import { LOGIN_COOKIE, SESSION_COOKIE, randomToken, sameSecret, signedState, validState } from "./security.ts";
import { authorizationUrl, exchangeIdentity } from "./oidc.ts";
import { apiRequest, BackendError, type Membership } from "./backend.ts";
import type { Principal } from "./internal-token.ts";

type LoginState = { expiresAt: number; startedAt: number; binding: string; nonce: string; verifier: string; returnToSecurity?: true };
type CurrentUser = { user: { auth_epoch: number }; memberships: Membership[] };
export type Session = Principal & {
  tenantId: string; authEpoch: number; expiresAt: number; displayName: string; tenantName: string; csrf: string; loginName?: string;
};

function sessionStore(config: Config): EncryptedStore { return new EncryptedStore(`${config.stateDir}/sessions`, config.sessionSecret); }
function loginStore(config: Config): EncryptedStore { return new EncryptedStore(`${config.stateDir}/logins`, config.sessionSecret); }

export async function beginLogin(returnToSecurity = false): Promise<{ authorizationUrl: string; binding: string }> {
  const config = await getConfig();
  const id = randomToken(), binding = randomToken(), nonce = randomToken(), verifier = randomToken();
  const state = signedState(id, binding, config.sessionSecret);
  const startedAt = Math.floor(Date.now() / 1000);
  await loginStore(config).put<LoginState>(id, { binding, nonce, verifier, startedAt, expiresAt: startedAt + 300,
    ...(returnToSecurity ? { returnToSecurity: true } : {}) });
  return { authorizationUrl: await authorizationUrl(config, { startedAt, nonce, verifier }, state, "/api/auth/callback"), binding };
}

export async function finishLogin(state: string, code: string, binding: string): Promise<{ id: string; expiresAt: number; returnToSecurity?: true }> {
  const config = await getConfig();
  if (!validState(state, binding, config.sessionSecret) || code.length > 4096 || !code) throw new Error("CALLBACK_REJECTED");
  const attempt = await loginStore(config).consume<LoginState>(state.split(".")[0]);
  if (!attempt || !sameSecret(attempt.binding, binding)) throw new Error("CALLBACK_REPLAYED");
  const identity = await exchangeIdentity(config, attempt, code, "/api/auth/callback");
  const principal: Principal = { subject: identity.subject, issuer: config.issuer, oidcAuthTime: identity.authTime };
  let me: CurrentUser;
  try {
    me = await apiRequest<CurrentUser>(principal, "/v1/me", {}, config);
  } catch (error) {
    if (!(error instanceof BackendError) || error.status !== 403 ||
        process.env.COCKPIT_USER_MANAGEMENT !== "1" || !identity.invitationUsername) throw error;
    await apiRequest(principal, "/v1/user-invitations/link", {
      method: "POST", body: JSON.stringify({ username: identity.invitationUsername }),
    }, config);
    me = await apiRequest<CurrentUser>(principal, "/v1/me", {}, config);
  }
  const membership = me.memberships[0];
  if (!membership || !Number.isSafeInteger(me.user.auth_epoch)) throw new Error("MEMBERSHIP_REQUIRED");
  const previous = (await cookies()).get(SESSION_COOKIE)?.value;
  if (previous) await sessionStore(config).delete(previous);
  const id = randomToken();
  // The short-lived ID token is validated at exchange. The private Cockpit
  // session is then bounded by the original MFA authentication time.
  const expiresAt = process.env.COCKPIT_USER_MANAGEMENT === "1" ? identity.authTime + 3600 : identity.expiresAt;
  await sessionStore(config).put<Session>(id, {
    ...principal, tenantId: membership.tenant_id, tenantName: membership.tenant_name,
    authEpoch: me.user.auth_epoch, displayName: identity.name, expiresAt, csrf: randomToken(),
    ...(identity.loginName ? { loginName: identity.loginName } : {}),
  });
  return { id, expiresAt, ...(attempt.returnToSecurity ? { returnToSecurity: true } : {}) };
}

export async function getSession(): Promise<Session | null> {
  return (await getBoundSession())?.session ?? null;
}

export async function getBoundSession(): Promise<{ handle: string; session: Session } | null> {
  const id = (await cookies()).get(SESSION_COOKIE)?.value;
  if (!id) return null;
  try {
    const session = await sessionStore(await getConfig()).get<Session>(id);
    return session ? { handle: id, session } : null;
  } catch { return null; }
}

export async function destroySession(handle: string, config: Config): Promise<void> {
  await sessionStore(config).delete(handle);
}

export { LOGIN_COOKIE };
