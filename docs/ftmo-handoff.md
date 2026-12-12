# Übergabe an den Coding Agent für FTMO und MetaTrader 5

Stand 12.12.2026. Arbeitsbasis ist GitHubs `main` auf
`ce0897dbc45686edc99930145c6196b23390f606` (PR #163). Der Nutzer hat nach
dem Crypto-Ausbau die FTMO-Anbindung als nächsten Arbeitsschwerpunkt gesetzt.
Das Umsetzungsticket ist **IP-020**. [GitHub-Stand](https://github.com/cadm-balzer/Investalo_Trading-Platform/commit/ce0897dbc45686edc99930145c6196b23390f606) · [Ticketboard](tasks/board.md)

## Projektstand

- **Plattform und Nutzerkonten.** Next.js/TypeScript-Cockpit, Python/FastAPI,
  PostgreSQL mit mandantengebundenen Zugriffen, Authelia OIDC/MFA und getrennte
  Worker unter Docker Compose. Der Privatpilot nutzt Einladungen, die Gruppen
  Admin und Member und persönliche Mandanten. Account Settings bietet unter
  anderem Passkey-Verwaltung und Broker-Einstellungen. Plattformadministration
  und Berechtigungen auf persönlichen Handelskonten sind getrennt.
  [Architektur](architecture.md) · [Benutzerverwaltung ab PR #163](https://github.com/cadm-balzer/Investalo_Trading-Platform/blob/ce0897d/docs/user-management.md)
- **Bitget Demo.** Automatischer H1-Crypto-Basket-Handel mit geschlossenen
  Kerzen, RSI, isoliertem 2×-Hebel, Einstiegen und Nachkäufen, Start/Pause,
  Positionskarten, Funding- und Teilfüllungsabgleich sowie brokerseitigem
  Trailing-Pfad. Automatische Einstiege, Nachkäufe und ein regulärer
  Reduce-only-Ausgang sind anhand nativer Brokerdaten belegt. Der signierte
  Workerstatus vom 12.12. um 14:43 UTC meldete `running` und
  `execution_enabled=true`. [H1-Worker](bitget-demo-h1-worker.md) · [Entry-Recovery](bitget-demo-entry-recovery.md) · [Brokerseitige Stops](bitget-demo-native-stops.md)
- **Bitget Echtgeld.** Separater Futures-Key und Kapitalrahmen, Passkey-Start
  und Pause, H1-Folgezyklen, Nachkäufe, brokerseitiger Trailing-Stopp sowie
  persistenter Order- und Finanzabgleich sind gemergt. API und Live-Worker
  laufen mit dem ausgerollten Dauerbetriebsstand aus PR #162 (`f5d487c`).
  Der signierte Pilotstatus vom 12.12. um 14:42 UTC meldete
  `waiting_for_first_order_approval` und `execution_enabled=false`. Erster
  Live-Fill und aktiver Dauerhandel sind bei dieser Prüfung unbelegt. PR #163
  ergänzt eigene Worker, Schlüssel und Journale für weitere Kontoinhaber. Der
  Provisionierungstimer war aktiv. [Live-Orderkern](https://github.com/cadm-balzer/Investalo_Trading-Platform/blob/ce0897d/docs/bitget-live-trading-core.md) · [PR #162](https://github.com/cadm-balzer/Investalo_Trading-Platform/pull/162) · [PR #163](https://github.com/cadm-balzer/Investalo_Trading-Platform/pull/163)
- **Tradingjournal und Research.** Das Cockpit zeigt bestätigte native
  Bitget-Ausführungen und manuelle Journaleinträge. Paper ist seit PR #142
  aus der öffentlichen Laufzeit entfernt. Historische Daten, isolierte Tests
  und Backtests stehen für Research zur Verfügung. Das Journal ist ein
  Einstiegspunkt für MT5, die Regeln für automatische Einträge sind heute
  auf Crypto begrenzt. [Tradingjournal](https://github.com/cadm-balzer/Investalo_Trading-Platform/blob/ce0897d/docs/trading-journal.md) · [Migration 028](https://github.com/cadm-balzer/Investalo_Trading-Platform/blob/ce0897d/services/api/migrations/028_bitget_live_trade_journal.sql)
- **FTMO / MT5.** `Account Settings → FTMO Settings` existiert als
  authentifizierte Platzhalterseite. GitHubs `main` enthält den Bridge-Entwurf
  und Datenbankgrundlagen für `mt5` und `mt5_demo`. Eine operative Bridge,
  der MT5-Strategiepfad und eine Brokerabnahme stehen aus. Im Board steht
  IP-020 noch auf `BLOCKED`. Lokale Arbeit an Vertrag und Leseweg kann sofort
  beginnen. Für den Terminaltest fehlen aktuell verifizierte Geräte- und
  Kontodaten. [FTMO-Seite](https://github.com/cadm-balzer/Investalo_Trading-Platform/blob/ce0897d/apps/cockpit/src/app/account/settings/ftmo/page.tsx) · [Bridge-Entwurf](mt5-bridge.md)

## Bestätigte Vorgaben für den MT5-Start

- **Q10** bestätigt XAUUSD Trend/Pullback mit H1-Trendregime und
  M15-Einstieg. Verbindliche Parameter und Exitlogik anhand der Legacy-Quellen
  prüfen und vor der Auswertung versionieren. [Entscheidungen Q10, Q19, Q25 und Q28](interview.md)
- **Q19** bestätigt ein separates MT5-Brokerdemo mit 0,25 % modelliertem Risiko je Idee
  einschließlich Kosten, höchstens eine offene Idee, 1 % Tagesverlust gegen
  Equity um 00:00 `Europe/Prague`, 5 % Gesamtverlust gegen Start-Demoequity.
  Lots auf den Brokerschritt abrunden und unter Mindestlot auslassen. Das
  sind die Investalo-Grenzen für das Brokerdemo. FTMO-Vertragsregeln kommen
  als eigenes Kontoprofil hinzu. [Tradingregeln](trading.md#forex-gold-und-ftmo) · [Implementierungsbrief](implementation-brief.md)
- **Q25** verortet MT5 laut Nutzer auf einem separaten Heimnetzserver.
  Das Terminal baut HTTPS-Verbindungen zur Plattform auf. Neue Heimnetzports
  oder Routerfreigaben sind dafür unnötig. Auf dem Heimnetzhost eine separate
  Instanz für das Brokerdemo zuordnen. [Bridge-Entwurf](mt5-bridge.md)
- **Q28 und BL-004** halten Vertrags- und Betriebsentscheidungen für eine
  FTMO Challenge, Verification oder ein FTMO Account separat fest.
  Vor der Aktivierung des konkreten Profils klären, ob die geplante
  Geräte- und Betreiberstruktur zulässig ist. Einen eigenen Pilotbetrieb und
  eine spätere Nutzung durch eingeladene Personen jeweils prüfen.
  [Roadmap](roadmap.md#gate-vor-live) · [Backlog](backlog.md) · [FTMO Personal Use](https://ftmo.com/en/forbidden-trading-practices/)

## Erster Auftrag für IP-020

**Liefere eine durchgängig getestete, lesende MT5-Demo-Anbindung vom
Gerät bis zum Cockpit.** Der erste PR soll lokal mit einem simulierten
Terminal reproduzierbar sein. Sobald das separate Brokerdemo feststeht,
wird derselbe Vertrag mit einer echten MT5-Instanz abgenommen.

1. **Arbeitsbasis und Terminal erfassen.** Der saubere Worktree
   `/opt/investalo-ftmo` enthält `main` auf dem Stand von `origin/main`.
   Dort einen FTMO-Branch anlegen. Der Checkout unter
   `/opt/Investalo_Trading-Platform` steht auf `feat/m1-user-management`
   bei `8cbc8ca` und enthält lokale Änderungen. Die Referenzrepos
   `/opt/investalo-trading-system` (`f3771a8`, `mt5/AccountReporter.mq5`,
   Historienexport, `backend/app/core/strategies/trend_pullback.py`) und
   `/opt/investalo-autotrader` (`7ccfbd9`, `MT-EA/OrderAPI/investalo_order.mq5`,
   Poll/Ack und lokales Journal) lesend prüfen. Für die Terminalabnahme
   OS, MT5-Build, separate Instanz, Broker-Server, Kontoart und Kontoidentität,
   XAUUSD-Symbolsuffix, Kontowährung, Netting/Hedging, Brokerzeit und
   verfügbare Historie erfassen. Den Broker-Login in der lokalen
   MT5-Instanz einrichten. [Legacy-Inventar](inventory.md#referenzrepositories)
2. **Lesevertrag und Gerätebindung implementieren.** Versioniertes Schema
   für Heartbeat, Konto/Equity/Margin, offene Positionen und Orders,
   Symbolregeln, abgeschlossene H1-/M15-Kerzen und Deals mit stabilen IDs
   definieren. Geräteidentität serverseitig an Nutzer, Mandant, Umgebung,
   MT5-Login und Broker-Server binden. HTTPS, widerrufbare
   Maschinenanmeldung und Schutz gegen Replay vor der Datenannahme prüfen.
   Wiederholte fachliche Meldungen idempotent verarbeiten. Quellzeit in
   UTC und Empfangszeit speichern. MT5-Brokerzeit anhand der verifizierten
   Quelle umrechnen. Datenlücken und Verbindungsverlust
   im Status abbilden. Für die erste Stufe hat das Gerät ausschließlich
   Rechte zur Datenlieferung. [Bridge-Entwurf](mt5-bridge.md) · [Vertragsordner](../packages/contracts/README.md)
3. **Cockpit und Abnahme.** Auf der vorhandenen FTMO-Settings-Seite den
   Verbindungszustand, den zugeordneten Broker und Demo-Modus, die Zeit des
   letzten Heartbeats sowie Balance und Equity anzeigen. Fehlende oder alte
   Werte ausdrücklich als solche kennzeichnen. API-/PostgreSQL- und
   Cockpittests decken zwei Mandanten, ein widerrufenes Gerät, falschen
   Broker-Server/Login/Kontomodus, Replay, doppelte Deals und veraltete Daten
   ab. Terminal und Cockpit müssen denselben Kontosnapshot zeigen. Für den
   echten Test zusätzlich ausgehendes HTTPS und den Statuswechsel bei
   Verbindungsabbruch belegen. Die Abnahme im Ticket mit Quellzeiten und
   Prüfergebnissen dokumentieren. Unit- und Vertragstests laufen mit
   simuliertem Terminal, da `WebRequest` im MT5 Strategy Tester nicht zur
   Verfügung steht. [MQL5 WebRequest](https://www.mql5.com/en/docs/network/webrequest)

## Reihenfolge danach

1. **XAUUSD-Signalweg und Backtest (IP-010/IP-012/IP-020).** Strategie aus
   dem Legacy-Plugin fachlich portieren und zuerst im reinen Signalbetrieb
   auswerten. Das Plugin verschiebt den H1-Zeitindex um minus eine Stunde.
   Kerzenstart und -schluss explizit modellieren und mit Tests belegen, dass
   eine H1-Kerze erst ab ihrem Schluss auf M15 wirkt und spätere Bars frühere
   Signale nicht verändern. Die alte RiskGuard-Berechnung
   `max(cfg.risk_per_trade_pct, 1.0)` unterläuft Grenzen unter 1 %. Das neue Sizing
   eigenständig mit strikter Grenze, Kontraktgröße, Tickwert,
   Kontowährungsumrechnung und gerundetem Lot berechnen. Brokernahe Tests und
   chronologische Backtests mit Bid/Ask, Spread, Kommission, Swap, Slippage
   und Gaps aufsetzen. Datensatz, Parameter und Ergebnis versionieren.
   [Fachregeln](trading.md) · [Bekannte Legacy-Befunde](inventory.md#übernahmegrenzen)
2. **Risikoprofile und FTMO-Regeln.** Das Q19-Brokerdemoprofil zuerst
   implementieren. Für das gewählte FTMO-Produkt Kontotyp, Phase,
   Standard/Swing soweit verfügbar und Vertragsversion abbilden. Die
   Berechnungsbasis für tägliche und maximale Verluste, fixe oder
   nachgezogene Grenzen, weitere maßgebliche Trading Objectives sowie News-,
   Übernacht- und Wochenendregeln aus dem konkreten Profil ableiten. Equity
   samt offenen Ergebnissen, Gebühren und Swap sowie Pending Orders und
   manuelle Exposition berücksichtigen. UTC intern und Prager Tageswechsel
   einschließlich Sommerzeit prüfen. Ein fehlender Tagesstand, veraltete
   Kurse oder eine für das Profil erforderliche fehlende Kalenderquelle
   sperren neue Positionen. [FTMO Trading Objectives](https://ftmo.com/en/trading-objectives/) · [FTMO News](https://ftmo.com/en/faq/can-i-trade-news/) · [FTMO Swing](https://ftmo.com/en/faq/what-is-the-swing-account-type-and-how-does-it-work/) · [MQL5 Symbolregeln](https://www.mql5.com/en/docs/constants/environment_state/marketinfoconstants)
3. **Orderweg im persönlichen Brokerdemo.** Ausgehend pollende Bridge mit
   höchstens einem aktiven Order-Writer je tatsächlichem Brokerkonto.
   Commands an Konto, Geräteidentität, Freigabe, Strategie-/Riskversion,
   einmalige ID, Sequenz und Ablauf binden. Freigabe je Konto, Umgebung und
   Strategie mit nachvollziehbarem Start, Pause und Widerruf. Kontobindung,
   Datenfrische und Risiko vor Versand auch lokal prüfen. Lots, Stops- und
   Freeze-Level, Handelszeit und Fillpolicy validieren. Orderversuch vor
   `OrderSend` dauerhaft sichern, danach mit Retcodes, `OnTradeTransaction`,
   Deal-Historie und Positionszustand abgleichen. Timeout, Ack-Verlust,
   doppelte Zustellung und Neustart zuerst anhand des ursprünglichen
   Versuchs klären. Teilfüllungen und manuelle Trades berücksichtigen.
   Bei Pause oder Verbindungsausfall neue Exposition sperren, bestätigten
   Broker-SL und Dienste für den Abgleich weiterführen. Regel für offene
   Orders und Positionen vor Freigabe festlegen und in der UI zeigen.
   [MT5 OrderSend](https://www.mql5.com/en/docs/trading/ordersend) · [MT5 Tradeevents](https://www.mql5.com/en/docs/event_handlers/ontradetransaction)
4. **End-to-End-Abnahme und FTMO-Pilot.** Nach ausdrücklicher Demo-Freigabe
   einen bestätigten XAUUSD-Einstieg mit Broker-SL, Ausstieg, Kosten und
   Wiederanlauf im separaten Brokerdemo nachweisen. Bestätigte MT5-Deals über
   einen auf dieses Konto begrenzten, idempotenten Writer in das
   Cockpit-Tradingjournal projizieren. Menge in Lots und brokerseitige
   Kontowährung korrekt darstellen. Für ein konkretes FTMO-Konto separat
   Vertragsstand, Kontoprofil, Risikopuffer, Betreiber, Startfreigabe und
   Verhalten bei Pause und Ausfall dokumentieren. Die Challenge-Ausführung
   setzt diese Abnahme und die konto- und profilgebundene Aktivierung voraus.
   [Roadmap und Freigaben](roadmap.md#gate-vor-live) · [FTMO-Plattformen](https://ftmo.com/en/faq/which-platforms-can-i-use-for-trading/)

Für die Umsetzung vorhandene Session-/Tenancy-Prüfungen, Kontobindung,
Passkey-/Freigabeabläufe und das Tradingjournal wiederverwenden, soweit die
MT5-Semantik passt. Neue DB-Rechte eng auf den MT5-Pfad begrenzen und
Migrationen additiv auf dem aktuellen Stand `032` anlegen, falls der Leseweg
eine Migration braucht. Lokale Tests gegen isolierte Datenbank und eigenen
Compose-Projektnamen ausführen. Laufende Bitget-Dienste und private
Orderjournale sind die Referenz für die spätere Betriebsabnahme. Bei einem
genehmigten Rollout aktive Compose-Overlays, Journalzustände und kompatible
Worker-Images erfassen und die betroffenen Dienste gezielt aktualisieren.
