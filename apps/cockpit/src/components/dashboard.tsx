import { formatLiveCapital } from "@/lib/bitget-live-capital-contract";
import { readBitgetLiveSettings } from "@/lib/bitget-live-settings-server";
import Link from "next/link";
import { LogoutButton } from "./logout-button";
import { getSession, type Session } from "@/lib/auth";
import { apiRequest, BackendError, type Account, type Overview, type Job } from "@/lib/backend";
import { Icon, Brand } from "./icons";
import { Login } from "./login";
import { BacktestForm } from "./backtest-form";
import { parseOverview } from "@/lib/contracts";
import { parseDatasets, type Dataset } from "@/lib/backtest-contracts";
import { ResultMetrics } from "./backtest-result";
import { PaperStatusPanel } from "./paper-status";
import { FuturesPaperSettingsPanel } from "./futures-paper-settings";
import { parseBasketSettings, type BasketSettings } from "@/lib/futures-paper-settings-contracts";
import { parsePaperStatus, type PaperStatus } from "@/lib/paper-status-contracts";
import { parseRecoveryStatus, type RecoveryStatus } from "@/lib/futures-recovery-contracts";
import { FuturesRecoveryPanel } from "./futures-recovery";
import { FuturesAssetsPanel } from "./futures-paper-assets";
import { parseFuturesAssets, type FuturesAssets } from "@/lib/futures-paper-assets-contracts";
import { adminMailAvailable } from "@/lib/admin-mail-server";
import { DemoAccountPanel } from "./demo-account";
import { AccountNavigation, SettingsNavigation } from "./account-navigation";
import { accountNavigation } from "@/lib/account-navigation";
import { AccountProfileForm } from "./account-profile-form";
import { readAccountProfile } from "@/lib/account-settings-server";
import { parseTradePage, tradeStatuses, tradeSides, type Trade } from "@/lib/trading-journal-contract";
import { adminAccess, userManagementEnabled } from "@/lib/user-management-server";

