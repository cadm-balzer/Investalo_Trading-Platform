import "server-only";
import { createHash, randomUUID } from "node:crypto";
import { constants } from "node:fs";
import { lstat, open } from "node:fs/promises";
import { isIP } from "node:net";
import type { Session } from "./auth.ts";
import { LIVE_FUTURES_KEY_MODE } from "./credential-browser-body.ts";
import { managedBitgetIdentity } from "./bitget-managed-identity.ts";
import { getConfig } from "./config.ts";
import { canonicalUuid } from "./credential-action-contracts.ts";
import { actionProofBinding } from "./passkey-action-proof-state.ts";
import { passkeyActionPorts } from "./passkey-action-proof-server.ts";
import { createPasskeyCredentialBrowserFlow } from "./passkey-credential-browser-flow.ts";
import { createPasskeyCredentialExecutor } from "./passkey-credential-executor.ts";
import { executeTarget } from "./passkey-credential-http.ts";
import { exactObject, parseEnrollmentJson, parsePasskeyContext } from "./passkey-enrollment-state.ts";
import { randomToken } from "./security.ts";

const ROOT = "/run/bitget-live-read-identity";
const EXECUTOR = "https://bitget-live-read-executor.cockpit.internal:9443";
const now = () => Math.floor(Date.now() / 1000);
const hash = (value: Uint8Array) => createHash("sha256").update(value).digest("hex");
const reject = () => new Error("BITGET_LIVE_READ_UNAVAILABLE");

async function privateFile(root: string, name: string, max: number, fingerprint?: unknown): Promise<Buffer> {
  const parent = await open(root, constants.O_RDONLY | constants.O_DIRECTORY | constants.O_NOFOLLOW);
  try {
    const directory = await parent.stat();
    if (directory.uid !== 10002 || (directory.mode & 0o7777) !== 0o700) throw reject();
    const path = `/proc/self/fd/${parent.fd}/${name}`;
    const file = await open(path, constants.O_RDONLY | constants.O_NOFOLLOW | constants.O_NONBLOCK);
    try {
      const before = await file.stat({ bigint: true });
      if (!before.isFile() || before.uid !== 10002n || (before.mode & 0o7777n) !== 0o400n ||
          before.nlink !== 1n || before.size < 1n || before.size > BigInt(max)) throw reject();
      const buffer = Buffer.alloc(max + 1);
      let size = 0;
      while (size < buffer.length) {
        const { bytesRead } = await file.read(buffer, size, buffer.length - size, size);
        if (!bytesRead) break;
        size += bytesRead;
      }
      const after = await lstat(path, { bigint: true });
      const value = buffer.subarray(0, size);
      if (BigInt(size) !== before.size || before.ino !== after.ino || before.dev !== after.dev ||
          before.ctimeNs !== after.ctimeNs || before.mtimeNs !== after.mtimeNs ||
          (fingerprint !== undefined && hash(value) !== fingerprint)) throw reject();
      return value;
    } finally { await file.close(); }
  } finally { await parent.close(); }
}

export function liveFuturesKeySetupEnabled() {
  return process.env.COCKPIT_BITGET_LIVE_READ === "1" && process.env.COCKPIT_BITGET_LIVE_FUTURES_KEY_SETUP === "1";
}

