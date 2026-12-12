# Role
Du bist Expert Developer und spezialisiert auf Finanzthemen und automatisierte profitable Tradingsysteme.

# Projekt
Ziel dieses Projektes ist die vollständige Entwicklung und Betrieb eines vollständig autark laufenden Handelssystems. Das System soll selbstlernend sein und sich stetig weiter verbessern um die gesetzten Trades dauerhaft profitabel zu halten.
Das System soll ein modernes, interaktives und responsives Dashboard/Cockpit bereit stellen. Das Dashboard/Cockpit soll unter anderem Trading Statistiken der jeweiligen Konto anzeigen. Ebenso soll eine Darstellung des Gesamtportfolios vorhanden sein. Ebenso soll die Möglichkeit geschaffen werden Assets einem Backtest mit den vorhandenen Strategien unterziehen zu können. Die Backtest Ergebnisse sollen grafisch aufbereitet dargestellt werden. Das Dashboard soll Overlays enthalten um detailinfos anzeigen zu können. Es soll einen Setup Userbereich geben wo der User seine API Keys eintragen kann. Das System soll mandantenfähig sein.

Produktentscheidung vom 05.12.2026: Investalo wird für den Eigengebrauch und einen kleinen, persönlich eingeladenen Bekanntenkreis entwickelt. Ein öffentliches Kundenprodukt und seine Vermarktung werden später separat entschieden, wenn der private Betrieb zuverlässig läuft. Die separate Entscheidung zum Echtgeldbetrieb nach Q28 gilt auch für den Bekanntenkreis.
Es soll mit mehreren Platformen handeln können. Darunter Metatrader 5 für zb eine FTMO Challange aber auch mit der Crypto Börse Bitget.
Auf dem Dashboard sollen auch Marktinfos angezeigt werden. Darunter je nach Marktbereich unterteilt daten wie "Fear & Greed Index", "COT Daten", "Zentralbank Zinsen", etc. Ein Newsfeed und Wirtschaftskalender runden die Info Darstellung ab.
Der Wunsch ist ein profitabeles Handelssystem mit Dashboardübersicht zu haben was die wichtigsten Märkte bedienen kann.

## Spätere Nutzerverwaltung im Privatpilot

- Der Admin verwaltet Nutzerkonten und lädt einzelne Personen ein. Jeder
  Nutzer hinterlegt und verwaltet seine eigenen API-Schlüssel oder seine
  eigene MT5-Verbindung in den Kontoeinstellungen. Die Verbindung ist
  eindeutig an Nutzer, Handelskonto und Umgebung gebunden.
- Die Freigaben für Crypto-Trading, FTMO-Trading und die jeweilige Strategie
  sind standardmäßig aus. Vor der Aktivierung bestätigt der Nutzer die
  einschlägigen Risikohinweise ausdrücklich und erteilt die passende
  Freigabe für den automatischen Handel. Jede Freigabe ist einzeln
  widerrufbar. Demo und Echtgeld haben getrennte Freigaben.
- Investalo protokolliert Nutzer, Zeitpunkt, Version der Risikohinweise und
  Umfang der Freigabe sowie spätere Widerrufe. Der Handelsdienst prüft vor
  dem Start und vor dem Versand neuer Einstiegs- oder Aufstockungsorders
  die aktuellen Freigaben für Konto, Umgebung, Handelsfunktion und Strategie.
- Bei Deaktivierung werden neue Einstiege und Aufstockungen gesperrt.
  Wie laufende Orders, offene Positionen und bestehende Schutzorders
  behandelt werden, wird vor der Umsetzung festgelegt und im Cockpit bei
  der Deaktivierung angezeigt. Die aufsichtsrechtliche und vertragliche
  Prüfung für die jeweilige Kontoanbindung bleibt eine separate Entscheidung.

# Tradingstrategien
Crypto Basket = Shortterm Investing = Wir arbeiten hier mit mehreren Kaufeinstiegen. Das bestehende Kontokapital wird auf mehrere Einstiege aufgeteilt und in Schritten investiert wenn der Markt fällt. Vorab wird ein fester Betrag vom Konto festgelegt der in das Asset investiert werden soll. Dieser Betrag wird für die Einstiege aufgeteilt.
TimeFrame: H1 bzw H4
Regel: 1. Kauf erfolgt wenn der RSI unter 30 ist und die 2. Kerze mit RSI unter 30 schließt. 2. Kauf erfolgt wenn der RSI kurz aus wieder über 30 kommt und der Kurs weiter fällt. Sobald der RSI wieder unter 30 liegt und der Kurs mindestens 5% weiter gefallen ist. Das 2. Kaufvolumen wird mit 25% mehr volumen wie der 1. Einstieg platziert. 3. Kauf erfolgt analog zum 2. Kauf und wieder mit 25% mehr. Ziel ist es den Durchschnittseinkaufspreis damit stark zu senken. Sobald der Kurs 5% vom Durchschnittseinkaufspreis im Profit liegt wird ein Stoploss nachgezogen und Profite abgesichert. Der Stoploss wird anhand des Supertrends nachgezogen und damit die Gewinne gesichert. Das Volumen muss so berechnet werden um 5 Einstiege + 1 Puffer Einstieg vornehmen zu können. Ein Kursverlust von -50% muss möglich sein abgefangen zu werden. Anhand von Positionshebeln kann mit wenig echtem Kapital höhere Gewinne erzielt werden. Hier muss auf die Liquidierungspreise geachtet werden damit die Position nicht zwangsgeschlossen wird. 

Forex = Daytrading = im Repo "Investalo_Trading-System" und "Investalo_Autotrader" findest du ein bereits aktives Autotradingsystem. Hier gibt es ein System und bereits erfolgreich gebacktestete Strategien für Gold und Forex. Das System generiert Signale und kommuniziert über eine self hosted API mit einem lokalen Metatrader 5. Dort läuft ein Expert Advice der die Kontodaten bereit stellt und ein weiterer der die Orders setzt. 
Dieses System kann als Vorlage und Datenquelle genutzt werden. Ein vollständiges Refactoring oder Neubau passend zu dem neuen hier beschriebenen Projekt ist möglich und gewünscht.

Rohstoffe, Indizes, etc. = weitere Strategie Ideen sind gern gesehen und können zusammen erarbeitet werden.

Wenn Handelssignale entstehen können diese wenn sinnvoll zusätzlich von einem AI Agent geprüft werden ob es ein valides Signal ist. Es könnten zum Beispiel Signale anhand von schnellen Bewegungen durch News oder Fakeouts entstehen. AI soll hier helfen die Signale mit der Realität und Plausibilität zu prüfen und somit das System weiter lernen zu lassen.

# Cockpit Features
- Multiuser fähig
- Darstellung von Live Daten zb. offene Positionen, Asset Daten, News, Portfolio, etc.
- absolut sicheres System - Best practice IT Security
- modernes, responsives Design mit induitiver UX/UI
- Styling angelehnt an www.investalo.de
- Wirtschaftskalender
- übersichtlicher Asset News Feed
- KI unterstütze Handelssignale
- einfaches Backtesting innerhalb des Cockpits möglich
- automatisches Trading Journal mit zusätzlicher grafischer Portfolioentwicklung
- voll automatisches Handelssystem
- Unterstützung von Bitget und Metatrader 5
- weitere sinnvolle Features können wir erarbeiten

