"use client";

import { useEffect, useRef, useState, type FormEvent } from "react";

export function InvitationForm() {
  const [token, setToken] = useState<string | null>(null);
  const [accepted, setAccepted] = useState<{ email: string; mail: "submitted" | "unconfirmed" } | null>(null);
  const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState("");
  const fragmentRead = useRef(false);

  useEffect(() => {
    if (fragmentRead.current) return;
    fragmentRead.current = true;
    const fragment = window.location.hash.slice(1);
    if (fragment) window.history.replaceState(null, "", window.location.pathname);
    setToken(/^[A-Za-z0-9_-]{43}$/.test(fragment) ? fragment : "");
  }, []);

  async function accept(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = event.currentTarget;
    const values = new FormData(form), password = values.get("password");
    if (typeof password !== "string" || password !== values.get("confirmation")) {
      setMessage("Die Passwörter stimmen nicht überein.");
      return;
    }
    setBusy(true);
    setMessage("");
    try {
      const response = await fetch("/api/invitations/accept", { method: "POST", cache: "no-store",
        headers: { "Content-Type": "application/json" }, body: JSON.stringify({ token, password }) });
      if (response.ok) {
        setAccepted(await response.json());
        setToken("");
        form.reset();
      } else if (response.status === 404) setMessage("Diese Einladung ist ungültig, abgelaufen oder bereits eingelöst.");
      else if (response.status === 409) setMessage("Für diese E-Mail-Adresse besteht bereits ein Konto. Wende dich an die Person, die dich eingeladen hat.");
      else if (response.status === 422) setMessage("Das Passwort muss mindestens 15 Zeichen lang sein.");
      else setMessage("Die Annahme konnte nicht bestätigt werden. Bitte versuche es in Kürze erneut.");
    } catch { setMessage("Die Verbindung wurde unterbrochen. Bitte versuche es erneut."); }
    finally { setBusy(false); }
  }

  if (accepted) return <>
    <p>Dein Passwort ist gespeichert. Melde dich mit <strong>{accepted.email}</strong> an und richte deinen zweiten Faktor ein.</p>
    {accepted.mail === "unconfirmed" && <p>Der Versand der Begrüßungsmail konnte nicht bestätigt werden.</p>}
    <a className="button login-button" href="/api/auth/login">Zur Anmeldung</a>
  </>;
  if (token === null) return <p>Einladungslink wird gelesen …</p>;
  if (!token) return <p>Öffne den vollständigen Link, den du für deine Einladung erhalten hast.</p>;
  return <form className="user-management-form invitation-password-form" onSubmit={accept}>
    <p className="panel-intro">Wähle ein Passwort mit mindestens 15 Zeichen.</p>
    <div className="form-field"><label htmlFor="new-password">Passwort</label><input id="new-password" name="password" type="password" autoComplete="new-password" minLength={15} maxLength={512} required /></div>
    <div className="form-field"><label htmlFor="confirm-password">Passwort wiederholen</label><input id="confirm-password" name="confirmation" type="password" autoComplete="new-password" minLength={15} maxLength={512} required /></div>
    <button className="button login-button" disabled={busy}>Einladung annehmen</button>
    {message && <p className="form-result" role="status">{message}</p>}
  </form>;
}
