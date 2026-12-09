import { changeAccountSettings } from "@/lib/account-settings-server";

export const runtime = "nodejs";
export async function POST(request: Request) { return changeAccountSettings(request); }
