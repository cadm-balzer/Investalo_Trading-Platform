import "server-only";
import { getBoundSession } from "./auth.ts";
import { bitgetLiveRuntime } from "./bitget-live-read-runtime.ts";
import { getConfig } from "./config.ts";
import {
  handlePasskeyCredentialHttp, type CredentialHttpPhase, type CredentialHttpRequests,
} from "./passkey-credential-http.ts";

export async function handleCredentialBrowserRequest(request: Request, phase: CredentialHttpPhase) {
  const managed = process.env.COCKPIT_BITGET_MANAGED_WORKERS === "1";
  const legacy = managed ? null : await bitgetLiveRuntime();
  return handlePasskeyCredentialHttp(request, phase, {
    enabled: () => (managed || legacy !== null) && process.env.COCKPIT_BITGET_LIVE_READ === "1",
    origin: async () => (await getConfig()).origin,
    session: async () => {
      const bound = await getBoundSession();
      return bound ? { ...bound, origin: (await getConfig()).origin } : null;
    },
    execute: async (input, bound) => {
      const installed = managed ? await bitgetLiveRuntime(bound.session) : legacy;
      if (!installed || !installed.matches(bound.session)) throw new Error("BITGET_LIVE_READ_UNAVAILABLE");
      await installed.check();
      if (phase === "start") {
        const start = input as CredentialHttpRequests["start"];
        if (start.platform_account_id !== installed.accountId) throw new Error("BITGET_LIVE_READ_UNAVAILABLE");
        return installed.flow.start(bound, start.platform_account_id, start.action, start.credentials);
      }
      if (phase === "finish") {
        const finish = input as CredentialHttpRequests["finish"];
        return installed.flow.finish(bound, finish.flow_token, finish.credential);
      }
      const execute = input as CredentialHttpRequests["execute"];
      return installed.flow.execute(bound, execute.flow_token, execute.body, execute.consent);
    },
    now: () => Math.floor(Date.now() / 1000),
  });
}