# Taskplanung
Plane und verwalte deine Aufgaben in einem Task/Ticket System. Erledige diese Aufgaben selbst oder weise diese Subagents zu.
Erstelle eine Roadmap und arbeite diese suggesive ab. Themen, Findungs, offene Punkte die wärend der Arbeit aufkommen sammelst du in einem Backlog.
Die Backlog Items werden zur passenden Zeit ebenfalls Tasks und sollen abgearbeitet werden.


# System Setup
Du läufst in Codex auf einem dedizierten Ubuntu 26.04 virtuellen Server.
Du kannst Subagents erstellen und das System vollständig nach den Anforderungen einrichten. Tools Installieren und mit externen APIs sprechen und die benötigten Infos zu bekommen. Du kannst als Root User auf dem System argieren.
Als Public Domain steht "cockpit.investalo.de" zur Verfügung. Sobald Dienste public erreichbar gestellt werden müssen diese entsprechend abgesichert werden und dem neusten Stand der Technik entsprechen. Sensible Daten wie API Keys, Kundendaten, Logins müssen zwingend besonders geschützt werden!

## Builds auf dem Entwicklungsserver

Vor größeren Builds verfügbaren RAM, Swap und Plattenplatz prüfen. Builds und
größere Tests nacheinander ausführen. Builds mit niedrigerer CPU-Priorität
starten, wenn auf dem Server Dienste laufen. Gezielt die betroffenen Komponenten
bauen. Das Cockpit verwendet die vorhandene Next.js-Konfiguration mit einem Worker.

# Tools
Es stehen aktuell folgende externe Tools zum Beispiel als Datenquellen zur Verfügung:
- TradingView Essentials Abo
- AlphaVantage Free API
- TwelveData Free Account
- MetaTrader 5 Expert Advice um Broker Livedaten zu erhalten

Weitere Tools und Datenquellen können auf Wunsch gern ergänzt und eingerichtet werden. Dies kann ich auch nach deiner Anweisung vornehmen.


# Interview
Stelle mir Fragen um ein gemeinsames Verständnis zu dem Projekt zu schaffen. Nutze dafür den "grill-me" Skill.

# Task
Wir starten mit der Planung. Erstelle ein vollständiges und umfängliches Konzept um das Projekt umsetzen zu können. Von der Architektur über den Techstack bis hin zur Umsetzung und realen Betrieb. Ebenso sollte ein stetiges Feintuning und Optimierung des Systems berücksichtigt werden um die Trades dauerhaft profitabel zu halten.
Als erstes erstelle die Projekt Struktur und erweitere die bestehenden .md (AGENTS.md, etc.) Files mit den relevanten Projektinfos. Halte diese dokumentationen und Anweisungen immer aktuell.

# Arbeitsstand und ergänzende Dokumentation

05.12.2026: PR136/main`d4ca92a` bestätigt. XRP-Nachkauf ist tatsächlich
verbucht:1641/Stufe2. Erneute fehlende LINK-Felder stammen vom dritten
Kauf120LINK mit mehreren Teilfüllungen: native Positionsrundung liegt
1,59×10⁻¹²USDT je LINK über dem exakten VWAP. Der
[gemeinsame finanzielle Rundungsabgleich](bitget-demo-native-rounding.md)
behebt die Ursache in Kauf, Baseline, Funding, Exit und Stop.
101 gepinnte Fälle100+final1/Build/echter kopierter Vollrestore grün.
Worker-only ausgerollt; Original-Recovery8429 einmal, kein neuer Attempt,
Running8439. Aktuelle native Karten-Zuordnung für ursprünglichen
Cockpit-UID bestätigt: LINK272/drei Käufe/1124,1925USDT Margin,
nächste Preisgrenze7,284. BNB/XRP, sieben andere Dienste/Images,
private Hashes/Key1/1/Control/technisches8/Originalpräfix erhalten.
Originale Browserabnahme nach Neuladen steht aus.

04.12.2026: PR134/main`61ffdab`, dann PR135/main`36c1741` bestätigt;
LINK-Karte vom Nutzer abgenommen.
Neue Einstiege/Nachkäufe scheitern tatsächlich vor POST an der
HTTP-Zahlenprüfung des präzisen internen LINK-Durchschnitts.
[Gezielte Korrektur](bitget-demo-owned-average.md) erhält alle genauen
Werte und die nativen Preis-/Mengengrenzen.79 gepinnte Tests/Build grün,
echte Originalkopie und lesender nativer Marginabgleich bestätigt.
Worker-only ausgerollt, Running/execution true21:55UTC, sieben andere
Dienste/Images/Originalhashes/Key1/1/Control/technisches8/Journalpräfix
erhalten. Tatsächlicher regulärer22:00UTC-Schluss eröffnet BNB:
1,23@473,12,290,9688USDT Eigenkapital, Journal8413 bestätigt.
Zusätzliche XRP-Nachkaufsperre durch bereits bezahltes Funding behoben:
Zulassung verwendet dieselbe native Eigenkapitalbasis wie der Fillpfad;
reale Kosten/Equity/Liquidation bleiben belastet.67 Kapital-/Entryfälle
in66+final1-Läufen sowie echter Offline-Vollrestore grün.
Finaler Worker-only-Rollout22:05UTC erhält alle drei Baskets und
Originalzustände. Fundingfix als separater Folge-PR nach inzwischen
gemergtem PR135. Tatsächlicher XRP-Nachkauf weiterhin signalabhängig.

03.12.2026: PR133/main`0b3b306` verifiziert. Fehlende LINK-Basketdaten
stammen vom noch unbestätigten zweiten nativen Kauf87LINK (gesamt152):
gerundeter Orderpreis und genauerer Positionsdurchschnitt verhindern
bisher den Abgleich. [Native Recovery](bitget-demo-entry-recovery.md)
verwendet tatsächlichen Quote-Gesamtwert und vollständige
Margin-/Funding-/Cashbelege ohne neuen Orderversand.
94 finale Pythonfälle/Build sowie echter kopierter Vollrestore grün:
LINK zwei Käufe,664,1345USDT Eigenkapital, nächste Preisgrenze8,167.
Funding bleibt tatsächlich belastet; aktuelle native Marktbelege
verhindern künstliche Schutzgründe durch den verspäteten Abgleich.
Worker-only ausgerollt, echte einmalige Recovery8268 ohne neue Order;
Running/execution true8281 und frische vollständige LINK-Daten bestätigt.
Sieben übrige Dienste/Images/Control/Key1/1/technisches8/Originalpräfix
erhalten. Ursprüngliche Browserabnahme nach Neuladen bleibt ausstehend.

