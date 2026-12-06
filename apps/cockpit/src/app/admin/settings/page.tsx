import Link from "next/link";
import { notFound } from "next/navigation";
import { getSession } from "@/lib/auth";
import { adminMailAvailable, adminMailSummary } from "@/lib/admin-mail-server";
import { Shell } from "@/components/dashboard";
import { Login } from "@/components/login";
import { AdminMailForm } from "@/components/admin-mail-form";
import { adminAccess, userManagementEnabled } from "@/lib/user-management-server";

export const dynamic = "force-dynamic";
export default async function Page() {
  const session = await getSession();
  if (!session) return <Login />;
  const management = userManagementEnabled();
  if (management && !await adminAccess(session)) notFound();
  const mail = await adminMailAvailable(session);
  if (!management && !mail) notFound();
  return <Shell session={session} section={management ? "admin" : "shield"} connected>
    {management && <section className="panel">
      <div className="section-heading"><h2>Benutzerverwaltung</h2></div>
      <Link className="button secondary" href="/admin/settings/users">Nutzer und Einladungen verwalten</Link>
    </section>}
    {!management && <Link className="detail-back" href="/security">← Sicherheit</Link>}
    {mail && <section className="panel">
      <div className="section-heading"><h2>{management ? "E-Mail-Einstellungen" : "Administration · Systemeinstellungen"}</h2></div>
      <p className="panel-intro">Hier verwaltest du den E-Mail-Versand für das Cockpit. Speichere die SMTP-Einstellungen und bestätige anschließend deine E-Mail-Adresse.</p>
      <AdminMailForm csrf={session.csrf} initial={await adminMailSummary(session)} />
    </section>}
  </Shell>;
}
