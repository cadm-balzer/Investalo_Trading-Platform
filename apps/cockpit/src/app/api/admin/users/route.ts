import { changeUserManagement } from "@/lib/user-management-server";

export const runtime = "nodejs";
export async function POST(request: Request) { return changeUserManagement(request); }