01.12.2026: PR132/main`15f47ea` bestätigt, Positionskarten vom Nutzer
abgenommen. [Brokerseitige Trailing-Sicherung](bitget-demo-native-stops.md)
und Aktivierungspreis/aktueller ungehebelter Kursgewinn implementiert und
auf Cockpit/H1-Worker ausgerollt. Native Positions-SL werden ohne Löschen
nachgezogen; eigene dauerhafte GET-Wiederherstellung und tatsächlicher
Finanzabgleich verhindern doppelte Verkäufe.
126 Python-/final9 Native-/48 Nodefälle/Typprüfung/beide Builds grün.
Zusätzlich echten veralteten AVAX-Ausstiegskurs behoben: regulärer
Reduce-only-Vollabschluss92,7@6,602, tatsächliche Gebühr−0,36720324USDT,
Journal924/Worker Running. XRP636 noch offen; Trailing ab0,9664USDT.
Erster echter nativer SL noch signalabhängig ausstehend.
Sechs übrige Dienste/Images/Originalhashes/Key1/1/technisches8 und
Journalpräfix erhalten; acht Overlays und kompatible Workerimages bewahren.

29.11.2026: Nutzer bestätigt funktionierende RSI-Anzeige und zwei echte
automatische Demo-Baskets AVAX/XRP. [Positionskarten](
bitget-demo-basket-positions.md) mit bestätigter Margin, eingefrorenem
Rangebudget, letzter Stufenpreis×95%/RSI-Bedingung und aktivem Kernelstop/
Netto-Schätzung implementiert und ausgerollt.83 Python-/47 Nodefälle/
Typprüfung/beide Builds grün. Aktueller nativer Vollrestore bestätigt
AVAX92,7/Margin292,932 und XRP636/Margin292,6554, jeweils3333,30349287
allokiert. Stop noch nicht aktiv; Nachkaufgrenzen6,004/.8742USDT.
Sechs andere Dienste/Images/Key1/1/Originalhashes/technisches8 und aktueller
Journalpräfix erhalten. Kein neuer Handelsalgorithmus oder Anzeigeauftrag.
Erste native Strategie-Fillabnahme abgeschlossen; weitere Nachkäufe/
Trailing-Ausstiege werden nur bei tatsächlichen Signalen geprüft.

25.11.2026: PR130/main`7121439` bestätigt; automatischer Demohandel weiterhin
aktiv. Der [RSI-Leseweg](bitget-demo-h1-signals.md) hatte einen eigenen
Antwortfehler: gültige Signalberichte wurden im privaten HTTP-Dienst gegen
das Walletformat geprüft und als503 verworfen. Eigene strikte Signalprüfung
und passende Antwortweiterleitung korrigiert,121 Python-/30 Nodefälle grün.
Echte öffentliche sieben Coinberichte passieren finales Pythonimage und
unveränderten Browserparser. Executor-only ausgerollt; Cockpit/aktiver Worker/
fünf übrige Dienste, originale Freigaben/Keys/technisches8 und laufender
Journalpräfix erhalten. Originale Dashboard-RSI-Abnahme bleibt ausstehend.

25.11.2026: [Automatischer H1-Demohandel](bitget-demo-h1-worker.md)
operativ aktiv. Originalstart1/sieben Kandidaten/Obergrenze3,
native Profile vorbereitet,300 Indikatorstunden verarbeitet.
Tatsächlicher Status15:56UTC running/waiting_for_h1_signal/execution true;
echter Neustart15:57UTC bestätigt identisches Journal/Receipt13.
Bis dahin keine Strategieorder; kein erzwungenes RSI-Signal.
196 gepinnte Python-/12 Nodefälle/Typprüfung/finale Builds grün.
Cockpit+neuer Worker ausgerollt, sechs andere Dienste/Images und
Schlüssel active1/1/technisches Journal8/Originalhashes erhalten.
Künftige Deployments behalten alle acht Overlays einschließlich H1-Worker.

25.11.2026: PR128/main`0d07c13` bestätigt. Nutzer autorisiert automatischen
Demohandel, originaler Dashboard-Start1 gespeichert. [Dauerhafte Freigabe](
bitget-demo-worker-authorization.md) verbindet eigenen einmaligen
Strategie-Consumer und read-only020 Worker-SQL/AEAD mit ursprünglicher
Zustimmung; kein erfundener OIDC-Kontext.151 gepinnte Fälle/finaler Build grün.
Produktive020 nach privatem Backup; originale001–019/unveränderte sieben
Dienste/Images/privaten Hashes/technisches Journal8 geprüft.
Native drei GETs mit ausdrücklich genehmigter Demo-Ausnahme bestätigen
Flat und9.999,91047862USDT, Bonusfeld bleibt unbekannt.
Kontinuierlicher Worker/native Gesamtzulassung noch in Umsetzung;
automatischer Demohandel noch nicht aktiv.

2026-11-24: PR127/main`e28075e` verifiziert.
[Native Startquellen](bitget-demo-native-start-source.md) verbinden bestehende
Trading-AEAD/Identitäts-/Actorprüfungen mit eigenem Flat-Kontobeleg sowie
native H1-Handels-/Markserien mit dem Workerwarmup. Unbekannte Sicherheiten
bleiben Blocker; keine historischen Käufe/Guthaben.13 neue/133 betroffene
gepinnte Fälle in Gesamtabdeckung (132+final35), finaler Executorbuild/
vier Quellhashes/Imports grün. Echte verpackte öffentliche Demo-Probe:
14 GETs/sieben Coins/300 Stundenpaare/4.200 Kerzen, Ende24.11.2026 21UTC.
Keine private Konto-/Orderabnahme, kein Deployment. Ursprünglicher
Strategie-Consumer und laufende Handelskoordination folgen.

2026-11-24: PR126/main`69dffe6` verifiziert.
[Aktueller Workerstart](bitget-demo-worker-bootstrap.md) trennt heutiges
Kapital von 300 historischen Indikatorkerzen. Native Teil-Tagesbasis statt
erfundenem Mitternachtsguthaben; Forschungs-/Paperlayouts unverändert.
Journal`/7` erhält Kontoquelle/Warmupabschnitte/Vollrestore ohne historische
Käufe/Gebühren/Profite.13 neue/295 betroffene gepinnte Fälle in269+26 Läufen
und finaler Executorbuild/fünf Paketquellhashes/Imports ohne Netz/Mounts/Keys
grün. Producer, Strategie-Consumer und laufender Handelsworker folgen.

Gemergte Dashboard-Steuerung live: Cockpit-only, sechs andere laufende
Dienste/Images unverändert, sieben Overlays erhalten. TLS200/Control GET+POST
anonym401/private mTLS405/Key active1/1/Originalhashes/technisches Journal8
bestätigt. „Start angefordert“ ist gespeicherter Wunsch, noch kein Handel.

