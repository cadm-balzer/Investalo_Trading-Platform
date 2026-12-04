# Interne Durchschnittspreise blockieren native Kaufprüfung

Stand 04.12.2026; PR134/main `61ffdab`, dann PR135/main `36c1741`
verifiziert. PR135 enthält den internen Präzisionsfix; der anschließend
gefundene Fundingblocker folgt in einem separaten PR. Der Nutzer bestätigt
die vollständige LINK-Karte und meldet ausbleibende Einstiege/Nachkäufe
trotz erfüllter RSI-Bedingungen.

## Tatsächlicher Blocker

Der echte Worker bereitet neue Einstiege vor, scheitert jedoch vor dem
Versand mit `invalid_decimal` in `capture_margin_baseline`.
Der vollständige Kontoabgleich prüft auch vorhandene andere Baskets.
LINK hat nach dem bestätigten zweiten Kauf einen intern berechneten
Durchschnitt von `8.73861184210526315789473684210664474`.
Diese 36-stellige Rechenpräzision überschreitet die maximal30
Nachkommastellen des Validators für native HTTP-Zahlen.

Die Vorbereitung8406 für BNB wird deshalb ohne Versand abgebrochen;
Journal8407 enthält die Stornierung der ungesendeten Vorbereitung.
Dieser Fehler kann ebenso den XRP-Nachkauf blockieren.
Der anschließende Status `waiting_for_h1_signal` ist kein Beleg, dass
der vorherige Versandpfad erfolgreich war: Nach Ablauf der ursprünglichen
30-Sekunden-Signalgültigkeit wartet der Worker auf den nächsten H1-Schluss.

## Korrektur

Ein eigener begrenzter Validator behandelt ausschließlich interne
Durchschnittspreise der bestehenden eigenen Positionen. Der Wert bleibt
exakt; maximal48 Ziffern, positiver endlicher Wert bis `1e30` und höchstens
66 Stellen Exponent erlauben die native Eingangspräzision plus36 Stellen
des wirtschaftlichen Rechenkerns. Null ist nur für eine leere
Vorherposition zulässig.

Kauf-/Verkaufsintents und der vollständige Margin-Vorherabgleich verwenden
diesen internen Vertrag. Die kanonische Darstellung bisher gültiger
Intents bleibt bytegleich. Der interne Durchschnitt wird nicht als
Orderparameter an Bitget gesendet. Native Preis-/Mengen-/Marginparameter,
Preisraster, Mengenraster und genaue Positionsvergleiche behalten ihre
unveränderten strengen Grenzen.

Keine Änderung an Strategie, RSI, Budgets, Hebel, Journalformat oder
Freigaben. Abgelaufene H1-Signale werden nicht nachträglich ausgeführt;
unbestätigte Orders bleiben ausschließlich per GET abzugleichen.

## Zweiter Blocker beim XRP-Nachkauf

Nach der ersten Korrektur eröffnet der reguläre H1-Lauf tatsächlich BNB.
XRP bleibt jedoch bei einer Stufe. Die reine Auswertung der echten
Originalkopie zum gespeicherten22:00:28UTC-Stand belegt ausschließlich
`initial_margin_requirement` als Ablehnungsgrund:
292,6554USDT tatsächlich eingesetzte Kaufmargin,291,72438504USDT
verbleibende isolierte Balance und−0,93101496USDT bereits bezahltes
Funding. Die zweite geplante Stufe beträgt366,41379344USDT.

Die native Fillprüfung verwendet bereits das tatsächlich gebundene
Eigenkapital. Die Zulassung verwendet nun dieselbe native Basis und
dieselbe Rundungstoleranz von vier Kontoquanten. Reale Fundingkosten
werden weder aufgefüllt noch aus Kosten, Equity oder Maintenance-/
Liquidationsprüfung entfernt. Fehlendes echtes Kaufkapital bleibt
abgelehnt; ebenso ein tatsächlicher Liquidationsbedarf. Alte Research-
und Paperprofile behalten ihre bisherige isolierte Kapitalprüfung.

## Prüfung

