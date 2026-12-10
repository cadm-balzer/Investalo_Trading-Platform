# Bitget Echtgeld mit einem Futures-Handelsschlüssel

Die direkte Schlüsseleinrichtung ist seit dem 10.12.2026 produktiv.
Migration 026 und der private Einrichtungsdienst wurden über HTTPS sowie
gegenseitiges TLS geprüft. Der laufende Demo-Worker wurde separat bestätigt.

Der Pilot verbindet künftig einen dedizierten Schlüssel mit
**Read-Write für USDT-M Futures** und Leserechten für Kontoinformationen.
In Bitget gilt die im Cockpit angezeigte Server-IP als einzige erlaubte IP.
Der Nutzer hinterlegt API-Key, Secret und API-Passphrase unter
**Account Settings → Crypto Settings → Bitget Echtgeld** und bestätigt
die Schlüsseländerung per Passkey.

Die Kontoabnahme verwendet denselben Schlüssel für zwei signierte
Leseabfragen. Sie überprüft die Classic-Kontoidentität, Futures-Rechte,
IP-Bindung und USDT-M-Wallet. Schreibrechte außerhalb der vorgesehenen
Futures-Berechtigungen werden abgewiesen. Ein Konto mit bestehendem Leseschlüssel
kann den neuen Schlüssel über **Ersetzen** hinterlegen. Dabei prüft das
Cockpit dieselbe Bitget-UID und Parent-UID. Das USDT-Kapital gehört weiter
zum selben zugeordneten Pilotkonto.

Der Zweck der Schlüsseländerung steckt im bestätigten Body-Hash.
Migration 026 bindet Speicherung, Wechsel und Widerruf an den
Passkey-Transaktionslock und das zugeordnete Pilotkonto. Der gespeicherte
Futures-Schlüssel erhält einen eigenen verschlüsselten Bindungstyp.
Die Leseabfragen des späteren Kontoabgleichs können den Futures-Schlüssel
ebenfalls verwenden. Bei einem Widerruf dieses einen Zugangs endet auch
der Cockpit-Lesezugriff über ihn.

Diese Einrichtung erteilt die Freigabe zum Speichern eines Schlüssels.
Der H1-Worker, der finanzielle Orderabgleich und die Startfreigabe für
echte Orders bleiben gesonderte Arbeitsschritte nach dem
[Live-Gate](roadmap.md#gate-vor-live). Der Stand des H1-Beobachters und des
Orderabrufs ist [hier dokumentiert](bitget-live-h1-observer.md).

## Pilotrollout

1. Datenbank und Compose-Konfiguration sichern, Migration 026 prüfen und anwenden.
2. Die bestehenden Overlays inklusive der installierten Leseanbindung erhalten.
   Das Overlay `infra/compose.bitget-live-futures-key.yaml` für Cockpit und
   privaten Executor ergänzen. Beide Dienste brauchen den passenden Softwarestand.
3. Den privaten Executor zuerst erneuern. Er prüft beim Start die zugeordnete
   Pilotrolle und die neue Datenbankfunktion. Dann das Cockpit erneuern und den
   anonymen Zugriff, die private TLS-Strecke und den vorhandenen Demo-Worker prüfen.
4. Die eigentliche Kontoabnahme erfolgt beim Eintragen des persönlichen Schlüssels.
   Es werden ausschließlich Konto- und Wallet-GETs ausgeführt.

Die beiden Setup-Flags sind standardmäßig aus. Während des Rollouts kann
die vorhandene Konfiguration zurückgesetzt werden. Sobald ein Futures-Schlüssel
hinterlegt ist, benötigt dessen Verwaltung eine Version mit Migration-026-
Unterstützung. Der alte Leseweg kann den neuen Verschlüsselungstyp nicht verwalten.