type DashboardSection = "overview" | "portfolio" | "journal" | "backtest" | "account";
type Section = DashboardSection | "shield" | "crypto" | "ftmo" | "admin" | "users" | "debug";
const navigation: { label: string; href: string; section: DashboardSection }[] = [
  { label: "Übersicht", href: "/", section: "overview" },
  { label: "Portfolio", href: "/portfolio", section: "portfolio" },
  { label: "Tradingjournal", href: "/journal", section: "journal" },
  { label: "Backtests", href: "/backtests", section: "backtest" },
  { label: "Account Settings", href: "/account/settings", section: "account" },
];
const titles: Record<Section, [string, string]> = {
  overview: ["Alles im Blick.", "Dein Portfolio, deine Entscheidungen und der aktuelle Forschungsstand."],
  portfolio: ["Kapital mit Überblick.", "Konten und Positionen bleiben nach Währung und Handelsmodus getrennt."],
  journal: ["Tradingjournal", "Bestätigte Systemtrades und eigene Einträge."],
  backtest: ["Erst prüfen. Dann handeln.", "Strategien mit Daten und Nettokosten bewerten, bevor echtes Kapital ins Spiel kommt."],
  account: ["Account Settings", "Dein Profil, deine Sitzung und die zugeordneten Konten."],
  shield: ["Sicherheit", "Verwalte deine Anmeldung und deinen Passkey."],
  crypto: ["Crypto Settings", "Verwalte deine Bitget-Zugänge und die Einstellungen für den Demohandel."],
  ftmo: ["FTMO Settings", "Hier findest du künftig die Einstellungen für dein FTMO-Konto."],
  admin: ["Admin Settings", "Verwalte den Zugang zum Cockpit."],
  users: ["Benutzerverwaltung", "Lade Nutzer ein und verwalte ihre Gruppen."],
  debug: ["Admin Debug", "Prüfe das Bitget-Demokonto und den technischen BTC-Test."],
};
function money(value: string | undefined, currency: string): string {
  if (value === undefined || !Number.isFinite(Number(value))) return "—";
  return `${new Intl.NumberFormat("de-DE", { minimumFractionDigits: 2, maximumFractionDigits: 2 }).format(Number(value))} ${currency}`;
}
function date(value: string | undefined | null): string {
  if (!value || Number.isNaN(Date.parse(value))) return "Zeitpunkt nicht verfügbar";
  return new Intl.DateTimeFormat("de-DE", { dateStyle: "medium", timeStyle: "short", timeZone: "Europe/Berlin" }).format(new Date(value));
}
export function jobLabel(status: string) {
  const labels: Record<string, string> = { QUEUED: "Angefordert", RUNNING: "Wird geprüft", SUCCEEDED: "Abgeschlossen", FAILED: "Fehlgeschlagen", COMPLETED: "Abgeschlossen", PENDING: "Wartet", BLOCKED: "Voraussetzungen fehlen" };
  return labels[status.toUpperCase()] ?? status;
}
function Empty({ title, children, icon = "portfolio" }: { title: string; children: React.ReactNode; icon?: "portfolio" | "journal" | "backtest" }) {
  return <div className="empty-state"><span className="empty-icon"><Icon name={icon} size={26} /></span><h3>{title}</h3><p>{children}</p></div>;
}
function Jobs({ jobs }: { jobs: Job[] }) {
  if (!jobs.length) return <Empty title="Noch kein Backtest angefordert" icon="backtest">Fordere einen Lauf an. Nur tatsächlich verarbeitete Daten und Ergebnisse werden angezeigt.</Empty>;
  return <div className="job-list">{jobs.map((job) => <Link className="job-entry" href={`/backtests/${job.id}`} key={job.id}><div className="job-row"><div className="asset-symbol"><Icon name="backtest" /></div><div><strong>{job.payload.symbol} · H4</strong><small>{date(job.created_at)}</small></div><span className="badge neutral">{jobLabel(job.status)}</span><Icon name="arrow" size={16} /></div>{job.result_summary && <div className="job-summary"><span className={`badge ${job.result_summary.synthetic ? "warning" : "neutral"}`}>{job.result_summary.synthetic ? "SYNTHETISCH · NUR TEST" : "NICHT VALIDIERT"}</span><ResultMetrics result={job.result_summary} compact /></div>}</Link>)}</div>;
}
function Journal({ data }: { data: Overview }) {
  if (!data.journal.length) return <Empty title="Noch keine Journaleinträge" icon="journal">Für deine Handelskonten liegen hier noch keine Ereignisse vor.</Empty>;
  return <div className="journal-list">{data.journal.map((entry) => <article className="journal-row" key={entry.id}><div className="timeline-dot" /><div><span className="eyebrow">{entry.event_type}</span><p>{entry.message ?? "Handelsereignis protokolliert."}</p><small>{date(entry.created_at)}{entry.symbol ? ` · ${entry.symbol}` : ""}</small></div></article>)}</div>;
}
function RecentTrades({ trades }: { trades: Trade[] }) {
  if (!trades.length) return <Empty title="Noch keine Trades erfasst" icon="journal">
    Bestätigte Systemtrades und eigene Einträge erscheinen im Tradingjournal.
  </Empty>;
  return <div className="journal-list">{trades.map(trade => <article className="journal-row" key={trade.id}>
    <div className="timeline-dot" />
    <div><strong>{trade.symbol} · {tradeSides[trade.side]}</strong>
      <p>{tradeStatuses[trade.status]} · {trade.quantity.replace(".", ",")} @ {trade.price.replace(".", ",")} {trade.currency}</p>
      <small>{date(trade.executed_at)}</small></div>
  </article>)}</div>;
}
function Accounts({ accounts }: { accounts: Account[] }) {
  const modes: Record<string, string> = { bitget_demo: "Bitget Demo", mt5_demo: "MT5 Demo", read_only: "Lesezugriff" };
  return <div className="account-grid">{accounts.map((account) => <article key={account.id} className="account-card">
    <div className="card-heading"><strong>{account.name}</strong><span className="badge">{modes[account.mode] ?? account.mode}</span></div>
    {account.equity === undefined ? <small>{account.currency}</small> :
      <><span className="metric-label">Equity · {account.currency}</span><strong className="account-equity">{money(account.equity, account.currency)}</strong></>}
    {account.cash !== undefined && <p>Verfügbar <b>{money(account.cash, account.currency)}</b></p>}
    {account.updated_at && <small>Stand {date(account.updated_at)}</small>}
  </article>)}</div>;
}
function Positions({ data }: { data: Overview }) {
  return <div className="table-scroll"><table><thead><tr><th>Asset</th><th>Menge</th><th>Ø Einstieg</th><th>Stufe</th></tr></thead><tbody>{data.positions.map((p) => <tr key={`${p.account_id}:${p.symbol}`}><td><strong>{p.symbol}</strong></td><td>{p.quantity}</td><td>{p.average_price}</td><td>{p.stage ?? "—"}</td></tr>)}</tbody></table></div>;
}
type ShellProps = { session: Session; section: Section; children: React.ReactNode; connected: boolean; legacyAdmin?: boolean };

