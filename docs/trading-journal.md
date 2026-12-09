# Tradingjournal

Im Cockpit zeigt das Tradingjournal bestätigte Ausführungen aus dem
Systemhandel sowie eigene manuelle Einträge. Handelsmodus und Herkunft
sind getrennte Filter. Zusätzlich lassen sich Status, Markt, Kauf oder
Verkauf, Asset und die Berliner Kalendertage eingrenzen. Ältere Treffer
sind seitenweise abrufbar.

Der Bitget-H1-Worker übernimmt die Historie aus dem bestehenden
verifizierten Basket-Journal und ergänzt weitere Ausführungen nach dem
Brokerabgleich. Ausführungen werden pro nativer Order zusammengefasst.
Erfasst werden bestätigte Käufe, terminale Teilfüllungen, Marktverkäufe
und brokerseitige Stoppausführungen. Die Anzeige **Aktiv** gilt für die
Ausführungen eines offenen Baskets. Nach dem bestätigten Vollausstieg
steht dort **Abgeschlossen**. Technische Tests, unbestätigte Orderversuche
und reine Fundingbuchungen zählen nicht als Trades. Gebühren sind
vorzeichenbehaftet. Der Kurs-G/V berücksichtigt die Preisbewegung und
wird getrennt von Gebühren und Funding angezeigt.

Ein eigener Trade wird mit Ausführungszeit, Markt, Asset, Handelsmodus,
Kauf oder Verkauf, Menge, Preis, Kurswährung und Status erfasst. Gebühr,
Kurs-G/V und Notiz sind optional. Aktive manuelle Einträge lassen sich
abschließen. Erfassung und Abschluss sind reine Journalaktionen.

Migration `024_trading_journal` legt die mandanten- und nutzergebundene
Tabelle an. Für die Auslieferung sind API, Cockpit und ein kompatibles
Demo-Worker-Image erforderlich. Der Worker veröffentlicht rückwirkend nach
verifiziertem Replay und überträgt bestätigte Ausführungen außerhalb der
Handelsschleife. Wiederholungen derselben nativen Order erzeugen keine
zweite Zeile. Brokerjournal, Einstellungen und Auftragsrechte bleiben
beim Wechsel des Worker-Images erhalten.

## Nächste Umsetzung

Auf Nutzerwunsch vom 09.12.2026 folgt zuerst der Bitget-Echtgeldpfad für
den privaten Pilotbetrieb. Die Umsetzung beginnt mit der lesenden
Abnahme des getrennten Echtgeldkontos. Handelsgrenzen, Widerruf und
Brokerabgleich sind Teil der Freigabe. Die FTMO-/MT5-Demo-Anbindung
(IP-020) folgt danach.
[Roadmap](roadmap.md#gate-vor-live)
