import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import * as crypto from "node:crypto";
import ts from "typescript";
import * as security from "../src/lib/security.ts";
import * as sessionChecks from "../src/lib/authorized-session.ts";
import * as codecs from "../src/lib/passkey-enrollment-state.ts";
import { canonicalUuid } from "../src/lib/credential-action-contracts.ts";

const origin = "https://cockpit.test";
const issuer = "https://auth.cockpit.test";
const username = "invite-" + "a".repeat(32);
const inviteToken = security.randomToken();
const email = "member@example.invalid";

test("remembered consent applies to Cockpit login while credential reauthentication keeps its prompt", async t => {
  enableUserManagement(t);
  const dependencies: Record<string, unknown> = {
    "server-only": {}, jose: {}, "./security.ts": security, "./id-token.ts": {},
  };
  const code = ts.transpileModule(readFileSync(new URL("../src/lib/oidc.ts", import.meta.url), "utf8"),
    { compilerOptions: { module: ts.ModuleKind.CommonJS, target: ts.ScriptTarget.ES2022 } }).outputText;
  const exports = {} as typeof import("../src/lib/oidc.ts");
  new Function("require", "exports", code)((name: string) => dependencies[name], exports);
  t.mock.method(globalThis, "fetch", async () => Response.json({
    issuer, authorization_endpoint: `${issuer}/authorize`, token_endpoint: `${issuer}/token`, jwks_uri: `${issuer}/keys`,
  }));
  const config = { origin, issuer, clientId: "cockpit", clientSecret: "", sessionSecret: "", internalSecret: "", apiBase: "", stateDir: "" };
  const attempt = { startedAt: 1, nonce: "nonce", verifier: "verifier" };
  const login = new URL(await exports.authorizationUrl(config, attempt, "state", "/api/auth/callback")).searchParams;
  assert.equal(login.get("max_age"), "1");
  assert.equal(login.has("prompt"), false);
  assert.equal(JSON.parse(login.get("claims")!).id_token.preferred_username.essential, true);
  const credentials = new URL(await exports.authorizationUrl(config, attempt, "state", "/api/credentials/callback")).searchParams;
  assert.equal(credentials.get("prompt"), "login");
  assert.equal(credentials.has("max_age"), false);
});

function enableUserManagement(t: test.TestContext) {
  const previous = process.env.COCKPIT_USER_MANAGEMENT;
  process.env.COCKPIT_USER_MANAGEMENT = "1";
  t.after(() => {
    if (previous === undefined) delete process.env.COCKPIT_USER_MANAGEMENT;
    else process.env.COCKPIT_USER_MANAGEMENT = previous;
  });
}

