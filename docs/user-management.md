# Benutzerverwaltung im Privatpilot

**Admin Settings → Benutzerverwaltung** zeigt Nutzer und offene Einladungen. Ein
Admin gibt Name, E-Mail-Adresse und Gruppe an. Das Cockpit sendet eine
Einladungsmail mit einem einmalig nutzbaren Link, der 48 Stunden gilt. Der
Admin kann den Link zusätzlich kopieren. Nach dem Speichern des Passworts erhält
die eingeladene Person eine Begrüßungsmail. Sie meldet sich per E-Mail-Adresse
an. Die Seite nach dem Speichern und die Begrüßungsmail verweisen auf die
Einrichtung des zweiten Faktors. Die Anleitung unter `/einrichtung` bleibt
auch nach dem Schließen des Einladungslinks verfügbar. Im Anmeldeportal
bestätigt der Nutzer die Registrierung per Investalo-Sicherheitsmail, scannt den
QR-Code in seiner Authenticator-App und startet anschließend eine neue
Cockpit-Anmeldung. Die interne Konto-ID bleibt auch bei bestehenden Konten
gültig. Erst der bestätigte OIDC-Login legt den Cockpitzugang und den eigenen
Mandanten an. Offene Einladungen lassen sich widerrufen. Gruppen lassen sich
nachträglich wechseln. Der letzte aktive Admin kann seine Gruppe nicht verlassen.

Pro E-Mail-Adresse ist ein Konto oder eine offene Einladung möglich.
Das Cockpit zeigt an, wenn der Mailserver die Übergabe einer Nachricht nicht
bestätigt. Bei einer Einladung bleibt die Kopierfunktion verfügbar. Das
bereits gespeicherte Passwort gilt auch dann.

Authelia und Cockpit begrenzen die Sitzung auf eine Stunde ab der Anmeldung.
Beim ersten Cockpit-Login kann der Nutzer **Einwilligung merken** auswählen.
Authelia speichert die Zustimmung für dieselben Berechtigungen für zehn Jahre
oder bis zum Widerruf. Änderungen an den angefragten Berechtigungen können eine
neue Zustimmung erfordern.

| Gruppe | Cockpit | Admin Settings und Benutzerverwaltung |
| --- | --- | --- |
| Admin | Eigener Mandant | Ja |
| Member | Eigener Mandant | Nein |

**Admin Settings → Admin Debug** bündelt bei aktivierter Demo-Kontosynchronisierung
die Startprüfung, die BTC-Testvorschau und den separat aktivierten
BTC-Market-Demotest.

Die bestehende mandantenbezogene API-Rolle `owner` gilt für den jeweils eigenen
Mandanten. Migration `021` ergänzt davon unabhängige Plattformgruppen und das
Recht `manage_users`. Die API prüft das aktuelle Gruppenrecht bei jedem Zugriff.
Die bestehende SMTP-Verwaltung erfordert zusätzlich ihre bisherige feste
Pilotidentität. Brokerkonten, Handelsfreigaben und bestehende OIDC-Identitäten
bleiben an ihre ursprünglichen Nutzer und Mandanten gebunden.

