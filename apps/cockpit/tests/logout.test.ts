import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { NextResponse } from "next/server.js";
import ts from "typescript";
import * as security from "../src/lib/security.ts";

test("browser logout requires same origin and CSRF, destroys the bound session and clears both cookies", async () => {
  const origin = "https://cockpit.test", issuer = "https://auth.cockpit.test";
  const handle = security.randomToken(), csrf = security.randomToken();
  const removed: string[] = [];
  const dependencies: Record<string, unknown> = {
    "next/server": { NextResponse }, "@/lib/security": security,
    "@/lib/config": { getConfig: async () => ({ origin, issuer }) },
    "@/lib/auth": {
      getBoundSession: async () => ({ handle, session: { csrf } }),
      destroySession: async (id: string) => { removed.push(id); },
    },
  };
  const route = new URL("../src/app/api/auth/logout/route.ts", import.meta.url);
  const code = ts.transpileModule(readFileSync(route, "utf8"),
    { compilerOptions: { module: ts.ModuleKind.CommonJS, target: ts.ScriptTarget.ES2022 } }).outputText;
  const exports = {} as { POST(request: Request): Promise<Response> };
  new Function("require", "exports", code)((name: string) => dependencies[name], exports);
  function submit(source: string, token: string, site = "same-origin") {
    return exports.POST(new Request(`${origin}/api/auth/logout`, {
      method: "POST", headers: { Origin: source, "Sec-Fetch-Site": site, "X-CSRF-Token": token },
    }));
  }
  assert.equal((await submit("null", csrf)).status, 403);
  assert.equal((await submit(origin, csrf, "same-site")).status, 403);
  assert.equal((await submit(origin, "wrong")).status, 403);
  assert.deepEqual(removed, []);
  const response = await submit(origin, csrf);
  assert.equal(response.status, 200);
  const target = new URL((await response.json()).logout);
  assert.equal(target.origin, issuer);
  assert.equal(target.pathname, "/logout");
  assert.equal(target.searchParams.get("rd"), `${origin}/`);
  assert.deepEqual(removed, [handle]);
  assert.equal(response.headers.get("Cache-Control"), "no-store");
  for (const name of [security.LOGIN_COOKIE, security.SESSION_COOKIE]) {
    assert(response.headers.getSetCookie().some(cookie => cookie.startsWith(`${name}=`) && cookie.includes("Max-Age=0")));
  }
});
