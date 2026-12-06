# Einheitlicher Abgleich nativer Positionsdurchschnitte

Stand05.12.2026; PR136/main`d4ca92a` bestätigt.

## Wiederkehrende Ursache

Der dritte LINK-Kauf ist nativ vollständig ausgeführt:120LINK,
`quoteVolume=920.116`, gerundeter Orderdurchschnitt7,668 und
Gebühr−0,5520696USDT. Zwei Kauf-Bills bestätigen die Gesamtgebühr.
Die eigene Menge wächst von152 auf272LINK.

Der exakte wirtschaftliche Durchschnitt beträgt8,26612132352941…,
Bitget meldet8,266121323531. Fortgesetzte Rundung über mehrere
Teilausführungen reproduziert diese Abweichung. Auf die ganze Position
entfallen lediglich0,000000000432USDT; der bisherige Vergleich erlaubt
jedoch nur eine Stelle der letzten nativen Preisdezimalstelle.
Deshalb bleibt `observe`8428 unbekannt und die Karte blendet ihre
noch nicht bestätigten Basketfelder aus. Kein erneuter POST.

Die früheren Fixes für Quotevolumen und interne Decimalwerte bleiben
richtig, behandeln diese kumulierte native Positionsrundung aber nicht.
Außerdem bestand derselbe enge Preisvergleich separat im Margin-
Vorherabgleich, Funding und gemeinsamen Kauf-/Verkaufssettlement.
Nur eine einzelne dieser Stellen zu ändern würde den nächsten Blocker
verschieben.

## Gemeinsamer Vertrag

`native_average_matches` vergleicht native Position und exakten
wirtschaftlichen Durchschnitt. Die bisherige Erlaubnis einer berichteten
Preiseinheit bleibt erhalten. Zusätzliche Abweichung ist nur zulässig,
wenn ihr Wert über die gesamte Menge höchstens0,00000004USDT beträgt.
Das ist exakt die bereits vorhandene Toleranz von vier USDT-Kontoquanten
für Margin, Gebühren und Funding; diese Konstante wird gemeinsam verwendet.
Ein voller Preistick bleibt immer eine unabhängige Obergrenze.

Der gemeinsame Vergleich gilt für native Kauf-/Exitpositionen,
Margin-Vorherbelege, Funding, gemeinsames Order-/Fundingsettlement
und native Stopbelege. Keine pauschale Prozentabweichung und keine
Annahme einer universellen Bitget-Rundungsrichtung.

Mengen, ursprüngliche Orderidentität/Attempt, tatsächliches Quotevolumen,
Marginänderung, Gebühren, vollständige Bills und Cashsaldo werden weiterhin
unabhängig bestätigt. Interne Einstandspreise werden nicht auf den
Brokerwert umgeschrieben; Budgets, RSI, Hebel, Schutzregeln und
Journalformat bleiben erhalten. Unbestätigter Versand bleibt GET-only.

## Abnahme

101 betroffene gepinnte Pythonfälle in100+final1-Läufen grün.
Neue Fälle reproduzieren den tatsächlichen dritten Kauf, mehrere
Teilfüllungen bis zur fünften Stufe bei verschiedenen Rundungsrichtungen,
exakte Geld-/Tickgrenzen und ungültige/Nullwerte.
Der Integrationstest bestätigt Recovery→Funding→neuen Margin-Vorherbeleg
→vollständigen Journalrestore mit weiterhin getrennten exakten und
gerundeten Durchschnitten. Größere/fremde Abweichungen bleiben gesperrt.

Die tatsächliche private Originalkopie bis8428 ist mit echten GET-Belegen
abgeglichen. Recovery nur in der Kopie und vollständiger Neustart
bestätigen272LINK/Stufe3,1124,1925USDT Kaufmargin,
unverändertes Basketbudget3333,30349287USDT und nächste Preisgrenze7,284.
BNB1,23 und XRP1641/Stufe2 bleiben erhalten; kein Ledgerhalt.
Beleg: `infra/local/demo-link-third/probe-20261205T083030Z/`.

Finaler Build und zusätzlicher vollständiger Restore im finalen Image
ohne Netzwerk ebenfalls grün; kopierte Journalbytes unverändert.

Der Worker-only-Rollout ist abgeschlossen. Tatsächlich genau ein
`recover_entry`8429, kein neuer Attempt; anschließend acht echte
H1-Kerzen aufgeholt. Frischer Status8439 `running`/Ausführung aktiv.
Originaler Cockpitprozess unter UID10002 liest die frische HMAC-Projektion;
alle drei Karten stimmen mit nativer Menge und Einstand überein.
LINK272/drei Käufe/Margin1124,1925USDT/Preisgrenze7,284/
Trailingaktivierung8,680, BNB1,23 und XRP1641 bestätigt.

Sieben andere Dienst-/Image-IDs, private Hashes, Key1/1, Control,
technisches Journal8 und Originaljournalpräfix erhalten.
TLS200 und anonyme Konto-/Controlabrufe401 bestätigt.
Belege: `infra/local/demo-link-third/rollout-*/` und
`infra/local/demo-link-third/final-acceptance.json`.
Browserabnahme nach Neuladen bleibt beim Nutzer.
Alle acht Overlays, ursprünglichen Journal-/Consumerdateien und
kompatible neue Workerlogik für den erweiterten Replaystand erhalten.
