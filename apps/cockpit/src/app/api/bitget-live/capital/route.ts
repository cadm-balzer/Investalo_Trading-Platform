import { saveBitgetLiveCapital } from "@/lib/bitget-live-settings-server";

export const runtime = "nodejs";
export async function POST(request: Request) { return saveBitgetLiveCapital(request); }
