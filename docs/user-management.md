# Benutzerverwaltung im Privatpilot

**Admin Settings → Benutzerverwaltung** zeigt Nutzer und offene Einladungen. Ein
Admin gibt Name, E-Mail für die MFA-Einrichtung und Gruppe an. Das Cockpit zeigt
beim Erstellen einen 48 Stunden gültigen Einladungslink zum persönlichen Teilen.
Die empfangende Person wählt ihr Passwort und richtet bei Authelia den zweiten
Faktor ein. Erst der bestätigte OIDC-Login legt den Cockpitzugang und den eigenen
Mandanten an. Offene Einladungen lassen sich widerrufen. Gruppen lassen sich
nachträglich wechseln. Der letzte aktive Admin kann seine Gruppe nicht verlassen.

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
   Mit demselben dedizierten DB-Login einmalig
   `python -m investalo_api.bootstrap_user_management --user-id … --tenant-id … --issuer …`
   aufrufen. Die Werte stammen aus dem bestehenden privaten Pilot-Manifest.
3. `infra/scripts/prepare-user-management.py --smtp-host … --smtp-username … --smtp-sender …`
   kopiert die unveränderte Pilotidentität in die neue geschützte Datei und
   erzeugt die Authelia-Konfiguration. Das SMTP-Passwort wird verdeckt am TTY
   eingelesen. Authelia bestätigt die E-Mail-Adresse per SMTP, bevor der Nutzer
   TOTP oder WebAuthn einrichtet. Der bisherige Dateinotifier und
   die separate Cockpit-SMTP-Konfiguration erfüllen diesen Ablauf alleine nicht.
   [Authelia SMTP](https://www.authelia.com/configuration/notifications/smtp/).
4. `infra/compose.user-management.yaml` nach den acht bestehenden Overlays laden.
   Nur API, Cockpit und Authelia mit den geprüften Images erneuern. Authelia
   vorab mit der neuen Konfiguration prüfen. PostgreSQL, Journal und der
   laufende Demo-Trading-Worker benötigen keinen Neustart.
5. Im Pilotkonto **Admin Settings → Benutzerverwaltung** öffnen. Einen
   persönlichen Admin und einen Member einladen. Die Einladungen in getrennten
   Browserprofilen annehmen. Jeweils Passwort, E-Mail-Code und MFA bestätigen.
   Mit dem Member die Admin-Links und den Zugriff über direkte URLs prüfen.

Die Registrierung ist bis zum Overlay deaktiviert. Nach der ersten Einladung
gehören sowohl die neue IdP-Datei als auch PostgreSQL und Authelias Identitätsdaten
zur gemeinsamen Sicherung. Kontosperren und Handelsfreigaben für weitere Nutzer
werden separat spezifiziert.
