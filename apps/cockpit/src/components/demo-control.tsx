"use client";
import { useEffect, useRef, useState } from "react";
import { DEMO_SIGNAL_SYMBOLS } from "../lib/demo-signals-contract";
import { DEMO_START_CONFIRMATION, parseDemoControl, type DemoControl, type DemoControlAction } from "../lib/demo-control-contract";

export function DemoControlPanel({ tenantId, accountId, csrf, settings = false }: {
  tenantId: string; accountId: string; csrf?: string; settings?: boolean;
}) {
  const [state, setState] = useState<DemoControl | null>(null), [error, setError] = useState(""),
    [busy, setBusy] = useState(false), [available, setAvailable] = useState(true),
    [saved, setSaved] = useState(false),
    [draft, setDraft] = useState<{ revision: number; limit: number; assets: string[] } | null>(null);
  const pending = useRef(false), uncertain = useRef(false);
  const currentSettings = state && { revision: state.revision, limit: state.basket_limit, assets: state.assets };
  const selection = draft ?? currentSettings;
  const changed = !!draft && !!state && (draft.limit !== state.basket_limit ||
    draft.assets.length !== state.assets.length || draft.assets.some(symbol => !state.assets.includes(symbol)));
  async function call(action?: DemoControlAction) {
    const submitted = action === "configure" ? draft : currentSettings;
    if (pending.current || action && (!submitted || !csrf || uncertain.current)) return;
    const mutation = action && submitted && csrf ? {
      headers: { "Content-Type": "application/json", "X-CSRF-Token": csrf },
      body: JSON.stringify({
        expected_revision: submitted.revision, action, basket_limit: submitted.limit, assets: submitted.assets,
        confirmation: action === "start" ? DEMO_START_CONFIRMATION : action,
      }),
    } : {};
    pending.current = true; setBusy(true); setError("");
    try {
      const response = await fetch("/api/bitget-demo/control", { method: action ? "POST" : "GET",
        credentials: "same-origin", cache: "no-store", signal: AbortSignal.timeout(12000),
        ...mutation });
      if (response.status === 404) { setAvailable(false); return; }
      if (!response.ok) throw new Error();
      const value = parseDemoControl(await response.json(), tenantId, accountId);
      setState(value);
      if (action === "configure") { setDraft(null); setSaved(true); }
      uncertain.current = false;
    } catch {
      if (action) uncertain.current = true;
      setError("Steuerung derzeit nicht bestätigt. Bitte den Status neu laden.");
    } finally { pending.current = false; setBusy(false); }
  }
  useEffect(() => {
    void call();
    if (settings) return;
    const timer = setInterval(() => { if (document.visibilityState === "visible") void call(); }, 10000);
    return () => clearInterval(timer);
  }, []); // Parent keys this panel by tenant/account/session.
  const labels: Record<DemoControl["status"], string> = { not_started: "NOCH NICHT GESTARTET",
    start_requested: "START ANGEFORDERT", paused: "PAUSIERT", authorization_changed: "ERNEUTE STARTFREIGABE NÖTIG" };
  return <div className="demo-start-gate">
    {!settings && <>
      <div className="card-heading"><h3>Automatischer Demohandel</h3>
        <span className="badge neutral">{state?.execution_enabled ? "DEMOHANDEL AKTIV" :
        state?.worker_state === "blocked" ? "PRÜFUNG NÖTIG" : state ? labels[state.status] : "NOCH NICHT GESTARTET"}</span></div>
      <p>Long · H1 · 2× · isolierte Margin. Fünf Käufe, sechste Stufe manuell.
        Jeder Kauf verwendet die geplante Eigenkapital-Margin; der Hebel verdoppelt das Marktvolumen.</p>
    </>}
    {available ? <>
      {settings && <>
        <label>Maximal gleichzeitige Baskets{" "}
          <select value={selection?.limit ?? 3} disabled={busy || !selection}
            onChange={event => { setSaved(false); setDraft({ ...selection!, limit: Number(event.target.value) }); }}>
            {[3, 4, 5, 6, 7].map(n => <option value={n} key={n}>{n}</option>)}
          </select></label>
        <fieldset disabled={busy || !selection}><legend>Coin-Kandidaten</legend>
          {DEMO_SIGNAL_SYMBOLS.map(symbol => <label key={symbol} className="demo-coin">
            <input type="checkbox" checked={selection?.assets.includes(symbol) ?? false} onChange={event => {
              const assets = selection!.assets;
              setSaved(false);
              setDraft({ ...selection!, assets: event.target.checked ?
                [...assets, symbol] : assets.filter(value => value !== symbol) });
            }} /> {symbol.replace("USDT", "")}
          </label>)}
        </fieldset>
        {draft && draft.revision !== state?.revision &&
          <p role="status">Die Einstellungen wurden inzwischen geändert. Lade den aktuellen Stand neu.</p>}
      </>}
      <div className="card-heading" style={{ flexWrap: "wrap" }}>
        {settings ?
          <button className="button primary" type="button" disabled={busy || !csrf || uncertain.current ||
            !changed || !draft?.assets.length || draft.revision !== state?.revision}
            onClick={() => void call("configure")}>Einstellungen speichern</button> : <>
            <button className="button primary" type="button" disabled={busy || !state || !csrf ||
              uncertain.current || state.status === "start_requested"} onClick={() => void call("start")}>
              Demo-Start anfordern
            </button>
            <button className="button secondary" type="button" disabled={busy || !state || !csrf || uncertain.current}
              onClick={() => void call("pause")}>Pausieren</button>
            <a className="button secondary" href="/account/settings/crypto#demo-settings">Coin- und Basket-Einstellungen</a>
          </>}
        <button className="button secondary" type="button" disabled={busy} onClick={() => { setDraft(null); setSaved(false); void call(); }}>Status neu laden</button>
      </div>
    </> : <p>Die Steuerung für den Demohandel ist derzeit nicht verfügbar.</p>}
    {!settings && <p role="status">{state?.execution_enabled ?
      "Demohandel aktiv. Der Worker prüft geschlossene H1-RSI-Signale und verwaltet eigene Positionen." :
      state?.worker_state === "waiting" && state.worker_detail?.includes("reconciliation") ?
        "Die Orderausführung wird mit Bitget abgeglichen. Es erfolgt kein erneuter Versand." :
      state?.worker_state === "waiting" ? "Der Worker bereitet die nativen Kontoeinstellungen und H1-Indikatoren vor." :
      state?.worker_state === "blocked" ? "Der native Konto- oder Orderabgleich ist noch nicht bestätigt. Neue Käufe bleiben gesperrt; der Worker prüft erneut." :
      state?.worker_state === "offline" ? "Der Workerstatus ist derzeit nicht bestätigt. Neue Käufe sind nicht freigegeben." :
      state?.status === "start_requested" ?
      "Dein Startwunsch ist gespeichert. Der Handelsworker wird noch angebunden; es werden noch keine Strategieorders gesendet." :
      state?.status === "paused" ? "Der Startwunsch ist pausiert. Bestehende Positionen werden dadurch nicht geschlossen." :
      state?.status === "authorization_changed" ? "Kontozugang oder Anmeldung haben sich geändert. Der frühere Startwunsch gilt nicht mehr." :
      "Der Handelsworker wird noch angebunden. Automatischer Demohandel ist noch nicht aktiv."}</p>}
    {error && <p role="alert">{error}</p>}
    {saved && <p role="status">Coin- und Basket-Einstellungen gespeichert.</p>}
    {!settings && state?.requested_at && <small>Steuerung seit {new Date(state.requested_at).toLocaleString("de-DE")} · Stand {state.revision}</small>}
  </div>;
}