2026-11-24: PR125/main`a2f35c6` verifiziert.
[Dashboard-Demosteuerung](bitget-demo-dashboard-control.md) speichert
Coin-Kandidaten, Basketobergrenze und Start-/Pause-Wunsch mit originaler
Session/Pilotidentität/aktueller Rolle und Keymetadaten. Eigene private
signierte Datei/CAS/fsync/atomarer Rename/Readback, Neustart und Statusabruf
nach unbestätigter Änderung geprüft.11 neue/41 betroffene gepinnte Nodefälle
und volle Typprüfung grün. Finaler Cockpitbuild und tatsächlicher
Next-GET/POST mit Default-off ohne Netz/Quell-/Credentialmounts grün.
Originalhashes/sieben laufende Dienste/Images/technisches Journal8 unverändert.
Keine Migration/Abhängigkeit/native Anfrage/Order oder Dienständerung.
Start angefordert bedeutet noch nicht laufender Handel. Eigener Worker/
Consumer/native Zulassung bleiben in Umsetzung.

2026-11-24: PR124/main`c25c767` verifiziert.
[Gemeinsamer Order-/Fundingabschluss](bitget-demo-order-funding-settlement.md)
bestätigt Funding anderer Baskets während terminalen Käufen/Verkäufen und
Funding des vollständig geschlossenen Baskets zusammen mit tatsächlichen
Bills, Cashsaldo und Nullposition. Keine erfundene Kapitalzuordnung.
Journal`/6` bestätigt Order, Funding-IDs und Originalprüfzeitraum atomar;
Restore/ACK-Verlust bleiben GET-only.20 neue/454 betroffene gepinnte Pythonfälle
grün in Gesamtabdeckung (breite453 + finale88).
Finaler Executorbuild/Paketimport/zehn Quellhashes ohne Netz/Mounts/Keys grün.
Originalhashes/sieben laufende Dienste/Images unverändert, technisches
Journal8. Worker/Start-Pause/native Zulassung und ungeklärte Marginzuordnung
bei Käufen/Teilverkauf mit Zielasset-Funding bleiben in Umsetzung.
Automatischer Demo-Handel nicht aktiviert.

2026-11-24: PR123/main`8d78526` verifiziert.
[Tatsächliche Fundingbuchungen](bitget-demo-basket-funding.md) ergänzen
gebuchte Billbeträge, konkrete Wallet-/Marginzuordnung, getrennte Brutto-/Netto-
Kosten und einmalige atomare Verarbeitung samt originalem Quellenzeitfenster
im Basketjournal`/5`. Historische simulierte Basket-/Fundinglayouts bleiben
erhalten.22 neue/434 betroffene gepinnte Pythonfälle grün in Gesamtabdeckung
(breite433-Fall-Regression + finale68-Fall-Gruppe).
Finaler Executorbuild/Paketimport/elf Quellhashes ohne Netz/Mounts/Keys grün.
Lesender Audit: Originalhashes und sieben laufende Dienste/Images unverändert,
technisches Journal8. Nächste operative Schritte: Start-/Pause-Consumer und
H1-Worker einschließlich gemeinsamen Funding-/Orderabgleichs bei offenen
Versandversuchen. Automatischer Demo-Handel weiterhin nicht aktiviert.

2026-11-24: PR122/main`eada41c` verifiziert.
[Native Basket-Ausstiege](bitget-demo-basket-exits.md) verbinden eigene
Reduce-only-Marketpakete, gemeinsame Stopplogik, Basketjournal`/4` und
tatsächliche Konto-/Bill-/Positionsabrechnung. Teilfills behalten die
Restmenge; erst bestätigter Vollabschluss zählt als geschlossener Basket.
Realisierte Verluste werden ebenso tatsächlich erfasst.
20 neue/351 betroffene gepinnte Pythonfälle und finaler Executorbuild/
Paketimport/sechs Quellhashes ohne Netz/Mounts/Keys grün. Lesender Audit:
alle ursprünglichen privaten Hashes und sieben laufenden Container-/Image-IDs
unverändert, technisches Journal8. Automatik noch nicht aktiviert:
operative Fundingbuchungen, native Zulassung, ursprünglicher dauerhafter
Start-/Pause-Consumer und vollständiger H1-Worker bleiben in Umsetzung.

2026-11-24: PR121/main7f69226 verifiziert. Eigener
[nativer Stufenmargin-Abgleich](bitget-demo-basket-margin.md) ergänzt feste
signierte Wallet-/Positions-/Bill-GETs, gemeinsame native Konto-/Positions-
korroboration und Gebührenabgleich ohne UPL als Kaufprincipal.
Originales Before-Image liegt fsync-bestätigt in Basketjournal`/3`,
Restore bleibt GET-only; `/2` wird nicht automatisch verändert.
Funding, Marginänderungen, Transfers und unbekannte Beträge bleiben
ausstehend statt als Kaufmargin gebucht.16 neue/331 betroffene gepinnte
Pythonfälle grün in Gesamtabdeckung; finale77-Fall-Gruppe vollständig grün,
finaler Executorbuild/Paketimport/Quellhashes ohne Netz/Mounts/Keys grün.
Lesender Audit bestätigt alle ursprünglichen privaten Hashes und sieben
laufenden Container-/Image-IDs unverändert; technisches Originaljournal8.
Keine tatsächliche neue Order oder Änderung laufender Dienste.
Operative native Zulassung/Start-/Pause-Freigabe und vollständiger
Worker einschließlich Ausstiegen/Funding bleiben in Umsetzung.

2026-11-24: PR120/main97241f9 verifiziert; Nutzer genehmigt automatischen
Demohandel mit Dashboard-Startfreigabe und wünscht aktuelle RSI-Anzeige.
Eigene [Demo-H1-Signalbeobachtung](bitget-demo-h1-signals.md) über originalen
Session-/Actor-/Tradingmetadaten-/mTLS-Leseweg: sieben Kandidaten,
300 abgeschlossene H1-Kerzen, gemeinsame Decimal-Wilder-Berechnung,
Originalzeiten/Stundencache und einzeln unbekannte Quellen. Anzeige von
RSI/Vorwert/Abstand zu30 und Erstkaufbestätigungen; keine erfundene
Nachkaufgrenze aus Durchschnittseinstand. Startbereich bleibt wahrheitsgetreu
„Noch nicht gestartet“; operative Start-/Pause-Freigabe und vollständiger
Worker/Marginabgleich weiterhin offen.87 betroffene Python-/40 Nodefälle
grün, tatsächlicher schlüsselloser BTC-Abruf RSI44,90848 bestätigt.
Volle Typprüfung/beide finalen Produktionsbuilds grün; gepackter öffentlicher
Collector bestätigt alle sieben Assets mit tatsächlichem Python→TS-Vertrag.
Autorisierter Rollout2db8a86 abgeschlossen: nur Cockpit/Executor erneuert,
fünf Dienste und alle6 Overlays/Flags/privaten Dateihashes unverändert,
Credential active1/1/technisches Journal8 erhalten. TLS200/anonyme neue
Signalroute und Account/alle5 technischen POSTs401, privates mTLS405.
Keine Order durch Deployment; originale Dashboardabnahme angefordert.

