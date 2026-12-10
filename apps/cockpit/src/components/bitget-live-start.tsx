"use client";

import { useRef, useState } from "react";
import { browserBytes, serializeBrowserProofAssertion } from "@/lib/passkey-browser-proof";
import { formatLiveCapital, parseLiveCapitalInput } from "@/lib/bitget-live-capital-contract";
import { BITGET_LIVE_SYMBOLS, type LiveStartPreview, type LiveStartStatus } from "@/lib/bitget-live-start-contract";

export function BitgetLiveStart({ initial, csrf, capitalRevision, canPrepare }:
  { initial: LiveStartStatus; csrf: string; capitalRevision: number; canPrepare: boolean }) {
  const [status, setStatus] = useState(initial);
  const [preview, setPreview] = useState<LiveStartPreview | null>(null);
  const [busy, setBusy] = useState(false);
  const [unknown, setUnknown] = useState(false);
  const [firstSymbol, setFirstSymbol] = useState("");
  const [firstNotional, setFirstNotional] = useState("");
  const maximum = parseLiveCapitalInput(firstNotional);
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
        capital_revision: capitalRevision, first_symbol: firstSymbol, first_max_planned_notional: maximum,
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
      "Automatische Einstiege sind pausiert."}</p>
    {preview ? <>
      <dl>
        <dt>Handelskonto</dt><dd>{preview.accountName}</dd>
        <dt>CBT-Handelskapital</dt><dd>{formatLiveCapital(preview.capital)} USDT</dd>
        <dt>Handelsgrenzen</dt><dd>Isoliert, {preview.leverage}× Hebel, maximal {preview.basketLimit} gleichzeitige Baskets</dd>
        <dt>Kontrakte</dt><dd>{preview.symbols.join(", ")}</dd>
        <dt>Erster Echtgeldauftrag</dt>
        <dd>{preview.firstOrder.symbol} · geplanter Höchstwert {formatLiveCapital(preview.firstOrder.maxPlannedNotional)} USDT
          · Freigabe für {preview.firstOrder.validSeconds / 3600} Stunden</dd>
      </dl>
      <button type="button" disabled={busy} onClick={() => void change("finish")}>Start und erste Echtgeldorder per Passkey freigeben</button>
      <button type="button" disabled={busy} onClick={() => setPreview(null)}>Abbrechen</button>
    </> : <>
      <div className="form-grid">
        <label>Kontrakt für die erste Echtgeldorder
          <select value={firstSymbol} disabled={busy || !canPrepare} onChange={event => setFirstSymbol(event.target.value)}>
            <option value="">Kontrakt auswählen</option>
            {BITGET_LIVE_SYMBOLS.map(symbol => <option key={symbol}>{symbol}</option>)}
          </select>
        </label>
        <label>Geplanter Höchstwert in USDT
          <input type="text" inputMode="decimal" maxLength={21} value={firstNotional} disabled={busy || !canPrepare}
            onChange={event => setFirstNotional(event.target.value)} />
        </label>
      </div>
      <button type="button" disabled={busy || unknown || !canPrepare || !firstSymbol || maximum === null || Number(maximum) < 5}
        onClick={() => void change("prepare")}>
        Startbedingungen prüfen
      </button>
      {status.state !== "paused" && <button type="button" disabled={busy || unknown}
        onClick={() => void change("pause")}>Neue Einstiege pausieren</button>}
    </>}
  </section>;
}
