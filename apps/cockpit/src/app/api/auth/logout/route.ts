import { NextRequest, NextResponse } from "next/server";
import { destroySession, getBoundSession } from "@/lib/auth";
import { getConfig } from "@/lib/config";
import { COOKIE_OPTIONS, LOGIN_COOKIE, SESSION_COOKIE, limitedBody, requireCsrf, requireSameOrigin } from "@/lib/security";

const headers = { "Cache-Control": "no-store" };
export async function POST(request: NextRequest) {
  try {
    const config = await getConfig();
    requireSameOrigin(request, config.origin);
    const bound = await getBoundSession();
    if (!bound) return NextResponse.json({ error: "Nicht angemeldet." }, { status: 401, headers });
    const csrfHeader = request.headers.get("x-csrf-token");
    if (csrfHeader === null) {
      if (request.headers.get("content-type")?.split(";")[0] !== "application/x-www-form-urlencoded") throw new Error("BODY_REJECTED");
      const form = new URLSearchParams(await limitedBody(request));
      if (form.getAll("csrf").length !== 1) throw new Error("CSRF_REJECTED");
      requireCsrf(bound.session.csrf, form.get("csrf"));
    } else {
      requireCsrf(bound.session.csrf, csrfHeader);
    }
    await destroySession(bound.handle, config);
    const logout = new URL("/logout", config.issuer);
    logout.searchParams.set("rd", `${config.origin}/`);
    const response = csrfHeader === null ? NextResponse.redirect(`${config.origin}/`, 303)
      : NextResponse.json({ logout: logout.href }, { headers });
    for (const cookie of [SESSION_COOKIE, LOGIN_COOKIE]) {
      response.cookies.set(cookie, "", { ...COOKIE_OPTIONS, maxAge: 0 });
    }
    response.headers.set("Cache-Control", "no-store");
    return response;
  } catch { return NextResponse.json({ error: "Abmeldung abgelehnt." }, { status: 403, headers }); }
}
