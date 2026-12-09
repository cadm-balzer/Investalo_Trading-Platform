# Kontoabgleich und Orderkern für Bitget Echtgeld

Der Produktionsrollout des [Echtgeld-Lesezugangs](bitget-live-read.md) ist
seit 09.12.2026, 20:04 Uhr MEZ aktiv. Migration 025 und die private
PostgreSQL-TLS-Regel sind installiert. Cockpit, API und der neue Leseexecutor
wurden geprüft. Der Demo-Worker meldet laufende Ausführung. Sein
Journalpräfix und alle 35 erfassten privaten Dateien wurden verifiziert.
Die Bestätigung am persönlichen Bitget-Konto steht aus.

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
CBT-Positionen sperren weitere Einstiege bis zum Abgleich. Ein späterer
Worker muss zusätzlich die Buchungen nach dem ursprünglichen
Orderversuch und die ausschließliche Verwendung laufender CBT-Kontrakte
prüfen.

Das Käuferbudget begrenzt die Planung gemeinsam mit den vollständigen
laufenden Reservierungen und der tatsächlich verfügbaren Margin. Die
native Auftragsgröße wird gegen Mindestmenge, Mindestnotional, Schrittweite
und Market-Höchstmenge geprüft. Der öffentliche USDT-M-Kontraktabruf aus
dem Produktions-Leseexecutor bestätigte die Market-Höchstmenge für alle
sieben CBT-Kandidaten. Die getrennte Wirkung von Gebühren, Funding und
Ausführungspreisen bleibt Teil des Abgleichs vor der Freigabe.

## Getrennte Schlüssel und Wiederanlauf

Der Kern prüft die Rechte eines eigenen Futures-Handelsschlüssels,
dieselbe Bitget-UID und Parent-UID wie beim verifizierten Lesekonto sowie
dessen IP-Freigabe. Der Handelsschlüssel erhält einen separaten
Verschlüsselungskontext. Die tatsächliche Speicherung und der
Passkey-Ablauf für diesen zweiten Schlüssel sind noch anzubinden.

Der Echtgeld-Orderkern verwendet eine eigene Kennung je Auftrag. Er
schreibt den Versuch vor dem Netzwerkaufruf synchron in ein privates,
authentifiziertes Journal. Nach einem Abbruch liest der Wiederanlauf
ausschließlich den ursprünglichen Auftrag über den gebundenen
Leseschlüssel. Damit bleibt die Statusabfrage nach Widerruf des
Handelsschlüssels möglich. Eine Bestätigung des POST zählt noch nicht als
Ausführung. Eine native Stornierung ohne Füllung wird erst mit einem
passenden späteren Kontoabgleich abgeschlossen. Füllungen bleiben bis zur
Prüfung der tatsächlichen Gebühren, Margin und Finanzierung offen.

Der Code ist für lokale Abnahme mit synthetischen Brokerantworten gebaut.
Offen bleiben der operative H1-Worker, die eigene Passkey-Freigabe für
Start/Pause und Schlüsselverwaltung, der finanzielle Abgleich von
Füllungen und deren Übernahme ins Tradingjournal. Die Abnahme am
persönlichen Konto und die separate Freigabe der ersten Order gelten
gemäß [Live-Gate](roadmap.md#gate-vor-live).
