"use client";

import { useState, type FormEvent } from "react";
import { submitAccountSettings } from "./account-profile-form";

type Action = "password" | "request_email" | "confirm_email";
const errors: Record<number, string> = {
  401: "Melde dich bitte erneut mit deinem zweiten Faktor an.",
  403: "Das aktuelle Passwort konnte nicht bestätigt werden.",
  409: "Die Änderung kollidiert mit einer bestehenden Adresse, Einladung oder Kontoänderung.",
  422: "Prüfe deine Eingaben. Ist der Code abgelaufen, fordere einen neuen an.",
  429: "Bitte warte kurz und versuche es erneut.",
};

export function AccountSecurityForm({ email, csrf }: { email: string; csrf: string }) {
  const [currentEmail, setCurrentEmail] = useState(email);
  const [busy, setBusy] = useState<Action | null>(null);
  const [message, setMessage] = useState("");

  async function save(event: FormEvent<HTMLFormElement>, action: Action) {
    event.preventDefault();
    if (busy) return;
    const form = event.currentTarget;
    const values = new FormData(form);
    const current_password = values.get("current_password");
    const password = values.get("password");
    if (action === "password" && password !== values.get("repeat_password")) {
      setMessage("Die neuen Passwörter stimmen nicht überein.");
      return;
    }
    const payload = action === "password" ? { action, current_password, password } :
      action === "request_email" ? { action, current_password, email: values.get("email") } :
        { action, token: String(values.get("token") ?? "").trim() };
    setBusy(action);
    setMessage("");
    try {
      const response = await submitAccountSettings(csrf, payload);
      if (!response.ok) {
        setMessage(errors[response.status] ?? "Die Änderung konnte nicht bestätigt werden. Prüfe den aktuellen Stand.");
        return;
      }
      if (action === "password") {
        setMessage("Dein neues Passwort wurde gespeichert.");
      } else if (action === "request_email") {
        const { mail } = await response.json();
        setMessage(mail === "submitted" ? "Bestätigungscode gesendet. Gib ihn unten ein." :
          "Der Mailversand konnte nicht bestätigt werden. Falls die Mail ankommt, kannst du ihren Code verwenden.");
      } else {
        const { email } = await response.json();
        setCurrentEmail(email);
        setMessage("Deine neue E-Mail-Adresse wurde gespeichert.");
      }
    } catch {
      setMessage("Die Änderung konnte nicht bestätigt werden. Prüfe den aktuellen Stand.");
    } finally {
      form.reset();
      setBusy(null);
    }
  }

  return <>
    <section className="panel">
      <div className="section-heading"><h2>Cockpit-Passwort ändern</h2></div>
      <form method="post" className="backtest-form user-management-form" onSubmit={event => void save(event, "password")}>
        <div className="form-field"><label htmlFor="password-current">Aktuelles Passwort</label>
          <input id="password-current" name="current_password" type="password" autoComplete="current-password" maxLength={512} required />
        </div>
        <div className="form-field"><label htmlFor="password-new">Neues Passwort</label>
          <input id="password-new" name="password" type="password" autoComplete="new-password" minLength={15} maxLength={512} required />
        </div>
        <div className="form-field"><label htmlFor="password-repeat">Neues Passwort wiederholen</label>
          <input id="password-repeat" name="repeat_password" type="password" autoComplete="new-password" minLength={15} maxLength={512} required />
        </div>
        <button className="button primary" disabled={!!busy}>Passwort speichern</button>
      </form>
    </section>
    <section className="panel">
      <div className="section-heading"><h2>E-Mail-Adresse ändern</h2></div>
      <dl className="security-list"><div><dt>Login-Adresse</dt><dd>{currentEmail}</dd></div></dl>
      <form method="post" className="backtest-form user-management-form" onSubmit={event => void save(event, "request_email")}>
        <div className="form-field"><label htmlFor="email-new">Neue E-Mail-Adresse</label>
          <input id="email-new" name="email" type="email" autoComplete="email" maxLength={254} required />
        </div>
        <div className="form-field"><label htmlFor="email-password">Aktuelles Passwort</label>
          <input id="email-password" name="current_password" type="password" autoComplete="current-password" maxLength={512} required />
        </div>
        <button className="button secondary" disabled={!!busy}>Bestätigungscode senden</button>
      </form>
      <form method="post" className="backtest-form user-management-form" onSubmit={event => void save(event, "confirm_email")}>
        <div className="form-field"><label htmlFor="email-token">Bestätigungscode aus der E-Mail</label>
          <input id="email-token" name="token" autoComplete="one-time-code" spellCheck={false} maxLength={43} required />
        </div>
        <button className="button primary" disabled={!!busy}>E-Mail-Adresse bestätigen</button>
      </form>
    </section>
    {message && <p className="form-result account-security-message" role="status">{message}</p>}
  </>;
}