async function loadRuntime(directory: string, managed?: { userId: string; tenantId: string }) {
  const read = (name: string, max: number, fingerprint?: unknown) => privateFile(directory, name, max, fingerprint);
  const keyMode = liveFuturesKeySetupEnabled() ? LIVE_FUTURES_KEY_MODE : undefined;
  const [config, raw] = await Promise.all([getConfig(), read("config", 4096)]);
  const manifest = exactObject(parseEnrollmentJson(raw.toString("utf8")), [
    "schema", "tenant_id", "user_id", "account_id", "egress_ip", "signing_sha256",
    "ca_sha256", "certificate_sha256", "private_key_sha256",
  ]);
  const tenantId = canonicalUuid(manifest.tenant_id), userId = canonicalUuid(manifest.user_id);
  const accountId = canonicalUuid(manifest.account_id), egressIp = manifest.egress_ip;
  if (manifest.schema !== "investalo-bitget-live-read-browser/1" ||
      typeof egressIp !== "string" || isIP(egressIp) === 0) throw reject();
  for (const value of [manifest.signing_sha256, manifest.ca_sha256,
    manifest.certificate_sha256, manifest.private_key_sha256]) {
    if (typeof value !== "string" || !/^[a-f0-9]{64}$/.test(value)) throw reject();
  }
  if (managed && (userId !== managed.userId || tenantId !== managed.tenantId)) throw reject();
  const executor = managed ? `https://bg-l-${accountId.replaceAll("-", "")}.cockpit.internal:9443` : EXECUTOR;
  const manifestPin = hash(raw);
  async function check() { await read("config", 4096, manifestPin); }
  async function signingKey() {
    const value = await read("signing-key", 32, manifest.signing_sha256);
    if (value.length !== 32 || value.equals(Buffer.from(config.internalSecret)) ||
        value.equals(Buffer.from(config.sessionSecret))) throw reject();
    return value;
  }
  const tls = async () => ({
    ca: await read("executor-ca", 16384, manifest.ca_sha256),
    certificate: await read("client-certificate", 16384, manifest.certificate_sha256),
    privateKey: await read("client-private-key", 16384, manifest.private_key_sha256),
  });
  const key = await signingKey();
  key.fill(0);
  await tls();

  const flow = createPasskeyCredentialBrowserFlow({
    now, randomToken, keyMode,
    acceptCredentials: (action, triple) => action === "revoke" ? triple === undefined : triple !== undefined,
    portsFor(bound) {
      if (!matches(bound.session) || bound.origin !== config.origin) throw reject();
      const ports = passkeyActionPorts(bound.session);
      return {
        current: async () => { await check(); return ports.current(); },
        async context(session) {
          const result = await ports.context(session);
          const context = parsePasskeyContext(result, { tenantId, authEpoch: session.authEpoch,
            rpId: new URL(bound.origin).hostname });
          if (context.user_id !== userId) throw reject();
          return result;
        },
        metadata(session, id) {
          if (id !== accountId) throw reject();
          return ports.metadata(session, id);
        },
        request: ports.request, now, randomToken, randomUuid: randomUUID,
        async credentialKey() { await check(); return signingKey(); },
        async execute(token, body) {
          const target = executeTarget(body);
          if (target.platform_account_id !== accountId) throw reject();
          const material = await tls();
          await check();
          const send = createPasskeyCredentialExecutor({ origin: executor, target, tls: material, timeoutMs: 15000,
            context: { tenantId, userId, subject: bound.session.subject, authEpoch: bound.session.authEpoch,
              oidcAuthTime: bound.session.oidcAuthTime, sessionBinding: actionProofBinding(bound),
              sessionExpiresAt: bound.session.expiresAt } });
          return send(token, body);
        },
      };
    },
  });

  function matches(session: Session) { return session.tenantId === tenantId && session.issuer === config.issuer; }
  return { accountId, userId, egressIp, matches, flow, check, keyMode } as const;
}

const runtimeKey = Symbol.for("investalo.bitget-live-read.browser-runtime/1");
const state = globalThis as typeof globalThis & { [runtimeKey]?: Map<string, ReturnType<typeof loadRuntime>> };

export async function bitgetLiveRuntime(session?: Session) {
  if (process.env.COCKPIT_BITGET_LIVE_READ !== "1") return null;
  const managed = await managedBitgetIdentity("live", session);
  const directory = managed?.directory ?? ROOT;
  const cache = state[runtimeKey] ??= new Map();
  let current = cache.get(directory);
  if (!current) {
    current = loadRuntime(directory, managed && session ? { userId: managed.userId, tenantId: session.tenantId } : undefined);
    cache.set(directory, current);
  }
  try {
    const value = await current;
    await value.check();
    return value;
  } catch {
    if (cache.get(directory) === current) cache.delete(directory);
    return null;
  }
}
