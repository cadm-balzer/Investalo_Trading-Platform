"use client";

import { useRouter } from "next/navigation";
import { useState, type FormEvent } from "react";
import type { Group, UserManagement } from "@/lib/user-management-server";

const groupNames: Record<Group, string> = { admin: "Admin", member: "Member" };
const invitationStates = { pending: "Offen", mfa_pending: "MFA ausstehend", expired: "Abgelaufen" };
const displayDate = new Intl.DateTimeFormat("de-DE", { dateStyle: "medium", timeStyle: "short", timeZone: "Europe/Berlin" });

export function UserManagementPanel({ data, csrf }: { data: UserManagement; csrf: string }) {
  const router = useRouter();
  const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState("");
  const [link, setLink] = useState("");

  async function submit(payload: object) {
    setBusy(true);
    setMessage("");
    try {
      const response = await fetch("/api/admin/users", {
        method: "POST", cache: "no-store",
        headers: { "Content-Type": "application/json", "X-CSRF-Token": csrf }, body: JSON.stringify(payload),
      });
      if (!response.ok) {
        const errors: Record<number, string> = {
          401: "Bitte melde dich erneut an.", 403: "Dir fehlt die Admin-Berechtigung.",
          404: "Der Eintrag ist nicht mehr verfügbar.",
          409: "Die Gruppe konnte nicht geändert werden. Mindestens ein aktiver Admin muss verbleiben.",
          422: "Bitte prüfe die Eingaben.",
        };
        const duplicate = response.status === 409 && "action" in payload && payload.action === "invite";
        setMessage(duplicate ? "Für diese E-Mail-Adresse gibt es bereits ein Konto oder eine offene Einladung."
          : errors[response.status] ?? "Ergebnis unklar. Bitte prüfe den aktuellen Stand.");
        router.refresh();
        return false;
      }
      if (response.status === 201) {
        const invitation = await response.json();
        setLink(invitation.link);
        setMessage(invitation.mail === "submitted" ? "Einladung per E-Mail versendet."
          : "Einladung erstellt. Der Mailversand konnte nicht bestätigt werden. Du kannst den Link kopieren.");
      } else setMessage("Änderung gespeichert.");
      router.refresh();
      return true;
    } catch {
      setMessage("Verbindung unterbrochen. Bitte prüfe den aktuellen Stand.");
      router.refresh();
      return false;
    } finally { setBusy(false); }
  }

  async function invite(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = event.currentTarget;
    const values = new FormData(form);
    setLink("");
    if (await submit({ action: "invite", name: values.get("name"), email: values.get("email"), group: values.get("group") })) form.reset();
  }

  return <>
    <section className="panel">
      <div className="section-heading"><h2>Nutzer einladen</h2></div>
      <form className="backtest-form user-management-form" onSubmit={invite}>
        <div className="form-field"><label htmlFor="invite-name">Name</label><input id="invite-name" name="name" maxLength={100} required /></div>
        <div className="form-field"><label htmlFor="invite-email">E-Mail-Adresse</label><input id="invite-email" name="email" type="email" maxLength={254} required /></div>
        <div className="form-field"><label htmlFor="invite-group">Gruppe</label><select id="invite-group" name="group" defaultValue="member"><option value="member">Member</option><option value="admin">Admin</option></select></div>
        <button className="button" disabled={busy}>Einladung senden</button>
      </form>
      {link && <div className="user-invite-link">
        <label htmlFor="invite-link">Einladungslink · 48 Stunden gültig</label>
        <input id="invite-link" value={link} readOnly onFocus={event => event.currentTarget.select()} />
        <button className="button secondary" onClick={async () => {
          try { await navigator.clipboard.writeText(link); setMessage("Einladungslink kopiert."); }
          catch { setMessage("Bitte kopiere den Link aus dem Feld."); }
        }}>Link kopieren</button>
      </div>}
      {message && <p className="form-result" role="status">{message}</p>}
    </section>
    <section className="panel">
      <div className="section-heading"><h2>Nutzer</h2></div>
      <div className="table-scroll"><table><thead><tr><th>Name</th><th>E-Mail</th><th>Gruppe</th><th>Status</th><th>Gruppe ändern</th></tr></thead>
        <tbody>{data.users.map(user => <tr key={user.id}>
          <td><strong>{user.name ?? "Pilotnutzer"}</strong>{user.self ? " (du)" : ""}</td>
          <td>{user.email ?? "—"}</td><td>{groupNames[user.group]}</td><td>{user.active ? "Aktiv" : "Inaktiv"}</td>
          <td><button className="button secondary" disabled={busy || !user.active} onClick={() => {
            const group = user.group === "admin" ? "member" : "admin";
            if (window.confirm(`${user.name ?? "Pilotnutzer"} der Gruppe ${groupNames[group]} zuweisen?`))
              void submit({ action: "group", id: user.id, group, expectedGroup: user.group });
          }}>Zu {user.group === "admin" ? "Member" : "Admin"} wechseln</button></td>
        </tr>)}</tbody>
      </table></div>
    </section>
    <section className="panel">
      <div className="section-heading"><h2>Einladungen</h2></div>
      {data.invitations.length === 0 ? <p className="panel-intro">Es liegen keine Einladungen vor.</p> :
        <div className="table-scroll"><table><thead><tr><th>Name</th><th>E-Mail</th><th>Gruppe</th><th>Status</th><th>Link gültig bis</th><th>Aktion</th></tr></thead>
          <tbody>{data.invitations.map(invitation => <tr key={invitation.id}>
            <td><strong>{invitation.name}</strong></td>
            <td>{invitation.email}</td><td>{groupNames[invitation.group]}</td>
            <td>{invitationStates[invitation.status]}</td><td>{displayDate.format(new Date(invitation.expires_at))}</td>
            <td><button className="button secondary" disabled={busy} onClick={() => {
              if (window.confirm(`Einladung für ${invitation.name} widerrufen?`))
                void submit({ action: "revoke", id: invitation.id });
            }}>Widerrufen</button></td>
          </tr>)}</tbody>
        </table></div>}
    </section>
  </>;
}
