# Bitget Echtgeld H1-Beobachter und Wiederanlauf

Der private Beobachter und Migration 027 sind seit dem 10.12.2026
produktiv. Das fertige Image hat sieben Kontrakte und 4.200
abgeschlossene Trade- und Mark-Kerzen direkt von Bitget eingelesen.
Der signierte Status meldet `waiting_for_futures_key`. Im Cockpit
waren Futures-Schlüssel und Handelskapital bei der Abnahme noch offen.
Der Demo-Worker läuft weiter.

Der private Beobachter verwendet den öffentlichen USDT-M-Echtgeldmarkt.
Er sammelt 300 vollständig abgeschlossene H1-Kerzen für Handel und Mark je
Kandidat. Die erste RSI-Bedingung verwendet denselben Wilder-Indikator und
zwei aufeinanderfolgende Abschlüsse unter 30. Ihre Aktualität endet
30 Sekunden nach Kerzenschluss.

Migration 027 gibt dem bestehenden Pilot-Login einen auf Konto und
Mitgliedschaft beschränkten Blick auf die aktuelle Schlüsselversion und
Kapitalrevision. Änderungsrechte entstehen dadurch nicht. Der Beobachter
nutzt nach der Einrichtung den vorhandenen Futures-Schlüssel für lesende
Abfragen. Die geplanten Kandidaten, Wallet, Positionen, Kontraktmodi und
offenen Orders einschließlich Triggern gehören zu demselben kurzen
Zeitfenster. Eigene Positionen auf anderen Kontrakten mindern die freie
Margin. Der Beobachter prüft sieben Kandidaten mit drei verfügbaren Plätzen
als Voreinstellung für die technische Abnahme.

Die Wiederanlaufprüfung einer bereits im Echtgeld-Outbox-Journal
gespeicherten Order nutzt deren ursprüngliche Client-Order-ID. Nach der
nativen Orderdetail-Abfrage werden die zugehörigen Ausführungen vollständig
über GET geladen. Menge, Quote-Summe, Ausführungspreis und USDT-Gebühr
müssen den nativen Summen entsprechen. Die einzelnen Ausführungen sind über
die native Order-ID, den Kontrakt, die Seite und die ursprünglichen
Ausführungszeiten gebunden. Der finanzielle Status bleibt bis zum Abgleich
von Margin und Funding offen.

Das optionale Compose-Overlay startet einen separaten, privaten
Beobachter und schreibt dessen Status authentifiziert in ein
betreibereigenes Verzeichnis. Der Status weist Ausführung als deaktiviert
aus. Für eine Installation werden Migration 027, das getestete Image und
ein privates Statusverzeichnis mit UID 10003 und Berechtigung 0700 benötigt.
Ein eigener zufälliger 32-Byte-Statusschlüssel liegt unter
`infra/local/bitget-live-h1-status-key` (UID 10003, Berechtigung 0400).
Änderungen an den gemounteten Datenbank- und Verschlüsselungsdateien
werden mit dem Neustart des Beobachters übernommen.
Die Erstabnahme prüft den Status mit und ohne persönlich eingerichteten
Futures-Schlüssel und erwartet jeweils `execution_enabled=false`.

Die Schlüsseleinrichtung läuft seit Migration 026. Der Wiederanlauf
mit nativen Fill-Antworten, der finanzielle Abgleich und die Weitergabe
bestätigter Echtgeld-Fills sind im Entwicklungsstand geprüft.
Der operative H1-Ablauf mit Passkey-Startfreigabe steht noch aus.
[Geldabgleich und Tradingjournal](bitget-live-trading-core.md#finanzieller-wiederanlauf-und-tradingjournal).
