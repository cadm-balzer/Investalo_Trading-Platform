import { notFound } from "next/navigation";
import { Shell } from "@/components/dashboard";
import { Login } from "@/components/login";
import { UserManagementPanel } from "@/components/user-management";
import { getSession } from "@/lib/auth";
import { BackendError } from "@/lib/backend";
import { readUserManagement, userManagementEnabled } from "@/lib/user-management-server";

export const dynamic = "force-dynamic";

export default async function Page() {
  if (!userManagementEnabled()) notFound();
  const session = await getSession();
  if (!session) return <Login />;
  try {
    const data = await readUserManagement(session);
    return <Shell session={session} section="users" connected><UserManagementPanel csrf={session.csrf} data={data} /></Shell>;
  } catch (error) {
    if (error instanceof BackendError && error.status === 401) return <Login expired />;
    notFound();
  }
}
