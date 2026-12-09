# Git-basiertes Ticketboard

Stand 2026-12-07. Dieses Board ist das initiale Task-/Ticketsystem ohne
zusätzliche Tools oder externe Veröffentlichung.

Status: `READY` ausführbar, `IN_PROGRESS` aktiv, `WAITING_DECISION` benötigt
konkrete Nutzerentscheidung, `BLOCKED` benötigt Voraussetzung, `DONE` geprüft,
`ARCHIVED` aus dem Produktumfang genommen.
Ein Ticket wird mit Ergebnis, Prüfbeleg und gegebenenfalls Commit abgeschlossen.
Priorität `P0` ist kritisch, `P1` Kernumfang, `P2` Ausbau.

09.12.2026: IP-014, [Tradingjournal](../trading-journal.md) produktiv mit
Commit `0f40314`. Migration `024` nach geprüfter Sicherung installiert.
API, Demo-Worker und Cockpit einzeln erneuert. Der Demo-Worker meldet
`running`. Zehn native Ausführungen aus dem bestehenden Brokerjournal
entsprechen drei aktiven und zwei abgeschlossenen Baskets. Journalroute
und Zugriffsschutz geprüft. Als Nächstes folgt Bitget Echtgeld vor FTMO.

09.12.2026: IP-008/IP-014, [Account Settings](../user-management.md#account-settings)
mit privatem Profil, Passwort- und E-Mail-Änderung, Passkey-Verwaltung und
Demo-Einstellungen. Der Produktionsrollout benötigt Migration `023`.

07.12.2026: IP-014, Paper-Abschaltung `DONE` mit PR 142 (`e086f1e`).
1.362 Cockpit- und 41 API-/PostgreSQL-Tests, Typprüfung und beide
Produktionsbuilds bestanden. Nur Cockpit und API erneuert. HTTPS,
Paper-Konfiguration 404 und signierter Demo-Workerstatus `running` geprüft.
Historische Paper-Daten und isolierte Prüfungen bleiben verfügbar.
IP-047 und IP-090 sind archiviert. Die Echtgeldintegration folgt mit
getrenntem Konto und eigener Freigabe.

IP-015/IP-016: [Konsistente native Teilfüllungsrundung](
../bitget-demo-native-rounding.md) Implementierung/Deployment `DONE`,
05.12.2026. Gemeinsamer finanzieller Durchschnittsvergleich verhindert
weitere einzelne Fixes an Kauf/Baseline/Funding/Exit/Stop. Native Einheit
bleibt erhalten, zusätzliche Drift höchstens bestehende vier Geldquanten
und immer höchstens ein Preistick. Kein Umschreiben des exakten VWAP.
101 gepinnte Fälle100+final1 inklusive Stufen2–5/Teilfüllungen und
Recovery→Funding→Baseline→Restore, Build/echter Vollrestore grün.
Echte Original-Recovery8429 einmal, kein neuer Attempt, Running8439:
LINK272/drei Käufe/Margin1124,1925USDT/Preisgrenze7,284. BNB1,23/
XRP1641 unverändert. Nur Worker erneuert; sieben andere Dienste/Images/
Originalhashes/Key1/1/Control/technisches8/Journalpräfix erhalten,
TLS200/anonymous401 und frische Karten-Zuordnung für originalen
Cockpit-UID bestätigt. Browserabnahme nach Neuladen `IN_PROGRESS`.

IP-015/IP-016: [Interne Durchschnittspräzision](
../bitget-demo-owned-average.md) Implementierung/Workerdeployment `DONE`,
04.12.2026. Nach PR134 blockiert der36-stellige interne LINK-Durchschnitt
die native Marginprüfung vor neuen Orders. Eigener begrenzter interner
Vertrag erhält Durchschnitt und alte Intentdigests; externe Wire-/Grid-
Validatoren unverändert.79 gepinnte Fälle/Build grün; echter kopierter
Restore plus Originalvorbereitung8406 im lesenden Kontoabgleich bestätigt.
Worker Running/execution true; sieben andere Dienste/Images/private
Hashes/Key1/1/Control/technisches8/Journalpräfix erhalten.
Tatsächliche erste Signalausführung `DONE`: regulärer22:00UTC-H1 eröffnet
BNB1,23@473,12 mit290,9688USDT Margin, einmaliger Attempt8412/
bestätigte Settlement8413. Keine erzwungene Order.
Zusätzlicher XRP-Fundingblocker ebenfalls behoben/ausgerollt: Zulassung
verwendet bereits vereinbarte native Eigenkapitalbasis, Funding bleibt
real belastet.67 betroffene Kapital-/Entryfälle in66+final1-Läufen,
finaler Build und tatsächlicher kopierter Vollrestore mit zulässiger
XRP-Stufe2 grün. Erster tatsächlicher XRP-Nachkauf `IN_PROGRESS`,
nur bei erneutem frischem H1-Signal.

IP-015/IP-016: [Präziser nativer Nachkauf-Abgleich](
../bitget-demo-entry-recovery.md) Implementierung/Deployment `DONE`,03.12.2026.
LINK tatsächlich65+87=152, Orderpreis gerundet, genauer nativer Quote-
Gesamtwert beweist Positionsdurchschnitt. Eigene atomare GET-only-Recovery
mit ursprünglichem Attempt, vollständigen Bills/Wallet/Margin und
nachfolgendem Funding; keine gelockerten Preisvergleiche oder zweiten POSTs.
94 finale gepinnte Fälle/Build grün; tatsächliche Originalkopie inklusive
neuem Ereignis vollständig replayt: zwei LINK-Stufen,664,1345USDT
Eigenkapital, nächste Preisgrenze8,167, keine künstlichen Schutzgründe.
Worker-only ausgerollt: genau eine echte Recovery8268, kein neuer
Orderversuch, Running/execution true8281, sieben andere Dienste/Images/
Control/Key1/1/technisches8/Originalpräfix erhalten. Frische vollständige
LINK-Karte für ursprünglichen Cockpit-UID bestätigt; Browserabnahme
nach Neuladen beim Nutzer.
Gesonderter Backlog: tatsächliche Demo-Market-Ausführung8,597862… gegenüber
Planung8,347 untersuchen; echte Kosten/Overrun verbuchen, Orderart beibehalten.

IP-015/IP-016/IP-017: [Native Demo-Trailing-Sicherung](
../bitget-demo-native-stops.md) Implementierung/Deployment `DONE`,
erste tatsächliche Broker-SL-Abnahme `IN_PROGRESS`,01.12.2026.
Aktivierungspreis/aktueller Kursgewinn sowie GET-bestätigter Positions-SL
mit Modify ohne Cancel/Absenken; dauerhafte Unknown-before-POST-Zustände,
native vollständige Gebühren-/Cash-/Mengenabstimmung, keine Doppelverkäufe.
126 Python-/final9 Native-/48 Nodefälle/Typprüfung/beide Builds grün.
Cockpit+Worker renewed, sechs übrige Dienste/Images/Originalhashes/Key1/1/
technisches8/Journalpräfix erhalten. Echter veralteter AVAX-Ausstieg
behoben und vollständiger regulärer Verkauf92,7@6,602 im Journal924
bestätigt. Worker Running; XRP636 noch nicht geschützt, Aktivierung0,9664.
Native SL-Place/Modify/Ausführung nur bei tatsächlichem Signal abnehmen.

IP-015/IP-016: [Native Basket-Positionsanzeige](
../bitget-demo-basket-positions.md) `DONE`,29.11.2026 ausgerollt:
Margin/frozen Rangebudget/last-fill95%-Preisgrenze/RSI-Rearm/exakter
Kernelstop/geschätzter Nettogewinn mit tatsächlichen Kosten und klarem
Stufenmargin-Prozentbezug. Mobile Karten, eigener frischer signierter
Readonly-Workerbericht über bestehenden authentifizierten Control-GET.
83 Python-/47 Nodefälle/Typprüfung/beide Builds und tatsächlicher
Restore->Browserparser grün. Cockpit+Anzeige-Worker renewed; sechs übrige
Dienste/Images/Originalhashes/Key1/1/technisches8 und Journalpräfix erhalten.
Erste automatische AVAX-/XRP-Fills vom Nutzer und restored Journal bestätigt.
Spätere echte Nachkäufe/Trailing-Ausstiege und originale Kartenabnahme
bleiben `IN_PROGRESS`; keine Signale erzwingen.

IP-015/IP-016: [RSI-Antwortkorrektur](../bitget-demo-h1-signals.md) `DONE`
und Executor-only ausgerollt nach PR130/main`7121439`. Tatsächlich aktiver
H1-Worker unabhängig vom defekten Dashboard-Lesepfad bestätigt. Lokaler
ASGI/mTLS reproduziert503 durch fehlenden Signalzweig im Ergebnisrouter;
eigene strikte öffentliche Signalvalidierung behebt den Fehler.
121 Python-/30 Nodefälle und echte sieben native Coinberichte durch
finales Pythonimage/Browserparser grün. Sieben andere Dienste/Images,
Key1/1/Originalhashes/technisches8 und laufender Journalpräfix erhalten;
TLS200/Read anonym401/private mTLS405. Originale Browserabnahme `IN_PROGRESS`.

IP-015/IP-016: [Operativer H1-Worker](../bitget-demo-h1-worker.md) `DONE`
für autorisierten ersten automatischen Demolauf: Originalcontrol/020/AEAD/
nativer Plan/Margin-/Fundingpolicy/Orderconsumer/H1-Koordination/Heartbeat,
208 gepinnte Fälle inklusive196 Python+12 Node/Typprüfung/Builds grün.
Echte Profile/Warmup300/Runningstatus sowie tatsächlicher Neustart mit
unverändertem Journal13 bestätigt. Acht Overlays, sechs übrige Dienste/
Originalhashes/Key1/1/technisches8 erhalten.
**Erste native Strategie-Fillabnahme `DONE`**29.11.2026: tatsächliche
AVAX-/XRP-Longpositionen und Margin im Restore bestätigt, Nutzer sieht
beide bei Bitget. Spätere Nachkäufe/Trailing-Ausstiege `IN_PROGRESS`;
keine erzwungene Teststrategieorder.

IP-015/IP-016: [Dauerhafte Freigabe/native Startkette](
../bitget-demo-worker-authorization.md) `DONE` als eigener Consumer/
Read-only-020-/AEADbaustein. Originaler Nutzer-Start1 und tatsächlicher
Worker-LOGIN/Native-GET-Abruf bestätigt; genehmigte Strategie-Demo-Ausnahme
am echten Flat-Konto mit9.999,91047862USDT geprüft.151 gepinnte Fälle/build/
Paketquellhashes grün.020 mit Backup installiert; sieben Dienste/Images/
Originalhashes/technisches8 unverändert, keine Order.
**Aktivierung `IN_PROGRESS`**: laufender H1-Worker, operative
Kontrollübergabe/Status und vollständige native Strategiegrid-/Margin-/
Fundingzulassung. Keine weitere Nutzerklärung zur bestätigten Demo-Ausnahme
nötig; keine aktive automatische Ausführung behaupten.

IP-015/IP-016: [Native Startquellen](../bitget-demo-native-start-source.md)
`DONE` lokal nach PR127/main`e28075e`: originale private Trading-Identität/
Actor-/Keyprüfung, feste drei Konto-GETs, unbekannte Sicherheiten ausdrücklich
blockiert; echte H1-Handels-/Markdaten und ursprüngliches Warmupfenster.
13 neue/133 betroffene gepinnte Fälle in132+final35-Läufen; finaler Executor/
vier Pakethashes/Imports grün. Tatsächliche öffentliche14-GET-Probe aus dem
Paket liefert sieben Coins/300 Stundenpaare/4.200 valide native Kerzen.
Keine native Privatkontoabnahme/Order oder Bereitstellung.
**Gesamtintegration `IN_PROGRESS`:** ursprünglicher Strategie-Consumer,
native vollständige Orderzulassung und laufende Handelskoordination.

IP-015/IP-016: [Aktueller Workerstart](../bitget-demo-worker-bootstrap.md)
`DONE` lokal als Bootstraphelper nach PR126/main`69dffe6`.
Aktueller Flat-Kontobeleg/originale Quellenzeit/native Teil-Tagesbasis,
300 Indikatorstunden/24er-Journalcommits/Restore ohne historische
Finanzereignisse.13 neue/295 betroffene gepinnte Fälle in269+26 Läufen,
finaler Executorbuild/fünf Paketquellhashes/Imports grün.
**Operative Integration `IN_PROGRESS`:** nativer Producer, ursprünglicher
Strategie-Consumer und laufende Handelskoordination.

IP-015/IP-016: gemergte Dashboard-Steuerung **live bereitgestellt**:
Cockpit-only, sechs andere Dienste/Images/Key1/1/Originalhashes/technisches
Journal8 unverändert. TLS200/control GET+POST anonym401/private mTLS405.
Sieben Overlays erhalten; originale Browserabnahme noch nicht bestätigt.
Startwunsch bedeutet weiterhin keinen aktiven Demohandel.

IP-015/IP-016: [Dashboard-Steuerung](../bitget-demo-dashboard-control.md)
`DONE` lokal für gespeicherten Start-/Pause-Wunsch nach PR125/main`a2f35c6`.
Coin-Kandidaten/3–7 Basketobergrenze, originale Session/Pilotidentität/aktuelle
Rolle/Keymetadaten, eigene signierte private Datei/CAS/fsync/Readback.
11 neue/41 betroffene gepinnte Nodefälle/volle Typprüfung grün.
Finaler Cockpitbuild/tatsächlicher Next-GET/POST default-off ohne Netz/Mounts
grün; Originalhashes/sieben laufende Dienste/Images/technisches Journal8
unverändert. Eigener Opt-in standardmäßig aus. Keine native Anfrage/
Order/Dienständerung. **Gesamtintegration `IN_PROGRESS`:** Worker,
Strategie-Consumer und native Zulassung. Status lautet „Start angefordert“,
kein aktiver Handel und keine native Orderfreigabe aus gespeicherten Wünschen.

IP-015/IP-016: [Gemeinsamer Order-/Fundingabschluss](../bitget-demo-order-funding-settlement.md)
`DONE` für belegte Source-/Ledger-/Journalfälle nach PR124/main`c25c767`:
Funding anderer Baskets während terminaler Order sowie Funding des vollständig
geschlossenen Baskets. Ein atomarer Originalabschluss, allseitiger Cash-/
Positions-/Billabgleich,20 neue/454 gepinnte Fälle in Gesamtabdeckung grün
(453 breite Regression + finale88), Originalhashes/
sieben laufende Dienste/Images unverändert, technisches Journal8. Finaler
Executorbuild/Paketimport/zehn Quellhashes grün, Versand standardmäßig aus.
**Gesamtintegration bleibt `IN_PROGRESS`:** H1-Worker, dauerhafter ursprünglicher
Start-/Pause-Consumer, native Zulassung und unabhängiger Marginnachweis bei
Käufen/Teilverkauf mit Funding desselben Assets. Keine automatische Demoaktivierung.

IP-015/IP-016: [Native Fundingbuchungen](../bitget-demo-basket-funding.md)
`DONE` als eigener read-only Producer-/Ledger-/Journalbaustein nach
PR123/main`8d78526`: echte Funding-Billbeträge, native Wallet-/Marginzuordnung,
getrennte Brutto-/Nettokosten, atomare Originalfenster und gehashte Bill-IDs,
Restore und anschließender nativer Reduce-only-Abschluss geprüft.
22 neue/434 verschiedene gepinnte Fälle grün in Gesamtabdeckung
(433 breite Regression, finale68-Fall-Gruppe); Originalhashes/sieben laufende
Dienste/Images unverändert, technisches Journal8. Finaler Executorbuild/
Paketimport/elf Quellhashes grün, Versand standardmäßig aus.
**Operative Gesamtintegration `IN_PROGRESS`:** ursprünglicher dauerhafter
Start-/Pause-Consumer, H1-Worker/native Zulassung und gemeinsamer
Funding-/Orderabgleich bei ungeklärtem Versand. Kein aktivierter Demohandel.

IP-015/IP-016: [Native Basket-Ausstiege](../bitget-demo-basket-exits.md)
`DONE` als privater Dispatcher-/Ledger-/Journalbaustein nach PR122/main`eada41c`:
eigene Stoppevidenz und bestätigte Restmenge, Reduce-only-Market/sell, separates
ivx/Exit-Purpose, originale Vorzustands-/Versandmarke, vollständiger native
Cash-/Margin-/Bill-/Positionsabgleich. Terminale Teilfills einmal gebucht,
Restposition erhalten; vollständiger Abschluss setzt nächsten RSI-Zyklus
zurück. Journal`/4` wiederherstellbar/GET-only, keine ältere Adoption.
20 neue/351 verschiedene betroffene gepinnte Pythonfälle und finaler
Executorbuild/Paketimport/sechs Quellhashes grün. Lesender Audit:
Originalhashes und sieben Dienste/Images unverändert, technisches Journal8.
**Operative Gesamtintegration bleibt `IN_PROGRESS`:** Fundingbuchungen, native
Zulassung, ursprünglicher dauerhafter Start-/Pause-Consumer und H1-Worker.
Kein aktivierter automatischer Demo-Handel.

IP-015/IP-016: [Native Stufenmarginquelle](../bitget-demo-basket-margin.md)
`DONE` als private Producer-/Journalanbindung nach PR121/main7f69226:
signierte feste GETs, originale Vorzustands-/Versandmarke auf Platte,
zusätzliche native Margin mit Konto/Positionen/Cash/Gebühren abgeglichen;
Nachkauf/andere Baskets/Teilfill/Neustart/Pagination/Widerruf geprüft.
16 neue/331 verschiedene betroffene Pythonfälle grün in Gesamtabdeckung;
final77 Fälle einschließlich Quellenzeitversatz grün.
Finaler Build/Import/verpackte Quellhashes grün, Versand standardmäßig aus.
Lesender Audit: alle ursprünglichen privaten Hashes und sieben laufenden
Container-/Image-IDs unverändert; technisches Journal8. Keine native Order
oder Serviceänderung.
Operative Gesamtintegration bleibt `IN_PROGRESS`; Worker/Startfreigabe und
native Zulassung sowie Ausstiegs-/Fundingverarbeitung nicht aktiviert.

IP-015/IP-016: [Aktuelle Demo-H1-RSI-Anzeige](../bitget-demo-h1-signals.md)
`DONE` für Implementierung/Rollout: PR120/main97241f9 verifiziert; originale authentifizierte
Read-Anbindung und öffentliche sieben Kandidaten/300 geschlossene Kerzen/
gemeinsame Wilderberechnung, Quellzeitcache, individuelle Unknowns und
RSI-/Schwellen-/Bestätigungsanzeige implementiert.13 neue/87 betroffene
Python und11 neue/40 Nodefälle grün; tatsächlicher keyloser BTC-Abruf gültig.
Typprüfung/beide finale Images/gepackter tatsächlicher7-Asset-Collector
mit Python→TS-Vertrag grün; autorisiertes Deployment2db8a86 abgeschlossen.
Nur Cockpit/Executor erneuert, fünf Dienste/Key1/1/Originaljournal8 und
private Hashes/alle6 Overlays unverändert; TLS200/Signals+Account+5POSTs
anonym401/privates mTLS405. Originale Dashboardabnahme noch offen.
**Automatischer Demo-Start bleibt IN_PROGRESS:** native Margin-/Zulassungs-
quelle, ursprünglicher dauerhafter Start-/Pause-Consumer und kompletter
Worker einschließlich Ausstiegen/Funding noch zu installieren.
Deaktivierter Dashboardstart ist ein wahrheitsgetreuer Status, keine
aktivierte Handelsfunktion. Echtgeld bleibt aus; technisches Journal8 erhalten.

IP-015/IP-016: [Native H1-Basket-Marketanbindung](../bitget-demo-basket-native-orders.md)
`DONE` als privater, standardmäßig deaktivierter Adapter nach PR119/maine6e5b46:
eigene Market-/Approval-/Signaturpakete, Trading-AEAD und Originaljournal,
POST-Markierung vor Versand, ACK ohne Fill, GET-only-Restart.
Native Menge/VWAP/Gebühr und Gesamtpositionsabgleich für Erst-/Nachkauf,
dauerhafte native Order-/Updatebindung im Basketjournal`/2`.
18 neue/263 verschiedene gepinnte Fälle und Executorbuild/Import grün;
Native-/Actor-/Consumer-/Marginports synthetisch. Operative native Producer,
eigene Strategie-Startfreigabe und Worker weiterhin `IN_PROGRESS`.

IP-015/IP-016: [Dauerhaftes H1-Basketjournal](../bitget-demo-basket-journal.md)
`DONE` als Persistenzanbindung nach PR118/mainfa7f922: eigene Header/Commands/Vollrestore,
externer Minimumreceipt, private exklusive IO, PID/Inode/Dateigeneration,
fsync-Versandmarke vor injiziertem Sender und GET-only nach Versuch.
Keine doppelte Ausführung nach ACK-Verlust; verworfene unsent Vorbereitung
verbraucht keine Stufe. Echte Prozesse/Threads/Dateien mit synthetischem
Sender;22 neue/177 verschiedene gepinnte Fälle und82 Subtests grün.
Native Adapter und Dashboard-Start bleiben nächste operative Schritte;
Gesamtintegration weiterhin `IN_PROGRESS`.

IP-015/IP-016: [H1-Basket-Kaufabgleich](../bitget-demo-h1-basket-entries.md)
`DONE` als Domainanbindung nach PR117/main89a511c:
gemeinsame RSI-/Kapitalprüfung, Stufenmargin×2/fester Baskethebel,
fünf tatsächliche Kaufstufen und manuelle sechste. Kumulative Teilfills/
Unknowns bleiben ausstehend; terminale Teilfills zählen einmal, gemeldete
Gebühren/Margin/VWAP werden gebucht. Rastermaxima verkleinern die Staffel
nicht still,6-/8-% bleiben Warnungen.21 neue/155 verschiedene gepinnte Fälle
und69 Subtests grün.
Operative Gesamtanbindung `IN_PROGRESS`: eigenes dauerhaftes Basketjournal/
Restore, nativer H1-/Konto-/Orderadapter und Dashboard-Startfreigabe folgen.
Keine neuen nativen Orders, kein Deployment zur Aktivierung dieses Reducers.

IP-015/IP-016: [Operativer einzelner Markettest](../bitget-demo-market-runtime.md)
`IN_PROGRESS`: PR114/main563d49c verifiziert, Nutzer verlangt tatsächlichen
Demotest. Originale Session-/Actor-/Metadaten-/mTLS-/AEAD-Anbindung für
prepare/submit/observe, persistente Once-only-Registry/Consumer/Journal,
native11-GET-Quelle und aktuelle5s-Prüfung implementiert.
134 Python/72 Node/Typprüfung grün; tatsächliches lokales ASGI/mTLS und
Neustart/ACK-Verlust, private Brokerantworten synthetisch.
Eigene UID10003-Verzeichnisse vorbereitet. Produktionsbuilds/autorisiertes
Deployment, dann originaler Nutzerstart und tatsächlicher Fill-/Positions-
Abgleich stehen an. Keine zusätzliche Freigabefrage zum bereits genehmigten
Testprofil; Originalsession kann nicht durch Chat/Operator erfunden werden.

Rollout199b1fc `DONE`: beide finalen gepinnten Images/Sourcehash, nur
Cockpit/Executor erneuert; fünf Dienste/Key active1/1 erhalten.
TLS200/anonyme Konto-/Vorschau-/drei POSTs401/privates mTLS405 geprüft.
Native Eröffnungsabnahme `DONE`: nach PR116/mainc336f86 Nutzerbericht
und Bitget-Screenshot bestätigt;0,0003BTC/2× isoliert/Ø61.425,7USDT/
Gebühr−0,01105662USDT/Positionsabgleich passt. Journal-Hashkette und
Checkpoint Revision4 geprüft: prepare1/dispatch1/ack1/observation1,
verbrauchter Consent1. Private native Beobachtung completed/2132ms/
HTTP200/00000. Kein zusätzlicher Brokeraufruf im Abnahmeaudit.

IP-015/IP-016: [Abschluss derselben Testposition](../bitget-demo-market-close.md) `DONE`.
Eigener Reduce-only-Marketabschluss implementiert: aktuelle Mengen-/
Einstands-/Profilprüfung und gesonderte Dashboardbestätigung; einmaliger
Versand im bestehenden Journal. Frische Nullposition und Ein-/Ausstiegs-
gebühren/Kontostand werden getrennt abgeglichen. Teilfill/Unknown,
fehlendes ACK-ID, Restore und falsche Menge/Zwecke geprüft.
173 Python-/75 Nodefälle/volle Typprüfung/beide finalen Builds grün.
Eröffnungsjournal tatsächlich unverändert Revision4. Rollout `DONE`:
Cockpit+Executor und notwendige Executor-only-Launcherweiterleitung0ad9681,
sechs Originaloverlays/Key1/1/alle Journaldateihashes erhalten.
TLS/Auth/mTLS geprüft, private Originalimage-/Aktivbelege vorhanden.
PR117 bereit; native Abschlussabnahme `DONE`: Nutzer bestätigt vollständige
Ausführung/Nullposition, tatsächlicher Journalcheckpoint Revision8 mit
genau zwei Versänden/ACKs/Fills, Verbrauch2. Abschluss0,0003BTC/
Ø61.207USDT/Gebühr−0,01101726USDT. Private Beobachtung+Kontolesen
completed/3822ms/200/00000. Lesender Audit ohne zusätzlichen Brokeraufruf.
Operative H1-/Basketanbindung `READY`, Eigenkapital-Kaufstaffel×Hebel
und gestaffelte Nachkäufe/Exits aus bestehendem Kern übernehmen.
Anschließend operativer H1-Demobasketablauf mit tatsächlichen Nachkäufen
und Exits; Gesamtintegration bleibt `IN_PROGRESS`.

Market-Proxy-Fix `DONE`: PR115/main3ae310e verifiziert; Nutzerfehler
tritt vor Executor/Journal auf. Tatsächlicher Next-Listenerorigin ist intern;
beide falschen URL-Originvergleiche korrigiert, Browser-Origin/CSRF und
signierter öffentlicher Origin bleiben verbindlich. Regression vor Fix503,
danach alle drei Phasen und Fremdheader geprüft;73 Nodefälle/Typprüfung/
finaler Build grün. Fix861091d Cockpit-only ausgerollt, sechs Dienste,
Key active1/1 und leeres Testjournal erhalten; TLS/Auth/mTLS geprüft.
PR116/mainc336f86 verifiziert; originaler Dashboard-Aufruf erfolgreich,
native Eröffnungsabnahme siehe oben.

IP-015/IP-016: [Kleiner BTC-Markettest](../bitget-demo-btc-market-test.md)
`DONE` als Vertrag/Admission/Vorschau nach PR113/mainac1246b:
Nutzer genehmigt technische Unknown-Ausnahme und wählt Market.
Eigene Intent-/Consentdomain, native Marketmaximalmenge bleibt unbekannt,
1% Planungspuffer/exakte feste Basismenge, POST ohne price/force,
dauerhafte Outbox/Consumer/AEAD und tatsächliche schlechtere/partielle
Fills beim Restore geprüft.215 Python/27 Node/Typprüfung/beide Builds grün.
Unverändertes gepinntes Node→Python→Consumer→AEAD/Journal-Paket abgenommen;
Broker-ACK synthetisch. Öffentliche native Marketprobe0,0003BTC/
18,38613USDT ohne Keys, native Höchstmenge unbekannt.
Originale11-GET-Marketvorschau im Dashboard, tatsächliches lokales mTLS,
Broker/Actor synthetisch. Operativer Source-/Issueradapter, private
Registry-/Consumerinstallation und echte Submit-/Observe-Route `READY`;
anschließend genehmigten einzelnen virtuellen Test durchführen.
Noch kein Deployment oder tatsächlicher Auftrag. Die frühere
`WAITING_DECISION`-Testprofilfrage ist durch D-151 entschieden.

IP-015/IP-016: [Konkrete BTC-Orderzustimmung](../bitget-demo-btc-order-consent.md)
`DONE` implementiert/geprüft nach PR112/main dc879b3: Original-HTTP/CSRF/
Session/aktuelle Rolle + Metadaten; eigene kurze exakte HMAC-Domain,
Trading-Snapshotvergleich vor Verbrauch/AEAD.197 Python/23 Node/Typprüfung/
Executorbuild und unverändertes tatsächliches Node→Python→Consumer→AEAD/
Outbox-Paket grün; Broker/Actor synthetisch, keine operative Orderroute.
Native Konto-/Registry-/Handlerintegration `READY`.
[Einmaliges enges technisches Testprofil](../bitget-demo-small-test-policy.md)
`DONE` als Nutzerentscheidung in D-151: bekannte fehlende Grant-/Maximalangaben und unbestätigte
Kosten/ältere Scope für den kleinen virtuellen Markettest mit20-USDT-Ziel akzeptieren;
normales Handelssystem bleibt streng. Kein Auftrag.

IP-015/IP-016: [BTC-Testvorschau](../bitget-demo-btc-test-preview.md)
`DONE` implementiert/geprüft: Nutzer bestätigt BTC manuell vorbereitet, PR108 gemergt/
verifiziert. Gezielte BTC-Konfiguration, gesamtes Konto und fünf
Pendingfamilien, aktuelle Demo-Quotes und exakte kleine20-USDT-Vorschau.
167 Python/47 Node/Typprüfung/finale gepinnte Produktionsbuilds grün.
Tatsächliche öffentliche Demo-Marktprobe erfolgreich; PR109/main6d741a3
verifiziert und Rollout nach Nutzerbestätigung `DONE`. Originale Images/
Overlays gesichert, nur zwei Dienste erneuert, fünf andere IDs unverändert,
HTTPS200/anonyme Reads401/mTLS405 und Key1/1 bestätigt.
Originaler privater BTC-Leseabruf `DONE`:11 GETs/4044ms/200/00000,
Nutzer bestätigt sichtbare Vorschau und null Aufträge in fünf Kategorien.
BTC-Profilvorbereitung `DONE`: Nutzer bestätigt12:23:39 isoliert/einseitig/2×,
Profil passt. PR110/maina532e07 verifiziert.
Grant-Quellenabgleich `DONE` implementiert/geprüft: bestätigtes Feld aus
bereits abgefragtem BTC-Konto kann fehlendes Listenfeld ergänzen;
Widerspruch ablehnen, positiv bleibt blockierend, beidseitig fehlend unbekannt.
176 gepinnte Pythonfälle/Executorbuild grün, elf GETs unverändert.
PR111/mainbf5ddbe verifiziert, Grant-Rollout `DONE`: nur Executor erneuert,
sechs andere Dienste unverändert, TLS200/anonyme Reads401/mTLS405/Key1/1.
Originale private Quellenprüfung `DONE`:elf GETs/3952ms/200/00000,
`unconfirmed`; Nutzer bestätigt Grant/native Maximalmenge weiter unbekannt.
Es wurde kein Nullbetrag bestätigt. Native Limit-/Kosten-/ältere
Scopeklärung bleiben Folgeblock.
Native Kostengrundlage/Orderlimit/Pendingscope und tatsächliche einmalige
Orderfreigabe bleiben Folgeblock; keine Orders oder Kontoänderungen.

IP-015/IP-016: [Dauerhafter Orderfreigabe-Verbrauch](../bitget-demo-order-consumer.md)
`DONE` implementiert/geprüft: private create-only Marker mit fsync/readback,
exakte Approval-/Outboxbindung vor AEAD, Konkurrenz/Neustart/Teilmarker sperren
erneuten Verbrauch.185 gepinnte Pythonfälle/Executorbuild grün.
Nutzer wünscht kleine BTC-Demo-Testorder; eigentlicher Issuer/Accountguard/
Registryinstallation/Orderroute sowie native Limit-/Kostenabnahme `READY`.
Kein nativer Versand oder automatische Handelsaktivierung.

IP-015/IP-016: PR106-Rollout `DONE` nach Nutzerfreigabe, nur zwei Dienste
erneuert, fünf andere unverändert, TLS/anonym/private mTLS geprüft, Key1/1 aktiv.
Nutzerretry: native200/00000, zehn GETs/5265ms, serielle5s-Kohorte überschritten.
Fix: höchstens3 parallele Leseworker mit110ms-Zulassung und unveränderten
Credential-/Zeitguards;161 Offlinefälle/Executorbuild grün. Weitere Original-
Antwort:13 GETs/4371ms, belegte native null/null-Leerseite; eigener
Startupadapter erhält Clock/alte Readverträge und alle bisherigen Aufträge.
Weitere15 GETs/5246ms: gemeinsame Queue entfernt Konfiguration/Pending-Barriere.
Fixrollout `DONE`
innerhalb bestehender Freigabe, mTLS405/andere Dienste unverändert.
Vollständiger nativer Originalabruf `DONE`:15 GETs/4551ms/200/00000,
private Abschlussdiagnose ohne Fehler. Browserberichtbestätigung `DONE`:
Cross/Hedge/10× weichen vom vorgesehenen Profil ab.
Unbekannte Sicherheiten als unbekannt statt als tatsächliche Margin gemeldet.
[Privater Orderkern/Testvorschau](../bitget-demo-order-dispatch.md) implementiert;
native Orderautorisierung/Accountguard/Outbox-Einrichtung und echte
Testfreigabe bleiben `READY` als Folgeblock, keine Orderruntime aktiv.

IP-015/IP-016: manuelle [Demo-Startprüfung](../bitget-demo-startup-check.md)
`DONE` implementiert/geprüft: sieben Coin-Konfigurationen und fünf
Auftragsfamilien, begrenzte Pagination, datierter Bericht und Vergleich mit
Nutzer-Startguthaben10k; keine Handelsfreigabe aus leeren API-Seiten.
50 Node/53 Python, Typprüfung/Compose/beide gepinnten Builds grün.
Öffentlicher Rollout/native Prüfung nach
Merge/Freigabe; ältere Auftragsabdeckung, tatsächliche Kosten und
Orderdispatcher/Testvorschau `READY` als Folgeblock.

IP-015: Demo-Konto-Sync implementiert: sichere lesende private Anbindung,
USDT-Futures-Kontowert/freie Margin/UPL/Positionen auf Dashboard und Portfolio,
30s-Aktualisierung und manueller Abruf. Default-off, vorhandener AEAD-Key,
keine Migration oder Orders.60 Node/42 Python, Typprüfung/Compose grün.
Native Vorabprobe vor HTTP gestoppt, da originaler
Registrierungssitzungskontext abgelaufen; erste tatsächliche Anzeige nach
gültiger Anmeldung prüfen. PR104 am20261122 gemergt, Nutzerfreigabe erhalten,
öffentlich ausgerollt: beide Flags aktiv, gesunde Dienste/null Neustarts,
HTTPS200/anonym401/echtes privates mTLS mit falschem MAC403;
Demo-Key weiterhin active/revision1/storage1. Sync-Overlay künftig beibehalten.
[Betrieb](../bitget-demo-account-sync.md).

IP-015: erste tatsächliche Demo-Keyregistrierung `DONE`: aktiver verschlüsselter
Datensatz revision1/storage1 mit passendem completed019-Abschlussbeleg.
Native200/00000 accepted, UID/Parent und coow/cpow/stow passen. Sechs failed-
Belege behalten. Fehlendes Holdings-Recht ergänzt; private native Demo-UID/
Parent nach streng geprüftem Bezug zur bestätigten Konto-UID vor erster
Speicherung korrigiert, Originalbackup erhalten. Nur Executor neu gestartet,
echtes mTLS405/API/Cockpit gesund; keine Orders/DB-Umschreibung/alten Replays.
Nutzer bestätigt Erfolg. Nächster Schritt: native ganze Konto-/Kosten-/Quota-
Abnahme vor Demo-Orders. [Betrieb](../bitget-demo-trading-runtime.md).

IP-009: Admin-SMTP/E-Mail-Bestätigung `DONE` implementiert und nach PR99/
Nutzerfreigabe öffentlich ausgerollt.25 Node/3 Offline-Issuerfälle grün;
TLS200/Admin401/Demo401, gesunde Dienste und private Rolloutbelege geprüft.
2026-11-21 SMTP/Code durch Nutzer abgeschlossen; aktuelle Bestätigung geprüft,
erstes600s-Ticket ausgestellt und SMTP-Handoff bestätigt. Helperstdin korrigiert/
ACK verpflichtend,4 Offlinefälle plus tatsächlicher Node-Proofread grün.
Passkeyregistrierung durch Nutzer bestätigt. [Ablauf](../admin-email-settings.md).

IP-009/IP-015: operative Verdrahtung/Benutzerkonfiguration und genehmigter
öffentlicher Rollout `DONE`; erstes Nutzer-Passkey-Enrollment und erste
tatsächliche Demo-Keyregistrierung abgeschlossen.
81 Node/10 neue Python/37 bestehende
Fälle grün; sieben reale ausstehende Migrationen vollständig zurückrollend
geprüft. Native Demo-Reconciliation/-Orders folgen.
Exakte HBA-Regel/öffentliche Passkey-Origin korrigiert, tatsächliche
HTTPS/API/mTLS-Prüfungen bestanden. [Konkreter Ablauf](../bitget-demo-trading-runtime.md).

IP-009/IP-015: gemeinsamer isolierter Handelskey-Abnahmecheckpoint bestanden:
449 HTTPS/BFF/API/PG/AEAD-/Executorprüfungen,48 gezielte Fälle/57 Unterfälle,
gepackter Node-Treiber typgeprüft. Sitzung/Keys/Provenienz synthetisch.
Separaten operativen Runtime/Identitäten/native Abnahme vor öffentlicher
Freischaltung vorbereiten. [Beleg](../bitget-demo-trading-acceptance.md).

IP-009/IP-015: eigener Handelskey-Dashboard-/BFF-/Private-Identity-/mTLS-
Checkpoint lokal geprüft:352 neue Node/9 neue Python,1388 verschiedene
Fälle plus121 Interopassertions grün. Publicruntime fest aus.
Gemeinsame isolierte Tradingabnahme bestanden; operative Einrichtung/
native Abnahme folgen. [Vertrag](../bitget-demo-trading-dashboard.md).

IP-009/IP-015: eigene Default-off-Handelskey-API und sichere Rechte-/
Metadatenprojektion geprüft:107 neue/427 verschiedene gepinnte Fälle grün.
Eigene BFF-/Browser-/private HTTP-Anbindung ergänzt; operative Einrichtung
und gemeinsame Abnahme folgen. [Abnahme](../bitget-demo-trading-api.md).

IP-009/IP-015: eigener Handels-Passkey-/Consent-/Consume-/Executorcheckpoint
lokal geprüft:67 neue/206 verschiedene gepinnte Fälle grün.
Fixture019 nach Rollbackpreflight;
eigene API ergänzt; BFF-/Browseranbindung und operative Einrichtung folgen.
[Abnahme](../bitget-demo-trading-passkey.md).

IP-009/IP-015: eigener Trading-Store/Provider, gemeinsame Demo-UID-/Kontoslots
und sichere Metadatengrundlage in Fixture018 geprüft:27 neue/212 Fälle grün.
Handels-Proof-/Consent-/Executorpfad in019 ergänzt; Dashboardanbindung folgt.
[Abnahme](../bitget-demo-trading-store.md).

IP-009/IP-015: Demo-Read-Write für Futures/Spot bestätigt. Eigenes natives
Rechte-/Origin-/AEAD-Profil mit50 neuen/160 Fällen/38 Unterfällen geprüft.
Dauerhafter Purpose und Dashboardpfad folgen.
[Vertrag](../bitget-demo-trading-profile.md).

Aktueller IP-009/IP-015-Checkpoint: gemeinsame isolierte HTTPS/BFF/API/PG/
Python-mTLS-Executorabnahme mit Registrierung, tatsächlichem Prozessneustart,
Widerruf und fehlender Erfolgsantwort nach dem Commit. Unabhängige tatsächliche
AEAD-/015-/016-/017-Prüfung; Sitzung und Brokerprovenienz synthetisch.
Operative Installation/native Demo-Key-/Readabnahme bleiben offen.
[Vertrag und Prüfbeleg](../bitget-demo-local-acceptance.md).
Folgecheckpoint: private MAC-gebundene Herkunftsfreigabe und nativer
Registrierungsprüfer mit einem festen signierten Demo-Identitäts-GET.
115 gepinnte Fälle/84 Unterfälle grün, tatsächliche Dateien/AEAD,
synthetische Keys und Brokerantworten. Operative/native Abnahme bleibt offen.
[Registrierungsprüfer](../bitget-demo-native-provisioning.md).
Privater einmaliger TTY-Aufruf für den nächsten tatsächlichen Demo-Keycheck
ergänzt:20 neue/135 gepinnte Fälle/84 Unterfälle, tatsächliches Linux-Terminal,
synthetische Brokerantworten. Reale Metadaten-/Keyeinrichtung bleibt offen.
[Privater Prüfaufruf](../bitget-demo-private-probe.md).

Sichtbarer Demo-Einrichtungseinstieg im Sicherheitsbereich ergänzt.
Laufender öffentlicher Stand enthält die Route noch nicht; echte Eingabe
erfordert zusätzlich operative Anbindung.
[Betriebsstand und nächste Schritte](../bitget-demo-dashboard-setup.md).

| ID | Prio / Phase | Status | Aufgabe | Abhängigkeit / Abnahme |
|---|---|---|---|---|
| IP-001 | P0 / P0 | DONE | Originalauftrag, Skills, Host und Referenzrepos inventarisieren | Vollständig gelesen; read-only Quellenstände in inventory.md |
| IP-002 | P0 / P0 | DONE | grill-me-Interview und gemeinsames Verständnis | Q1–Q31 bestätigt, Nutzer beauftragt Umsetzung |
| IP-003 | P0 / P0 | DONE | Struktur, Konzept und Projektdokumentation | Vollständiger Entwurf; Links/Tickets/Beispiele/Diff geprüft, im Planungsbranch gesichert |
| IP-004 | P0 / P0 | DONE | Git-Containment für Credentialpfad | Ignore + aus Tracking entfernt, lokale Datei erhalten; Resthistory dokumentiert |
| IP-005 | P0 / P0 | WAITING_DECISION | Credentialrotation und Historyremediation koordinieren | Inhalte nicht ausgeben; Rotation falls echte Keys; Rewrite/Force-Push nur explizit |
| IP-006 | P0 / P1 | IN_PROGRESS | Runtimepins und bestätigten Betriebsentwurf konkretisieren | Pins/Locks/Digests und lokaler Lauf geprüft; SMTP/Recovery/Backup/Pilot noch offen |
| IP-007 | P1 / P1 | IN_PROGRESS | Gepinntes Bootstrap und reproduzierbarer privater Start | Fünf Basisdienste plus Researchprofil aufgebaut; unabhängiger Clean-Checkout-Nachweis vor Pilot |
| IP-008 | P0 / P1 | IN_PROGRESS | Auth, Tenants, RBAC und DB-Isolation | [Benutzerverwaltung](../user-management.md) mit Einladungen, Admin-/Member-Gruppen und eigenen Mandanten implementiert. Produktiver MFA-Mailversand, Browserabnahme und Recovery folgen. |
| IP-009 | P0 / P1 | IN_PROGRESS | Credentialverschlüsselung und minimale Serviceidentitäten | AEAD/gebundener Store/privater Normalablauf geprüft. Eigener Demo-AEAD-/SealedProviderkern und dauerhafter Store/DB-Reader/CAS/Audit in Fixture014 vorhanden;31 neue/229 Fälle/204 Subtests grün. Eigene Demo-Passkey-Zweckfreigabe/Assertion-/Consume-/Lockclient in Fixture015 ergänzt. Eigener privater Demo-Executor/atomarer Completionvertrag in Fixture016 ergänzt. Eigene Default-off-Proof-/Consent-API über015 mit52 neuen/163 verschiedenen gepinnten Fällen grün. Eigener privater BFF/WebAuthn/Consent/Signer/mTLStransport geprüft;194 neue/434 verschiedene gepinnte Fälle+111 Interopchecks grün. Eigener Default-off-Metadaten-GET/Fixture017 und aktueller Cockpit-Serveradapter ergänzt;54 neue/348 verschiedene gepinnte Fälle. Eigener geschützter Demo-Browserablauf/Formular/Next-Routen ergänzt;101 neue/881 gesamte gepinnte Cockpitfälle, Typecheck/Build grün. Runtime fest aus. Eigener privater Dateiprovider/Serverfactory mit tatsächlicher Datei-/mTLSprüfung ergänzt;33 neue/914 gesamte Cockpitfälle grün. [Private Identität](../bitget-demo-private-identity.md). Gemeinsame isolierte Abnahme mit438 Prüfungen bestanden; operative/native Abnahme folgt. [Gemeinsame Abnahme](../bitget-demo-local-acceptance.md). [Browserablauf](../bitget-demo-browser-flow.md). [Metadaten](../bitget-demo-metadata-provider.md). [BFF](../bitget-demo-bff-flow.md). [API](../bitget-demo-passkey-api.md). [Executor](../bitget-demo-passkey-executor.md). [Freigabe](../bitget-demo-passkey-purpose.md), [Store](../bitget-demo-credential-store.md) |
| IP-010 | P1 / P2 | IN_PROGRESS | Crypto- und MT5-Strategien vollständig spezifizieren | Sachentscheidungen bestätigt; Regeln dokumentiert, technische Kern-/Broker-/Kausalitätsabnahme folgt |
| IP-011 | P1 / P2 | IN_PROGRESS | Marktdatenimport, Instrumentmetadaten und Snapshots | Strikte H4-Snapshots/CSV/Bitgetpagination und IP-046-Dreijahresfenster BTC/ETH mit reserviertem Jahres-Holdout; Datenrechte und historische Instrumentregeln offen |
| IP-012 | P0 / P2 | IN_PROGRESS | Tradingkern und unabhängige Risk Engine | Crypto-Core: 31 Tests; Offlineworker nutzt denselben Kern; MT5, Broker-/Paper-Riskintegration folgen |
| IP-013 | P1 / P3 | IN_PROGRESS | Kosten-/Fillmodell, reproduzierbare Backtests und kontrolliertes Feintuning | Gefrorene Dreijahresresultate IP-046; Nutzerpriorität2026-11-09: geringe Kontorendite anhand Kapitalnutzung, RSI-Einstiegen, Ausstiegen, Kosten und Benchmark erklären. Danach begrenzte Kandidatenprüfung mit chronologischer Validierung; Regeländerungen separat abstimmen, Auswahl vor unabhängiger Holdoutabnahme einfrieren. [Forschungsplan](../long-history-backtests.md#geplantes-feintuning) |
| IP-014 | P1 / P3 | IN_PROGRESS | Cockpit, Portfolio und Journal | MFA/Portfolio/Journal plus Datasetwahl, tatsächliche Nettoergebnisse und Equitykurven; visuelle Browserabnahme und Paperbedienung folgen |
| IP-015 | P0 / P4 | IN_PROGRESS | Bitget-Anbindung für Paper/Demo | Registry/signierte Readgates, eigener Demo-AEAD-/SealedProviderkern und dauerhafter DB-/Actor-/Epoch-/Readyreader/CAS/Audit in Fixture014 vorhanden;31 neue/229 Fälle/204 Subtests grün. Eigene Demo-Passkey-Zweckfreigabe/Assertion-/Consume-/Lockclient in Fixture015 ergänzt. Eigener privater Demo-Executor/atomarer Completion in Fixture016 ergänzt. Eigene Default-off-Demo-Proof-/Consent-API geprüft,52 neue/163 verschiedene gepinnte Fälle grün. Eigener privater BFF/WebAuthn/Consent/Signer/mTLStransport geprüft;194 neue/434 verschiedene gepinnte Fälle+111 Interopchecks grün. Eigener Default-off-Metadaten-GET/Fixture017 und aktueller Cockpit-Serveradapter ergänzt;54 neue/348 verschiedene gepinnte Fälle. Eigener geschützter Demo-Browserablauf/Formular/Next-Routen ergänzt;101 neue/881 gesamte gepinnte Cockpitfälle, Typecheck/Build grün. Runtime fest aus. Eigener privater Dateiprovider/Serverfactory mit tatsächlicher Datei-/mTLSprüfung ergänzt;33 neue/914 gesamte Cockpitfälle grün. [Private Identität](../bitget-demo-private-identity.md). Gemeinsame isolierte Abnahme mit438 Prüfungen bestanden; operative/native Abnahme folgt. [Gemeinsame Abnahme](../bitget-demo-local-acceptance.md). [Browserablauf](../bitget-demo-browser-flow.md). [Metadaten](../bitget-demo-metadata-provider.md). [BFF](../bitget-demo-bff-flow.md). [API](../bitget-demo-passkey-api.md). [Executor](../bitget-demo-passkey-executor.md). Separate Demo-/spätere Livekeys bestätigt. Erster tatsächlicher BTC-Market-Demoauftrag nach PR116 vollständig ausgeführt und abgeglichen; kontrollierter Abschluss und Strategieausführung folgen. [Freigabe](../bitget-demo-passkey-purpose.md) |
| IP-016 | P0 / P4 | IN_PROGRESS | Outbox, Executionjournal und Reconciliation | Eigene private bounded Outbox/CAS/fsync/Mindestreceipt/Crashrestore und readonly Account-/Pending-/Trigger-/Cash-/Mengencheck unter tatsächlichem Receipt. Unknown/Teilfill/Storno bleiben erhalten;22 neue Accountfälle/92 Gesamtfälle grün. Ursprüngliche shared-root UID-/Kontopfadregistry und bound Wrapper vorhanden;29 neue tatsächliche Registryfälle/121 Gesamtfälle grün. Getrennter registrierter signierter Readtransport geprüft,22 neue/143 Gesamtfälle grün. Tatsächlicher Demo-Provider/native Kontolesen und einmaliger BTC-Markettransport abgenommen; Journalrevision4 mit genau einem Versand/ACK/Fill belegt. Reduce-only-Abschluss, breiter Strategieablauf sowie vollständige Kosten-/Funding-/alte Orderabdeckung bleiben offen. [Outbox](../bitget-demo-outbox.md), [Abgleich](../bitget-demo-account-check.md) |
| IP-017 | P0 / P4 | BLOCKED | Kill-Switch, Schutz und Fachalarmierung | IP-016; neue Exposition, Cancel und Flatten getrennt nachweisen |
| IP-018 | P0 / P4 | BLOCKED | Backup/Restore und Betriebsabnahme | IP-007/016; extern/offline verschlüsselt, Schlüssel getrennt, RPO 24h/RTO 4h, Restore isoliert mit Brokerabgleich |
| IP-019 | P0 / P5 | BLOCKED | Livepilot vorbereiten und Freigabe einholen | IP-013/017/018; vorher vereinbarte Nettonachweise, Konto/Budget/Production konkret |
| IP-020 | P0 / P4 | BLOCKED | MT5-Heimnetzbridge und Legacyportierung im MVP | Ausgehendes HTTPS, Demo-/Gerätebindung; Auth/Risk/Lotsizing/Zeitkausalität, ein Writer/Konto |
| IP-021 | P2 / P7 | BLOCKED | Makro, Kalender und News integrieren | Rechte/Quoten/Provider geklärt; Point-in-time und Datenalter |
| IP-022 | P2 / P7 | BLOCKED | KI-Prüfung von RSI-Signalen im Shadow Mode und Kandidatenpromotion | Q33/IP-013/021/055; Marktphase/Fear & Greed/News/Halving-Kontext, historischer Wissensstand und prospektiver Vergleich. Provider/Datenschutz/Aufrufbudget und Variante festlegen;6%/8% bleiben außerhalb der KI bindend. Hebel/variable Stufen separat validieren |
| IP-023 | P2 / P8 | WAITING_DECISION | Öffentliches Kundenprodukt definieren | Privatpilot; neue Scope-, Rechts-, Lizenz- und Betriebsentscheidung |
| IP-024 | P0 / P3–P4 | IN_PROGRESS | Manuellen Crypto-Paperpuffer und Nutzerinformation umsetzen | Domainvorschau/Bestätigung/Risk implementiert; echte MFA-Schrittbestätigung, UI/Worker/optionale E-Mail folgen |
| IP-025 | P1 / P1–P3 | DONE | Lokales Fundament zur Zwischenabnahme bereitstellen | Gepinnte Builds, 82 automatisierte Tests und 28 reale HTTPS-/MFA-/BFF-Prüfpunkte bestanden; kein fertiger M1-Pilot |
| IP-026 | P1 / P2–P3 | DONE | Lokalen Daten-/Research-/Ergebnisablauf schließen | 540 reale BTC-H4-Kerzen importiert; 132 Tests und 32 reale HTTPS-Prüfpunkte bestanden, einschließlich Offlineworker und Equitykurve |
| IP-027 | P0 / P4 | DONE | Classic-Bitget-Verbindungsplan und isolierten Readkern prüfen | Eigene Nutzerkeys und Classic bestätigt; 24 Offline-Tests plus unabhängiger Review; echte Keyeingabe und Serviceanbindung bleiben IP-009/IP-015 |
| IP-028 | P0 / P1 | DONE | Isolierten Credential-Envelopekern prüfen | 20 AES-GCM-Tests mit gepinnten Wheels, unabhängiger Review und gehärteter Offline-Checkcontainer; echte Keyannahme und persistente Integration bleiben IP-009 |
| IP-029 | P0 / P1 | DONE | Gebundene persistente Credential-Speicherung prüfen | 19 Client +18 echte PG-Tests, vier Provisionierungstests und Rollen-Driftprobe; damals003 nur Fixture-DB, inzwischen001–005 beide DBs; Betriebsprovider/HTTP/MFA bleiben IP-009 |
| IP-030 | P0 / P1–P4 | DONE | Bitget-Prüfung, Triple-Speicherung und einmalige Actionfreigabe verbinden | 120 Tests inkl. 60 echte PG-Fälle bestanden; synthetische Freigaben/Broker, damals004 nur Fixture-DB; HTTP/BFF-MFA und Pilotprovider bleiben IP-009 |
| IP-031 | P0 / P1 | DONE | Geschützte Kontometadaten und vorbereitete Actionzustände prüfen | Additive005, 36 reine +20 PG-Metadatenfälle, 25 Actionzustandsfälle; 40 reale HTTPS-Prüfpunkte einschließlich gesperrtem Step-up und IdP-Faktorfrischebefund |
| IP-032 | P0 / P1 | DONE | Bestätigten zusätzlichen Passkey-Assertionkern prüfen | SimpleWebAuthn14.1.0, 19 echte synthetische Signaturtests, voller Cockpitlauf78/Typecheck/Containerbuild grün; unabhängiger Review, kein aktiver HTTP-Verifier |
| IP-033 | P0 / P1 | IN_PROGRESS | Dauerhafte Passkeyverwaltung und Browser-Schrittflow integrieren | Registry/Enrollment IP-034, Nachweis007 IP-036, synthetischer BFF-Durchlauf IP-037, Vertrag IP-038, Zweckfreigabe008 IP-039, privater Executor IP-040, Cockpitablauf IP-041 und Entwicklungs-HTTPS IP-042 vorhanden; IP-043/044 prüfen den getrennten ASGI-Dienst, IP-045 den isolierten Browsercontroller. Tatsächliche Next-/physische Geräteabnahme, Betriebsschlüssel und öffentliche Aktivierung folgen; BL-020/021/025 |
| IP-034 | P0 / P1 | DONE | Dauerhafte Passkeyregistry und lokales Browser-Enrollment implementieren | Additive006, Einmalticket, FORCE RLS, Counter-/Versions-CAS, terminaler Widerruf/Audit und BFF-Enrollment; 528 Tests und48 HTTPS-Prüfpunkte grün, unabhängige Reviews, keine Actionfreigabe |
| IP-035 | P0 / P1 | DONE | Freigegebene HTTPS-Entwicklungsvorschau aktivieren | Nutzerfreigabe und beide DNS-Namen vorhanden; zwei gültige LE-Zertifikate, zwölf Helpertests und48 öffentliche HTTPS-/MFA-/Backtestprüfpunkte grün. Separate öffentliche Identität im bestehenden Entwicklungstenant; nur Edge80/443, Zertifikate nach Neustart erhalten. BL-026/Pilotabnahme bleiben offen |
| IP-036 | P0 / P1 | DONE | Dauerhaften zielgebundenen Passkey-Aktionsnachweis implementieren | Additive007, Claim vor Kryptoprüfung, Counter-/Versions-CAS und einmalige Vorschau-Bestätigung; 724 Prüfungen grün, unabhängige Reviews. Originale OIDC-Claims erhalten; Browseraktivierung und Credentialausführung bleiben separate Gates |
| IP-037 | P0 / P1 | DONE | Passkey-Prüfseite und vollständigen BFF-Ablauf integrieren | Gated Vorschau/Assertion/Bestätigung, positiver synthetischer BFF-Enrollmentablauf;265 Cockpittests,99 isolierte HTTPS/BFF/PG-Prüfpunkte,8 Vorbereitungstests, Typecheck/Build und Review grün. Öffentliche Aktivierung/physische Geräteabnahme separat; keine Credentialausführung |
| IP-038 | P0 / P1 | DONE | Getrennten Passkey-Credential-Assertionvertrag vorbereiten | Eigener Zweck-/Actor-/Sitzungs-/Ziel-/Bodyvertrag, originale OIDC-Zeit und frische Passkeyzeit getrennt;333 Cockpittests,77 Offline-Onboardingtests auch im gepinnten Container,109 Interopprüfpunkte, Typecheck/Build und Review grün. Dauerhafte Ausgabe/Consume und004-Integration folgen |
| IP-039 | P0 / P1 | DONE | Zweckgebundene Passkey-Credentialfreigabe dauerhaft ausstellen und konsumieren | Additive008 mit explizitem Zweck ab Vorbereitung, Consentreceipt, globalem Einmalverbrauch und separatem finalem Lock; privater Client.271 Credential-/461 API-Workertests und gepinnte Builds bestanden;008 nur Fixture-DB, keine HTTP-/Broker-/Runtimeaktivierung |
| IP-040 | P0 / P1 | DONE | Private Passkeyfreigabe mit Credentialmutation und Abschlussaudit verbinden | Merge389082a in Mainbe13145 verifiziert;008 Consume vor Probe,008 Lock+003 AEADwrite+009 Abschlussaudit gleiche finale TX.356 Credential-/461 API-Workertests und gepinnte Builds bestanden;009 nur Fixture-DB. HTTP, echte Schlüssel und öffentliche Aktivierung bleiben gesondert |
| IP-041 | P0 / P1 | DONE | Privaten Cockpit-Zweckablauf mit API und Credentialexecutor verbinden | Merge3476f74 in Main0fd25b6 verifiziert; standardmäßig deaktivierte008 API-Brücke und injizierter BFF-Ablauf mit ursprünglicher Session, expliziter Credentialzustimmung und exaktem Body.572 API-/385 Cockpittests,299 integrierte Prüfpunkte, Typecheck/Builds/Review grün; Browser-Keyannahme und öffentlicher Betrieb bleiben gesondert |
| IP-042 | P0 / P1 | DONE | Privaten Entwicklungs-HTTPS-Transport zum Credentialexecutor prüfen | Mergecd66c3a in Mainc573ab3 verifiziert; gegenseitiges TLS, eigene BFF-Zertifikatsbindung, unabhängiger Sitzungskontext und unveränderte Bodybytes; ausschließlich synthetische Fixture, 376 Credential-/440 Cockpittests,346 mTLS-Prüfpunkte und gepinnte Builds/Review grün; kein Produktionslauncher oder öffentlicher Keyeingang |
| IP-043 | P0 / P1 | DONE | Synthetischen Credentialdienst mit eigener DB-/Schlüsselidentität starten | Merge94fb73b in Main6300971 verifiziert; getrennte Runtime/Admincontainer, feste Fixture-DB/LOGIN, Startprüfung und synthetische Guard vor008-Verbrauch.401 Credential-/10 Vorbereitungstests,440 tatsächliche Dienstprüfpunkte und gepinnte Builds/Review bestanden; Produktionsserver/Schlüsselbetrieb und Browser-Keyannahme folgen |
| IP-044 | P0 / P1 | DONE | Isolierten Credentialdienst mit gepinntem ASGI-HTTP-Unterbau prüfen | Merge998bb90 in Main9f2a9a5 verifiziert; bestehende Uvicorn-/h11-Pins, mTLS vor Parser, Rawframing und getrennte Verbindungs-/Arbeitsslots.419 Credentialtests/52 Subtests,451 Dienstprüfpunkte und gepinnte Pythonbuilds/Review bestanden; nur synthetischer lokaler Dienst |
| IP-045 | P0 / P1 | DONE | Isolierten Browserablauf für Passkey-Credentialaktionen integrieren | Merge9555624 in Maindcb9feb verifiziert; begrenzte Fortsetzungen, Vorschau/Passkey/ausdrücklicher Consent und privater Seitenspeicher.540 Cockpittests,481 Controller-/HTTPS-/Dienstprüfpunkte,6 tatsächliche gesperrte Next-Routenchecks,460 bestehende Dienstprüfpunkte und gepinnte Builds/Review grün. Next-Betriebsprovider/physische Abnahme und öffentliche Aktivierung bleiben separat |
| IP-046 | P1 / P2–P3 | DONE | Mehrjährige BTC/ETH-Forschung und echte lange Cockpitbacktests bereitstellen | Merge0a0751b in Main073c474 verifiziert; je8766 Quellkerzen,6576 Forschung/2190 reservierter Holdout.66 gepinnte Coretests/33 Subtests,5 Metadatenfälle,572 API-/Workerfälle,je48 reale HTTPS-Prüfpunkte,exakter Replay und null Holdoutjobs; Review grün, keine Migration/Serviceaktivierung |
| IP-047 | P1 / P3–P4 | ARCHIVED | Persistenten Crypto-Paperablauf mit Risk Gate und Journal umsetzen | Paper-Dauerbetrieb entfällt laut Produktentscheidung vom 07.12.2026. Umsetzung und Tests der Einzelbausteine stehen unter IP-048–054. |
| IP-048 | P1 / P3–P4 | DONE | Schrittweisen wiederherstellbaren Paperkern mit Journalvertrag ergänzen | Mainmergeeb62176/dd1903b geprüft;14 neue Runnerfälle,84 gepinnte gezielte Tests/48 Subtests. Frische spätere Quotes, keine doppelten Fills/automatischen manuellen Einstiege. PostgreSQL-Writer und laufender Feed/Cockpit bleiben IP-047 |
| IP-049 | P1 / P3–P4 | DONE | Paperzustand und Journal atomar in PostgreSQL speichern | Mergefe6309a in Maindc60c19 verifiziert; eigene SESSION_USER-Kontobindung, CAS und gemeinsamer Commit/Readback.78 gepinnte Tests/15 Subtests,29 tatsächliche PG-Fälle und Review grün;010 nur Fixture-DB. Feedworker/Cockpit bleiben IP-047 |
| IP-050 | P1 / P3–P4 | DONE | Öffentlichen Spotfeed und begrenzten Paperworker verbinden | Mergee0cfb45 in Main1a805e5 verifiziert; BTC/ETH-H4 plus echte Bid/Ask, persistierte Zyklen82/84/86 und Neustart88.151 Tests/48 Subtests,30 echte PG-Fälle; begrenzte Fixtureabnahme/Review grün. Tageswechsel/Dauerbetrieb und Cockpit bleiben IP-047 |
| IP-051 | P1 / P3–P4 | DONE | Tenantgebundenen Paperstatus und Journal im Cockpit bereitstellen | Mergeaf65c51 in Mainb9d4b41 verifiziert; lesende011/API und default-off Panel.170 gezielte Tests/48 Subtests inkl37 echte PG/API,16 Cockpit-Vertrags-/SSR-Fälle, Typecheck/Build/Review grün.011 nur Fixture; Q32/Tageswechsel/Dauerbetrieb/Anzeigeaktivierung bleiben offen |
| IP-052 | P1 / P3–P4 | DONE | Freigegebene H4-Mitternachtsbasis vor Paperfills speichern | Merge05ea009 in Main5d5c61e verifiziert; Q32 bestätigt. Eigener Tagesinput/Beleg/CAS, RSI unverändert.190 unterschiedliche gezielte Fälle/48 Subtests inkl43 PG/API,17 Cockpitfälle/Typecheck/Review grün.012 nur Fixture; Dauerbetrieb/Anzeigeaktivierung bleiben IP-047/BL-028 |
| IP-053 | P1 / P3–P4 | DONE | Stabile lokale Paperidentität und begrenzten Beobachtungsdienst ergänzen | Mergec1703c1 in Maina996bf2 verifiziert; Fixture-LOGIN/Manifest/Singleton,24h-Zyklusstartbudget/sechs Fehler/Unknowncommit terminal.44 Workerfälle/3 Dateischutztests und echte Drift-/TLS-/Sessionabnahme grün. Feed82/84/86/Neustart88 ohne Fills; lokaler Dienst gesund. Nutzer-/Anzeigeintegration und längerfristiger Betrieb bleiben IP-047/BL-028 |
| IP-054 | P1 / P3–P4 | DONE | Eigenen gespeicherten Paperstand in der Entwicklungsvorschau anzeigen | Merge03fee1e in Mainb0827ba verifiziert; normales012 nach zurückgerolltem Preflight, stabile eigene Paperidentität/ein begrenzter Kurslauf82 ohne Fills.34 Python/5 stdlib/17 Cockpit/29 HTTPS-MFA grün, Builds/Review. Lesende Anzeige aktiv, sensitive Routen503; laufender Previewworker/Betrieb bleiben IP-047/BL-028 |
| IP-055 | P1 / P3 | IN_PROGRESS | Gemeinsamen Multi-Basket-Researchlauf vorbereiten | Q33–35:14 Kandidaten,3–5 feste Slots, Wiederbelegung und6%/8% bestätigt. IP-056–060: Baseline/Allokator/Nachkaufkern/Poolzyklen. Vollständige erweiterte Historien, eingefrorene Kohorten/Benchmark und größerer Nettoleistungslauf offen. [Plan](../multi-basket-ai-plan.md) |
| IP-056 | P1 / P3 | DONE | Gemeinsame deterministische BTC-/ETH-Referenz und Kapitaldiagnose ergänzen | Mainef18d74 enthält9455bfe; separater Offlinekern, atomare H4-Batches/Tagesbasis und passive kostenvergleichbare Referenz.65 gepinnte Fälle/26 Subtests, vier Inputguards und Ergebnisreplay/Review grün. Reale Forschungnet228,72 USDT, zeitgewichtetes Kaufprincipal72,56. Erweiterter Allokator bleibt IP-055. [Vertrag](../portfolio-reference.md) |
| IP-057 | P1 / P3 | DONE | Prüffähigen Offlinevorschlag für größere Slots und Kaufreservierung ergänzen | 698146f in Main3bb0d0c verifiziert; gleiche3–5 Slots, Kostenreserve, gebundene immutable Views/Revision und Kauf-/Cash-/Budget-/Stressdiagnose.85 gepinnte Fälle/65 Subtests,81 Hostfälle und Review grün. Profilentscheidung/Coins und Researchadapter bleiben IP-055. [Vorschlag](../portfolio-allocation.md) |
| IP-058 | P1 / P3 | DONE | Bestätigtes Forschungsprofil mit vorhandener RSI-Nachkaufstaffel verbinden | d31dcf3 in Main1f44b7f verifiziert; eigene Researchversion, vollständige Staffel, Lifetime-Fillkosten und Allokation vor Intent/Dispatch.97 gepinnte Fälle/65 Subtests,93 Hostfälle;12 Adapterfälle nach manueller Fillergänzung erneut grün. Review ohne Blocker; bisher nur synthetische Zyklen, Marktassets/Wiederbelegung/Leistungslauf offen. [Vertrag](../staged-portfolio-research.md) |
| IP-059 | P1 / P3 | DONE | Öffentliche Verfügbarkeit und Instrumentregeln der vorgeschlagenen Coins prüfen | 4f56024 in Main7ec9b41 verifiziert; fünf echte Spot-Metadatenantworten und zehn H4-Kerzen am Forschungsbeginn geprüft, Record/JSON konsistent. ETH-Mindestmenge und damalige Coins-/Wiederbelegungsfragen inzwischen in IP-060/Q35 behandelt; kein vollständiger Dreijahres- oder Leistungsnachweis. [Vorcheck](../portfolio-history-preflight.md) |
| IP-060 | P1 / P3 | DONE | Bestätigten Kandidatenpool und feste Slotwiederbelegung implementieren | Q35:14 Kandidaten,3–5 Slots; eigene Researchversion/Abschlussbelege, normale vollständig abgeglichene Exits geben feste Budgets frei, Risikofälle quarantänisiert. Mindestmenge/gerundete Mindestquote geprüft.114 gepinnte Fälle/65 Subtests,17 neue; Review ohne Blocker.13 Spotmetadaten online, XMR nicht gefunden;20 H4-Proben insgesamt. Vollhistorie/Marktleistung/Paperaktivierung offen. [Vertrag](../candidate-pool-research.md) |
| IP-061 | P1 / P3 | DONE | Realisierte Gewinne in begrenzten Basketetappen einplanen | Q36 bestätigt zuerst Slots bis7, danach höhere neue Budgets. Eigene Offlineversion/Epochen, drei neue abgeglichene Abschlüsse und ein ursprüngliches Vollbudget je Freigabe; Verluste/Kosten/Einmalzuordnung, alte offene Budgets und ursprüngliche6%/8%-Basen geprüft.147 gepinnte Fälle/87 Subtests,143 Hostfälle/Review grün; alte Dreijahresbaseline exakt reproduziert. Erweiterte echte Nettovergleiche bleiben IP-055; keine Runtime-/DB-Aktivierung. [Vertrag](../profit-etapes.md) |
| IP-062 | P1 / P2–P3 | DONE | Bestätigtes Futuresziel und Alternativcoins öffentlich vorprüfen | Q37: isolierte USDT-M-Long-Baskets, echtes Kapital/Marginpuffer, kein Nachschuss anderer Baskets;−50%/6%/8% erhalten, Hebel reduzieren/sperren.20 normal Perpetuals,40 öffentliche Historienabfragen/52 geprüfte frühe Trade-/Markkerzen. AVAX/TRX mit2022-Proben, andere vier Alternativen ohne. JSON/Provenienz/Review geprüft; keine Futuresökonomie oder Aktivierung. [Vertrag](../futures-research.md) |
| IP-063 | P1 / P2–P3 | IN_PROGRESS | Eigene Offline-Futuresökonomie und Hebel-/Marginstressprüfung entwickeln | Ökonomie/Ledger/Pending/Restfillstress und IP-068 kausaler RSI-/Staffel-/Zyklusadapter vorhanden.−50%/6%/8% unverändert.317 gepinnte Fälle/228 Subtests grün. IP-069 historische Fundingquelle/langes Replayprotokoll; genaue Regime-/Budgetregeln und tatsächliche Nettovergleiche offen. [Rechenvertrag](../futures-economics.md) |
| IP-064 | P1 / P2–P3 | DONE | Eigenen Futures-/Preisart-Datenvertrag und begrenzten Historienimport ergänzen | Separate futures-h4-snapshot/1/funding/1; Classic-V2 bounded Import ohne Retry. BTC/ETH je6576 Trade-/Mark-/Indexkerzen,198 öffentliche Pages/39.456 Kerzen, gleiche UTC-Achse/Digests/Hashes belegt.23 neue Fälle,81 gepinnte Fälle/147 Subtests und Review grün. Fundingarchive, weitere Kandidaten/historische Kosten-/Marginregeln BL-030/IP-055; kein Leistungslauf/Holdout/Runtimewechsel. [Datenvertrag](../futures-marketdata.md) |
| IP-065 | P1 / P2–P3 | DONE | Reinen Futures-Ereignisledger für abgeglichene Buchungen ergänzen | Tenant/Plan/Revision/Hashkette;3–7 Slots, brutto Margin/signed Nettostand, Teil-/Vollkäufe/-verkäufe, einmaliges Funding, explizite Tagesbasis. Negativstände/Gaps ohne Stopfantasie, Halts bleiben; Reserveshortfall separat.31 neue Fälle,218 Host-/222 gepinnte Fälle mit157 Subtests grün, Eigenprüfung. Keine Kaufgenehmigung/Global-Fill-Dedupe/Persistenz/Performance;2×-Brokerpuffer-Timing nachweisen. [Vertrag](../futures-event-ledger.md) |
| IP-066 | P1 / P2–P3 | DONE | Futures-Kaufprüfung, Pending-/Teilfillabgleich und Ledger zusammenführen | Begrenzter Offlinewrapper: Tenant/Plan/Revision/Hash, Brutto-/Netto-Kaufprüfung, ein pending Kaufintent, einmalige Fill-IDs und exakte Terminalsummen; unknown niemals Zeitablauf/Retry. Bekannte ungeplante Fills buchen und dauerhaft sperren.28 neue Fälle,246 unterschiedliche Host-/250 gepinnte Fälle/167 Subtests grün. Kein dauerhaftes DB-CAS/Restore/Dispatch; volle Listen sperren, Restfillhülle IP-067. [Vertrag](../futures-pending-research.md) |
| IP-067 | P1 / P2–P3 | DONE | Kausalen Futures-Restfill-/Gapstress vor Replayintegration prüfen | Pure continuation/1: eigener First-fill-Anker, ausschließlich tatsächlich gestellter Nettostand, komplette Gapmarks, vorhandene und volle Restmenge mit freien Costs konservativ decken.31 neue Fälle/45 Zwischenmengen-Preis-Fee-Kombinationen;277 unterschiedliche Host-/281 gepinnte Fälle/219 Subtests grün. Mindestmarginanzeige kein Posting, requires_reconciliation=true/execution=false; keine Persistenz-/First-fill-Timingautorität. [Vertrag](../futures-continuation-stress.md) |
| IP-068 | P1 / P2–P3 | DONE | Bestätigte RSI-/Nachkaufstaffel mit begrenztem Futures-Replay verbinden | Gemeinsamer RSI14/Wilder/Supertrend, native komplette H4-Trade-/Markframes; fünf tatsächliche abgeglichene Stufen-VWAPs, manuelle sechste/Puffer separat. Immutable Intent-/Zyklusbindung, bekannte Latefills buchen/quarantänisieren, keine Stopfillfantasie.36 neue Fälle/313 unterschiedliche Host-/317 gepinnte Fälle/228 Subtests grün. Deklarierte2×-/First-fragment-Marginannahme, kein wirtschaftlich freigegebenes Profil/Nettojob/Dispatch. [Vertrag](../futures-signal-replay.md) |
| IP-069 | P1 / P2–P3 | IN_PROGRESS | Historische Fundingquelle und eingefrorenes langes Futures-Replayprotokoll prüfen | Q38 separater Binancevergleich; native Kohorte/Journal/Wirtschaftsprofil und Marktjobs vorhanden. Budgetkorrekturen IP-079–082 vollständig; IP-083 Diagnose, IP-084 aktuelle Classic-Verträge, IP-085 vollständiger separater Rastervergleich netto+9596,82/DD18,01%. IP-086 feste Hebel vollständig verglichen;2× bestes Netto,5×/10× terminale Slots. Vollständige Classic-Kalibrierung sowie separate Recovery-/kausale Regimekriterien bleiben offen. Geldrundung/historische Regeln unbekannt; unabhängiger Holdout bleibt gesperrt. [Ergebnisse](../futures-current-grid-results-20261113.md) |
| IP-070 | P1 / P3 | DONE | Bestätigten separaten Binancevergleich mit Dreijahresdaten vorbereiten | Q38: eigener Vergleich, Bitget bleibt Handelsziel. BTC/ETH je6576 native H4-Trade/Mark/Index und3288 echte Fundingraten;52 GETs/8 Artefakte/Hashes, null deklarierte8h-Bucketlücken. Originaloffsets bis29ms, je1369 fehlende Settlement-Markpreise sichtbar.28 neue Fälle/130 unterschiedliche gepinnte Marktdatafälle grün. Keine Performance/Holdout/Runtimeänderung; wirtschaftliches Profil/Langlaufjournal IP-069. [Vertrag](../binance-futures-research-data.md) |
| IP-071 | P1 / P3 | DONE | Vollständige Futures-ID-Historien und langes dauerhaftes Replayjournal ergänzen | Eigener Pending/2-Modus mit allen immutable IDs, Journalrestore faltet vollständige Inputs einschließlich Unknownorders/Teilfills/Halts; bestätigter Mindestanker erkennt verlorene ganze Tails.6576 synthetische H4-Schritte/7672 IDs/identischer vollständiger Restore belegt.25 neue Fälle/342 unterschiedliche gepinnte Trading-/Workerfälle grün. Kein Markt-Nettoleistungslauf; wirtschaftliches Profil/Kohorte IP-069. [Vertrag](../futures-long-replay-journal.md) |
| IP-073 | P1 / P3 | DONE | Bestätigten Futures-Kapital-/Liquidationskern separat implementieren | Q41–Q43: Eigenkapitalstaffel/fester Zyklushebel, Warnungen/Stressdiagnosen, eigene Liquidation mit terminalem Beleg und unverbrauchter Reserve.24 neue/295 unterschiedliche gepinnte Fälle; Legacydigests identisch,35 normale Zyklen ohne Gebührenerstattung. Kein RSI-/Broker-/Journalrestore-/Marktjob. [Vertrag](../futures-capital-research.md) |
| IP-074 | P1 / P3 | DONE | Neues Kapitalprofil an RSI und H1-Supertrend anschließen | Geschlossene H4-Einstiege, fünf tatsächliche RSI-Nachkäufe und getrennter H1/H4-Supertrend, native Kohorte/Journal/Wirtschaftsprofil verbunden. IP-078 zehn vollständige Marktjobs/Restores belegt; Modellbremsen IP-079/Historical-Broker-/Holdoutfreigabe bleiben offen. [Ergebnisse](../futures-market-results-20261112.md) |
| IP-075 | P1 / P2–P3 | DONE | Gemeinsame native H1-Futures-/Fundingkohorte ergänzen | Vorab festgelegte BNB/BTC/ETH/SOL/XRP-Quelle2022–2025:263040 H1-Trade-/Markkerzen,16515 Fundingevents,295 öffentliche GETs.15 Datei-/Datasetdigests und identische Preisachsen geprüft;75 zusätzliche native SOL-Abrechnungen und sechs Legacy-H4-Abweichungen erhalten.22 neue/50 unterschiedliche gezielte gepinnte Fälle grün. Kein Nettojob/Holdout. [Quelle](../futures-hourly-history.md) |
| IP-076 | P1 / P3 | DONE | Neues Kapital-/Signalprofil vollständig journalisieren und wiederherstellen | Eigene Genesis/Kette/Anker und größere versionierte ID-Politik ohne Eviction; alte Module unverändert.23 neue/99 unterschiedliche gezielte gepinnte Fälle grün.1200 synthetische Fünf-Coin-Stunden/6000 Commands/6050 IDs identisch restauriert;100005 IDs vollständig geprüft. Kosten/Fundingnominal-/Margin-/Intrabarprofil und tatsächlicher Nettojob bleiben IP-074/IP-069. [Wiederanlauf](../futures-capital-journal.md) |
| IP-077 | P1 / P3 | DONE | Wirtschaftsprofil und native gleichzeitige Fundingverarbeitung einfrieren | Zehn vorab erklärte Fälle/fünf native Slots; Preise/Fundingzeiten nicht verschoben. valued_hour vor Tagesbasis und atomare Fundingbatches inkl Journalrestore.263040 Preise/16515 Fundingevents/15 Hashbindungen für alle Profile geprüft;10937 volle Stunden/6920 ausdrücklich approximierte Marks.27 neue/56 unterschiedliche gezielte gepinnte Fälle grün. Vollständiger Marktjob folgt IP-074/IP-069; keine Rendite/Holdout/Runtimeaktivierung. [Profil](../futures-economic-profile.md) |
| IP-078 | P1 / P3 | DONE | Alle eingefrorenen Futures-Varianten auf nativer Dreijahreskohorte netto replayen | Zehn vollständige native Marktjobs/Restores,451193 Commands/40 Artefakthashes belegt.115 gezielte gepinnte Fälle/166 Subtests grün; byteidentische Hashbeschleunigung. H1 Basis2×/5×/10× netto+687,70/+1670,50/−625,65 USDT; H4−7,28/−213,35/−725,44. Brutto-Funding/Leerslotreservierung verursachen Stillstand; keine wirtschaftliche Freigabe, nächste Korrektur IP-079. [Ergebnisse](../futures-market-results-20261112.md) |
| IP-079 | P1 / P3 | DONE | Eigene Cashkosten und aktive Rangebindung im nächsten Futures-Forschungsprofil korrigieren | PR49 gemerged, main0c0c7ce verifiziert. Alle zehn korrigierten Jobs/Restores vollständig,666180 Commands/40 Artefakthashes.2× H1/H4+2507,71/+2410,79 USDT;5×/Stress teils echte Kostenbudgethaltes,10× fünf terminale Liquidationen.160 gezielte gepinnte Fälle/101 Subtests grün; keine wirtschaftliche Freigabe. [Vollständige Ergebnisse](../futures-cash-results-20261112.md) |
| IP-080 | P1 / P3 | DONE | H1-RSI-Einstiege im korrigierten nativen Futures-Profil gegen H4 prüfen | Separate Identität/vorab eingefrorenes Protokoll,85 gepinnte Fälle/57 Subtests grün. Nativer voller Restore:46212 Commands/vier Hashes, netto+2643,89/DD17,62%,43 Abschlüsse/keine Liquidationen, sieben volle Fünfstufen-Baskets. Konto stoppt2023-01-16 wegen2,30 USDT Kostenreserveüberschreitung beim profitablen BTC-Exit; kein durchgehender Dreijahreshandel. Keine Livefreigabe. [Ergebnisse und Auslöser](../futures-h1-entry-results-20261112.md) |
| IP-081 | P1 / P3 | DONE | Bestätigte eigene Gewinnfinanzierung bei vollständig profitablem Basketabschluss vergleichen | Q44/separate realized-cash/3-Policy:174 gepinnte Fälle/103 Subtests grün. Voller nativer Restore64277 Commands/vier Artefakte/acht Implementationshashes. Netto+3928,28/DD17,62%,98 Abschlüsse/keine Liquidationen,13 volle Fünfstufen-Baskets. Handel endet2023-10-02 durch weiterhin verbindliches offenes XRP-Fundingbudget (+0,139 USDT über Reserve). Keine Ausnahme für andere/unrealisierte Gewinne oder Haltlöschung. [Ergebnisse](../futures-realized-cost-results-20261112.md) |
| IP-082 | P1 / P3 | DONE | Festes eigenes Basketbudget von zusätzlichem Fundingquotenhalt trennen | Q45/separate reserved-cash/4: nur Walletgebühren/Restoration gegen Barreserve; Funding isoliert/netto. Reguläre Restkauf-/Ausstiegsgebührenbacking, alle sechs Kapitalbeträge unverändert. 183 gepinnte Fälle/108 Subtests; nativer Vollrestore109440 Commands/vier Artefakte/acht Start-End-Hashes. Netto+9579,93/DD17,62%,269 Abschlüsse/24 volle Fünfstufen-Baskets, keine Liquidationen/Kontohaltes; letzter Einstieg2025-07-29.29 deklarierte Margin-/32 Preisgrenzenablehnungen separat. [Ergebnisse](../futures-reserved-budget-results-20261113.md) |
| IP-083 | P1 / P3 | DONE | Verbleibende deklarierte Margin- und Preisgrenzen aus nativen Inputs diagnostizieren | Read-only Vollrestore109440 Commands/530 Käufe/581 Kandidaten, vier Originalartefakte/zehn Start-End-Hashes; neun gepinnte Fälle/zehn Subtests.51 Ablehnungsversuche/34 Zyklusstufen,33 später ausgeführt.19 reine XRP-Marginablehnungen sind Rundungsreste unter1E−8 trotz eigener Restorationkapazität;32 Preisgrenzen deklarierte Guards, keine belegten Brokerablehnungen. Keine wirtschaftliche Regeländerung oder neue Performance. [Ergebnisse](../futures-admission-results-20261113.md) |
| IP-084 | P1 / P2–P3 | DONE | Aktuelle Classic-Brokerregeln erfassen und Rundungsdiagnose am Mengenraster prüfen | Ein unsigned GET/fünf hashgebundene Bitget-Verträge;16 gezielte gepinnte Fälle/20 Subtests.51 statische Proben,19 reine XRP-Marginreste durch Mengenfloor unter alter Formel gedeckt. USDT-Geldrundung/historische Regeln unbekannt; kein Preisraster-/Brokeracceptance-/PNL-Nachweis. Zehn Referenzmodule identisch; keine neue Performance/Runtimeänderung. [Kalibrierung](../futures-broker-calibration.md) |
| IP-085 | P1 / P3 | DONE | Separaten rastergerechten Futures-Forschungsvergleich auswerten | Eigene current-grid/5-Policy/vorab eingefrorenes Protokoll; aktuelle Bitget-Raster auf nativen Binance-Daten. Volle Eigenkapitalstaffel/Cash-/Margin-/Preisguards und Gebühren erhalten.13 neue/122 gezielte gepinnte Fälle/88 Subtests; kompletter nativer Restore108427 Commands/vier Artefakte/elf Start-End-Hashes. Netto+9596,82/DD18,01%,273 Abschlüsse/keine Liquidationen oder Kontohaltes;536 Käufe und273 Exits auf Raster.29 Marginablehnungen entfallen,28 alte Preisguards bleiben. Vollständige Classic-Orderfreeze-Mapping separat; keine historische Brokerabnahme. [Ergebnisse](../futures-current-grid-results-20261113.md) |
| IP-086 | P1 / P3 | DONE | Gewünschte feste2×/5×/10×-Baskethebel auf gleicher Rasterökonomie vergleichen | Vorabprotokoll/eigene Auswahl/Digestbindung, alte2×-Identität/Referenz erhalten. Zwei volle native Restores130889 Commands/acht Artefakte/elf Start-End-Hashes;252 neue Käufe/126 normale Exits/neun Liquidationen auf Raster/festem Hebel geprüft.2×+95,97%/DD18,01%/keine Liquidationen;5×+64,34%/DD29,44%/vier Liquidationen;10×−11,52%/DD18,15%/alle fünf Slots bis Oktober2022 terminal. Sechs neue/35 gepinnte Fälle/58 Subtests grün. Recovery/kausales Regime/Classic-Kalibrierung separat. [Ergebnisse](../futures-grid-leverage-results-20261113.md) |

| IP-087 | P1 / P3 | DONE | Feste3×/4× mit unverändertem2×/5×/10×-Vergleich ergänzen | 209512 volle Journalcommands/acht Artefakte/13 Abschluss- und11 ursprüngliche Implementationshashes.3×+85,23%/DD23,54%/zwei Liquidationen;4×+94,64%/DD29,65%/drei Liquidationen.2× bleibt beste Referenz. Unterbrochener4×-Restore nur lesend abgeschlossen, kein wiederholter Marktjob; fehlende Admissioncounter nicht erfunden. [Ergebnisse](../futures-moderate-results-20261113.md) |
| IP-088 | P1 / P2–P3 | IN_PROGRESS | Manuelle Liquidationsfreigabe und Dashboard-Blocker gemäß Q46 | Eigene gebuchte Paperliquidation/volles neues Cashbudget/Ziel-RSIreset mit additivem Journal-CAS/fsync/Vollrestore, Quellenbasis und Peerreserven erhalten. Optionale gemeinsame Status/3-Publikation, create-only private Allocation-/Journalregistry und normaler scoped GET-/POST-APIexecutor verbinden vorhandene Default-off-Startseiten-/Portfolio-/BFF-Komponenten. Sieben neue Domain-/neun tatsächliche PG/API-Fälle;172 gepinnte Regression/96 Subtests und575 Cockpitfälle/Typecheck grün. 42 echte lokale HTTPS/PG/SSR-Prüfungen mit ausdrücklich synthetischer Quelle bestanden; manuelle APIrevision12 im nächsten laufenden bounded Zyklus13 voll restauriert, Verluste/Cash/Peers erhalten. Final21 Fälle/7 Subtests und575 Cockpitfälle/Typecheck grün. Writerfreigabe zwischen Zyklen umgesetzt; große Journale/Dauerbetrieb benötigen Betriebsabnahme, echter Demoabgleich folgt separat IP-015/016. [Vertrag](../futures-manual-recovery.md) |
| IP-089 | P1 / P2 | DONE | Q47: eigene Futures-Paper-Basketobergrenze speichern und Kapitalempfehlung vorbereiten |3–7, Owner/Trader, eigener Revision-/Auditcommit, konkurrierende Tabs/Unknown-Response-Abgleich.28 neue/56 gezielte gepinnte Fälle/18 Subtests, neun Cockpitfälle, Typecheck/Build grün. Default-off API/BFF/Portfolio;013 nur Fixture nach Rollbackvorprüfung. Reiner cash-/reserve-/feste Budgetetappen-/kandidatengebundener Kapazitätsvorschlag; echte Futuresdatenanbindung bleibt IP-090. [Vertrag](../futures-paper-settings.md) |
| IP-090 | P1 / P2 | ARCHIVED | Dauerhaften eigenen Futures-Paperbetrieb mit2× und Cockpitstatus verbinden | Kandidatenpool/anfangs3–5 volle Ranges, H1-RSI/fünf Käufe/manuelle Reserve/H1-Schutz/Funding/Liquidationsverlust, fsync-Journal/CAS/Restore und eingespeister Worker implementiert.139 ursprüngliche gepinnte Fälle/76 Subtests. Aktueller Classic-Collector/Quellenübergabe:15 neue/111 gezielte gepinnte Fälle/100 Subtests; echte25-GET/58h-Probe mit580 Kerzen/fünf Quotes/40 Fundingereignissen und Quellenreceipt grün. Offene Baskets stoppen vor unbewertetem Funding. Q48: eigene RSI-/Positions-/Nachkaufanzeige mit H1-Check/scoped API/15s-Refresh implementiert; neun neue Domain-/vier tatsächliche PG+HTTP-/sechs Cockpitfälle,76 verschiedene gezielte gepinnte Fälle/34 Subtests und32 Cockpitfälle grün. Beide Opt-ins bleiben aus. Funding-only-Journal/Worker/Quellenfortsetzung mit injizierten exakten Settlementmarks:18 neue/93 gezielte gepinnte Fälle/57 Subtests grün; echte Quoteuhr und alte Journalidentität erhalten. Native Funding-/Mark-Minutenquelle und geschützter Collector real geprüft: zehn GETs/fünf Rates/fünf Minuten; zehn neue/103 gezielte gepinnte Fälle/82 Subtests grün. Q49 bestätigt: eigener Minuten-Open-Modell-/Journalvertrag mit vollständiger OHLC-/Quellen-/Wissenszeitbindung und nativer Quellenfortsetzung; zwölf neue/115 gezielte gepinnte Fälle/96 Subtests grün, alte exakte Goldenidentität erhalten. Kein exakter Broker-Settlementkurs und keine Verlängerung des30s-RSI-Fensters. Dauerhafte kompakte Workerpublikation nach Journalcommit und optionaler privater normaler API-Dateireader implementiert: zehn neue Domain/Dateisystem- und drei tatsächliche PG/HTTP-Fälle,128 gezielte gepinnte Fälle/105 Subtests grün; Frische pro Abruf, Unknown-write stoppt und erfordert Minimumreceipt-Vollrestore vor Reparatur. Archivierter Quellenworker mit drei additiven journalgebundenen Quellenbefehlen, Fundingcursor und begrenztem explizitem Launcher für vorhandene eigene UUID-/Genesisjournale implementiert: zwölf neue/140 gezielte gepinnte Fälle/109 Subtests grün; voller nativer Offline-Archiv-/Journalrestore, frische Quotes nach Funding, keine doppelte Buchung. Eigene explizite private Konto-/Kapital-/Genesisbereitstellung und013-Workeradapter implementiert: readonly Runtime-LOGIN/RLS, aktuelle Rolle/Epoche/ready-Prüfung vor Commits, tatsächliche letzte Settingsrevision ohne erfundene Zwischenwerte, unveränderte offene Budgets, gebundener begrenzter CLI-Init/Restart.22 neue/neun Domain- und13 echte PG-Fälle;161 Gesamtrun/114 Subtests sowie final22 Fälle/fünf Subtests grün,162 verschiedene Fälle insgesamt. Konkretes privates10k/3-Ranges/5-Kandidaten/2×-Laufprofil und echte native lokale HTTPS/BFF/API/PG/Next-SSR-Abnahme grün:43 Prüfungen, Settings5→3/CLI-Vollrestore/gleiches Kapital/Stale/Pause, Journal2→4/kein Entry oder Exit; erster Adressfehler ohne Receipt erhalten. Drei neue/44 gezielte gepinnte Fälle/15 Subtests und Cockpitbuild grün. [Lokale Abnahme](../futures-local-cockpit-acceptance.md). Eigene bestätigte Kapitalempfehlung mit aktuellen nativen Mindestorders und vollständigen offenen Reserven implementiert: gemeinsame atomare Statuspublikation/2 (/1 kompatibel), scoped APIfrische/Settings-Pending und konkrete Portfolioanzeige. Zehn neue/89 gezielte gepinnte Fälle/18 Subtests sowie574 Cockpitfälle/Typecheck/gepinnter Build grün. Drei finanzierte Ranges bleiben trotz Obergrenze7 maximal drei; keine neue finanzielle Sperre. Native lokale60-Punkt-Abnahme mit Empfehlung3/funded3/eligible5 und Journal2→4 grün; keine Entries/Closures im kurzen Lauf, Prüfdienste gestoppt. [Kapitalempfehlung](../futures-paper-capacity.md). Q36 jetzt als eigene profit/2-Paperpolicy mit echten Abschluss-/Netto-/Cash-/Equitypräfixen, once-only Journal-CAS/Vollrestore und gebundenem Kontoworker umgesetzt: Plätze bis7, dann nur zukünftiges Volumen; alte offene Budgets und verschobene Erhöhungen bleiben reserviert. Zwölf neue Fälle;224 breiter gepinnter Lauf/118 Subtests, final37 gezielte Fälle/11 Subtests sowie sechs Cockpit-/SSR-Fälle/Typecheck grün. Tatsächlicher PG-/APIreader empfiehlt4 nach bestätigter synthetischer Etappe. [Gewinnetappen](../futures-paper-profit-epochs.md). Echter Sieben-Coin-Pool mit LINK/AVAX,35-/14-GET-Archiv/Genesisprofil und normaler PG-/API-Anbindung umgesetzt:178 gepinnte Regression/130 Subtests,43 fokussierte/42 und final7 neue/7 Subtests grün. Native86-GET-Abnahme/22h-Warmup/full restore/Status7/eligible7/funded3, null Entries/Closures; keine Performanceaussage. [Sieben Kandidaten](../futures-seven-candidates.md). IP-088-Recovery folgt; danach Bitget-Demo. [Kontobindung](../futures-paper-account-binding.md). [Quellenworker](../futures-paper-source-worker.md). Keine Live-/Public-/AI-Freigabe. [Kern](../futures-paper-runtime.md), [Feed](../futures-paper-feed.md), [Assetanzeige](../futures-paper-assets.md) |

## Abschlussbelege

IP-058:97 unterschiedliche gezielte gepinnte Fälle/65 Subtests (93 Trading/
Paper, vier Worker) und93 Hostfälle grün. Zwölf neue Adapterfälle anschließend
auf Host und gepinnt nochmals mit tatsächlichem manuellem Fill/Ledger geprüft.
Unabhängiger fokussierter Review ohne Blocker. Alle fünf regulären Stufen
senken im kontrollierten Test mit vorhandenem synthetischem Gewinn den
Durchschnitt; konkurrierende Reservierungen können Nachkauf sperren.
Keine neue Rendite-/Holdout-/Browser-/Brokerabnahme oder Runtimeänderung.

IP-057:85 gezielte gepinnte Fälle/65 Subtests (81 Trading/Paper, vier Worker),
81 Hostfälle und unabhängiger gezielter Abschlussreview ohne Blocker.
20 neue Allokationsfälle einschließlich Reviewkorrekturen; keine DB-/Broker-/
Holdout-/Runtimeänderung. Größeres Profil vor Integration ausdrücklich erfragt;
vorhandene gefrorene Baseline-/Leistungsbelege bleiben unverändert.

IP-056:65 gezielte gepinnte Fälle/26 Subtests (61 Trading/Paper und vier
Worker-Compute), vier Host-Inputguards; 16 neue Batch-/Portfoliotests und
vier neue Protokollguards. Reale Forschungsreplays exakt gegen gespeicherte
Netto-/Kapital-/Benchmarkkennzahlen und Digests. Abschlussreview ohne Blocker,
Syntax/JSON/Dokumentlinks/Diff geprüft. Kein DB-/Holdout-/Brokerzugriff oder
öffentlicher Containerwechsel; ursprüngliche gefrorene Jobs unverändert.

IP-054:34 gepinnte gezielte Pythonfälle, fünf stdlib-Provisionierungsfälle,
17 Cockpit-Vertrags-/SSR-Fälle, gepinnte Builds/Review und29 echte HTTPS-/OIDC-/
MFA-/BFF-Prüfpunkte bestanden.008–012 vollständig zurückgerollt mit eigenen/
fremden/revokten/alten Epoch-/OIDC-Kontexten; danach atomar normal angewendet,
beide012-Hashes bestätigt. Neue feste eigene Kontobindung, vier Driftprobes
zurückgerollt, TLS/Fixture-/Tabellensperre und Readback geprüft. Reale Revision82
ohne Fills; eigener Stand auf Übersicht/Portfolio/Journal sichtbar. Nur API/
Cockpit neu erstellt; andere Dienste/Fixtureruntime gesund, sensitive Flags
und Routen gesperrt. Kein dauerhafter Previewworker/Profitabilitätsbeleg.
[Bedienung und Rückfall](../paper-preview-integration.md).

IP-053:44 gezielte gepinnte Runtime-/Workerfälle und drei stdlib-Dateischutztests
bestanden. Wiederholte Provisionierung erhält IDs/Dateien/Zeilenzahlen; vier echte
Driftprobes zurückgerollt. Eigener TLS-LOGIN, Doppelstart, Sessionverlust/-freigabe,
normale DB verweigert und Readback geprüft. Feed82/84/86, neuer Prozess88 ohne
Fills; gleicher RSI/Q32-Kern. Lokaler Dienst gesund, Doppelprozess abgewiesen,
Neustart nach100 fortgesetzt102+. Scoped Review ohne Blocker. Keine neue
Dependency/Migration/Build, normal007/Fixture012/Ledger bestätigt; öffentliche
Dienste unverändert/gesund/TLS200. Max24h für neue Zyklusstarts, restart:no.
[Bedienung/Grenzen](../paper-development-runtime.md).

IP-052: Q32 ausdrücklich bestätigt; H4-Modellbasis vor Quotes/Verkäufen
gespeichert, RSI-Zustand/6%/8%/gelatchte Halts unverändert.
190 unterschiedliche Python-/PG-Fälle/48 Subtests grün (43 tatsächliche PG/API);
Vollauf189 grün, fehlerhafte OHLC-Testdaten korrigiert und betroffener
Neustart-/CLI-Lauf3 grün.17 Cockpit-Vertrags-/SSR-Fälle, Typecheck und gepinnter
Cockpitbuild grün. Normal007/Fixture012/alle Ledgerprüfsummen bestätigt;
öffentliche Dienste unverändert/gesund, Cockpit TLS200.
012 nach vollständig zurückgerolltem tatsächlichem Writer-/Replaypreflight
und unabhängigem Review nur Fixture angewendet. Keine neuen Dependencies,
keine normale Migration oder öffentliche Aktivierung. Dauerbetrieb bleibt
bis Betriebsabnahme begrenzt. [Vertrag](../paper-midnight-basis.md).

IP-051:170 gepinnte gezielte Tests/48 Subtests, davon37 tatsächliche
PostgreSQL-/API-Fälle;16 Cockpit-Vertrags-/SSR-Paneltests, Typecheck und
gepinnter Cockpitbuild bestanden. Eigener/fremder Tenant, entzogene
Mitgliedschaft, Replay und fehlender Kontext geprüft; Runtime ohne
Tabellen-/Writerrechte. Review ohne Blocker.011 nach vollständig
zurückgerolltem Preflight ausschließlich Fixture-DB; normal007/Fixture011
und sämtliche Ledgerprüfsummen verifiziert. Keine neuen Dependencies;
keine breite Credential-/HTTP-Wiederholung. Öffentliche Container
unverändert/gesund, Cockpit TLS200. Beide Anzeigeflags ausgeschaltet.
Q32 zur Preisbasis der Mitternachtsbewertung offen; Risikoregeln unverändert.
[Vertrag und verbleibende Gates](../paper-status-readmodel.md).

IP-050:151 gepinnte Tests/48 Subtests,30 echte PostgreSQL-Fälle bestanden.
Öffentlicher Feedcheck je40 geschlossene H4 und frische echte Quotes.
Isolierter Worker committed drei Zyklen82/84/86, Prozessneustart88;
keine historischen Fills. Synthetischer Signal-/Fill-/Restartfall über
Feedparser/SQL erzeugt genau einen Fill. Review grün für begrenzte Abnahme.
CLI sperrt Dauerbetrieb bis sichere Tagesbaseline geklärt ist.
Keine Migration/Build/Dependency, normal007/Fixture010 unverändert.
Alle Einmalcontainer beendet, bestehende Dienste/Cockpit TLS200.
[Vertrag und verbleibende Betriebsgates](../paper-market-worker.md).

IP-049:78 gezielte gepinnte Tests/15 Subtests bestanden, davon29 tatsächliche
PostgreSQL-Fälle. Konkurrenz, atomarer Rollback, verlorene Commitantwort und
Restart mit genau einem simulierten Fill geprüft; Review ohne Blocker.
010 nach vollständig zurückgerolltem Preflight nur Fixture-DB angewendet:
normal007/Fixture010 und sämtliche Ledgerprüfsummen geprüft.
HBA nur um Fixture-TLS/SCRAM ergänzt und PostgreSQL-Konfiguration neu geladen.
Öffentliche Dienste nicht neu erstellt, Cockpit TLS/HTTP200. Keine neue
Dependency/Build oder breite HTTP-/Credentialregression.
[Vertrag und nächste Feed-/Cockpitintegration](../paper-postgres-store.md).

IP-048:84 gezielte gepinnte Trading-/Marktdata-/Workerberechnungstests mit
48 Subtests bestanden. Paper-Snapshot-Restore und Journaleintrag geprüft;
PostgreSQL-Writer/Feed/Cockpit bleiben IP-047. Kein neuer Dienst/DB-Grant/
Migration oder Imagebuild; kein breiter Auth-/Credential-Regressionslauf.
[Vertrag und genaue Grenzen](../paper-runner.md).

IP-046: je drei Jahre BTC/ETH-H4 im echten Cockpit-/Workerpfad und ein
separat reserviertes Jahr.66 gepinnte Coretests/33 Subtests, fünf Metadaten-
Fixturetests,572 API-/Workerfälle und je48 tatsächliche HTTPS-Prüfpunkte grün.
Deterministischer Replay reproduziert beide repräsentativen Nettowerte exakt;
Read-only-Audit bestätigt null Holdoutjobs/keinen importierten Vollquellensatz.
Review ohne Blocker. Keine Migration/öffentliche Dienstneuerstellung;
normal007/Fixture009 unverändert, beide TLS-Einstiege HTTP200.
[Protokoll, Ergebnisse und Grenzen](../long-history-backtests.md).

IP-045:540 Cockpittests mit100 neuen Fällen, Typecheck und gepinnte Cockpit-/
Nodebuilds bestanden.481 synthetische Controller-/HTTPS-/Dienstprüfpunkte und
sechs tatsächliche gesperrte Next-Routenchecks grün; bestehender Dienstablauf
mit460 Prüfpunkten erneut bestanden. Überlappende Prüfläufe nicht addieren.
Review ohne Restblocker. Keine Migration/Dependency/öffentliche Aktivierung;
normal007/Fixture009-Prüfsummen unverändert, Testcontainer beendet,
öffentliche sechs Dienste gesund und reguläres TLS HTTP200.
[Browservertrag und genaue Belege](../credential-browser-flow.md).

IP-044:419 gepinnte Credentialtests/52 Subtests und451 tatsächliche
Prüfpunkte im getrennten mTLS-Dienstablauf bestanden. 18 neue TLS-/ASGI-Fälle
prüfen Handshake, Rawframing, absolute Fristen und die getrennte Begrenzung
laufender Arbeit nach Disconnect. Beide Pythonbuilds und unabhängiger Review
grün. Keine neue Migration oder öffentliche Aktivierung; aktuelle Prüfsummen
normal007/Fixture009 stimmen überein, Testcontainer beendet, öffentliche
Dienste unverändert/gesund und Cockpit/Auth mit regulärem TLS HTTP200.
[ASGI-Vertrag und genaue Belege](../credential-asgi-transport.md).

IP-043:401 gepinnte Credentialtests mit52 Subtests, zehn Host-
Vorbereitungstests und440 integrierte Prüfpunkte im getrennten
Credentialdienst bestanden. Image ohne Entwicklungsoption beendet sich
vor dem Netzwerkstart. Unabhängiger Review ohne offene Blocker.
[Dienstgrenze und Betrieb](../credential-development-service.md).
Der bestehende injizierte HTTPS-Ablauf387 und Pipeablauf329 Prüfpunkte erneut bestanden;
überlappende Integrationsläufe nicht addieren. Alle gespeicherten
Migrationsprüfsummen normal007/Fixture009 stimmen mit den SQL-Dateien überein.
Fixturecontainer beendet, sechs öffentliche Dienste unverändert und beide
Domains mit regulärem TLS HTTP200.

Nutzerhinweis2026-11-08 zu kurzen Bitcoin-Backtests ist mit IP-046 praktisch
adressiert: je drei Jahre BTC/ETH und reservierter Jahres-Holdout. Der alte
90-Tage-Snapshot bleibt Funktionsnachweis. Kostenkalibrierung, eingefrorene
Auswahl und wirtschaftliche Holdoutabnahme bleiben IP-013/BL-018 offen.

IP-042:376 gepinnte Credentialtests,440 Cockpittests/Typecheck und346 reale
mTLS-/WebAuthn-/HTTPS-/API-/PG-/AEAD-Prüfpunkte bestanden. Pipevariante306
erneut geprüft; überlappende Läufe nicht addieren. Frühere572 API-/Workerfälle
nicht neu gezählt. Unabhängiger Review ohne verbleibenden Blocker;003–009
unverändert. [Vertrag und Grenzen](../passkey-credential-https.md).

- **IP-001:** [inventory.md](../inventory.md), [sources.md](../sources.md);
  Auftrag und beide lokalen Skills vollständig gelesen, Referenzrepos unverändert.
- **IP-002:** [interview.md](../interview.md) ist die alleinige Übersicht der
  bestätigten und noch offenen Nutzerentscheidungen.
- **IP-004:** `git rm --cached` entfernt den Credentialpfad aus dem Index,
  die lokale Datei bleibt erhalten und ist ignoriert. Inhalte wurden nicht gelesen.
  Historien-/Rotationsarbeit bleibt IP-005.
- **IP-003:** 28 Projekt-Markdown-Dateien und 23 Tickets geprüft:
  keine defekten lokalen Links oder unbekannten Ticketreferenzen.
  Basketanteile, Durchschnitt, +5%-Marke und −50%-Stress unabhängig nachgerechnet.
  Architektur-/Tradingreview eingearbeitet; `git diff --check` sauber.
  Lokaler Planungsbranch: `docs/project-foundation`.
- **IP-006, 2026-11-07:** [deployment-plan.md](../deployment-plan.md)
  konkretisiert Compose/Authelia. Offizieller Quellenabgleich und Architekturreview
  ohne weitere Befunde; keine Installation oder Laufzeitabnahme.
  Aktueller Check: 32 Projekt-Markdown-Dateien inklusive Agentpointer,
  keine defekten Links/Ticketreferenzen; damaliger Stand Q9–Q14 bestätigt,
  Q15–Q22 offen, inzwischen durch Runde 4 beantwortet.
- **Runde 4, 2026-11-07:** Signale/Schutz und Risikoprofile übernommen;
  Notfallreserve, öffentlicher HTTPS-Pilot und E-Mail-Recoverypräferenz ausdrücklich
  als Abweichungen dokumentiert. Offizieller Authelia-Abgleich: administrative
  Faktorresets möglich, Mail-only-Selbstservice/Logout nicht pauschal zusagen.
  Q23–Q28 bleiben Vorschläge; keine Dienste, Orders oder Nachrichten ausgeführt.
  Architektur-/Tradingreview eingearbeitet; 32 Markdown-Dateien/23 Tickets ohne
  defekte Links/Referenzen. Antwortstatus und Notfallbudget-/Stress-/Cashvergleich
  unabhängig geprüft, `git diff --check` sauber.
- **Runde 5, 2026-11-07:** Q23 ersetzt automatischen Puffer durch manuellen
  Einstieg mit Nutzerinformation. Q24/Q26–Q28 bestätigt, Q25 Heimnetzhost
  laut Nutzer; [mt5-bridge.md](../mt5-bridge.md) konkretisiert ausgehendes HTTPS,
  Demo-/Gerätebindung und Fehlerszenarien. Q29/Q30 bleiben offen.
  Die bisherigen Offenstatus in den historischen Rundennotizen sind überholt.
- **Runde 6, 2026-11-07:** Q29/Q30 bestätigt. M1-Sachentscheidungen vollständig,
  [implementation-brief.md](../implementation-brief.md) bündelt den Reviewstand.
  Q31 Abschlussbestätigung ausstehend; keine Implementierung freigegeben.
  Architektur-/Tradingreview ohne weitere Befunde. 34 Markdown-Dateien/24
  eindeutige Tickets, lokale Links, Antwortstatus und Fünferstaffel-/Cashstress
  geprüft; `git diff --check` sauber. Keine Anwendungs-Laufzeitabnahme.

- **Runde 7 / IP-025, 2026-11-07:** Q31 und autonome lokale Umsetzung bestätigt.
  Branch `feat/m1-foundation`. Docker/Compose exakt gepinnt installiert;
  API/Cockpit mit Locks gebaut, Migration/IdP-Provisionierung ausgeführt.
  Alle fünf Dienste laufen; Anwendungsgesundheit geprüft und ausschließlich
  `127.0.0.1:8443` veröffentlicht. Momentaufnahme nach Login: rund 408 MiB
  Container-RAM insgesamt, keine Last-/Produktionsabnahme.
  31 Crypto-, 39 API-/echte PG-Isolations- und 12 Cockpit-Sicherheitstests
  bestanden. 28 zusätzliche reale HTTPS-Prüfpunkte einschließlich
  Passwort/TOTP, frischem OIDC, BFF/Mandant, Callback-Replay, CSRF,
  idempotenter Jobannahme und Logout bestanden.
  Unabhängige Architektur-/Tradingreviews eingearbeitet. Lokale Tests erzeugen
  ausschließlich `.invalid`-Identität; Erstregistrierung/Recovery bleiben offen.
  [Startanleitung](../../infra/README.md), [Tests](../../tests/README.md).
  Queued bedeutet persistiert, nicht verarbeitet; Worker/Daten/Broker fehlen.
  Foundationcommit `5fe3a2e` auf GitHub-Branch `feat/m1-foundation` gesichert.
  Zwischenstand-Pushes ausdrücklich autorisiert; Remote-Historie vor Push
  abgeglichen. Credential-Historienarbeit bleibt IP-005, kein Force-Push.

- **IP-026, 2026-11-07:** Öffentlicher Bitget-V3-SPOT-Import für
  2026-08-09 08:00 bis 2026-11-07 08:00 UTC: 540 abgeschlossene H4-Kerzen,
  ohne Lücken im gewählten Fenster. Dataset immutable, Daten-/Contenthash
  getrennt; Job friert Strategie und Kosten bei Annahme ein.
  Eigener Researchworker mit `SESSION_USER`-Tenantbindung, begrenzten
  DB-Funktionen und Lease/Attempttoken; Testfixtures nutzen eine separate Rolle.
  Migration 002 angewendet, 001 unverändert. Broker- und BFF-Secrets bleiben
  unerreichbar. Sechs lokale Dienste geprüft, nur `127.0.0.1:8443` veröffentlicht.
  31 Trading-, 20 Marktdaten-, 56 API-/Worker-, 21 Cockpit- und 4
  Provisionierungstests bestanden; Typecheck und gepinnte Containerbuilds grün.
  32 reale HTTPS-Prüfpunkte umfassen MFA, Datasetwahl, idempotente Annahme,
  tatsächliche Berechnung, persistierten Datenhash und Equitydarstellung.
  Ergebnis bleibt ausdrücklich nicht wirtschaftlich validiert; Dreijahresziel,
  Kostenkalibrierung und unabhängiger Holdout nicht erfüllt.
  Implementierungscommit `3a73c12` auf `origin/feat/m1-foundation` gepusht.
  [Startanleitung](../../infra/README.md), [Tests](../../tests/README.md).

- **IP-027, 2026-11-07:** [Verbindungsplan](../bitget-connection.md) und
  [Classic-Readadapter](../../integrations/bitget/README.md) umgesetzt.
  Ausschließlich drei signierte GET-Pfade, TLS ohne Redirect/Umgebungsproxy,
  begrenzte Antworten, statische redigierte Fehler und getrennte Walletmodelle.
  Kontoinfoprobe lernt UID; Walletzugriff verlangt feste Nutzer-/UID-/Parentbindung,
  bekannte Leserechte und erwartete IP in der gemeldeten Whitelist.
  24 Offline-Tests bestanden, unabhängiger Review ohne kritische Restbefunde.
  Keine neuen Abhängigkeiten, echten Nutzerkeys oder Brokeraufrufe.
  Vault, tatsächliche Egress-/Kontoabnahme, atomare DB-Bindung, globale UID-Quota
  und API-/Cockpiteinbindung bleiben IP-009/IP-015.
  Implementierungscommit `3052560` auf `origin/feat/m1-foundation` gepusht;
  Nutzer hat die Zwischenabnahme ausdrücklich akzeptiert und übernimmt den
  Merge in den Hauptbranch selbst. Keine Produktions-/Echtgeldfreigabe.

- **IP-028, 2026-11-07:** [Credentialkern](../../packages/credentials/README.md)
  implementiert. Versionierte AES-256-GCM-Envelopes mit zufälligen DEKs,
  getrennten Payload-/Wrap-AAD-Domänen und authentifizierter Tenant-/Nutzer-/
  Konto-/UID-/Profil-/Revisionsbindung. KEK-Rewrap authentifiziert beide
  bestehenden AEAD-Schichten; ursprüngliche Ciphertexte bleiben unverändert.
  20 Tests mit erfundenen Schlüsseln bestanden, einschließlich Referenzvektor,
  Manipulationsabwehr, Rotation und lokaler Wiederherstellung.
  Unabhängiger Review ohne verbleibende Blocker. Offizielle Version-/Wheelhashpins;
  tatsächlicher Python-3.14.10-Checkcontainer Nonroot, ohne Netzwerk/Secrets,
  schreibgeschütztes Rootdateisystem und keine Capabilities.
  API-/Researchlocks und angewendete Migrationen unverändert.
  Kein Vaultdienst, Runtime-Schlüsselprovider, DB/API/UI oder echte Keyannahme.
  Root-of-Trust, Serviceidentitäten, Revisions-/Usagegates und externer Restore
  bleiben IP-009/BL-022. Hauptbranchmerge bis `3fd95b1` verifiziert;
  neue Arbeit auf `feat/m1-credential-envelope`.

**IP-029, 2026-11-07:** Hauptbranch enthält `7f83b33`, verifiziert bei
`71e57f1`; neuer Branch `feat/m1-credential-storage`. Migration003 ergänzt
private FORCE-RLS-Tabellen und feste Security-Definer-Funktionen, tatsächliche
SESSION_USER-Tenant-/Userbindung und aktive owner/trader-Gates. API und Research
haben keinen Credentialzugriff. Pythonstore verwendet aktuelle persistierte
AEAD-Bindung, CAS für Credential-/Speicherversion, authentifizierte Rotation und
terminalen Widerruf; pausiertes Konto und fehlender alter KEK verhindern
den schützenden Widerruf nicht.
37 Tests im gepinnten Python3.14.10-/PG18.6-Prüfablauf bestanden, zusätzlich vier
Provisionierungstests und eine erfolgreiche SQLSTATE42501-Driftprobe mit Baseline
und überprüftem Rollback. Unabhängiger Architekturreview eingearbeitet.
003 ausschließlich in `investalo_credentials_checks` angewendet;001/002
unverändert, gewöhnliche Entwicklungsdatenbank bleibt002. Checkprofil ist bewusst
administrativ und enthält die Migrationsidentität. Keine echte Keyannahme,
Schlüsselprovider, HTTP/UI oder Brokerkontakte.
Anleitung: [Credentialstore](../../services/credentials/README.md),
[Fixtureprüfung](../../infra/README.md).

**IP-030, 2026-11-07:** Hauptbranch enthält Storecheckpoint `46860ab`,
verifiziert bei `b3030de`; neuer Branch `feat/m1-bitget-onboarding`.
Private Einrichtung verbindet Classic-Probe und kanonisches Triple mit dem
gebundenen AEAD-Store. Gesonderte Assertion bindet Aktion/POST-Ziel/Bodyhash,
frische Authzeit ab Schrittstart und aktuelle Identität. Migration004 konsumiert
JTI vor der Probe; aktueller Actor/Epoch/Reauth/Konto/Zeit/Versionen und
transaktionsgebundener Write-/Auditabschluss werden erneut geprüft.
Keywechsel hält UID/Parent fest, Widerruf benötigt keine Probe oder alten KEK.
Expliziter Entwicklungsdateiprovider hält KEK-ID/Material mit festen Fingerprints
über Neustarts stabil und prüft Dateityp/Eigentümer/Modi.

120 Tests im gepinnten Python3.14.10-/PG18.6-Ablauf bestanden: 19 Client,
41 Onboarding-Offline, 60 tatsächliche PG-Fälle (18 Store, 30 Autorisierung,
12 synthetische Bitget-/AEAD-Flows). Replay, Sperrwartezeiten/Expiry, Epoch,
Brokeridentität/-rechte/IP, CAS und atomarer Rollback geprüft; unabhängige
Python-/SQL-/Dokumentationsreviews ohne Restblocker. Keine Brokerkontakte
oder echten Nutzerkeys. 001/002/003 unverändert; 004 ausschließlich Fixture-DB,
gewöhnliche Entwicklungsdatenbank nachweislich weiter 002. Migrationschecksummen
und Composekonfiguration geprüft. 40 Projekt-Markdown-Dateien: lokale Links und
54 Ticket-IDs gültig; `git diff --check` sauber.
SQL vertraut der Python-Signaturprüfung; direkte 003-Funktionen sind Server-
primitiven ohne universelle MFA-Garantie. Echter HTTP/BFF-MFA-Schrittflow,
Signaturidentität, CSRF und Betriebsschlüsselprovider bleiben IP-009/BL-021/022.
Retention-/Crash-/Commitausgangabgleich folgt BL-024.
Anleitung: [Credentialstore](../../services/credentials/README.md).

**IP-031/IP-032, 2026-11-07:** Onboardingmerge69a1f8b auf main56070ba
verifiziert; Branch `feat/m1-credential-step-up`. Additive005 veröffentlicht
nur aktuelle autorisierte eigene Konto-/Verbindungsmetadaten. Keine UID-/Parent-/
Envelope-/KEK-Abfrage; andere Tenantnutzer können keine fremde Verbindung als
freien Registrierungsslot sehen. Alle001–005 jetzt in beiden lokalen DBs
angewendet, Prüfsummen/idempotenter Lauf geprüft; vorherige SQL-Dateien unverändert.

Vorbereitete Actionzustände binden Session/CSRF/Actor/Tenant/Epoch/frozenTarget/
CAS und eigenen Previewtoken. Der unabhängige Review stellte fest:
Authelia-Reauth erhält alte MFA; normaler Login ist keine frische
Zweitfaktorfreigabe. Sensitive Server und UI bleiben geschlossen, auch mit
gültiger Sitzung/CSRF. Nutzer bestätigt zusätzlichen Cockpit-Passkey; dessen
isolierter Verifier mit exakt gepinnter Standardbibliothek ist umgesetzt.
Dauerhafte Registrierung/Counter-CAS/Widerruf/Audit, einmalige gebundene
Challenges und Browser-/Gerätetest folgen IP-033.

310 automatisierte Prüfungen bestanden:112 API/Worker,120 Credentialregression,
78 Cockpit einschließlich19 echten synthetischen P256-Passkeyfällen.
Typecheck, gepinnte Builds und40 tatsächliche HTTPS-Prüfpunkte grün.
Letztere bestätigen normalen Login/CSRF/Replay/Research/Logout, gesperrte
Credentialrouten und Reauth-Wiederverwendung des alten Faktors.
Sechs lokale Dienste gesund, nur127.0.0.1:8443 veröffentlicht.
Keine echte Keyannahme, Brokerkontakte oder öffentliche/Produktionsänderung.
Entwurf und verbleibende Gates: [Passkeys](../passkey-step-up.md).

**IP-034, 2026-11-07:** Hauptbranch enthält Schrittflowcheckpoint `d57bd56`,
verifiziert bei `b6198f7`; Branch `feat/m1-passkey-registry`.
Additive006 speichert gebundene Publickeys, Counter, Backupzustand, Versionen
und Audit unter FORCE RLS. Administrativ E-Mail-bestätigtes Einmalticket,
committed Claim vor Kryptoprüfung und einmaliger session-/CSRF-/Actor-/Epoch-/
RP-gebundener BFF-Versuch. Widerruf erhöht die globale Nutzerepoch und sperrt
alle Tenant-Sitzungen; terminaler Ersatz-/Recoveryweg bleibt BL-025.

528 automatisierte Tests bestanden:293 API/Worker einschließlich67 echter
Registry-/API-PG-Fälle,120 Credentialregressionen und115 Cockpitprüfungen.
Typecheck, gepinnte Builds, Migrationsprüfsummen/idempotente Läufe in beiden DBs
und48 tatsächliche HTTPS-Prüfpunkte grün. Zwei unabhängige Reviews ohne
Restblocker. Sechs lokale Dienste gesund; nur127.0.0.1:8443 veröffentlicht.
001–006 jetzt in beiden DBs angewendet und immutable.

`fmt=none`-Registrierung bleibt Kandidat ohne privaten Besitznachweis.
SQL-Counter-CAS ist kein Challenge-Replayschutz; kein HTTP-CAS.
Erfolgreicher vollständiger BFF-Enrollmentablauf, echte Browser-/Geräteabnahme
und frische zielgebundene Assertions/Grants folgen IP-033.
Kontoänderungen bleiben gesperrt; keine echten Brokerkeys, Brokerkontakte,
E-Mails, öffentliche Bereitstellung oder Echtgeldaktionen.
Anleitung und Abnahmegrenzen: [Passkeys](../passkey-step-up.md).

## Zwischenabnahme: öffentliche Entwicklungsvorschau

2026-11-07: Nutzer hat auth-DNS eingerichtet und die Vorschau ausdrücklich
freigegeben. Beide Domains zeigen auf5.45.96.83; gültige Let’s-Encrypt-
Zertifikate bis2027-02-05, HTTP308 und Zertifikatsvertrauen nach Proxyneustart
bestätigt. Nur Caddy veröffentlicht80/443; eingeschränkte Containerrechte bleiben.

Öffentliche Issueridentität als weiterer Owner im konkret ermittelten vorhandenen
Entwicklungstenant provisioniert. Lesende Prüfung bestätigt ursprünglichen Nutzer,
geteilte Mitgliedschaft, unveränderte Researchworkerbindung und vorhandene Datasets.
Zwölf Helpertests und48 tatsächliche öffentliche HTTPS-Prüfpunkte bestanden,
einschließlich TOTP/OIDC, Workerberechnung, Nettobericht/SVG und Logout.
Unabhängiger Abschlussreview ohne Blocker. Keine Broker- oder Echtgeldfreigabe;
IP-033 und BL-026 bleiben nächste Arbeitsbereiche.
[Zugang und Betrieb](../https-entry.md).

## Zwischenabnahme: interner Passkey-Aktionsnachweis

2026-11-07: HTTPS-Checkpoint `35960f3` ist in Main `e741c6b` gemerged;
Nutzer bestätigt Browserlogin und Google Authenticator und beauftragt Fortsetzung.
Branch `feat/m1-passkey-action-proof` ergänzt den dauerhaften Nachweis007:
konkrete Kontoaktion, eingefrorene Metadaten/CAS, aktuelle Faktorversion,
Sitzung/CSRF/Origin, originale OIDC-Zeit und eigene Vorschaukennung.
Claim wird vor Kryptoprüfung committed; Counter und Grant entstehen atomar,
Bestätigung verbraucht genau den eigenen Grant einmal.

724 Tests bestanden: 461 API/Worker einschließlich 70 neuer tatsächlicher
PG-Fälle, 143 Cockpit einschließlich 28 neuer synthetischer P256-Abläufe und
120 Credentialregressionen. Reviews von SQL, API und BFF ohne Restblocker.
Die drei vorhandenen Auth-Zeittests berechnen ihre Zukunftsgrenzen jetzt beim
Testaufruf, damit längere Suiten deren Aussage erhalten.
Browserrouten für Kontoänderungen, reale Keyannahme und003/004-Ausführung
bleiben gesperrt. Vollständiges BFF-Enrollment und reale Geräteabnahme folgen
IP-033. [Ablauf und Prüfbelege](../passkey-action-proofs.md).

## Zwischenabnahme: Passkey-Prüfseite und vollständiger BFF-Durchlauf

2026-11-08: Aktionsnachweis `9b47ae1` und Abnahmenotiz `4c9f63f` sind in
Main `2c996d5` gemerged und verifiziert. Branch `feat/m1-passkey-browser-proof`
verbindet007 mit einer ausdrücklich aktivierbaren Prüfseite: Konto/Aktion
ansehen, frische Passkey-Assertion und die eigene Vorschau einmalig bestätigen.
Die HTTP-autorisierten Sitzung/CSRF bleiben bis zum Ergebnis unverändert
gebunden. Enrollment behält die ursprüngliche Sitzungsfrist und verlangt
nach Speicherung eine autoritative Faktorlesebestätigung.

265 Cockpittests, Typecheck und gepinnter Build bestanden.90 tatsächliche
isolierte HTTPS/BFF/API/PG-Prüfpunkte einschließlich vollständiger Einrichtung,
P256-Assertions, drei Aktionen, Replay und Konkurrenz sowie9 Prüfungen mit
deaktivierter Oberfläche sind grün. Acht Vorbereitungstests prüfen Dateirechte,
Symlinks/Hardlinks und ersetzte Elternpfade. Reviewhinweise zur Sitzungsbindung
und zur privilegierten Dateivorbereitung sind behoben; keine Restblocker.

Testdienste verwendeten eigene synthetische Schlüssel/Tickets und die
Fixture-DB, veröffentlichten keine Ports und sind angehalten.001–007 bleiben
unverändert; API-/Credentialregressionen aus IP-036 wurden nicht erneut gezählt.
Öffentliche Dienste unverändert und gesund, Cockpit mit regulärem TLS200.
Default und öffentliche Vorschau behalten die Prüfseite ausgeschaltet.
`execution_enabled:false`, alte Credentialrouten503, keine003/004-Ausführung.
Physisches Gerät, tatsächliche E-Mail-Attestierung, öffentliche Aktivierung,
Credentialintegration, Recovery und Betrieb bleiben offene Abnahmen.
[Ablauf und Grenzen](../passkey-browser-proof.md).

## Zwischenabnahme: isolierter Passkey-Credential-Assertionvertrag

2026-11-08: Checkpoint84f7633 in Main512c096 verifiziert; neuer Branch
`feat/m1-passkey-credential-handoff`. IP-038 bereitet einen eigenen Zweckvertrag
zwischen TS/Jose und Python vor. Originale OIDC-Zeit bleibt erhalten, frische
Passkey-/Autorisierungszeiten separat; Actor/Sitzung/Origin/RP/Ziel/CAS/
Metadatendigest und exakte Bodybytes gebunden. Alter Signer/Verifier/004
unverändert,007-Prüfbestätigung keine Credentialzustimmung.

333 Cockpittests,77 Offline-Onboardingtests auf Host und gepinntem
Python3.14.10,109 tatsächliche sprachübergreifende Offlineprüfpunkte,
Typecheck und gepinnter Cockpitbuild bestanden. Unabhängiger Review ohne
Restblocker. Optionales gehärtetes Testprofil ohne Netzwerk/Secrets/Mounts/
Ports/DB-Abhängigkeiten; bestehende sechs öffentliche Dienste unverändert/
gesund, TLS200, Nachweisflag off. Historische461/120/99 Suiten nicht erneut
ausgeführt.

Kein dauerhafter Aussteller/Einmalverbrauch oder HTTP-/Brokerexecutor.
Künftige additive Integration benötigt ausdrücklich bestätigte Zweckfreigabe,
globalen Consume vor Probe und erneute aktuelle Bindungsprüfung bei Annahme/
Write. Physische Abnahme, tatsächliche E-Mail, Recovery und Betrieb bleiben
IP-033 und eigene Gates. [Vertrag/Grenzen](../passkey-credential-assertions.md).

## Zwischenabnahme IP-039 — dauerhafte Credentialfreigabe

Merge8bb64db in Main13ba2e2 verifiziert; neuer Branch
`feat/m1-passkey-credential-authorization`. Zweck, Origin und Bodydigest
werden vor dem Passkeynachweis eingefroren. Explizite Zustimmung erzeugt ein
dauerhaftes Receipt; der private Client prüft die Signatur, konsumiert vor
einer künftigen Probe einmalig und prüft aktuelle Bindungen im finalen Lock.

271 Credentialtests (19 Client,95 Offline,157 tatsächliche PG;97 neue PG)
und461 API-/Workertests bestanden. Gepinnte Builds und unabhängiger Review
ohne Blocker.008 nach zurückgerollter DDL-/Runtime-Vorprüfung nur in der
Fixture-DB angewendet; investalo bleibt001–007. Sechs öffentliche Dienste
unverändert/gesund, reguläres TLS HTTPS200.

Kein HTTP-/Broker-/003/004-Executor verbunden. Physische Geräteabnahme,
öffentliche Aktivierung, echte E-Mail/Keyeingabe und abschließende Integration
bleiben eigene Gates. [Ablauf/Grenzen](../passkey-credential-authorizations.md).

## Zwischenabnahme IP-040 — private Credentialausführung

Merge `389082a` in Main `be13145` verifiziert; Branch
`feat/m1-passkey-credential-execution`. Der private Executor verbindet committed
008-Consume vor Read/Probe mit einer separaten finalen Transaktion aus008-Lock,
003-Credentialmutation und009-Terminalaudit. Alle drei Aktionen durchlaufen
diesen Ablauf. Revoke benötigt keine Entschlüsselung/Probe.

356 Credentialtests (19 Client,116 Offline,221 tatsächliche PG) und461
API-/Workertests bestanden.64 neue PG-Fälle (48 Abschluss,16 Executor)
prüfen auch Sperrwartezeit/Ablauf nach Mutation, Concurrent-Replay, aktuelle
Authority/CAS, finale Rollbacks und verlorene Commitantworten.21 neue
Offlinefälle, gepinnte Builds und unabhängiger Review ohne Restblocker.

009 nach vollständig zurückgerollter DDL-/echter Failure-Abschlussvorprüfung
ausschließlich in Fixture-DB angewendet/immutable;001–008 unverändert,
investalo bleibt001–007. Öffentliche Dienste unverändert/gesund/TLS200.
Keine HTTP-/echte Key-/Brokeraktivierung; physische Geräteabnahme, tatsächliche
E-Mail, Browserintegration, Betrieb/Recovery bleiben separate Gates.
[Ablauf/Prüfbelege](../passkey-credential-execution.md).

## Zwischenabnahme IP-041 — privater Cockpit-Credentialablauf

Merge `3476f74` in Main `0fd25b6` verifiziert; Branch
`feat/m1-passkey-credential-cockpit`. Default-off008-API-Brücke und privater
BFF-Kern verbinden Zweckvorbereitung, echte Passkeyprüfung, ausdrückliche
Credentialzustimmung, separate Signatur und privaten Executor.
Ursprüngliche Session/CSRF/Origin/OIDC bleiben nach Await gebunden;
Bodybytes liegen nur beim vertrauenswürdigen Aufrufer im Speicher.

572 API-/Workertests (111 neue:87 Unit,24 tatsächliche PG),385 Cockpittests
(52 neue),299 integrierte TS/WebAuthn/HTTPS/API/PG/Jose/Python/AEAD/009-Prüfpunkte
und Typecheck/gepinnte Builds/Reviews bestanden. Alle drei Aktionen, Bodydrift,
Replay und unveränderte OIDC-Zeit geprüft. Ein bestehender Zeitparametertest
berechnet relative Werte beim Testaufruf; Produktionsregeln unverändert.

Keine neue Migration: investalo001–007, Fixture001–009 verifiziert/immutable.
Nach Nutzerneustart nur geschützte synthetische Fixtureablage neu vorbereitet.
Fixture-APIs gestoppt; sechs öffentliche Dienste gesund, reguläres TLS HTTPS200.
Browser-Keyannahme, physische Geräteabnahme, Betriebsidentität/-provider und
realer Credential-/Brokertransport bleiben gesonderte Arbeit.
[Ablauf und Belege](../passkey-credential-cockpit.md).

## Zwischenabnahme IP-043 — isolierter Entwicklungs-Credentialdienst

Register, Austausch und Widerruf laufen über mTLS in einem eigenen Container
mit gebundenem Fixture-LOGIN und eigenen Schlüsseldateien. Der administrative
Checker hat kein Credential-LOGIN-Passwort und prüft lediglich Setup/Ergebnisse.
Feste Startbedingungen, exakte Mounts und fehlende Zusatzgruppen sind geprüft.
Echte Keys werden vor Consentverbrauch abgewiesen; keine öffentlichen Ports,
neuen Abhängigkeiten oder Migrationen.

401 Credentialtests/52 Subtests, zehn Vorbereitungstests und440 reale
Dienstprüfpunkte bestanden; gepinnte Runtime-/Python-/Nodebuilds und unabhängiger
Review ohne offene Blocker. Historische HTTPS-/Pipeabläufe387/329 erneut bestanden;
überlappende Läufe nicht addieren. Fixturecontainer beendet, öffentliche
sechs Dienste gesund, Cockpit/Auth mit regulärem TLS200.
Produktionsserver, Schlüsselbetrieb, Browser-Keyeingabe/physische Geräteabnahme
und tatsächlicher Broker bleiben weitere M1-Arbeit.
[Vertrag und genaue Abnahme](../credential-development-service.md).

## Zwischenabnahme IP-044 — gepinnter ASGI-Transport

Merge `998bb90` in Main `9f2a9a5` verifiziert; Branch
`feat/m1-credential-asgi-transport`. Kontrollierte Socketübergabe an Uvicorn/h11,
Peerfingerprint vor HTTP, Rawheaderprüfung vor Parsernormalisierung und eine
absolute 20-Sekunden-Frist. Vier Verbindungen einschließlich Handshakes und
vier tatsächliche Executorarbeiten sind getrennt begrenzt; Disconnect oder
Timeout geben noch laufende Arbeit nicht frei und lösen keinen Retry aus.

419 Credentialtests/52 Subtests in154,35s und451 integrierte Dienstprüfpunkte
bestanden; Hashlockbuilds und Review ohne Restblocker. Nur synthetischer
Entwicklungslauncher, keine öffentliche oder echte Brokeraktivierung.
Uvicorn-Protokollkopplung bei Upgrades erneut prüfen; Betriebsidentitäten,
Schlüsselprovider, Quoten/Recovery und Browser-/Geräteabnahme bleiben offen.
[Vertrag und Abnahme](../credential-asgi-transport.md).

## Zwischenabnahme IP-045 — isolierter Credential-Browserablauf

Merge `9555624` in Main `dcb9feb` verifiziert; Branch
`feat/m1-credential-browser-flow`. Gemeinsame exakte Bodybildung,
prozessgebundene begrenzte Fortsetzungen und drei geschlossene HTTP-Phasen
verbinden Controller, Passkey und ausdrückliche Änderungszustimmung.
Private Bytes bleiben im Seitenspeicher; Abort/Ablauf/Identitätswechsel
verwerfen Referenzen und ignorieren verspätete Antworten. Unbekannte
Schreibergebnisse lösen kein Retry aus.

540 Cockpittests, Typecheck, gepinnte Builds und Review bestanden;
481 synthetische Browsercontroller-/HTTPS-/Dienstprüfpunkte,460 bestehende
Dienstprüfpunkte und sechs tatsächliche gesperrte Next-Routenchecks grün.
Öffentliche Dienste unverändert/gesund, Testcontainer beendet und DB-
Prüfsummen normal007/Fixture009 bestätigt. Tatsächliche aktivierte Next-
Sitzungen/physische Geräte, provisionierte BFF-/Dienstprovider, Schlüssel-/
Quota-/Recoverybetrieb und echte Brokerabnahme bleiben offen.
[Vertrag und Abnahme](../credential-browser-flow.md).

## Zwischenabnahme IP-046 — Dreijahresbacktests und nächste Paperausführung

Main073c474 enthält IP-0450a0751b (verifiziert). Nutzer priorisiert ausdrücklich
Trading und Backtesting; weitere Credentialaktivierung wird zurückgestellt.
Branch `feat/m1-long-history-backtests` stellt beide realen6576-Kerzenläufe
in der bestehenden Entwicklungsansicht bereit. Forschungsfenster/Strategie/
Kosten wurden vor Leistungsläufen im Protokoll eingefroren. Die reservierten
2190-Kerzen-Holdouts bleiben gesperrt und haben null Jobs. Positive
Forschungszahlen ersetzen keine unabhängige Validierung.
Abschlussbelege oben und [vollständiger Vertrag](../long-history-backtests.md).
IP-047 ist der nächste konkrete Papercheckpoint mit demselben Handelskern,
Journal und Crash-/Replay-/Riskprüfung; privater Brokerzugang dafür nicht nötig.

## IP-072 — H1/H4 mit bestätigter Kapitalplanung

DONE: sechs tatsächliche Dreijahresläufe;355 gepinnte Trading/Quellenfälle,
64 abschließende betroffene Prüfungen plus neuer Kosten-Fillfall grün,
356 unterschiedliche Fälle/18 neue. Alte Dreijahresbaseline unverändert.

Q39: gemeinsamer10.000-USDT-Spotvergleich für fünf bestätigte Coins,
drei/fünf feste wiederbelegbare Slots, alle regulären Nachkäufe und
unveränderte6%/8%/−50%-Gates. Vier Grund- und zwei vorab eingefrorene
Kostenstressläufe. Native H1-Quelle und daraus gebildetes H4 verwenden
dasselbe deklarierte Unterbrechungsfenster. Ergebnis und Abnahme:
[Vergleich](../h1-h4-basket-comparison.md).

## Routine

Nächster priorisierter Leistungsnachweis IP-069/Q40: tatsächlicher
Futures-Nettovergleich mit nativer gemeinsamer H1-Ausführungsachse,
H4-RSI-Einstiegen und getrennten H4-/H1-Supertrend-Varianten.
Funding/Kosten/Margin/Liquidation und das unten aktualisierte Risikoprofil einbeziehen;
vor Leistung wirtschaftliches Profil und passende native Kohorte einfrieren.
Spot-Investing folgt als separate spätere Strategie.
Q41 ersetzt für die neue Variante die sperrenden6%/8%-Kontogates und den
gemeinsamen−50%-Kontostress durch Warnungen/Diagnose; Margin/Budget/−55%
bleiben getrennte Bedingungen. Q42 bestätigt Tabellenbeträge als Eigenkapital
und akzeptiert Liquidationen vor Abschluss der Staffel; hypothetische−50%-
Liquidation wird diagnostisch statt sperrend bewertet. Tatsächliche
Initialmargin/aktuelle Liquidation bleiben Grenzen. Q43 bestätigt spätere
AI-Markt-/Risikobewertung vor dem ersten Kauf und festen Hebel für alle
Käufe des kompletten Baskets. IP-073 ergänzt den separaten Kapitalkern;
RSI/H1-Supertrend und native Marktleistung folgen IP-074, AI bleibt aus.
[Konkretes Kapitalprofil](../futures-capital-ladder.md).

Vor Beginn Status setzen, relevante Entscheidungs-/Pitfallnotizen lesen.
Nach fachlichem Abschluss passende Prüfungen einmal ausführen, Ergebnis
dokumentieren, betroffene Generaldocs aktualisieren und Arbeit in Git sichern.
Neue Findungen als Backlogpunkt erfassen; kritische Punkte sofort als Ticket.
