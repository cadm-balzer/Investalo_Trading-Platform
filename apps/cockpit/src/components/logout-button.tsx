"use client";

import { useState } from "react";
import { Icon } from "./icons";

export function LogoutButton({ csrf, mobile = false }: { csrf: string; mobile?: boolean }) {
  const [busy, setBusy] = useState(false);
  const [failed, setFailed] = useState(false);

  async function logout() {
    setBusy(true);
    setFailed(false);
    try {
      const response = await fetch("/api/auth/logout", {
        method: "POST", mode: "cors", cache: "no-store", headers: { "X-CSRF-Token": csrf },
      });
      if (response.status === 401) return window.location.replace("/");
      if (!response.ok) throw new Error("LOGOUT_REJECTED");
      const { logout: target } = await response.json();
      window.location.replace(target);
    } catch {
      setFailed(true);
      setBusy(false);
    }
  }

  return <span className={mobile ? "mobile-logout" : undefined}>
    <button type="button" title="Abmelden" aria-label="Abmelden" className="icon-button" disabled={busy} onClick={logout}>
      <Icon name="exit" />
    </button>
    {failed && <span role="status">Abmeldung fehlgeschlagen.</span>}
  </span>;
}
