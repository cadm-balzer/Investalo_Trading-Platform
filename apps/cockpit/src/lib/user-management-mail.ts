import "server-only";
import { readFile } from "node:fs/promises";
import { parseMailSettings } from "./admin-mail-state.ts";
import { sendAccountEmailCode, sendInvitationMail, sendWelcomeMail } from "./admin-smtp.ts";

export async function sendUserManagementMail(
  ...args: [kind: "invitation" | "welcome", recipient: string, url: string] |
    [kind: "account_email", recipient: string, url: string, token: string]
): Promise<"submitted" | "unconfirmed"> {
  try {
    const file = process.env.COCKPIT_USER_MAIL_FILE;
    if (!file) return "unconfirmed";
    const settings = parseMailSettings(JSON.parse(await readFile(file, "utf8")));
    const [kind, recipient, url] = args;
    if (kind === "account_email") await sendAccountEmailCode(settings, recipient, args[3], url);
    else await (kind === "invitation" ? sendInvitationMail : sendWelcomeMail)(settings, recipient, url);
    return "submitted";
  } catch {
    return "unconfirmed";
  }
}
