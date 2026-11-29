import { constants } from "node:fs";
import { open } from "node:fs/promises";
import { createHmac, timingSafeEqual } from "node:crypto";
import { exactObject, parseEnrollmentJson } from "./passkey-enrollment-state.ts";
import { parseDemoBaskets, type DemoBaskets } from "./demo-basket-contract.ts";
import type { DemoControlBinding } from "./demo-control-state.ts";

/** Read only the bounded signed projection; never open the financial journal. */
export async function readDemoBaskets(directory: string, key: Buffer, binding: DemoControlBinding,
  revision: number): Promise<DemoBaskets | null> {
  let file;
  try {
    file = await open(directory+"/baskets.json", constants.O_RDONLY | constants.O_NOFOLLOW | constants.O_NONBLOCK);
    const before = await file.stat({ bigint: true });
    if (!before.isFile() || before.uid !== 10003n || before.gid !== 10002n || before.nlink !== 1n ||
      (before.mode & 0o7777n) !== 0o640n || before.size < 1n || before.size > 32768n) throw new Error();
    const bytes = Buffer.alloc(32769), count = (await file.read(bytes, 0, bytes.length, 0)).bytesRead;
    const after = await file.stat({ bigint: true });
    if (BigInt(count) !== before.size || after.size !== before.size ||
      after.mtimeNs !== before.mtimeNs || after.ctimeNs !== before.ctimeNs) throw new Error();
    const w = exactObject(parseEnrollmentJson(new TextDecoder("utf-8", { fatal: true })
      .decode(bytes.subarray(0, count))), ["payload", "mac"]);
    if (typeof w.payload !== "string" || typeof w.mac !== "string" || !/^[a-f0-9]{64}$/.test(w.mac)) throw new Error();
    const mac = createHmac("sha256", key).update("investalo-demo-h1-baskets/1\0"+w.payload).digest();
    if (!timingSafeEqual(mac, Buffer.from(w.mac, "hex"))) throw new Error();
    const result = parseDemoBaskets(parseEnrollmentJson(w.payload), binding.tenant_id, binding.account_id);
    const age = Date.now()-Date.parse(result.observed_at);
    if (result.connection_id !== binding.connection_id || result.storage_version !== binding.storage_version ||
      result.auth_epoch !== binding.auth_epoch || result.control_revision !== revision ||
      !Number.isFinite(age) || age < 0 || age > 30000) throw new Error();
    return result;
  } catch { return null; }
  finally { await file?.close(); }
}
