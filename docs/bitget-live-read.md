# Bitget Echtgeld im Cockpit

Der erste Pilotstand verbindet das Bitget-Classic-Echtgeldkonto per Lesezugriff.
Unter **Account Settings → Crypto Settings → Bitget Echtgeld** stehen
Kurzanleitung, Zugangspflege und CBT-Handelskapital. Das **Portfolio** zeigt
den hinterlegten Verbindungsstatus und Kapitalbetrag.

1. Einen Cockpit-Passkey unter **Sicherheit** aktivieren.
2. Im Bitget-Classic-Echtgeldkonto einen separaten API-Key erstellen.
   Für Kontoinformationen und USDT-M Futures **Read-only (Nur Lesen)**
   wählen. Als einzige IP die im Cockpit eingeblendete Server-IP eintragen.
   Die spätere Handelsfreigabe verwendet einen eigenen Read-Write-Schlüssel.
3. API-Key, Secret und API-Passphrase im Cockpit eintragen. Die Abfrage mit
   dem Passkey und anschließend die angezeigte Änderung bestätigen.
4. Das gewünschte Cockpit-Handelskapital in USDT speichern. Bei 10.000 USDT
   auf Bitget und einem Limit von 5.000 USDT stehen der CBT-Planung bis zu
   5.000 USDT zur Verfügung. Eigenes Trading nutzt dasselbe Futures-Konto
   und kann dessen freie Margin beeinflussen.

Das Cockpit prüft die Classic-Kontoidentität, Leserechte, den IP-Eintrag
und die Antwort des USDT-M-Futures-Wallets, bevor es den Schlüssel
verschlüsselt speichert. Beim Wechsel müssen Bitget-UID und Parent-UID
identisch bleiben. Widerruf nutzt den vorhandenen Passkey-Ablauf.
Die Portfolioanzeige beschreibt den hinterlegten Zugang. Ein aktueller
Wallet-Saldo wird dort erst nach Anbindung der laufenden Kontoabfrage
angezeigt.

## Kapital für CBT-Baskets

Die Migration 025 speichert das Limit mit bis zu acht Nachkommastellen pro
zugeordnetem Nutzer und Konto. Änderungen verwenden eine Revisionsprüfung.
0 USDT bedeutet, dass kein Budget für neue Baskets vorgesehen ist.

Die Planungsfunktion reserviert zunächst die vollständigen Budgets aller
laufenden Baskets und offener Eröffnungsversuche. Von der aktuellen freien
Futures-Margin zieht sie den aus dieser Margin noch benötigten Teil dieser
Reservierungen ab. Das kleinere verbleibende Budget wird auf die freien
Basket-Plätze verteilt und abgerundet. Ein Limit unter den laufenden
Reservierungen ergibt 0 USDT für neue Baskets. Bereits reservierte Budgets
und Stufen bleiben bestehen.

Die Planungsfunktion steht für den späteren Live-Worker bereit. Dieser
benötigt einen eigenen Echtgeld-Schlüssel mit Handelsrechten, Start- und
Pause-Freigaben, aktuelles Broker-Reconciliation, ein dauerhaftes Orderjournal
und die Zuordnung der bestätigten Ausführungen zum Tradingjournal. Bitget
kann manuelle und automatische Positionen im selben Kontrakt zusammenfassen.
Die Ausführung muss deshalb fremde Positionen und offene Orders beim Einstieg
erkennen sowie bei Abweichungen in einem laufenden Basket anhalten. Die
erste Echtgeldorder erfordert die Freigabe aus dem [Live-Gate](roadmap.md#gate-vor-live).

## Direkte Einrichtung des Futures-Schlüssels

Die Folgeversion ermöglicht die Kontoabnahme mit dem persönlichen
Futures-Read-Write-Key. [Anleitung und Betriebsstand](bitget-live-futures-key.md).

## Produktionsstand

PR 146 ist seit 09.12.2026, 20:04 Uhr MEZ ausgerollt.
Die sichere Verbindung und das Konto-Limit werden vom Pilot-Owner in
**Crypto Settings → Bitget Echtgeld** bestätigt.
[Abnahme für die automatische Orderausführung](bitget-live-trading-core.md).

## Pilotbetrieb vorbereiten

1. Die tatsächliche ausgehende IP für den separaten Executor verifizieren.
   Privaten DB-Backup und die installierten Migrationsprüfsummen prüfen.
2. Aus dem aktiven Produktions-Checkout
   `sudo python3 infra/scripts/setup-bitget-live-read.py --egress-ip <IP>`
   ausführen. Der Befehl erzeugt einmalig die privaten mTLS-, Signatur- und
   Verschlüsselungsdateien unter `infra/local/bitget-live-read`.
3. Migration 025 anwenden. Die neue exakte LOGIN-Regel in `pg_hba.conf`
   installieren und PostgreSQLs Konfiguration laden. Danach
   `sudo python3 infra/scripts/setup-bitget-live-read.py --bind-account`
   ausführen. Das richtet das USDT-Lesekonto und dessen leeren Budgeteintrag dem
   bestehenden Pilot-Owner zu.
4. Für Cockpit, API und den neuen Executor die vollständigen bestehenden
   Compose-Overlays mit `infra/compose.bitget-live-read.yaml` ergänzen.
   Images nacheinander mit begrenzter CPU und begrenztem Speicher bauen.
   Der private Executor hat keinen Host-Port und läuft mit 96 MiB und
   0,25 CPU. Das bestehende Demo-Konto und sein Worker behalten ihre
   Konfiguration und Journale.
5. Die privaten Transportgrenzen und den anonymen Zugriff prüfen.
   Der Pilot verbindet anschließend selbst den Leseschlüssel und bestätigt
   das Kapital im Cockpit. Das ist die Abnahme am echten Konto.

Bei Bedarf lässt sich der Lesezugang durch Entfernen des Echtgeld-Overlays
und Stoppen des privaten Executors deaktivieren. Die DB- und privaten
Schlüsseldateien werden für Wiederaufnahme oder Widerruf erhalten.