export function Shell(props: ShellProps) {
  return userManagementEnabled() ? <GroupShell {...props} /> :
    <ShellFrame {...props} showAdmin={!!props.legacyAdmin || props.section === "admin" || props.section === "debug"} />;
}

async function GroupShell(props: ShellProps) {
  return <ShellFrame {...props} showAdmin={await adminAccess(props.session)} />;
}

function ShellFrame({ session, section, children, connected, showAdmin }: ShellProps & { showAdmin: boolean }) {
  const admin = { label: "Admin Settings", href: "/admin/settings", section: "admin" };
  const adminLinks = [
    ...(userManagementEnabled() ? [{ label: "Benutzerverwaltung", href: "/admin/settings/users", section: "users" }] : []),
    ...(process.env.COCKPIT_DEMO_ACCOUNT_SYNC === "1" ? [{ label: "Admin Debug", href: "/admin/settings/debug", section: "debug" }] : []),
  ];
  return <div className="app-shell">
    <aside className="sidebar"><Link href="/" className="brand-link" aria-label="Investalo Übersicht"><Brand /></Link><span className="sidebar-subtitle">TRADING COCKPIT</span>
      <nav aria-label="Hauptnavigation">{navigation.map((n) => {
        if (n.section === "account") return <AccountNavigation key={n.href} section={section} />;
        const active = n.section === section;
        return <Link key={n.href} href={n.href} className={`nav-link${active ? " active" : ""}`}
          aria-current={active ? "page" : undefined}><Icon name={n.section} /><span>{n.label}</span>
          {active && <span className="nav-active-dot" />}</Link>;
      })}
      {showAdmin && <SettingsNavigation menu={admin} items={adminLinks} section={section} />}</nav>
      <div className="sidebar-bottom"><div className="pilot-card"><Icon name="shield" /><strong>Privater Nutzerkreis</strong><p>Echtgeldhandel gesperrt.</p></div><div className="user-block"><span className="avatar">{session.displayName.slice(0, 1).toUpperCase()}</span><div><strong>{session.displayName}</strong><small>{session.tenantName}</small></div><LogoutButton csrf={session.csrf} /></div></div></aside>
    <div className="main-column"><header className="topbar"><div className="breadcrumb">Cockpit <span>/</span> <strong>{[...navigation, ...accountNavigation, ...(showAdmin ? [admin, ...adminLinks] : [])].find(n => n.section === section)?.label}</strong></div><div className="topbar-status"><span className={`connection ${connected ? "" : "disconnected"}`}><span className="status-dot" />{connected ? "API verbunden" : "API nicht verfügbar"}</span><LogoutButton csrf={session.csrf} mobile /></div></header><main className="content"><div className="page-heading"><span className="eyebrow">DEIN INVESTALO COCKPIT</span><h1>{titles[section][0]}</h1><p>{titles[section][1]}</p></div>{children}<footer className="dashboard-footer"><span>Zeiten: Europe/Berlin</span></footer></main></div>
  </div>;
}
export async function DashboardPage({ section }: { section: DashboardSection }) {
  const session = await getSession();
  if (!session) return <Login />;
  let data: Overview | null = null;
  let live: Awaited<ReturnType<typeof readBitgetLiveSettings>> | undefined;
  let datasets: Dataset[] | null = null;
  let paper: PaperStatus | null = null;
  let recovery: RecoveryStatus | null = null;
  let basketSettings: BasketSettings | null = null;
  let futuresAssets: FuturesAssets | null = null;
  const demoAccounts = process.env.COCKPIT_DEMO_ACCOUNT_SYNC === "1";
  const assetsPreview = process.env.COCKPIT_FUTURES_PAPER_ASSETS_PREVIEW === "1" && ["overview", "portfolio"].includes(section);
  const basketPreview = process.env.COCKPIT_FUTURES_PAPER_SETTINGS_PREVIEW === "1" && section === "portfolio";
  const recoveryPreview = process.env.COCKPIT_FUTURES_RECOVERY_PREVIEW === "1" && ["overview", "portfolio"].includes(section);
  const paperPreview = process.env.COCKPIT_PAPER_STATUS_PREVIEW === "1" && ["overview", "portfolio", "journal"].includes(section);
  try {
    const candidate = await apiRequest<unknown>(session, "/v1/overview");
    data = parseOverview(candidate, session.tenantId);
    if (data.mode === "paper" && process.env.COCKPIT_PAPER_STATUS_PREVIEW !== "1") {
      // Compatibility with the API installed before the rollout.
      const accounts = data.accounts.filter((account) => account.mode !== "paper");
      const allowed = new Set(accounts.map((account) => account.id));
      data = {
        ...data, accounts,
        positions: data.positions.filter((position) => allowed.has(position.account_id)),
        journal: data.journal.filter((entry) => allowed.has(entry.account_id)),
      };
    }
  } catch (error) {
    data = null;
    if (error instanceof BackendError && [401, 403].includes(error.status)) return <Login expired />;
  }
  if (section === "portfolio" && data) {
    try { live = await readBitgetLiveSettings(session); }
    catch (error) {
      if (error instanceof BackendError && error.status === 401) return <Login expired />;
    }
  }
  if (paperPreview && data) {
    try { paper = parsePaperStatus(await apiRequest<unknown>(session, "/v1/paper-status"), session.tenantId); }
    catch (error) {
      if (error instanceof BackendError && [401, 403].includes(error.status)) return <Login expired />;
    }
  }
  if (recoveryPreview && data) {
    try { recovery = parseRecoveryStatus(await apiRequest<unknown>(session, "/v1/futures-recovery"), session.tenantId); }
    catch (error) {
      if (error instanceof BackendError && [401, 403].includes(error.status)) return <Login expired />;
    }
  }
  if (basketPreview && data) {
    try { basketSettings = parseBasketSettings(await apiRequest<unknown>(session, "/v1/futures-paper-settings"), session.tenantId); }
    catch (error) {
      if (error instanceof BackendError && [401, 403].includes(error.status)) return <Login expired />;
    }
  }
  if (assetsPreview && data) {
    try { futuresAssets = parseFuturesAssets(await apiRequest<unknown>(session, "/v1/futures-paper-assets"), session.tenantId); }
    catch (error) {
      if (error instanceof BackendError && [401, 403].includes(error.status)) return <Login expired />;
    }
  }
  if (section === "backtest" && data) {
    try { datasets = parseDatasets(await apiRequest<unknown>(session, "/v1/datasets"), session.tenantId); }
    catch (error) {
      datasets = null;
      if (error instanceof BackendError && [401, 403].includes(error.status)) return <Login expired />;
    }
  }
  let latestTrades: Trade[] | null = null;
  if (section === "overview" && data) {
    try {
      latestTrades = parseTradePage(await apiRequest<unknown>(session, "/v1/trading-journal"), session.tenantId).entries.slice(0, 4);
    } catch (error) {
      if (error instanceof BackendError && [401, 403].includes(error.status)) return <Login expired />;
    }
  }
  let nickname: string | null | undefined;
  if (section === "account" && data) {
    try { nickname = (await readAccountProfile(session)).nickname; }
    catch (error) {
      if (error instanceof BackendError && [401, 403].includes(error.status)) return <Login expired />;
    }
  }
  const legacyAdmin = section === "account" && !userManagementEnabled() && await adminMailAvailable(session);
  return <Shell session={session} section={section} connected={!!data} legacyAdmin={legacyAdmin}>
    {section === "account" && <div className="account-settings-grid">
      <section className="panel">
        <div className="section-heading"><h2>Deine Cockpitsitzung</h2><span className="badge">MFA BESTÄTIGT</span></div>
        <dl className="security-list">
          <div><dt>Angemeldet als</dt><dd>{session.displayName}</dd></div>
          <div><dt>Sitzung gültig bis</dt><dd>{date(new Date(session.expiresAt * 1000).toISOString())}</dd></div>
          <div><dt>Echtgeldhandel</dt><dd>Gesperrt</dd></div>
        </dl>
      </section>
      <section className="panel">
        <div className="section-heading"><h2>Bestätigte Risikoprofile</h2></div>
        <div className="risk-grid"><article>
          <span className="eyebrow">MT5 DEMO · FREIGABE AUSSTEHEND</span>
          <strong>1 % täglich / 5 % initial</strong>
          <p>0,25 % modelliertes Risiko je Idee. Maximal eine offene Idee auf getrenntem Brokerdemo.</p>
        </article></div>
      </section>
      <section className="panel account-settings-wide">
        <div className="section-heading"><h2>Zugeordnete Brokerkonten</h2></div>
        {!data ? <p role="status">Die Kontozuordnung konnte gerade nicht geprüft werden.</p> :
          data.accounts.length ? <Accounts accounts={data.accounts} /> : <p>Dir ist noch kein Brokerkonto zugeordnet.</p>}
      </section>
      <section className="panel account-settings-wide">
        <div className="section-heading"><h2>Deine Profildaten</h2></div>
        <p className="panel-intro">Dein Nickname wird für die spätere Community-Funktion gespeichert.</p>
        {nickname === undefined ? <p role="status">Dein Profil ist derzeit nicht verfügbar.</p> :
          <AccountProfileForm nickname={nickname ?? ""} csrf={session.csrf} />}
      </section>
    </div>}
    {!data ? <section className="panel connection-error" role="status"><Icon name="shield" size={28} /><h2>Verbindung noch nicht bestätigt</h2><p>Die geschützte API ist aktuell nicht erreichbar. Konten und Ergebnisse werden erst nach einer bestätigten Antwort angezeigt.</p><Link href={navigation.find(n => n.section === section)!.href} className="button secondary">Erneut laden</Link></section> : <>
      {recoveryPreview && <FuturesRecoveryPanel data={recovery} csrf={session.csrf} summary={section === "overview"} />}
      {basketPreview && <FuturesPaperSettingsPanel data={basketSettings} csrf={session.csrf} />}
      {assetsPreview && <FuturesAssetsPanel data={futuresAssets} />}
      {demoAccounts && ["overview", "portfolio"].includes(section) &&
        <DemoAccountPanel tenantId={session.tenantId} csrf={session.csrf} />}
      {section === "overview" && <>
        <div className="overview-banner"><div><span className="eyebrow">DEIN ERSTER SCHRITT</span><h2>Nachweise statt Versprechen.</h2><p>BTC und ETH auf H4. Gold auf H1/M15.</p><Link href="/backtests" className="text-link">Zur Strategieforschung <Icon name="arrow" size={17} /></Link></div><div className="banner-icon" aria-hidden="true"><Icon name="globe" size={82} /></div></div>
        <div className="two-column"><section className="panel"><div className="section-heading"><h2>{latestTrades ? "Letzte Trades" : "Letzte Handelsereignisse"}</h2><Link href="/journal">Journal <Icon name="arrow" size={16} /></Link></div>{latestTrades ? <RecentTrades trades={latestTrades} /> : <Journal data={{ ...data, journal: data.journal.slice(0, 4) }} />}</section><section className="panel"><div className="section-heading"><h2>Forschungsstand</h2><Link href="/backtests">Backtests <Icon name="arrow" size={16} /></Link></div><Jobs jobs={data.jobs.slice(0, 4)} /></section></div>
      </>}
      {section === "portfolio" && <>
        {data.positions.length > 0 && <section className="panel">
          <div className="section-heading"><h2>Gespeicherte Positionen</h2><span className="count">{data.positions.length}</span></div>
          <Positions data={data} />
        </section>}
        <section className="panel">
          <div className="section-heading"><h2>Bitget Echtgeldhandel</h2><span className="badge neutral">
            {live?.metadata.connection?.status === "active" ? "LESEZUGANG HINTERLEGT" : "EINRICHTUNG"}
          </span></div>
          {live ? <p className="panel-intro">Cockpit-Handelskapital für neue Baskets {live.capital.capital_usdt === null
            ? "noch offen" : `${formatLiveCapital(live.capital.capital_usdt)} USDT`}.</p>
            : live === undefined && <p role="status">Die Echtgelddaten konnten nicht geladen werden.</p>}
          <p className="panel-intro">Die automatische Orderausführung erhält eine separate Freigabe.</p>
          <Link href="/account/settings/crypto/live" className="button secondary">Echtgeldeinstellungen</Link>
        </section>
      </>}
      {section === "journal" && <section className="panel"><div className="section-heading"><h2>Dein Tradingjournal</h2><span className="count">{data.journal.length} Ereignisse</span></div><Journal data={data} /></section>}
      {section === "backtest" && <><section className="panel"><div className="section-heading"><h2>Crypto Basket prüfen</h2><span className="badge neutral">BTC / ETH · SPOT · H4</span></div><p className="panel-intro">Fünf reguläre Stufen; die manuelle Reserve bleibt im Referenzbacktest als Cash. Nachträglich ausgewählte Käufe werden nicht als automatische Leistung gerechnet.</p><BacktestForm csrf={session.csrf} datasets={datasets} /></section><section className="panel"><div className="section-heading"><h2>Angeforderte Läufe</h2><Link href="/backtests">Stand aktualisieren <Icon name="arrow" size={16} /></Link></div><Jobs jobs={data.jobs} /></section><div className="research-note"><Icon name="shield" /><p><strong>Freigabe braucht unabhängige Nachweise.</strong> Positiver Nettoertrag, Profitfaktor ≥ 1,2 und mindestens 30 geschlossene Baskets je Cryptoasset im unabhängigen Holdout. Gold wird gesondert nach Kosten- und Kausalitätsprüfung freigegeben.</p></div></>}
      {paperPreview && <PaperStatusPanel data={paper} />}
    </>}
  </Shell>;
}
