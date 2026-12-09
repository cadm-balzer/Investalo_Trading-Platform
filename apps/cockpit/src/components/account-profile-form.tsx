"use client";

import { useState, type FormEvent } from "react";

export async function submitAccountSettings(csrf: string, payload: object) {
  return fetch("/api/account/settings", {
    method: "POST", cache: "no-store", credentials: "same-origin",
    headers: { "Content-Type": "application/json", "X-CSRF-Token": csrf },
    body: JSON.stringify(payload), signal: AbortSignal.timeout(15000),
  });
}

export function AccountProfileForm({ nickname, csrf }: { nickname: string; csrf: string }) {
  const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState("");

  async function save(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (busy) return;
    const input = new FormData(event.currentTarget).get("nickname");
    if (typeof input !== "string") return;
    setBusy(true);
    setMessage("");
    try {
      const response = await submitAccountSettings(csrf, { action: "profile", nickname: input.trim() || null });
      setMessage(response.ok ? "Profil gespeichert." : response.status === 422 ?
        "Bitte prüfe deinen Nickname." : "Speichern nicht bestätigt. Lade die Seite neu.");
    } catch {
      setMessage("Speichern nicht bestätigt. Lade die Seite neu.");
    } finally { setBusy(false); }
  }

  return <form method="post" className="backtest-form user-management-form" onSubmit={save} aria-busy={busy}>
    <div className="form-field"><label htmlFor="nickname">Nickname</label>
      <input id="nickname" name="nickname" defaultValue={nickname} maxLength={40} autoComplete="nickname" disabled={busy} />
    </div>
    <button className="button primary" disabled={busy}>Profil speichern</button>
    {message && <p className="form-result" role="status">{message}</p>}
  </form>;
}
