# Kontoabgleich und Orderkern für Bitget Echtgeld

Der Produktionsrollout des [Echtgeld-Lesezugangs](bitget-live-read.md) ist
seit 09.12.2026, 20:04 Uhr MEZ aktiv. Migration 025 und die private
PostgreSQL-TLS-Regel sind installiert. Cockpit, API und der neue Leseexecutor
wurden geprüft. Der Demo-Worker meldet laufende Ausführung. Sein
Journalpräfix und alle 35 erfassten privaten Dateien wurden verifiziert.
Der Futures-Schlüssel des persönlichen Kontos wurde am 10.12.2026
bestätigt. Der lesende H1-Beobachter prüft das Handelsprofil in Produktion.
Bitget hat am 10.12.2026 nach der bestätigten Leerkontoprüfung One-Way
für USDT-M sowie isolierte Margin und 2× Hebel für AVAX, BNB, BTC, ETH,
LINK, SOL und XRP bestätigt. Das Bonusguthaben (`grant`) bleibt unbekannt,
weil die Kontoantworten dafür ein leeres Feld liefern.

## Gemeinsames Futures-Konto

Der neue Classic-Adapter prüft die fest gebundene Kontoidentität und
Server-IP. Er liest die freie und isoliert verfügbare USDT-Margin, alle
Positionen, das Profil des vorgesehenen Kontrakts sowie die vollständigen
Seiten für laufende und teilgefüllte Orders, normale und nachlaufende
Trigger sowie TP/SL. Die Quellen für eine Entscheidung müssen innerhalb
desselben Fünf-Sekunden-Fensters liegen.

Manuelle Positionen oder Orders schließen den betroffenen Kontrakt für
einen weiteren CBT-Start aus. Andere Kontrakte bleiben für eigene Trades
verfügbar. Ihre Belegung kann die freie Margin und damit das Budget für
neue CBT-Baskets reduzieren. Abweichungen bei bereits zugeordneten
CBT-Positionen sperren weitere Einstiege bis zum Abgleich. Der Worker
prüft die Buchungen anhand des gesicherten Kontostands vor dem
Orderversuch.

Das Käuferbudget begrenzt die Planung gemeinsam mit den vollständigen
laufenden Reservierungen und der tatsächlich verfügbaren Margin. Die
native Auftragsgröße wird gegen Mindestmenge, Mindestnotional, Schrittweite
und Market-Höchstmenge geprüft. Der öffentliche USDT-M-Kontraktabruf aus
dem Produktions-Leseexecutor bestätigte die Market-Höchstmenge für alle
sieben CBT-Kandidaten. Die getrennte Wirkung von Gebühren, Funding und
Ausführungspreisen bleibt Teil des Abgleichs vor der Freigabe.

## Futures-Schlüssel und Wiederanlauf

Seit Migration 026 verwendet die
[Schlüsseleinrichtung](bitget-live-futures-key.md) denselben Futures-Key
für die Kontoabnahme und die spätere Handelsanbindung. Beim Wechsel von
einem bestehenden Leseschlüssel prüft das Cockpit dieselbe Bitget-UID
und Parent-UID. Der Futures-Schlüssel hat einen eigenen
Verschlüsselungskontext und wird per Passkey hinterlegt.

Der Echtgeld-Orderkern verwendet eine eigene Kennung je Auftrag. Er
schreibt den Versuch vor dem Netzwerkaufruf synchron in ein privates,
authentifiziertes Journal. Der vorbereitete
[Wiederanlauf](bitget-live-h1-observer.md) liest den ursprünglichen Auftrag
und die zugehörigen Ausführungen über GET mit dem Futures-Schlüssel.
Ein Widerruf des Schlüssels beendet auch diesen Lesezugriff. Eine native
Stornierung ohne Füllung wird erst mit einem passenden späteren
Kontoabgleich abgeschlossen. Füllungen bleiben bis zur Prüfung der
tatsächlichen Margin und Finanzierung offen.

## Finanzieller Wiederanlauf und Tradingjournal

Der Orderversuch kann den nativen Margin- und Walletstand vor dem
Aufruf zusammen mit dem ursprünglichen Basket-Zyklus synchron sichern.
Der Wiederanlauf liest die alte Order, alle Füllungen, den späteren
Finanzstand und die vollständige native Bill-Paginierung über GETs.
Der Abgleich verwendet die tatsächlichen Unterschiede bei Margin und
Wallet ohne offene Kursgewinne. Er prüft Gebühr, realisierten Kurs-PnL
und Funding über unabhängige Börsenquellen. Broker-ACKs und unbekannte
Buchungen lassen den Versuch offen.
Belegtes Funding anderer Positionen erklärt den Kontostand. Eine
Zuordnung zum CBT-Ergebnis erfordert separat bestätigten Basketbesitz.
Die Journalprüfung für die Orderzulassung leitet den CBT-Besitz aus
bestätigten Einstiegen ab. Sie hält den ursprünglichen Basket-Rahmen über
einen Neustart und bei Kapitaländerungen fest. Erst der vollständig
abgeglichene Ausstieg gibt diese Reservierung frei. Manuelle Positionen
auf einem anderen Kontrakt bleiben vom CBT-Bestand unabhängig.

