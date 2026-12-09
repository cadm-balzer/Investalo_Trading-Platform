import { Shell } from "@/components/dashboard";
import { Login } from "@/components/login";
import { getSession } from "@/lib/auth";
import { apiRequest, BackendError } from "@/lib/backend";

export const dynamic = "force-dynamic";

export default async function Page() {
  const session = await getSession();
  if (!session) return <Login />;
  let connected = false;
  try {
    await apiRequest(session, "/v1/me");
    connected = true;
  } catch (error) {
    if (error instanceof BackendError && [401, 403].includes(error.status)) return <Login expired />;
  }
  return <Shell session={session} section="ftmo" connected={connected}>
    <section className="panel"><h2>FTMO-Konto</h2><p className="panel-intro">Die FTMO-Anbindung ist noch nicht verfügbar.</p></section>
  </Shell>;
}