Der Einladungslink enthält ein Zufallsgeheimnis im URL-Fragment. PostgreSQL
speichert den SHA-256-Digest. Beim Einlösen hasht das Cockpit das gewählte Passwort
mit Argon2id. Nur der Hash geht an die interne API und in das geschützte
Authelia-Verzeichnis. Der Watcher liest die atomar ersetzte `users.json`. Die
Anwendung bindet die erzeugte IdP-Kennung einmalig über einen signierten,
MFA-bestätigten Token. Dauerhafte Identität ist `iss` + `sub`.
[Authelia-Dateibackend](https://www.authelia.com/configuration/first-factor/file/)
und [OIDC-Claims](https://www.authelia.com/integration/openid-connect/openid-connect-1.0-claims/).

## Installation nach Freigabe

1. Die private PostgreSQL-Sicherung und die bisherige Authelia-Nutzerdatei,
   Konfiguration und OIDC-Identitätsdaten sichern. Bestehende Compose-Overlays
   und Images erfassen.
2. Das geprüfte Migration-Image für `python -m investalo_api.migrate` verwenden.
   Migration `022` verhindert doppelte Einladungen an dieselbe E-Mail-Adresse.
   Bei der Erstinstallation mit demselben dedizierten DB-Login einmalig
   `python -m investalo_api.bootstrap_user_management --user-id … --tenant-id … --issuer …`
   aufrufen. Die Werte stammen aus dem bestehenden privaten Pilot-Manifest.
3. `infra/scripts/prepare-user-management.py --smtp-host … --smtp-username … --smtp-sender …`
   kopiert die unveränderte Pilotidentität in die neue geschützte Datei und
   erzeugt die Authelia-Konfiguration. Das SMTP-Passwort wird verdeckt am TTY
   eingelesen. Authelia bestätigt die E-Mail-Adresse per SMTP, bevor der Nutzer
   TOTP oder WebAuthn einrichtet. Der bisherige Dateinotifier und
   die separate Cockpit-SMTP-Verwaltung für den Pilot erfüllen diesen Ablauf alleine nicht.
   Das Skript richtet auch die nur für das Cockpit lesbare Datei `cockpit-mail.json`
   für Einladungs- und Begrüßungsmails ein. Bei einer bestehenden Installation
   mit denselben SMTP-Parametern zusätzlich `--prepare-cockpit-mail` angeben.
   [Authelia SMTP](https://www.authelia.com/configuration/notifications/smtp/).
4. `infra/compose.user-management.yaml` nach den acht bestehenden Overlays laden.
   Nur API, Cockpit und Authelia mit den geprüften Images erneuern. Authelia
   vorab mit der neuen Konfiguration prüfen. Vor der Umstellung einer vorhandenen
   Installation die E-Mail-Adressen im Authelia-Verzeichnis auf Duplikate
   prüfen. PostgreSQL, Journal und der
   laufende Demo-Trading-Worker benötigen keinen Neustart.
5. Im Pilotkonto **Admin Settings → Benutzerverwaltung** öffnen. Einen
   persönlichen Admin und einen Member einladen. Die Einladungen in getrennten
   Browserprofilen annehmen. Einladung, Begrüßungsmail, E-Mail-Login, MFA und
   Abmeldung jeweils im Browser prüfen.
   Mit dem Member die Admin-Links und den Zugriff über direkte URLs prüfen.

Für ein Upgrade einer laufenden Benutzerverwaltung die vorhandene `authelia.yml`
privat sichern und das Vorbereitungsskript mit den vorhandenen SMTP-Parametern
und `--prepare-onboarding` ausführen. Die neue Compose-Datei bindet die
Investalo-Mailvorlagen lesend ein. Authelia vorab mit der neuen Konfiguration
validieren und für dieses Upgrade nur Authelia und Cockpit erneuern.

Die Registrierung ist bis zum Overlay deaktiviert. Nach der ersten Einladung
gehören sowohl die neue IdP-Datei als auch PostgreSQL und Authelias Identitätsdaten
zur gemeinsamen Sicherung. Kontosperren und Handelsfreigaben für weitere Nutzer
werden separat spezifiziert.

## Account Settings

**Account Settings** zeigt Cockpitsitzung, Risikoprofile, zugeordnete
Brokerkonten und den privaten Nickname. Der Nickname gehört zur persönlichen
Cockpit-Identität und wird erst durch eine spätere Community-Funktion
veröffentlicht. Das Aufklappmenü führt zu **Sicherheit**, **Crypto Settings**
und **FTMO Settings**.

Unter **Sicherheit** ändert der Nutzer die Authelia-Login-Daten mit seiner
MFA-Anmeldung der letzten 15 Minuten und dem bisherigen Passwort. Für eine
neue Login-Adresse wird ein einmaliger Code an die gewünschte Adresse
gesendet. Die Bestätigung erfolgt im selben Browser und ist bis zu zehn
Minuten gültig, innerhalb der Frist der aktuellen MFA-Anmeldung. Die bisherige
Adresse gilt bis zur Bestätigung. Bereits gültige Sitzungen laufen bis zu
ihrem regulären Ablauf. Benutzername, OIDC-Identität und Passkey bleiben
demselben Konto zugeordnet. Die Passkey-Verwaltung ist direkt auf dieser Seite.

Unter **Crypto Settings** stehen die Bitget-Zugänge und die gespeicherten
Coin-Kandidaten und das Basket-Limit des bestehenden Demo-Kontos. Speichern
übernimmt eine bereits erteilte Startfreigabe nur bei derselben Identität und
demselben Schlüssel. Start und Pause sind im Portfolio erreichbar. Die
Echtgeld-Freigabe wird separat verwaltet. **FTMO Settings** zeigt den
aktuellen Stand der Anbindung.

Für eine Installation mit laufender Benutzerverwaltung Migration `023`
mit dem dedizierten Migrationslogin einspielen. Sie legt das Profil an und
berücksichtigt bei der E-Mail-Prüfung offene Einladungen und das vorhandene
Authelia-Verzeichnis. Danach die getesteten API- und Cockpit-Images mit den
bestehenden Compose-Overlays einspielen. Das Cockpit nutzt den bereits
konfigurierten SMTP-Zugang für die Adressbestätigung. Authelia liest die
atomar aktualisierte Nutzerdatei über den vorhandenen Watcher.
