import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { mkdtemp, rm } from "node:fs/promises";
import { createRequire } from "node:module";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { fileURLToPath } from "node:url";
import test from "node:test";
import React from "react";
import { renderToStaticMarkup } from "react-dom/server";
import ts from "typescript";
import * as authorized from "../src/lib/authorized-session.ts";
import * as objects from "../src/lib/passkey-enrollment-state.ts";
import * as security from "../src/lib/security.ts";
import * as storage from "../src/lib/store.ts";
import * as mail from "../src/lib/admin-mail-state.ts";
import * as navigation from "../src/lib/account-navigation.ts";

function load(relative: string, modules: Record<string, unknown>) {
  const file = new URL(relative, import.meta.url);
  const compiled = ts.transpileModule(readFileSync(file, "utf8"), {
    fileName: fileURLToPath(file),
    compilerOptions: { module: ts.ModuleKind.CommonJS, jsx: ts.JsxEmit.ReactJSX, target: ts.ScriptTarget.ES2022 },
  }).outputText;
  const result = { exports: {} };
  const require = createRequire(import.meta.url);
  new Function("require", "module", "exports", compiled)(
    (key: string) => Object.hasOwn(modules, key) ? modules[key] : require(key), result, result.exports);
  return result.exports as Record<string, any>;
}

test("Account Settings submenu starts collapsed and opens for its active page", () => {
  const { AccountNavigation } = load("../src/components/account-navigation.tsx", {
    "next/link": { default: ({ children, ...props }: any) => React.createElement("a", props, children) },
    "./icons": { Icon: () => null }, "../lib/account-navigation": navigation,
  });
  const overview = renderToStaticMarkup(React.createElement(AccountNavigation, { section: "portfolio" }));
  assert.match(overview, /aria-expanded="false"/);
  assert.match(overview, /class="account-nav-children" hidden=""/);
  const crypto = renderToStaticMarkup(React.createElement(AccountNavigation, { section: "crypto" }));
  assert.match(crypto, /aria-expanded="true"/);
  assert.match(crypto, /href="\/account\/settings\/crypto"[^>]*aria-current="page"/);
});

test("an email change uses the authenticated login, a same-browser code and one confirmation", async t => {
  const root = await mkdtemp(join(tmpdir(), "investalo-account-test-"));
  const previous = process.env.COCKPIT_USER_MANAGEMENT;
  process.env.COCKPIT_USER_MANAGEMENT = "1";
  t.after(async () => {
    if (previous === undefined) delete process.env.COCKPIT_USER_MANAGEMENT;
    else process.env.COCKPIT_USER_MANAGEMENT = previous;
    await rm(root, { recursive: true, force: true });
  });
  const now = Math.floor(Date.now() / 1000);
  const session = { csrf: security.randomToken(), subject: "test-user", issuer: "https://auth.example.test",
    tenantId: "00000000-0000-0000-0000-000000000001", authEpoch: 0, displayName: "Demo",
    tenantName: "Private", oidcAuthTime: now - 5, expiresAt: now + 600, loginName: "pilot" };
  const config = { origin: "https://cockpit.example.test", stateDir: root, sessionSecret: security.randomToken() };
  const originalHandle = security.randomToken();
  let bound = { handle: originalHandle, session };
  let delivered = "", calls = 0;
  const { changeAccountSettings } = load("../src/lib/account-settings-server.ts", {
    "server-only": {}, "./auth.ts": { getBoundSession: async () => bound },
    "./authorized-session.ts": authorized, "./security.ts": security, "./store.ts": storage,
    "./passkey-enrollment-state.ts": objects, "./admin-mail-state.ts": mail, "./config.ts": { getConfig: async () => config },
    "./backend.ts": { BackendError: class BffError extends Error {}, apiRequest: async (_: unknown, path: string, init: { body: string }) => {
      calls++;
      const body = JSON.parse(init.body);
      assert.equal(body.username, "pilot");
      if (path.endsWith("/request")) return { expected: "a".repeat(64) };
      assert.equal(path, "/v1/account/security/email/confirm");
      assert.deepEqual(body, { username: "pilot", expected: "a".repeat(64), email: "new@example.test" });
      return { email: body.email };
    } },
    "./user-management-mail.ts": { sendUserManagementMail: async (_: string, __: string, ___: string, token: string) => {
      delivered = token;
      return "submitted";
    } },
  });
  const request = (body: object, csrf = session.csrf) => changeAccountSettings(new Request(
    config.origin + "/api/account/settings", { method: "POST",
      headers: { "Content-Type": "application/json", Origin: config.origin, "X-CSRF-Token": csrf },
      body: JSON.stringify(body) }));
  const input = { action: "request_email", email: "new@example.test", current_password: "synthetic" };
  assert.equal((await request(input, "foreign")).status, 400);
  assert.equal((await request({ ...input, username: "invite-" + "f".repeat(32) })).status, 400);
  assert.deepEqual(await (await request(input)).json(), { mail: "submitted" });
  assert.equal(calls, 1);
  assert.match(delivered, /^[A-Za-z0-9_-]{43}$/);
  assert.equal((await request(input)).status, 429);
  bound = { handle: security.randomToken(), session };
  const confirm = { action: "confirm_email", token: delivered };
  assert.equal((await request(confirm)).status, 422);
  bound = { handle: originalHandle, session };
  assert.equal((await request({ ...confirm, token: security.randomToken() })).status, 422);
  assert.deepEqual(await (await request(confirm)).json(), { email: "new@example.test" });
  assert.equal((await request(confirm)).status, 422);
  assert.equal(calls, 2);
});

test("Admin Settings shares the accessible submenu behavior", () => {
  const { SettingsNavigation } = load("../src/components/account-navigation.tsx", {
    "next/link": { default: ({ children, ...props }: any) => React.createElement("a", props, children) },
    "./icons": { Icon: () => null }, "../lib/account-navigation": navigation,
  });
  const menu = { label: "Admin Settings", href: "/admin/settings", section: "admin" };
  const items = [{ label: "Admin Debug", href: "/admin/settings/debug", section: "debug" }];
  const normal = renderToStaticMarkup(React.createElement(SettingsNavigation, { section: "portfolio", menu, items }));
  assert.match(normal, /aria-label="Admin Settings aufklappen"/);
  assert.match(normal, /class="account-nav-children" hidden=""/);
  const active = renderToStaticMarkup(React.createElement(SettingsNavigation, { section: "debug", menu, items }));
  assert.match(active, /aria-label="Admin Settings einklappen"/);
  assert.match(active, /href="\/admin\/settings\/debug"[^>]*aria-current="page"/);
});
