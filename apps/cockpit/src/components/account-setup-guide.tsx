export function AccountSetupGuide({ issuer, email }: { issuer: string; email?: string }) {
  return <ol className="account-setup-steps">
    <li>
      <h2>Zweiten Faktor einrichten</h2>
      <p>Melde dich im Anmeldeportal mit {email ? <strong>{email}</strong> : "deiner E-Mail-Adresse"} und deinem Passwort an.</p>
      <p>Wähle <strong>Einmal-Passwort</strong> („One-Time Password“) und klicke auf <strong>Gerät registrieren</strong> („Register device“).</p>
      <p>Bestätige deine E-Mail-Adresse im selben Browser mit dem Code aus der Investalo-Sicherheitsmail. Scanne den QR-Code mit deiner Authenticator-App und gib den angezeigten Code ein, um das Gerät zu registrieren.</p>
      <a className="button login-button" href={`${issuer}/`} target="_blank" rel="noopener noreferrer">Anmeldeportal in neuem Tab öffnen</a>
    </li>
    <li>
      <h2>Erneut im Cockpit anmelden</h2>
      <p>Kehre nach der Registrierung zu diesem Tab zurück. Starte die Anmeldung neu und gib deine E-Mail-Adresse, dein Passwort und den aktuellen sechsstelligen Code aus deiner Authenticator-App ein.</p>
      <p>Zeigt die App noch den Code, den du bei der Einrichtung verwendet hast? Warte auf den nächsten Code.</p>
      <p>Wenn Investalo um Berechtigungen bittet, wähle <strong>Einwilligung merken</strong> („Remember Consent“) und bestätige die Anfrage.</p>
      <a className="button login-button" href="/api/auth/login">Im Cockpit anmelden</a>
    </li>
  </ol>;
}