2026-11-24: PR119/maine6e5b46 verifiziert. Eigene
[native Basket-Marketanbindung](bitget-demo-basket-native-orders.md)
verbindet Journal mit Trading-AEAD/HMAC, eigener stabiler Clientkennung,
separater Approval-/Packetdomäne und GET-only nach Versuch. Native Fill-/
Gebühren-/Gesamtpositionsabgleich einschließlich RSI-Nachkauf/gemittelter
Position implementiert; ungeklärte Margin bleibt ausstehend.
18 neue/263 verschiedene gepinnte Pythonfälle grün; Executorbuild/Import
ohne Mounts grün. Keine tatsächliche neue Order oder Serviceänderung.
Operative Quellen-/Margin-/Strategiefreigabe und Worker folgen.

2026-11-24: PR118/mainfa7f922 verifiziert. Eigenes
[dauerhaftes H1-Basketjournal](bitget-demo-basket-journal.md) mit vollständigem
Replay, externer bestätigter Präfixbindung und fsync-Versandmarke vor
injiziertem Sender implementiert. Neustart nach Versuch ist GET-only;
unsent Vorbereitung kann ohne Kaufstufe verworfen werden. Echter Kindprozess-
abbruch/Parallelversuch/Schreibfehler und Datei-/PID-/Inodeänderungen geprüft:
22 neue/177 verschiedene gepinnte Fälle und82 Subtests vollständig grün.
Native Quellen-/Orderports und originale Dashboard-Startfreigabe folgen;
keine neue tatsächliche Order oder Serviceänderung.

2026-11-24: PR117/main89a511c verifiziert; technischer Demo-Roundtrip
abgeschlossen. Eigener [H1-Basket-Kaufabgleich](bitget-demo-h1-basket-entries.md)
verbindet RSI/Staffel und Kaufmargin×2 mit tatsächlicher Menge, Fillkurs,
Gebühr und bestätigtem Stufendebit. Kumulative Teilfills zählen einmal;
fehlende Belege bleiben ausstehend, Marketabweichungen werden wahrheitsgetreu
gebucht. Fünf reguläre Stufen/manuelle sechste, finanzierte Plätze und
6-/8-%-Warnungen geprüft.21 neue/155 verschiedene gepinnte Fälle plus69
Subtests grün; eigene dauerhafte
Worker-/Orderanbindung und originale Dashboard-Startfreigabe folgen.

2026-11-24: [Abschluss-Test](bitget-demo-market-close.md) implementiert:
eigene Vorbereitung/Zustimmung, exakt bestätigte ursprüngliche BTC-Menge,
Market Reduce-only, derselbe einmalige Journal-/Consumerablauf.
Frische Originalposition und Pendingfamilien geprüft; Preisanstieg über
den20USDT-Testwert verhindert keine Reduzierung. Nullposition, gemeldete
Ein-/Ausstiegsgebühren und aktueller Kontowert werden separat abgeglichen.
Teilfill/Unknown werden nicht als vollständiger Abschluss ausgegeben.
173 Python-/75 Nodefälle, volle Typprüfung und beide Produktionsbuilds
grün. Bestehendes tatsächliches Eröffnungsjournal unverändert Revision4.
Operativer Rollout inklusive finaler Launcherweiterleitung0ad9681
abgeschlossen: sechs Originaloverlays/Key active1/1 und sämtliche
Journaldateihashes erhalten, Revision4. TLS/Auth/mTLS geprüft;
Abschluss aus originaler Dashboard-Sitzung angefragt. PR117 bereit.
Nutzer bestätigt anschließend vollständigen Abschluss und Nullposition.
Journal-/Checkpoint-Hashkette Revision8: genau zwei Vorbereitungen/
Versände/ACKs/Fills und zwei verbrauchte Zustimmungen.
Abschluss0,0003BTC zu61.207USDT, Gebühr−0,01101726USDT;
private native Beobachtung+Kontolesen completed/3822ms/200/00000.
Technischer Eröffnungs-/Abschlusstest `DONE`; nächster Schritt ist die
operative H1-/Basketanbindung mit Kaufmargin×Hebel.

2026-11-24: PR116/mainc336f86 verifiziert. Nutzer bestätigt die erste
tatsächliche Demo-Marketorder mit Screenshot und Cockpit-Positionsabgleich:
0,0003BTC,2× isoliert, vollständig ausgeführt zu61.425,7USDT,
gemeldete Gebühr−0,01105662USDT. Dauerhafte Journal-Hashkette und
Checkpoint lesend bestätigt: Revision4, genau eine Vorbereitung/ein
Versand/ein ACK/eine Beobachtung/ein verbrauchter Consent.
Private native Statusdiagnose completed/2132ms/200/00000.
[Eröffnungsabnahme](bitget-demo-market-runtime.md) abgeschlossen.
Nächster Schritt ist der kontrollierte Reduce-only-Marketabschluss mit
Gebühren-/Kontostandsabgleich, danach der H1-Basketablauf im Demokonto.

2026-11-23: PR115/main3ae310e verifiziert. Erster Demotest scheitert
vor dem Executor, Journal und private Testverzeichnisse leer. Ursache
ist der Vergleich der internen Next-Requestadresse mit dem öffentlichen
Cockpit-Origin. [Proxy-Fix](bitget-demo-market-runtime.md) behält feste
Browser-Origin-/CSRF-/Sessionguards und öffentlichen Consent-Origin.
Alle drei Orderphasen und gefälschte Header in73 gepinnten Nodefällen
geprüft; volle Typprüfung/finaler Build grün. Fix861091d live:
nur Cockpit erneuert, sechs Dienste/Key active1/1 und leeres Testjournal
unverändert. TLS/Auth/mTLS geprüft, Overlays/Rollbackbelege erhalten.
PR116 erstellt, originale Dashboard-Vorbereitung angefragt; native
Fillabnahme bleibt offen.

2026-11-23: PR114/main563d49c verifiziert. Nutzer verlangt den Demoteststart.
[Operative Testanbindung](bitget-demo-market-runtime.md) verbindet
Vorbereitung, exakte Marketzustimmung, dauerhaften einmaligen Versand
und Status-/Positionsabgleich mit Originalsession/mTLS/Trading-AEAD.
134 Python/72 Node/volle Typprüfung grün, echte lokale ASGI-/mTLS-Kette
mit realer Quota und privaten Dateien, Broker/Actor synthetisch.
Private persistente UID10003-Testverzeichnisse vorbereitet. Autorisierte
Produktionsbuilds/Rollout folgen; echte Bitget-Abnahme anschließend aus
der ursprünglichen Dashboard-Sitzung. Noch kein tatsächlicher Auftrag.

2026-11-23: Operativer Marketteststand199b1fc ausgerollt. Beide finalen
Builds/Pakethash geprüft; nur Cockpit/Executor erneuert, fünf andere
Dienste und Demo-Key active1/1 unverändert. Beide Testflags aktiv,
TLS200/anonyme Konto-/Vorschau-/alle3 Orderrouten401/privates mTLS405
geprüft. Originaloverlays und private Rollbackbelege erhalten.
Nutzerstart aus eigener Dashboard-Sitzung angefragt; kein Auftrag durch
das Deployment und noch keine tatsächliche Fillbestätigung.

