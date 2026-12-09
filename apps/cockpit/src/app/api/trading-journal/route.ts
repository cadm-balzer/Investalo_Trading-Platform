import { getBoundSession } from "@/lib/auth";
import { assertAuthorizedSession, snapshotAuthorizedSession } from "@/lib/authorized-session";
import { apiRequest, BackendError } from "@/lib/backend";
import { getConfig } from "@/lib/config";
import { canonicalUuid } from "@/lib/credential-action-contracts";
import { exactObject, parseEnrollmentJson } from "@/lib/passkey-enrollment-state";
import { limitedBody, requireCsrf, requireSameOrigin } from "@/lib/security";

export const runtime = "nodejs";
const headers = { "Cache-Control": "no-store", "X-Content-Type-Options": "nosniff" };
const reject = (status: number) => Response.json({ error: true }, { status, headers });

export async function POST(request: Request) {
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
    const current = await getBoundSession();
    if (!current || current.handle !== bound.handle) return reject(401);
    assertAuthorizedSession(session, current.session);
    if (input.action === "create") {
      const { trade } = exactObject(input, ["action", "trade"]);
      await apiRequest(session, "/v1/trading-journal", { method: "POST", body: JSON.stringify(trade) }, config);
    } else if (input.action === "close") {
      const { id } = exactObject(input, ["action", "id"]);
      await apiRequest(session, `/v1/trading-journal/${canonicalUuid(id)}/close`, { method: "POST" }, config);
    } else return reject(422);
    return Response.json({ ok: true }, { headers });
  } catch (error) {
    return reject(error instanceof BackendError ? error.status : 400);
  }
}
