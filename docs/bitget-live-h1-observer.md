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

Für einen neuen Basket prüft der Beobachter auch die erste der sechs
CBT-Stufen. Er berücksichtigt die kleinere von verfügbarer isolierter
Margin und freigegebenem Cockpit-Kapital, die Kostenreserve, den Hebel von
2× sowie Bitgets Mindestwert, Mengenschritt und Market-Höchstmenge. Bei
80 USDT und drei freien Plätzen ergibt sich vor Mengenrundung ein
Erstorderwert von rund 4,69 USDT. Alle sieben Kontrakte meldeten bei der
Abnahme einen Mindestorderwert von 5 USDT. Bei unbestätigtem Bonusguthaben
dient die gemeldete freie Margin als rechnerische Obergrenze für die
Prüfung des Mindestwerts. Die Orderzulassung erfordert bestätigte Margin.

Den Restsaldo eines aktivierten Futures-Handelsbonus und sein Ablaufdatum
zeigt Bitget im [Coupon-Center](https://www.bitget.com/de/events/coupon-center)
oder im Handelskonto. Für den privaten Pilot kann der Betreiber nach der
erteilten Zustimmung `BITGET_LIVE_ALLOW_BLANK_GRANT=1` für den gebundenen
Worker setzen. Dies akzeptiert ausschließlich einen von Bitget gelieferten
leeren `grant`-String bei ausdrücklich bestätigtem `coupon=0`. Der gespeicherte
Quellhash enthält weiter die ursprüngliche Antwort. Fehlende Felder,
positives Bonusguthaben, verwendete Coupons und unerklärte Buchungen
sperren weiterhin den Geldabgleich.

Die Wiederanlaufprüfung einer bereits im Echtgeld-Outbox-Journal
gespeicherten Order nutzt deren ursprüngliche Client-Order-ID. Nach der
nativen Orderdetail-Abfrage werden die zugehörigen Ausführungen vollständig
über GET geladen. Menge, Quote-Summe, Ausführungspreis und USDT-Gebühr
müssen den nativen Summen entsprechen. Die einzelnen Ausführungen sind über
die native Order-ID, den Kontrakt, die Seite und die ursprünglichen
Ausführungszeiten gebunden. Der finanzielle Status bleibt bis zum Abgleich
von Margin und Funding offen.

Wenn der H1-Lauf ein wiederhergestelltes Echtgeldjournal erhält, bearbeitet
er den ursprünglichen Versuch vor neuen Marktsignalen. Er prüft die
gebundene Schlüssel- und Speicherversion erneut vor dem Journalcommit.
Eine neue Kapitalrevision verändert die bereits versuchte Order nicht.
Bestätigte Füllungen können danach über den getrennten Journal-Login
publiziert werden. Nach verlorener Datenbankbestätigung sendet der
Wiederanlauf nur die bereits bestätigten Journalzeilen erneut an die
idempotente Datenbankfunktion. Der Produktionsbeobachter läuft weiter
ohne Orderjournal und ohne den separaten Journal-Login.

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

## Passkey-Startfreigabe

Migration 029 und das getrennte Overlay für API, Cockpit und H1-Beobachter
ergänzen die Freigabe für Echtgeldeinstiege. Die Vorschau zeigt das
persönlich zugeordnete Bitget-Konto, das freigegebene USDT-Kapital sowie
die sieben Kontrakte mit höchstens drei gleichzeitigen Baskets bei 2×.
Die Challenge bindet diese Vorschau an Konto, ursprüngliche Sitzung,
Passkey-Version und die aktiven Schlüssel-, Kapital- und Steuerungsrevisionen.
Die einmalige Claim-Transaktion muss vor der WebAuthn-Prüfung abgeschlossen
sein. Passkey-Counter und Steuerungsreceipts werden atomar gespeichert.

Eine Pause widerruft die Freigabe für neue Einstiege. Ein Wechsel des
Schlüssels oder des Handelskapitals verlangt eine neue Startfreigabe für
künftige Einstiege. Der lesende Worker prüft das gespeicherte Receipt
gegen das aktuelle Konto und die aktuelle Authentifizierungs-Epoche.
Die bestehende Logik für Budget und Wiederanlauf laufender Baskets verwendet
deren ursprüngliche Daten. Der Beobachter meldet weiterhin deaktivierte
Ausführung. Für eine echte Order sind der operative Strategie- und
Orderpfad, ein bestätigter Brokerabgleich und das Live-Gate erforderlich.

## Erster H1-Orderversuch

Der private H1-Orderpfad für den ersten Einstieg liest eine aktuelle
Startfreigabe und einen gesonderten, an Konto, Kontrakt und maximalen
geplanten Orderwert gebundenen Nachweis. Ein ursprünglicher H1-Abschluss
mit zwei RSI-Werten unter 30, eine frische native Geldbasis und Bitgets
Mengenraster sind Voraussetzung. Die Orderzulassung und der spätere
Geldabgleich verwenden dieselben nativen Wallet- und Positionsantworten.
Alle fünf Orderkategorien werden vollständig abgerufen. Der kürzeste
Quellzeitraum begrenzt die Order bis zum POST. Das Kapital bleibt auf das
kleinere Cockpit- und Marginbudget beschränkt.

Der Worker prüft die Freigaben erneut rund um den dauerhaften
Journalversuch. Für diesen ersten Einstieg ist genau ein POST vorgesehen.
Nach unbekannter Antwort liest der Wiederanlauf ausschließlich die
ursprüngliche Order, Füllungen, Kontostände und Bills. Die Freigabe bleibt
nach einem Versuch verbraucht, auch nach Neustart oder Stornierung.

Migration 030 ergänzt die Erstorder-Konditionen in der Passkey-Vorschau.
Der Betreiber wählt Kontrakt und maximalen geplanten Orderwert. Der
Bestätigungsschritt speichert den eigenen Erstorder-Nachweis zusammen mit
der Startfreigabe. Der Worker erhält ihn für 24 Stunden und nur für den
aktuellen Start. Eine gewöhnliche Startfreigabe ohne diese Konditionen
erteilt keine Erstorder-Freigabe.

Das optionale Overlay für den ersten Echtgeldauftrag setzt einen
vorhandenen, konto- und schlüsselgebundenen Orderjournalstand, dessen
externes Mindest-Receipt und den getrennten SQL-Journal-Login voraus.
Der Starter prüft den SQL-Login und dessen zugeordneten Nutzer vor dem
ersten H1-Zyklus. Der Produktionsbeobachter nutzt den Lese-Startmodus.

Für die erste eigene Position kann der Worker den bereits im CBT-Kern
definierten Notausstieg bei höchstens 45 Prozent des ersten Fillpreises als
Reduce-only-Order abwickeln. Er prüft den eigenen Restbestand, speichert
den Versuch vor dem POST und gleicht den tatsächlichen Verkauf danach ab.
Eine Pause oder ein geändertes Budget für neue Einstiege blockieren diesen
Ausstieg nicht.

### Automatische Nachkäufe

Nach bestätigter Füllung verwendet der Echtgeldpfad dieselben sechs
gewichteten Kapitalstufen, denselben Wilder-RSI und dieselbe Kaufpreisgrenze
wie der Demo-Kern. Nach einem H1-Abschluss über 30 seit der letzten
tatsächlichen Füllung muss ein späterer H1-Abschluss unter 30 vorliegen.
Die geplante Ausführung liegt mindestens fünf Prozent unter dem tatsächlichen
VWAP dieser Füllung. Stufen zwei bis fünf verwenden das ursprüngliche
Basketbudget. Die sechste Stufe bleibt Reserve. Der Worker prüft freie
Margin für die restlichen Stufen und die Kostenreserve gegen bereits
verbuchte Gebühren und negatives Funding. Er gleicht Nachkäufe über das
ursprüngliche Orderjournal und denselben finanziellen Wiederanlauf ab.

Die beobachtete Überschreitung der bestehenden Fünf-Prozent-Gewinnschwelle
sperrt weitere Nachkäufe dauerhaft für den laufenden Basket. Kurs-Hochs
abgeschlossener Stunden seit der letzten Füllung können nach einem
Neustart dieselbe Sperre auslösen. Neue Journalereignisse dafür benötigen
einen kompatiblen Worker beim Restore. Börsenseitiger Trailing-Schutz
und der vollständige Produktionsrollout stehen noch aus.