2026-11-23: PR113/mainac1246b verifiziert. Nutzer genehmigt das kleine
technische Demo-Testprofil und wählt Market. [Market-Testvertrag](bitget-demo-btc-market-test.md)
ergänzt eigene Mengenprojektion mit1% Planungspuffer, richtige native
Market-Höchstmenge/Unknowns, signierte separate Zustimmung, Market-POST,
dauerhaftes Journal und tatsächliche Fillabnahme. Die Vorschau zeigt
Schätzungen statt garantierter Limitbeträge.215 Python/27 Node/volle
Typprüfung/beide gepinnte Builds grün; tatsächliches Node→Python-Market-
Paket über Consumer/AEAD/Journal mit synthetischem ACK abgenommen.
Öffentliche native Probe ergibt0,0003 BTC/18,38613 USDT bei2×.
Keine operative Sendroute oder echten Orders;
der nächste Schritt verbindet ursprüngliche Quelle/Issuer mit persistentem
Versand/Status und führt den genehmigten kleinen Demotest aus.

2026-11-23: PR112/main dc879b3 verifiziert. Eigene
[konkrete BTC-Orderzustimmung](bitget-demo-btc-order-consent.md) bindet
Original-HTTP/CSRF/Session, aktuelle Rolle/Metadaten und exakten Intent/
Outboxbeleg.197 Python/23 Node/Typprüfung/Executorbuild grün, tatsächliche
Node→Python→Consumer→AEAD/Outbox-Kette mit synthetischem Broker-ACK geprüft.
Kein echter Auftrag oder operative Route. Begrenztes
[technisches Testprofil](bitget-demo-small-test-policy.md) zur Entscheidung
vorgeschlagen, um die tatsächlich fehlenden Brokerangaben für einen
einzelnen20-USDT-Demotest bewusst zu behandeln.

2026-11-23: PR111/mainbf5ddbe verifiziert und Bonusguthaben-Fix ausgerollt.
Nur Executor erneuert, sechs andere Dienste/Key1/1 unverändert; TLS/mTLS/
Anmeldeschutz geprüft. Nutzer wünscht kleinen BTC-Demo-Test. Der
[dauerhafte Freigabeverbrauch](bitget-demo-order-consumer.md) ergänzt
den Versandkern gegen erneuten Verbrauch nach Konkurrenz/Neustart:
185 gepinnte Pythonfälle/Executorbuild grün. Operative Orderroute/Issuer/
Accountbasis und native Limits/Kosten weiterhin offen; kein Auftrag.
Originaler frischer Grant-Abgleich erfolgreich mitelf GETs/3952ms/200/00000;
beide nativen Kontoquellen liefern keinen Grantbetrag. Nutzer bestätigt
weiterhin die Bonus-/Maximalmengenwarnung; kein Nullbetrag erfunden.

2026-11-23: PR108/mainad32086 verifiziert; Nutzer bestätigt vorbereiteten BTC.
Die [BTC-Testvorschau](bitget-demo-btc-test-preview.md) ergänzt Dashboard/
Portfolio um frische BTC-Konfiguration, vollständige Konto-/Pendingprüfung
und genaue 20-USDT-Ordervorschau bei2×. Fehlende Kontofelder werden benannt.
167 Python/47 Node/Typprüfung/finale gepinnte Builds grün. Öffentliche native
Demo-Marktprobe liefert gültige0,0003-BTC-Vorschau; private Abnahme nach
Rollout offen. PR109/main6d741a3 jetzt verifiziert und nach Nutzerbestätigung
ausgerollt: nur Cockpit/Executor erneuert, fünf andere Dienste unverändert,
TLS200/anonyme Reads401/privates mTLS405, Key active1/1. Originaler privater
BTC-Abruf jetzt erfolgreich:11 GETs/4044ms/200/00000, sichtbare Vorschau
vom Nutzer bestätigt. Neue Nutzervorschau12:23:39 bestätigt nun
BTC isoliert/einseitig/2× und passende Profileinstellung.
Bonusguthaben/Maximalmenge unbekannt, Kosten/ältere Scopefreigabe offen.
Kein Auftrag.

2026-11-23: PR110/maina532e07 verifiziert. Der BTC-Lesepfad gleicht
das dokumentierte Grant-Feld der Kontoliste mit der ohnehin abgefragten
BTC-Einzelkontoantwort ab. Fehlende Listenwerte können durch bestätigte
BTC-Werte ergänzt werden; Widersprüche werden abgelehnt. Positive Beträge
bleiben Sicherheitenwarnungen, beidseitig fehlende Werte unbekannt.
176 gepinnte Pythonfälle/Executorbuild grün; keine zusätzliche Abfrage,
Frontendänderung oder Orderfreigabe. Rollout erledigt; native Quellenabnahme folgt.

2026-11-22: native Startdiagnose bestätigt einen Laufzeitfehler: zehn
erfolgreiche Bitget-GETs benötigen5265ms und überschreiten5s.
Der [Fix](bitget-demo-startup-check.md) überlappt unabhängige Lesegruppen
mit maximal3 Workern bei unveränderten Quoten-/Credential-/Zeitprüfungen.
Weitere native Antwort in4371ms: `entrustedList:null,endId:null`;
eigener Startupadapter unterstützt genau diese leere Abschlussseite,
Originalclock/alte Readverträge erhalten. Weitere5246ms bei15 GETs durch
gemeinsame Queue ohne Gruppenbarriere behoben; nur Executor
betroffen. Originaler Nutzerabruf jetzt erfolgreich:15 GETs/4551ms,
HTTP200/00000 und private Abschlussdiagnose ohne Fehler. Nutzer bestätigt
Browserbericht mit Cross/Hedge/10×-Abweichungen. Unbekannte Sicherheiten
werden als unbekannt gemeldet, nicht als belegte Margin.161 Offlinefälle grün.

2026-11-22: PR106 gemergt, Startprüfung nach Nutzerfreigabe ausgerollt.
Nur zwei Dienste erneuert; TLS/mTLS/Anmeldeschutz und unveränderter Key geprüft.
Erster Nutzerabruf unbestätigt, private technische Diagnose installiert.
[Orderkern und BTC-Vorschau](bitget-demo-order-dispatch.md) verwenden bestehende
Outbox/Trading-AEAD, bleiben ohne operative Orderfreigabe/HTTP-Route.
Öffentliche Demo-Maximalmenge unbekannt; keine echten Orders.

2026-11-22: Nutzer bestätigt Demo-Aufladen auf 10.000 virtuelle USDT und
passenden Cockpitstand. [Demo-Startprüfung](bitget-demo-startup-check.md)
ergänzt manuelle Sicht auf sieben Coin-Einstellungen und fünf Auftragsarten.
Originale Sitzung/Trading-AEAD und begrenzte private GETs, keine Orders oder
automatischen Kontoänderungen. Nächster Schritt nach Merge/Rollout:
nativer Bericht, Kosten-/Auftragsabdeckung und Dispatcher/Testvorschau.