Nach erfolgreichem Abgleich lässt sich die bestätigte Order aus dem
authentifizierten Journal identisch wiederherstellen. Eine bestätigte
Stornierung ohne Füllung erscheint nicht im Tradingjournal. Migration
028 erlaubt einem getrennt gebundenen Echtgeld-Worker, die bestätigten
Füllungen mit Modus Echtgeld einmalig zu veröffentlichen. Die vorhandene
Journalansicht zeigt einen Basket bis zum vollständig bestätigten
Verkauf als aktiv. Der Benutzer des lesenden H1-Beobachters kann keine
Echtgeld-Füllungen veröffentlichen.

Die erste finanzielle Abnahme umfasst dokumentierte Order- und
Kontobuchungen. Fremde Trades im Abgleichsfenster, ungeklärte
Umbuchungen und Funding mit fehlender unabhängiger Zuordnung bleiben
offen. Eine frühere Pilotfreigabe ist weiterhin auf den ersten
freigegebenen Auftrag begrenzt.

## Börsenseitiger Trailing-Schutz

Ab fünf Prozent ungehebeltem Gewinn über dem gewichteten Einstieg
sperrt die Strategie weitere Nachkäufe und legt einen nativen
Bitget-Positionsstopp über die gesamte bestätigte CBT-Position an. Sie
berechnet den Trigger aus H1-Supertrend und der Kostendeckungsschwelle
einschließlich erfasster Gebühren und Finanzierung sowie kalkulierter
Ausstiegskosten. Der Trigger wird auf den Preisschritt gerundet und kann
nur steigen. Bitget löst den Verkauf bei Erreichen des Triggers als
Market-Order aus.

Das Journal sichert Platzierung und Änderung vor dem Broker-Aufruf.
Nach einer unklaren Antwort liest der Worker den ursprünglichen Plan
und dessen Historie. Solange der Plan ungeklärt ist, bleiben weitere Worker-Orders
gesperrt. Der Ausstieg erscheint nach bestätigter
Börsenausführung und vollständigem Abgleich von Füllungen, Wallet und
Buchungen im Tradingjournal.

## Start, Pause und weitere Baskets

Unter **Crypto Settings → Bitget Echtgeld → Automatischer Echtgeldhandel**
wählt der Nutzer die Coin-Kandidaten und die Obergrenze von drei bis sieben
gleichzeitigen Baskets. Eine Passkey-Bestätigung bindet die Auswahl an
das Echtgeldkonto, dessen aktuellen Futures-Schlüssel und das freigegebene
CBT-Handelskapital. Diese Freigabe gilt für neue H1-Orders und Folgezyklen.
Eine Änderung der gewählten Grenzen oder des CBT-Kapitals benötigt eine
erneute Startfreigabe. Die Reservierungen laufender Baskets bleiben an
deren ursprüngliches Budget gebunden.

Die Steuerung folgt dem Demo-Worker. Sie klärt offene Versuche und
verwaltet Positionen und Stops vor neuen Käufen. Pause stoppt Einstiege
und Nachkäufe. Ein komplett abgeglichener Ausstieg gibt den Platz frei.
Ein Folgezyklus auf demselben Coin erfordert zwei passende geschlossene
H1-Kerzen nach dem Ausstieg. Ein übernommener Orderversuch wird mit seiner
ursprünglichen Kennung per GET weiter geprüft.

Pro Kontrakt gibt es höchstens einen offenen CBT-Basket und einen eigenen
Bitget-Stopp. Der Worker sendet pro Konto jeweils einen Market-Auftrag und
wartet dessen Abgleich ab. Bitget kann mehrere Stopps im selben Fenster
ausführen. Deren Zuordnung stützt sich pro Kontrakt auf den ursprünglichen
Plan, die native Child-Order und deren Füllungen. Wallet, Positionsmargin
und die vollständigen Börsenbuchungen werden für das gemeinsame Fenster
geprüft und in einem Journalschritt bestätigt.

Migration 031 übernimmt bestehende Freigaben mit unverändertem Umfang.
Eine neue Startfreigabe für den Dauerbetrieb ist im Cockpit sichtbar und
setzt eine eigene Passkey-Bestätigung voraus.

Weitere Nutzerkonten erhalten eine getrennte [Bitget-Worker-Einrichtung](bitget-managed-workers.md).
