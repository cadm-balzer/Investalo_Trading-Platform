import Link from "next/link";
import { notFound } from "next/navigation";
import { Shell } from "@/components/dashboard";
import { DemoAccountPanel } from "@/components/demo-account";
import { Login } from "@/components/login";
import { adminMailAvailable } from "@/lib/admin-mail-server";
import { getSession } from "@/lib/auth";
import { adminAccess, userManagementEnabled } from "@/lib/user-management-server";

export const dynamic = "force-dynamic";

export default async function Page() {
  if (process.env.COCKPIT_DEMO_ACCOUNT_SYNC !== "1") notFound();
  const session = await getSession();
  if (!session) return <Login />;
  const allowed = userManagementEnabled() ? await adminAccess(session) : await adminMailAvailable(session);
  if (!allowed) notFound();
  return <Shell session={session} section="debug" connected>
    <Link className="detail-back" href="/admin/settings">← Admin Settings</Link>
    <DemoAccountPanel tenantId={session.tenantId} csrf={session.csrf}
      debug={{ marketTest: process.env.COCKPIT_DEMO_BTC_MARKET_TEST === "1" }} />
  </Shell>;
}