2026-11-21: [Demo-Konto-Sync](bitget-demo-account-sync.md) implementiert:
eigener lesender mTLS-Pfad über den vorhandenen verschlüsselten Demo-Key,
USDT-Kontowert, freie Margin, UPL und Positionen im Dashboard/Portfolio,
30s-Aktualisierung mit Quellezeit. Standardmäßig aus; separate
Rolloutfreigabe und erster tatsächlicher Abruf nach gültiger Anmeldung folgen.
Keine neue Migration, Keyänderung oder Orderausführung.

2026-11-21: [erste tatsächliche Demo-Keyregistrierung](bitget-demo-trading-runtime.md)
erfolgreich: active/revision1/storage1, verschlüsselter Datensatz und passender
completed019-Beleg. Holdings-Recht ergänzt und native Demo-UID/Parent anhand
des bestätigten Kontobezugs privat korrigiert, Originalbackup erhalten.
Native UID/Rechte passen; API/Cockpit gesund, keine Orders. Nutzer bestätigt
Erfolg; native ganze Konto-/Kosten-/Quotaabnahme folgt.

2026-11-21: Nutzer bestätigt Passkeyregistrierung; tatsächliche Bitget-
Demo-Keyeinrichtung scheitert nach Freigabe. Vier failed-Completionbelege,
kein gespeicherter Key. Netzwerk/TLS/Zeit geprüft; [private native Diagnose](bitget-demo-trading-runtime.md)
ohne Zugangsdaten ergänzt und eigener Executor aktualisiert.37 Offlinefälle
grün. Neuer Versuch: Bitget akzeptiert API-Daten (200/00000), eigene
Rechteprüfung lehnt zusätzliches Margin-smow ab. UID/Parent passen ebenfalls
nicht zur vorbereiteten Bindung. Nutzer vertagt Arbeit und erstellt neuen
Demo-Key ohne Margin/weitere Writes; danach nativen Identitätsabgleich erledigen.

2026-11-20: [Admin-E-Mail-Einstellungen](admin-email-settings.md) öffentlich aktiv:
reguläre Codebestätigung, geschützter SMTP-Login und eigener verschlüsselter
Store.25 Node/3 Offline-Issuerfälle/Build grün. PR99 gemerged, Rollout genehmigt;
TLS200/Admin401/Demo401 und gesunde Dienste geprüft. Nutzer trägt SMTP-Login ein
und bestätigt den Code; erstes Ticket danach bereits autorisiert.
2026-11-21: tatsächliche aktuelle Bestätigung geprüft, erstes Ticket angefordert,
ausgestellt und SMTP-Handoff bestätigt. User registriert seinen Passkey;
Ticket-Helferstdin korrigiert,4 Offlinefälle und tatsächlicher Node-Proofread grün.

2026-11-19: [Demo-Runtime](bitget-demo-trading-runtime.md) nach gemergtem PR97
und ausdrücklicher Nutzerfreigabe öffentlich ausgerollt.001–019 geprüft,
Kontobindung und private mTLS/API/Cockpit gesund. Der erste Nutzer-Passkey
steht noch aus; keine echte Brokerkeyaufnahme oder Orders.

2026-11-19: [Operativer Demo-Key-Zugang](bitget-demo-trading-runtime.md)
verdrahtet, private Benutzerkonfiguration vorbereitet. Demo ohne IP-Bindung
nach Nutzerangabe ausdrücklich berücksichtigt. Rollout nach Merge/Freigabe;
native Registrierung im Dashboard folgt, Orders bleiben aus.

2026-11-19: [gemeinsame Handelskey-Abnahme](bitget-demo-trading-acceptance.md)
mit449 tatsächlichen HTTPS/BFF/API/PG/AEAD-/Executorprüfungen bestanden.
Operative private/native Einrichtung folgt; öffentliche Eingabe weiterhin aus.

2026-11-19: [geschützter Handelskey-Dashboardablauf](bitget-demo-trading-dashboard.md)
mit eigener Seite/Formular/Passkey/Consent und privatem mTLS-Transport.
1388 Fälle plus121 Interopassertions grün. Gemeinsame laufende Tradingabnahme
und operative Einrichtung folgen; öffentlicher Eingang weiter aus.

2026-11-19: [Handelskey-API](bitget-demo-trading-api.md) ergänzt eigene
Passkey-Endpunkte und sichere Rechte-/Metadatenanzeige.427 Prüfungen grün.
Eigene BFF-/Browser-/private HTTP-Anbindung und operative Abnahme folgen.

2026-11-19: [Handels-Passkey und privater Executor](bitget-demo-trading-passkey.md)
verbinden dauerhafte einmalige Freigabe und atomare Speicherung in Fixture019.
Eigene API-/BFF-/Dashboardanbindung und operative Abnahme folgen.

2026-11-18: [Demo-Handelsstore](bitget-demo-trading-store.md) und aktuelle
Provider-/Metadatengrundlage in isolierter Fixture018 geprüft.
Eigene Trading-Passkey-/Dashboardanbindung bleibt der nächste Schritt.

2026-11-17: Nutzer bestätigt Demo-Read-Write für Futures und Spot.
[Eigenes Handelskeyprofil](bitget-demo-trading-profile.md) prüft und
verschlüsselt diesen Umfang separat; dauerhafte Dashboardanbindung folgt.

2026-11-17: Der [Demo-Einrichtungsbereich](bitget-demo-dashboard-setup.md)
erhält einen sichtbaren Einstieg auf der Sicherheitsseite und erklärt die
offene Freischaltung. Echte Keyeingabe und öffentlicher Rollout bleiben offen.

