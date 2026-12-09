import Link from "next/link";
import { getSession } from "@/lib/auth";
import { listCredentialMetadata } from "@/lib/credential-step-up";
import { apiRequest, BackendError } from "@/lib/backend";
import type { CredentialActionMetadata } from "@/lib/credential-action-contracts";
import { Shell } from "@/components/dashboard";
import { Login } from "@/components/login";
import { CredentialActionForm } from "@/components/credential-action-form";
import { DemoControlPanel } from "@/components/demo-control";
import { runtime } from "@/lib/demo-trading-passkey-credential-browser-server";
import { parseOverview, type Overview } from "@/lib/contracts";
import { BitgetDemoAccessPanel } from "@/components/bitget-demo-access";

export const dynamic = "force-dynamic";

export default async function Page() {
  const session = await getSession();
  if (!session) return <Login />;
  let accounts: CredentialActionMetadata[] | null = null, overview: Overview | null = null;
  try {
    overview = parseOverview(await apiRequest<unknown>(session, "/v1/overview"), session.tenantId);
    accounts = await listCredentialMetadata(session, overview);
  } catch (error) {
    if (error instanceof BackendError && [401, 403].includes(error.status)) return <Login expired />;
  }
  let demoAccountId: string | undefined;
  if (overview && process.env.COCKPIT_DEMO_H1_CONTROL === "1") {
    try {
      const installed = await runtime();
      if (installed) {
        demoAccountId = overview.accounts.find(account => account.mode === "bitget_demo" && account.id === installed.accountId)?.id;
      }
    } catch (error) {
      if (error instanceof BackendError && [401, 403].includes(error.status)) return <Login expired />;
    }
  }
  return <Shell session={session} section="crypto" connected={accounts !== null}>
    <Link href="/account/settings" className="detail-back">← Account Settings</Link>
    <BitgetDemoAccessPanel />
    <section className="panel" id="demo-settings">
      <div className="section-heading"><h2>Bitget-Demohandel</h2></div>
      {demoAccountId ? <DemoControlPanel key={`${session.tenantId}:${demoAccountId}:${session.csrf}`}
        tenantId={session.tenantId} accountId={demoAccountId} csrf={session.csrf} settings /> :
        <p role="status">Für dein Konto ist derzeit keine Demo-Handelssteuerung verfügbar.</p>}
    </section>
    <section className="panel">
      <div className="section-heading"><h2>Bitget-Zugänge mit Lesezugriff</h2><span className="badge neutral">LESEZUGRIFF</span></div>
      <p className="panel-intro">Hier siehst du deine zugeordneten Konten und die vorgesehenen Aktionen. Der Bestätigungsschritt bleibt gesperrt, solange der zusätzliche Nachweis eines frischen zweiten Faktors fehlt.</p>
      {accounts === null ? <div className="connection-error" role="status">
        <h3>Kontostand nicht bestätigt</h3><p>Die geschützten Kontometadaten sind aktuell nicht verfügbar. Eine neue Aktion kann erst nach einer bestätigten Antwort gestartet werden.</p>
        <Link href="/account/settings/crypto" className="button secondary">Erneut laden</Link>
      </div> : <CredentialActionForm csrf={session.csrf} accounts={accounts} />}
    </section>
    <section className="panel">
      <div className="section-heading"><h2>Bitget Echtgeld</h2><span className="badge neutral">GESPERRT</span></div>
      <p className="panel-intro">Echtgeldhandel und die Eingabe von Handelsschlüsseln benötigen eine separate Freigabe.</p>
      <Link href="/account/settings/crypto/connect" className="button secondary">Zugang mit Lesezugriff verwalten</Link>
    </section>
  </Shell>;
}
