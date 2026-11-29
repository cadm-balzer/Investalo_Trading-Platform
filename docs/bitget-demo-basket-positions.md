# Offene Demo-Baskets im Cockpit

29.11.2026: Nutzer bestätigt zwei native automatische Demo-Einstiege.
Screenshots zeigen AVAXUSDT92,7 und XRPUSDT636, jeweils Long/isoliert/2×.
PR131/main`f0ef2c1` bestätigt; RSI-Anzeige vom Nutzer erfolgreich abgenommen.

## Anzeige und Berechnung

Mobile Positionskarten ersetzen die horizontal breite Demo-Positionstabelle.
Native Menge, Durchschnittseinstand, Markpreis, unrealisiertes Ergebnis,
Hebel/Modus und Liquidationspreis bleiben sichtbar. Ergänzungen stammen
ausschließlich aus dem bestätigten eigenen Basketjournal:

- Investierte Margin ist die tatsächliche noch gebundene Stufenmargin,
  keine durch Hebel dividierte Budgetzahl und kein Positionswert.
- Allokiertes Kapital ist das eingefrorene vollständige Rangebudget;
  Kaufmargin einschließlich manueller sechster Stufe und Kostenreserve
  werden zusätzlich getrennt genannt. Neue Basketobergrenzen verändern
  bestehende Budgets nicht.
- Früheste Nachkaufgrenze:95% des letzten tatsächlichen Stufen-VWAP,
  auf das native Preisraster abgerundet. RSI-Rearm über30 und danach
  bestätigter H1-Schluss unter30 bleiben zusätzlich nötig. Fünf Käufe,
  laufender Abgleich und Ausstiegs-/Gewinnschutz werden gesondert dargestellt.
- Trailing-Stop ist der exakte aktive Stop des Strategiekerns, einschließlich
  H1-Supertrend/Netto-Breakeven-Untergrenze. Der Worker überwacht diesen
  Level und sendet bei Erreichen den Market-Ausstieg; kein nativer
  Bitget-Stopauftrag wird durch die Anzeige erfunden.
- Netto-Schätzung des gesamten Basketgewinns am Stop verwendet bisherige
  reale Gebühren, Funding und gegebenenfalls schon realisierten Teilgewinn,
  verbleibende Menge, geplante adverse Slippage und Exitgebühr desselben
  Profils wie der Schutzkern. Prozent bezieht sich auf die Summe tatsächlich
  eingesetzter Stufenmargin des aktuellen Zyklus, nicht auf Hebelnotional
  oder ungenutztes Rangebudget. Künftige Ausführung/Kosten sind nicht garantiert.
  Bei laufendem Orderabgleich bleibt die Schätzung unbekannt.

## Datenweg

`futures_broker_view.basket_positions` projiziert den bestätigten nativen
Zustand ohne Mutation. Der Worker schreibt separat `baskets.json` im
bereits vorhandenen privaten Statusverzeichnis: UID10003/GID10002/640,
atomisch/fsync mit eigener HMAC-Domäne`investalo-demo-h1-baskets/1`.
Finanzjournal/Receipt und Handelssteuerung bleiben unverändert.
Fehler dieser wegwerfbaren Anzeige stoppen keine Handelskoordination;
alte Berichte verlieren nach30s ihre Gültigkeit.

Der vorhandene authentifizierte Control-GET prüft weiterhin originale
Session, private Pilotidentität, aktuelle Rolle/Epoch und aktive Keymetadaten
vor/nach dem Abruf. Er liest ausschließlich den maximal32KiB großen
signierten Bericht, niemals das Finanzjournal. Dateityp/Owner/GID/Mode/
Hardlink/Symlink/Generation, HMAC, Konto/Key/Epoch/Controlrevision und
30s-Frische werden geprüft. Der additive öffentliche `basket_view` ist
optional; alte/default-off Steuerungsantworten bleiben gültig.

Karten aktualisieren bei sichtbarem Tab alle10s. Nur übereinstimmende
native Long-/isolierte2×-Positionen mit exakt gleicher normalisierter Menge
und Durchschnittseinstand innerhalb des ursprünglichen nativen Preisticks
bekommen Basketwerte. Veraltete Konto- oder Basketdaten, fehlender Bericht,
fremde Position oder noch nicht abgeglichene Mengen zeigen unbekannte Werte.

## Abnahme und Betrieb

83 betroffene gepinnte Pythonfälle: tatsächlicher synthetischer
Entry-/Fee-/Margin-/Funding-/Exitflow und dauerhafter Consumer, neue
Projektions-/Budget-/Stoptests einschließlich Anzeigeausfall ohne Einfluss
auf Journal/Workerstatus.47 gepinnte Nodefälle: privater signierter
Dateileser mit Manipulations-/Stale-/Keydrift-/Symlinkfällen, mobile SSR,
Positionenabgleich und bestehende Konto/RSI/Steuerungsregression.
Vollständige Typprüfung und beide finalen Produktionsbuilds grün.

Cockpit und Anzeige-Erweiterung des Workers ausgerollt; sechs andere
Dienste/Images, originale private Hashes/Startfreigabe/Key active1/1/
technisches BTC-Journal8 erhalten. Originaler Strategie-Journalpräfix
unverändert, vollständiger nativer Restore und Runningstatus bestätigt.
TLS200, Control/Account anonym401. Die tatsächliche Cockpit-UID liest und
verifiziert den aktuellen signierten Bericht. Dessen echte Zahlen passieren
den unveränderten gepinnten Browserparser; ausschließlich Kontobindung der
reinen Interopprobe synthetisch.

Tatsächlicher Bericht29.11.2026 19:33:34.034UTC:

| Asset | Menge | Ø Einstieg | Investierte Margin | Gesamtbudget | Nachkaufgrenze |
|---|---:|---:|---:|---:|---:|
| AVAXUSDT |92,7|6,32|292,932|3333,30349287|6,004|
| XRPUSDT |636|0,9203|292,6554|3333,30349287|0,8742|

Beide eine Stufe, RSI-Rearm erfolgt/wartet auf erneuten RSI unter30,
Trailing-Stop noch nicht aktiv. Dies ist ein zeitgestempelter Beleg,
keine Profitentwicklungsaussage. Erste automatische Fillabnahme abgeschlossen;
echte weitere Nachkäufe und Trailing-Ausstiege folgen nur bei Strategiesignalen.

Private Before-/Aktiv-/Imagebelege unter
`infra/local/demo-basket-positions/rollout-*`. Erste Nachprüfung nutzte
fälschlich `revision` statt tatsächlichem Receiptfeld`sequence`; Deployment
war schon erfolgt. Ausschließlich lesend nachgeprüft, kein erneuter
Restart/Deployment/Versand. Alle acht Overlays und die tatsächlichen
Imagepins dieser Belege auf künftigen Deployments erhalten.