Stand 2026-11-07: Der Auftrag oben bleibt als ursprünglicher Projektprompt erhalten.
Planung und Interview nach `SKILLS/grill-me/SKILL.md` sind durch Q31 bestätigt.
Die lokale M1-Umsetzung läuft: Compose, MFA-/API-/Cockpitfundament und
Crypto-Kern sowie immutable Marktdaten und tenantgebundene Offlinebacktests
mit grafischen Ergebnissen. Aktueller Start: [infra/README.md](../infra/README.md).
Der eigene Futures-Paperpfad samt lokaler Cockpit-Recovery ist umgesetzt.
Der separate [Classic-Demo-Auftragsvertrag](bitget-futures-demo.md) startet
mit unsignierten Plänen und Teilfill-/Positionsmengenabgleich.
Die [private Demo-Outbox](bitget-demo-outbox.md) erhält Aufträge dauerhaft
über Prozessabbrüche. Native Ausführung, Kontobindung und Kostenabnahme
folgen ohne Liveaktivierung.
Der [Demo-Accountcheck](bitget-demo-account-check.md) erkennt Abweichungen
zwischen eigenem Outboxstand und Wallet-/Positions-/Order-/Trigger-Snapshots;
der Reader erteilt noch keine Brokerfreigabe.
Die [Demo-Kontopfadregistry](bitget-demo-account-registry.md) bindet
kooperierende Writer unter einem gemeinsamen privaten Root dauerhaft
an das Originaljournal. Native Demo-Key-/UID-Provenienz bleibt offen.
Der [getrennte Demo-Lesezugang](bitget-demo-read-transport.md) bindet
signierte feste Requests an diese Registry und eine aktuelle geschützte
Providerdeklaration. Tatsächlicher Provider/Keyeinrichtung und native
Endpointabnahme fehlen; keine automatische Brokeraktivierung.
Der [eigene verschlüsselte Demo-Providerkern](bitget-demo-secret-provider.md)
trennt Demo-/Normal-Purpose kryptografisch. Dauerhafte Demo-Purpose-/Passkey-
Einrichtung und geschützte Dashboard-Eingabe werden als Nächstes angebunden.
Demo-Key wird ausdrücklich im Bitget-Demo-Modus erstellt, Live später separat.
Der [dauerhafte Demo-Store](bitget-demo-credential-store.md) ergänzt inzwischen
einen eigenen Kontomodus/Ciphertextdatensatz und aktuellen tatsächlichen
DB-Actor-/Epoch-/Reauth-/Readyreader mit CAS und atomarem Audit.
Additive014 ist nur in der isolierten Fixture angewendet.
Die [eigene Demo-Passkey-Zweckfreigabe](bitget-demo-passkey-purpose.md) ergänzt
inzwischen Fixture015, getrennte signierte Assertionprüfung und einmaligen
Consume-/Lockclient. Der [eigene private Demo-Executor](bitget-demo-passkey-executor.md)
verbindet dies mit014-Storewrite und eigenem atomarem016-Abschluss.
Die [eigene interne Demo-API](bitget-demo-passkey-api.md) ergänzt fünf
standardmäßig gesperrte Proof-/Consent-Routen über015 mit getrennten Domains.
Der [eigene private Demo-BFF](bitget-demo-bff-flow.md) ergänzt tatsächliche
WebAuthnprüfung, Demo-Consent/Signing und getrennten mTLS-Executortransport
mit injizierten vertrauenswürdigen Adaptern.
Der [eigene Metadatenzugriff und Cockpit-Serveradapter](bitget-demo-metadata-provider.md)
verbinden aktuelle Serversitzung/APIassertions mit dem getrennten Demo-Kontostand.
Der [eigene geschützte Demo-Browserablauf](bitget-demo-browser-flow.md) ergänzt
Formular, Passkey/Consent und getrennte Next-Routen mit fest gesperrtem Provider.
101 neue/881 gepinnte Cockpitfälle, Typecheck/Build grün. Private
Identitätsverdrahtung, kombinierte laufende und native Abnahme folgen.
Der [eigene private Demo-Dateiprovider](bitget-demo-private-identity.md) ergänzt
nun Originaldatei-/Fingerprint-/TLSprüfung und explizite Serverfactory mit
unabhängig gelesenem API-Benutzer.33 neue/914 gepinnte Cockpitfälle grün.
Die operative Installation und native Demo-Key-/Readabnahme folgen;
echte Demo-Keys werden weiterhin nicht angenommen.
Die [gemeinsame isolierte Demo-Abnahme](bitget-demo-local-acceptance.md) verbindet
inzwischen den HTTPS-BFF mit echter API, PostgreSQL und getrenntem privaten
Python-Executor. Registrierung, Neustart, Widerruf und unbestätigte Antwort
nach erfolgreichem Commit werden zusammen geprüft. Sitzung und
Brokerprovenienz bleiben synthetisch; native Demo-Key-/Readabnahme folgt.
438 tatsächliche gemeinsame Prüfungen und54 gepinnte Python-Fälle/35
Unterfälle bestanden; normaler Browserprovider weiterhin gesperrt.
Der [eigene native Registrierungsprüfer](bitget-demo-native-provisioning.md)
ergänzt inzwischen private MAC-gebundene Herkunftsfreigabe, ursprüngliche
Dateibindung und einen festen signierten Demo-Identitäts-GET mit exakter
Konto/IP/Rechteprüfung.115 gepinnte Fälle/84 Unterfälle grün; Schlüssel und
Brokerantworten synthetisch. Herkunft ist eine Betreiberattestation,
operative Einrichtung und echte Brokerabnahme bleiben erforderlich.
Der [private Demo-Key-Prüfaufruf](bitget-demo-private-probe.md) ermöglicht
nun eine explizite einmalige Operatorprüfung am Terminal mit verdeckter
Schlüsseleingabe und privatem Ergebnisbeleg.135 gepinnte Fälle/84 Unterfälle,
einschließlich echtem Linux-PTY, grün; Brokerantworten synthetisch.
Private reale Metadaten-/Keyvorbereitung und native Abnahme folgen.
Classic-Bitget-Readkern, AEAD-Envelopes und ein gebundener persistenter
Credentialstore sind mit synthetischen Daten geprüft. Die private Einrichtung
verbindet sie mit einmaligen Actionfreigaben und einem Entwicklungs-Dateiprovider.
Geschützte echte Keyeingabe, BFF-MFA-Schrittflow und Betriebsschlüssel befinden
sich weiter in Umsetzung.
Geschützte Konto-/Verbindungsmetadaten sind im Cockpit verfügbar. Der Nutzer
hat einen zusätzlichen Cockpit-Passkey bestätigt, weil Authelia-Reauth keinen
frischen zweiten Faktor belegt. Dauerhafte Registry und lokales Browser-
Enrollment mit administrativem Einmalticket sind implementiert. Kontoänderungen
bleiben bis zur zielgebundenen Assertionfreigabe und Geräteabnahme gesperrt.
Details: [passkey-step-up.md](passkey-step-up.md).
Der dauerhafte zielgebundene Aktionsnachweis007 ist intern implementiert.
Browseraktivierung und Verbindung zur tatsächlichen Credentialeinrichtung
folgen separat: [passkey-action-proofs.md](passkey-action-proofs.md).
Die ausdrücklich freigegebene öffentliche Entwicklungsvorschau ist aktiv.
Beide Domains haben gültige Let’s-Encrypt-Zertifikate; MFA, bestehende
Researchdaten und Backtestdiagramme sind mit48 HTTPS-Prüfpunkten bestätigt.
Zugang und verbleibende Betriebsabnahmen: [https-entry.md](https-entry.md).

- Gesamtkonzept: [concept.md](concept.md)
- Technischer Entwurf: [architecture.md](architecture.md)
- Strategien, Risiko und Nachweisverfahren: [trading.md](trading.md)
- Meilensteine: [roadmap.md](roadmap.md), Aufgaben: [tasks/board.md](tasks/board.md)
- Bestätigte und offene Entscheidungen: [interview.md](interview.md)

Noch nicht bestätigte Vorschläge sind ausdrücklich als solche gekennzeichnet.
Langfristige Profitabilität kann nicht zugesichert werden; sie wird anhand
reproduzierbarer Nettoergebnisse und festgelegter Risikogrenzen bewertet.
