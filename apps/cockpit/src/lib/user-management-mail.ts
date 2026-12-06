import "server-only";
import { readFile } from "node:fs/promises";
import { parseMailSettings } from "./admin-mail-state.ts";
import { sendInvitationMail, sendWelcomeMail } from "./admin-smtp.ts";

export async function sendUserManagementMail(
  kind: "invitation" | "welcome", recipient: string, url: string,
): Promise<"submitted" | "unconfirmed"> {
  try {
    const file = process.env.COCKPIT_USER_MAIL_FILE;
    if (!file) return "unconfirmed";
    const settings = parseMailSettings(JSON.parse(await readFile(file, "utf8")));
    await (kind === "invitation" ? sendInvitationMail : sendWelcomeMail)(settings, recipient, url);
    return "submitted";
  } catch {
    return "unconfirmed";
  }
}
