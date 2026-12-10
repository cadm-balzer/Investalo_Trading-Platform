import "server-only";
import { join } from "node:path";
import { lstat } from "node:fs/promises";
import type { Session } from "./auth.ts";
import { canonicalUuid } from "./credential-action-contracts.ts";
import { getPasskeyContext } from "./passkey-enrollment.ts";

export async function managedBitgetIdentity(mode: "demo" | "live", session?: Session) {
  if (!session || process.env.COCKPIT_BITGET_MANAGED_WORKERS !== "1") return null;
  const actor = await getPasskeyContext(session);
  const userId = canonicalUuid(actor.user_id);
  const directory = join("/run/bitget-managed-identities", mode, `${canonicalUuid(session.tenantId)}.${userId}`);
  try {
    const record = await lstat(directory);
    if (!record.isDirectory() || record.uid !== 10002 || (record.mode & 0o7777) !== 0o700) throw new Error();
  } catch (error) {
    if ((error as NodeJS.ErrnoException).code === "ENOENT") return null;
    throw error;
  }
  return { directory, userId };
}