function load(t: test.TestContext) {
  enableUserManagement(t);
  const session = { issuer, subject: "opaque-admin", tenantId: "00000000-0000-0000-0000-000000000001", authEpoch: 0,
    oidcAuthTime: Math.floor(Date.now() / 1000), expiresAt: Math.floor(Date.now() / 1000) + 120, csrf: security.randomToken() };
  const calls: { principal: unknown; path: string; options: { method: string; body: string } }[] = [];
  class BackendError extends Error {
    status: number;
    constructor(status: number) { super(); this.status = status; }
  }
  const state = { bound: { handle: security.randomToken(), session }, allowed: true, mail: "submitted" };
  const messages: { kind: string; recipient: string; url: string }[] = [];
  const dependencies: Record<string, unknown> = {
    "server-only": {}, "node:crypto": crypto, react: { cache: (fn: object) => fn },
    "./auth.ts": { getBoundSession: async () => state.bound },
    "./config.ts": { getConfig: async () => ({ origin, issuer }) },
    "./authorized-session.ts": sessionChecks, "./passkey-enrollment-state.ts": codecs,
    "./credential-action-contracts.ts": { canonicalUuid }, "./security.ts": security,
    "./admin-mail-state.ts": { mailAddress: (value: unknown) => value },
    "./user-management-mail.ts": { sendUserManagementMail: async (kind: string, recipient: string, url: string) => {
      messages.push({ kind, recipient, url });
      return state.mail;
    } },
    "./backend.ts": { BackendError, apiRequest: async (principal: unknown, path: string, options: { method: string; body: string }) => {
      calls.push({ principal, path, options });
      if (path === "/v1/admin/access") return { allowed: state.allowed };
      if (path === "/v1/admin/invitations") {
        if (!state.allowed) throw new BackendError(403);
        return { token: inviteToken };
      }
      return { username, email };
    } },
  };
  const code = ts.transpileModule(readFileSync(new URL("../src/lib/user-management-server.ts", import.meta.url), "utf8"),
    { compilerOptions: { module: ts.ModuleKind.CommonJS, target: ts.ScriptTarget.ES2022 } }).outputText;
  const module = { exports: {} as typeof import("../src/lib/user-management-server.ts") };
  new Function("require", "exports", code)((name: string) => dependencies[name], module.exports);
  const request = (path: string, payload: object, source = origin, csrf = session.csrf) => new Request(`${origin}${path}`, {
    method: "POST", headers: { Origin: source, "Content-Type": "application/json", "X-CSRF-Token": csrf },
    body: JSON.stringify(payload),
  });
  return { server: module.exports, session, state, request, calls, messages };
}

test("admin invitation requires CSRF and current backend permission; URL fragment stays local", async t => {
  const { server, session, state, request, calls, messages } = load(t);
  const payload = { action: "invite", name: "Member", email: "member@example.invalid", group: "member" };
  const path = "/api/admin/users";
  assert.equal((await server.changeUserManagement(request(path, payload, origin, "wrong"))).status, 400);
  assert.equal((await server.changeUserManagement(request(path, payload, "https://other.test"))).status, 400);
  assert.equal(calls.length, 0);
  assert.equal(await server.adminAccess(session as Parameters<typeof server.adminAccess>[0]), true);
  const accepted = await server.changeUserManagement(request(path, payload));
  assert.equal(accepted.status, 201);
  const result = await accepted.json();
  const url = new URL(result.link);
  assert.equal(result.mail, "submitted");
  assert.deepEqual(messages, [{ kind: "invitation", recipient: email, url: url.href }]);
  assert.equal(url.pathname, "/einladung");
  assert.equal(url.search, "");
  assert.equal(url.hash, `#${inviteToken}`);
  state.allowed = false;
  assert.equal(await server.adminAccess(session as Parameters<typeof server.adminAccess>[0]), false);
  assert.equal((await server.changeUserManagement(request(path, payload))).status, 403);
  assert.equal(messages.length, 1);
});

test("invitation checks the token before hashing and forwards only an Authelia Argon2id digest", async t => {
  const { server, request, calls, messages, state } = load(t);
  const path = "/api/invitations/accept", password = "a long fixture passphrase";
  assert.equal((await server.acceptUserInvitation(request(path, { token: inviteToken, password: "short" }))).status, 422);
  assert.equal(calls.length, 0);
  state.mail = "unconfirmed";
  const response = await server.acceptUserInvitation(request(path, { token: inviteToken, password }));
  assert.equal(response.status, 200);
  assert.deepEqual(await response.json(), { email, mail: "unconfirmed" });
  assert.deepEqual(messages, [{ kind: "welcome", recipient: email, url: origin }]);
  assert.deepEqual(calls.map(call => call.path), ["/v1/user-invitations/check", "/v1/user-invitations/accept"]);
  assert.equal(calls[0].options.body, JSON.stringify({ token: inviteToken }));
  assert.doesNotMatch(JSON.stringify(calls), /a long fixture passphrase/);
  const { password_hash } = JSON.parse(calls[1].options.body);
  assert.match(password_hash, /^\$argon2id\$v=19\$m=65536,t=3,p=2\$[A-Za-z0-9+/]{22}\$[A-Za-z0-9+/]{43}$/);
});