79 gepinnte Pythonfälle und finaler Workerbuild grün.
Regressionen prüfen genaue interne Werte, unverändert abgelehnte
ungültige/native Zahlen, ursprüngliche Intentdigests und unveränderte
native Orderkörper. Ein Integrationstest stellt einen präzisen zweiten
Kauf wieder her und bereitet anschließend einen anderen Coin vor.
Der vollständige native Marginabgleich funktioniert damit; eine echte
Preisabweichung bleibt abgelehnt.

Zusätzlich bestätigt das finale Image einen tatsächlichen vollständigen
Restore einer privaten Originalkopie bis8407. Die ursprünglich gespeicherte
ungesendete BNB-Vorbereitung8406 wird ausschließlich für einen lesenden
Kontoabgleich verwendet. Wallet/Positionen bestätigen LINK152 und XRP636
mit den tatsächlichen nativen Durchschnittspreisen. Keine Freigabe
verbraucht, kein POST und kein zweiter Writer des Originaljournals.
Beleg: `infra/local/demo-owned-average/probe-20261204T215156Z/`.

Zusätzlich67 betroffene Kapital-/Brokerentryfälle in66+final1-Läufen
grün. Der neue Regressionstest bestätigt zugelassenen nativen Nachkauf
bei belegtem Fundingabzug, unveränderte reale Equity-/Cashbelastung,
weiterhin gesperrtes fehlendes Kaufkapital und Liquidationsbedarf.
Ohne die native Eigenschaft bleibt der bisherige Zulassungsvertrag
erhalten. Finaler Workerbuild ebenfalls grün.

Das finale Image stellt die tatsächliche Originalkopie inklusive
BNB-Abschluss vollständig offline wieder her. Die reine ursprüngliche
XRP-Stufe2-Zulassung wechselt damit von abgelehnt zu erlaubt; der echte
Fundingabzug bleibt exakt unverändert. Keine gespeicherte Vorbereitung,
kein nativer Zugriff und keine Ausführung eines historischen Signals.
Vorher-/Nachherbelege unter
`infra/local/demo-owned-average/admission-20261204T220302Z/` und
`infra/local/demo-owned-average/admission-20261204T220454Z/`.

Der gezielte Workerrollout ist abgeschlossen. Frischer signierter Status
vom04.12.2026,21:55UTC bestätigt `running`/`execution_enabled=true`.
LINK152/Stufe2 und XRP636/Stufe1 bleiben vollständig erhalten.
Sieben andere Dienst-/Image-IDs, private Originalhashes, Key1/1,
Control, technisches Journal8 und nativer Journalpräfix unverändert.
Tatsächlicher Cockpit-UID kann die aktuelle HMAC-Projektion lesen;
öffentliches TLS200 und anonyme Konto-/Controlabrufe401 bestätigt.
Private Rolloutbelege unter `infra/local/demo-owned-average/rollout-*`.

Der nächste natürliche H1-Schluss um22:00UTC bestätigt die tatsächliche
Ausführung: BNB1,23 zum Durchschnitt473,12USDT,
290,9688USDT eigene Margin, genau ein Attempt8412 und
bestätigte Settlement `recover_entry`8413. Frischer Status8415 wieder
`running`/Ausführung aktiv. Beleg:
`infra/local/demo-owned-average/observe-20261204T220042Z.json`.

Der zusätzliche Fundingfix ist ebenfalls ausschließlich auf dem Worker
ausgerollt; frischer Stand22:05UTC bestätigt BNB/LINK/XRP unverändert.
Sieben andere Dienste/Images, private Hashes, Key1/1, Control,
technisches8 und der inzwischen um BNB erweiterte Originalpräfix
erhalten. Ein tatsächlicher XRP-Nachkauf bleibt bis zu einem nächsten
frischen H1-Signal ausstehend. Alle acht Overlays und kompatible Decoder
für `recover_entry` und `native_stop_exit` müssen erhalten bleiben.
Nach einer mit dem Fundingfix zugelassenen Vorbereitung muss auch diese
Zulassungslogik beim Replay erhalten bleiben; kein älteres Workerimage
für den erweiterten Originaljournalstand verwenden.
