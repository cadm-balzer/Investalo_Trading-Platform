"use client";

import { useRef, useState } from "react";
import { browserBytes, serializeBrowserProofAssertion } from "@/lib/passkey-browser-proof";
import { formatLiveCapital } from "@/lib/bitget-live-capital-contract";
import { BITGET_LIVE_SYMBOLS, type LiveStartPreview, type LiveStartStatus } from "@/lib/bitget-live-start-contract";

export function BitgetLiveStart({ initial, csrf, capitalRevision, canPrepare }:
  { initial: LiveStartStatus; csrf: string; capitalRevision: number; canPrepare: boolean }) {
  const [status, setStatus] = useState(initial);
  const [preview, setPreview] = useState<LiveStartPreview | null>(null);
  const [busy, setBusy] = useState(false);
  const [unknown, setUnknown] = useState(false);
  const [selected, setSelected] = useState(initial.symbols);
  const [basketLimit, setBasketLimit] = useState(initial.basket_limit);
  const changed = selected.join() !== status.symbols.join() || basketLimit !== status.basket_limit;
  const inFlight = useRef(false);

  async function post<T>(action: "prepare" | "finish" | "pause", body: Record<string, unknown>): Promise<T> {
    const response = await fetch(`/api/bitget-live/control/${action}`, {
      method: "POST", credentials: "same-origin", cache: "no-store",
      headers: { "Content-Type": "application/json", "X-CSRF-Token": csrf }, body: JSON.stringify(body),
    });
    if (!response.ok) throw new Error();
    return response.json();
  }
  async function change(action: "prepare" | "finish" | "pause") {
    if (inFlight.current) return;
    inFlight.current = true; setBusy(true);
    try {
      if (action === "prepare") setPreview(await post<LiveStartPreview>("prepare", {
        capital_revision: capitalRevision, symbols: selected, basket_limit: basketLimit,
      }));
      else if (action === "pause") {
        setStatus(await post<LiveStartStatus>("pause", { revision: status.revision }));
        setPreview(null);
      } else if (preview) {
        const options = preview.options;
        if (!window.isSecureContext || options.rpId !== window.location.hostname ||
            options.userVerification !== "required" || !options.allowCredentials?.length) throw new Error();
        const credential = await navigator.credentials.get({ publicKey: {
          challenge: browserBytes(options.challenge, 32, 32), rpId: options.rpId,
          timeout: options.timeout, userVerification: "required",
          allowCredentials: options.allowCredentials.map(item => ({
            type: "public-key", id: browserBytes(item.id, 1, 1023),
          })),
        } });
        setStatus(await post<LiveStartStatus>("finish", { attempt_id: preview.attemptId,
          terms_digest: preview.termsDigest, response: serializeBrowserProofAssertion(credential) }));
        setPreview(null);
      }
    } catch {
      setPreview(null);
      setUnknown(true);
    } finally { inFlight.current = false; setBusy(false); }
  }

  return <section className="panel">
    <div className="section-heading"><h2>Automatischer Echtgeldhandel</h2></div>
    <p role="status">{unknown ? "Status unbestätigt. Lade die Seite neu." :
      status.state === "start_confirmed" ? "Startfreigabe gespeichert. Der Worker prüft die Handelsvoraussetzungen." :
      status.state === "stale" ? "Die bisherige Freigabe ist abgelaufen. Prüfe die aktuellen Konditionen." :
      status.state === "pilot_confirmed" ? "Die Pilotfreigabe ist gespeichert. Für den Dauerbetrieb ist eine Startfreigabe erforderlich." :
      "Automatische Einstiege sind pausiert."}</p>
    {unknown && <button type="button" onClick={() => window.location.reload()}>Status neu laden</button>}
    {preview ? <>
      <dl>
        <dt>Handelskonto</dt><dd>{preview.accountName}</dd>
        <dt>CBT-Handelskapital</dt><dd>{formatLiveCapital(preview.capital)} USDT</dd>
        <dt>Handelsgrenzen</dt><dd>Isoliert, {preview.leverage}× Hebel, maximal {preview.basketLimit} gleichzeitige Baskets</dd>
        <dt>Kontrakte</dt><dd>{preview.symbols.join(", ")}</dd>
      </dl>
      <button type="button" disabled={busy} onClick={() => void change("finish")}>Echtgeldhandel per Passkey starten</button>
      <button type="button" disabled={busy} onClick={() => setPreview(null)}>Abbrechen</button>
    </> : <>
      <fieldset disabled={busy || unknown || !canPrepare}>
        <legend>Coins für automatische Einstiege</legend>
        <div className="form-grid">
          {BITGET_LIVE_SYMBOLS.map(symbol => <label key={symbol}>
            <input type="checkbox" checked={selected.includes(symbol)} onChange={event => {
              const enabled = event.currentTarget.checked;
              setSelected(current => enabled ? BITGET_LIVE_SYMBOLS.filter(item => item === symbol || current.includes(item))
                : current.filter(item => item !== symbol));
            }} /> {symbol}
          </label>)}
        </div>
      </fieldset>
      <label>Maximal gleichzeitige Baskets
        <select value={basketLimit} disabled={busy || unknown || !canPrepare}
          onChange={event => setBasketLimit(Number(event.target.value))}>
          {[3, 4, 5, 6, 7].map(limit => <option key={limit}>{limit}</option>)}
        </select>
      </label>
      {!selected.length && <p role="status">Wähle mindestens einen Coin.</p>}
      {(status.state !== "start_confirmed" || changed) && <button type="button"
        disabled={busy || unknown || !canPrepare || !selected.length}
        onClick={() => void change("prepare")}>
        {status.state === "start_confirmed" ? "Handelsgrenzen ändern" : "Echtgeldhandel starten"}
      </button>}
      {status.state !== "paused" && <button type="button" disabled={busy || unknown}
        onClick={() => void change("pause")}>Neue Einstiege pausieren</button>}
    </>}
  </section>;
}
