import Link from "next/link";
import { getSession } from "@/lib/auth";
import { getPasskeyContext } from "@/lib/passkey-enrollment";
import { passkeyProofPreviewEnabled } from "@/lib/passkey-action-preview";
import type { PasskeyContext } from "@/lib/passkey-enrollment-state";
import { BackendError } from "@/lib/backend";
import { Shell } from "@/components/dashboard";
import { Login } from "@/components/login";
import { AccountSecurityForm } from "@/components/account-security-form";
import { canChangeLogin, readAccountLogin } from "@/lib/account-settings-server";
import { userManagementEnabled } from "@/lib/user-management-server";
import { PasskeyEnrollmentForm } from "@/components/passkey-enrollment-form";

export const dynamic = "force-dynamic";
export default async function Page() {
  const session = await getSession();
  if (!session) return <Login />;
  let context: PasskeyContext | null = null;
  try { context = await getPasskeyContext(session); }
  catch (error) {
    if (error instanceof BackendError && [401, 403].includes(error.status)) return <Login expired />;
  }
  const managed = userManagementEnabled();
  let email: string | null = null;
  if (managed) {
    try { email = await readAccountLogin(session); }
    catch (error) {
      if (error instanceof BackendError && error.status === 401) return <Login expired />;
    }
  }
  return <Shell session={session} section="shield" connected={context !== null}>
    <Link href="/account/settings" className="detail-back">← Account Settings</Link>
    {managed && email && canChangeLogin(session) ?
      <AccountSecurityForm email={email} csrf={session.csrf} /> :
      <section className="panel">
        <div className="section-heading"><h2>Passwort und E-Mail-Adresse</h2></div>
        {email && <dl className="security-list"><div><dt>Login-Adresse</dt><dd>{email}</dd></div></dl>}
        {managed && !canChangeLogin(session) ? <>
          <p className="panel-intro">Für Änderungen ist eine MFA-Anmeldung der letzten 15 Minuten erforderlich.</p>
          <Link href="/api/auth/login?return_to=security" className="button secondary">Erneut anmelden</Link>
        </> : <p role="status">Die Verwaltung deiner Login-Daten ist derzeit nicht verfügbar.</p>}
      </section>}
    <section className="panel">
      <div className="section-heading"><h2>Dein Passkey</h2></div>
      <p className="panel-intro">Der Passkey ist für die zusätzliche Bestätigung wichtiger Kontoänderungen vorgesehen.</p>
      {context === null ? <div className="connection-error" role="status"><h3>Status nicht bestätigt</h3>
        <p>Die geschützte Passkey-Verwaltung ist aktuell nicht verfügbar.</p></div>
        : context.credential === null ? <PasskeyEnrollmentForm csrf={session.csrf} />
          : context.credential.status === "revoked" ? <p role="status">Dieser Passkey wurde widerrufen. Wende dich für die Wiederherstellung an die Administration.</p>
            : <p role="status">Dein Passkey ist registriert.</p>}
      {passkeyProofPreviewEnabled() && <Link href="/account/settings/security/verify" className="button secondary">Passkey-Bestätigung prüfen</Link>}
    </section>
  </Shell>;
}
