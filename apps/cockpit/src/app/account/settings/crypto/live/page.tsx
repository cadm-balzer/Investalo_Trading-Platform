import Link from "next/link";
import { getSession } from "@/lib/auth";
import { BackendError } from "@/lib/backend";
import { liveFuturesKeySetupEnabled } from "@/lib/bitget-live-read-runtime";
import { readBitgetLiveSettings } from "@/lib/bitget-live-settings-server";
import { Shell } from "@/components/dashboard";
import { Login } from "@/components/login";
import { PasskeyCredentialForm } from "@/components/passkey-credential-form";
import { readBitgetLiveStartStatus } from "@/lib/bitget-live-start-server";
import { BitgetLiveStart } from "@/components/bitget-live-start";
import { BitgetLiveCapitalForm } from "@/components/bitget-live-capital-form";

export const dynamic = "force-dynamic";

export default async function Page() {
  const session = await getSession();
  if (!session) return <Login />;
  let data: Awaited<ReturnType<typeof readBitgetLiveSettings>> | undefined;
  try { data = await readBitgetLiveSettings(session); }
  catch (error) {
    if (error instanceof BackendError && error.status === 401) return <Login expired />;
  }
  const tradingKey = liveFuturesKeySetupEnabled();
  const start = data && tradingKey ? await readBitgetLiveStartStatus(session, data.accountId).catch(() => null) : null;
  return <Shell session={session} section="crypto" connected={data !== undefined}>
    <Link href="/account/settings/crypto" className="detail-back">← Crypto Settings</Link>
    <section className="panel">
      <details className="settings-guide" open>
        <summary>Bitget Echtgeld einrichten</summary>
        <ol>
          <li>Aktiviere unter <Link href="/account/settings/security">Sicherheit</Link> deinen Cockpit-Passkey.</li>
          <li>Öffne in Bitget dein Classic-Echtgeldkonto mit USDT-M Futures. Erstelle einen separaten API-Schlüssel.
            Wähle {tradingKey ? <><strong>Read-Write für Futures</strong> und Leserechte für Kontoinformationen.
              Beschränke Schreibrechte auf Futures.</> : <>für Kontoinformationen und Futures <strong>Read-only (Nur Lesen)</strong>.</>}
            {data && <> Trage als einzige erlaubte IP <code>{data.egressIp}</code> ein.</>}</li>
          <li>Gib API-Key, Secret und API-Passphrase unten im Cockpit ein und bestätige die Verbindung mit deinem Passkey.</li>
          <li>Speichere das USDT-Kapital, das dem Cockpit zur Verfügung stehen soll.
            Bei 10.000 USDT im Futures-Konto und 5.000 USDT Cockpit-Kapital plant CBT mit bis zu 5.000 USDT.
            Das übrige Guthaben bleibt für eigene Trades verfügbar.</li>
          <li>Eröffne eigene Trades nur auf Coins, für die keine CBT-Position läuft.</li>
          <li>Wähle unter „Automatischer Echtgeldhandel“ die Coins und die maximale Anzahl paralleler Baskets.
            Bestätige den Start mit deinem Passkey. Den Verbindungsstatus findest du im <Link href="/portfolio">Portfolio</Link>.</li>
        </ol>
      </details>
    </section>
    <section className="panel">
      <div className="section-heading"><h2>Bitget-Echtgeldkonto</h2><span className="badge neutral">
        {data?.metadata.connection?.status === "active" ? "SCHLÜSSEL HINTERLEGT" : tradingKey ? "FUTURES" : "LESEZUGANG"}
      </span></div>
      {tradingKey ? <p className="panel-intro">Das Cockpit prüft mit deinem Futures-Handelsschlüssel zunächst den Kontozugriff.
        Die Freigabe zum Speichern des Schlüssels und die Startfreigabe für den Handel sind getrennte Schritte.</p> :
        <p className="panel-intro">Für diese Maske brauchst du einen Schlüssel mit <strong>Read-only (Nur Lesen)</strong>.</p>}
      {data === undefined ? <p role="status">Die Kontodaten konnten nicht geladen werden.</p>
        : !data ? <p role="status">Dir ist derzeit kein Bitget-Echtgeldzugang zugeordnet.</p>
        : !data.hasPasskey ? <p>Aktiviere deinen Cockpit-Passkey, um den Bitget-Schlüssel zu verwalten.</p>
        : <PasskeyCredentialForm csrf={session.csrf} accounts={[data.metadata]} keyMode={data.keyMode} reloadHref="/account/settings/crypto/live" />}
    </section>
    {data && <section className="panel">
      <div className="section-heading"><h2>CBT-Handelskapital</h2></div>
      <BitgetLiveCapitalForm initial={data.capital} tenantId={session.tenantId} accountId={data.accountId} csrf={session.csrf} />
    </section>}
    {data && start && <BitgetLiveStart key={`${start.revision}:${data.capital.revision}`}
      initial={start} csrf={session.csrf} capitalRevision={data.capital.revision}
      canPrepare={data.hasPasskey && data.metadata.connection?.status === "active" && Number(data.capital.capital_usdt) > 0} />}
  </Shell>;
}
