import { handleBitgetLiveStart } from "@/lib/bitget-live-start-server";

export function POST(request: Request) { return handleBitgetLiveStart(request, "prepare"); }
