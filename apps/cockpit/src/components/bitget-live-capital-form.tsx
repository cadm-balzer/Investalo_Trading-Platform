"use client";

import { useState, type FormEvent } from "react";
import { formatLiveCapital, parseLiveCapital, parseLiveCapitalInput, type LiveCapital } from "../lib/bitget-live-capital-contract";

export function BitgetLiveCapitalForm({ initial, tenantId, accountId, csrf }: {
  initial: LiveCapital; tenantId: string; accountId: string; csrf: string;
}) {
  const [saved, setSaved] = useState(initial);
  const [input, setInput] = useState(initial.capital_usdt === null ? "" : formatLiveCapital(initial.capital_usdt));
  const [pending, setPending] = useState(false);
  const [reload, setReload] = useState(false);
  const [message, setMessage] = useState("");
  const amount = parseLiveCapitalInput(input);

  async function save(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (pending || reload || amount === null) return;
    setPending(true);
    setMessage("");
    try {
      const response = await fetch("/api/bitget-live/capital", {
        method: "POST", cache: "no-store", redirect: "error", signal: AbortSignal.timeout(8000),
        headers: { "Content-Type": "application/json", "X-CSRF-Token": csrf },
        body: JSON.stringify({ capital_usdt: amount, revision: saved.revision }),
      });
      if (!response.ok) {
        setReload(true);
        setMessage(response.status === 409 ? "Das Kapital wurde inzwischen geändert. Lade den Stand neu." :
          "Das Speichern wurde nicht bestätigt. Lade den Stand neu.");
        return;
      }
      const result = parseLiveCapital(await response.json(), tenantId, accountId);
      if (result.capital_usdt !== amount || result.revision !== saved.revision + 1) throw new Error();
      setSaved(result);
      setInput(formatLiveCapital(amount));
      setMessage("Handelskapital für neue Baskets gespeichert.");
    } catch {
      setReload(true);
      setMessage("Das Speichern wurde nicht bestätigt. Lade den Stand neu.");
    } finally { setPending(false); }
  }

  return <form onSubmit={save}>
    <div className="form-field">
      <label htmlFor="live-cbt-capital">Cockpit-Handelskapital in USDT</label>
      <input id="live-cbt-capital" type="text" inputMode="decimal" autoComplete="off"
        maxLength={24} required value={input} onChange={event => setInput(event.target.value)}
        placeholder="z. B. 5.000,50" aria-describedby="live-capital-help" disabled={pending || reload} />
    </div>
    <p id="live-capital-help">Der Betrag gilt für neue CBT-Baskets. Laufende Baskets behalten ihr reserviertes Budget.
      Dezimalstellen trennst du mit einem Komma. Mit 0 USDT planst du keine neuen Baskets.</p>
    <button className="button" disabled={pending || reload || amount === null ||
      amount === saved.capital_usdt} type="submit">{pending ? "Wird gespeichert …" : "Handelskapital speichern"}</button>
    {reload && <button className="button secondary" type="button" onClick={() => location.reload()}>Stand neu laden</button>}
    <p role="status">{message}</p>
  </form>;
}
