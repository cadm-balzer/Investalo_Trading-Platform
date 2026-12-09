"use client";

import { useRef, useState, type FormEvent } from "react";
import { useRouter } from "next/navigation";
import { tradeMarkets, tradeModes, tradeSides, tradeStatuses } from "../lib/trading-journal-contract";

async function journalChange(csrf: string, payload: object) {
  return fetch("/api/trading-journal", { method: "POST", credentials: "same-origin", cache: "no-store",
    headers: { "Content-Type": "application/json", "X-CSRF-Token": csrf },
    body: JSON.stringify(payload), signal: AbortSignal.timeout(15000) });
}

function TradeSelect({ label, name, options }: { label: string; name: string; options: Record<string, string> }) {
  return <label className="journal-field">{label}<select name={name} required>
    {Object.entries(options).map(([value, text]) => <option value={value} key={value}>{text}</option>)}
  </select></label>;
}

export function ManualTradeForm({ csrf }: { csrf: string }) {
  const router = useRouter();
  const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState("");
  const pending = useRef(false);
  const attempt = useRef<{ payload: string; id: string } | null>(null);

  async function save(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (pending.current) return;
    const form = event.currentTarget;
    const values = new FormData(form);
    const text = (field: string) => String(values.get(field) ?? "").trim();
    const amount = (field: string) => text(field).replace(",", ".");
    const time = new Date(text("executed_at"));
    if (!Number.isFinite(time.valueOf())) {
      setMessage("Bitte gib einen gültigen Ausführungszeitpunkt an.");
      return;
    }
    const trade = {
      mode: text("mode"), market: text("market"), symbol: text("symbol").toUpperCase(), side: text("side"),
      executed_at: time.toISOString(), quantity: amount("quantity"), price: amount("price"),
      currency: text("currency").toUpperCase(), fee: amount("fee") || null,
      realized_pnl: amount("realized_pnl") || null, status: text("status"), note: text("note") || null,
    };
    const payload = JSON.stringify(trade);
    if (attempt.current?.payload !== payload) attempt.current = { payload, id: crypto.randomUUID() };
    pending.current = true;
    setBusy(true);
    setMessage("");
    try {
      const response = await journalChange(csrf, { action: "create", trade: { ...trade, id: attempt.current.id } });
      if (!response.ok) {
        setMessage(response.status === 422 ? "Bitte prüfe die Angaben zum Trade." :
          response.status === 401 ? "Bitte melde dich erneut an." : "Speichern unbestätigt. Prüfe den aktuellen Stand.");
        return;
      }
      attempt.current = null;
      form.reset();
      setMessage("Trade gespeichert.");
      router.refresh();
    } catch {
      setMessage("Speichern unbestätigt. Lade das Journal neu oder wiederhole die Eingabe.");
    } finally {
      pending.current = false;
      setBusy(false);
    }
  }

  return <details className="panel settings-guide">
    <summary>Eigenen Trade erfassen</summary>
    <p className="panel-intro">Erfasst einen eigenen Trade im Journal. Die Ausführungszeit bezieht sich auf die lokale Zeit deines Geräts.</p>
    <form method="post" onSubmit={save}>
      <fieldset className="journal-fields" disabled={busy}>
        <TradeSelect label="Handelsmodus" name="mode" options={tradeModes} />
        <TradeSelect label="Markt" name="market" options={tradeMarkets} />
        <label className="journal-field">Asset<input name="symbol" placeholder="BTCUSDT" required maxLength={32} /></label>
        <TradeSelect label="Seite" name="side" options={tradeSides} />
        <TradeSelect label="Status" name="status" options={tradeStatuses} />
        <label className="journal-field">Ausgeführt am<input type="datetime-local" name="executed_at" required /></label>
        <label className="journal-field">Menge<input name="quantity" inputMode="decimal" required maxLength={39} /></label>
        <label className="journal-field">Preis<input name="price" inputMode="decimal" required maxLength={39} /></label>
        <label className="journal-field">Kurswährung<input name="currency" placeholder="USDT" required maxLength={10} /></label>
        <label className="journal-field">Gebühr <small>optional, Belastung mit Minus</small>
          <input name="fee" inputMode="decimal" maxLength={40} /></label>
        <label className="journal-field">Realisierter Kurs-G/V <small>optional</small>
          <input name="realized_pnl" inputMode="decimal" maxLength={40} /></label>
        <label className="journal-field">Notiz <small>optional</small><input name="note" maxLength={500} /></label>
      </fieldset>
      <button type="submit" className="button primary" disabled={busy}>{busy ? "Wird gespeichert …" : "Trade speichern"}</button>
      {message && <p className="form-result" role="status">{message}</p>}
    </form>
  </details>;
}

export function CloseTradeButton({ id, csrf }: { id: string; csrf: string }) {
  const router = useRouter();
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState(false);

  async function close() {
    if (busy) return;
    setBusy(true);
    setError(false);
    try {
      if (!(await journalChange(csrf, { action: "close", id })).ok) throw new Error();
      router.refresh();
    } catch { setError(true); }
    finally { setBusy(false); }
  }

  return <><button type="button" className="button secondary" disabled={busy} onClick={() => void close()}>
    Abschließen</button>{error && <small role="status">Änderung unbestätigt.</small>}</>;
}
