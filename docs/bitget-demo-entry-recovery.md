# Präziser Nachkauf- und Fundingabgleich

Stand 03.12.2026; PR133/main `0b3b306` verifiziert.

## Tatsächlicher Fehler

Bitget bestätigt den zweiten LINK-Kauf mit87LINK. Die Position wächst von
65 auf152LINK. Der Orderdatensatz rundet `priceAvg` auf8,598, enthält aber
`quoteVolume=748.014`. Der tatsächliche Ausführungsdurchschnitt ist damit
8,5978620689655…; zusammen mit65LINK zu8,927 entsteht der nativ gemeldete
Positionsdurchschnitt8,738611842106.

Der bisherige Vergleich berechnet den neuen Durchschnitt aus dem gerundeten
Orderpreis und lehnt die genauere Position korrekt als nicht übereinstimmend
ab. Das Journal bleibt bei65LINK/Stufe1 und unbekannter Margin. Die
Positionskarte blendet ihre Basketfelder wegen der abweichenden Menge aus.
Der Worker meldet `blocked/order_reconciliation`, sendet keine zweite Order
und nimmt keine fremde Position an.

Während dieses Abgleichs fallen zusätzlich echte Fundinggebühren auf
LINK/SOL/XRP an. Deshalb genügt eine Korrektur der Preisarithmetik allein
nicht. Die ursprünglichen Belege sind privat unter
`infra/local/demo-link-reconciliation/probe-*` gesichert.

## Korrektur

Ein eigener GET-only-Recovery-Pfad verwendet den nativen quotierten
Gesamtwert geteilt durch die vollständig ausgeführte Basismenge.
30 signifikante Stellen und maximal30 Nachkommastellen halten den
vorhandenen nativen Decimal-Vertrag ein. Die genaue Zahl muss innerhalb
einer berichteten Einheit, begrenzt durch den eingefrorenen Preistick,
mit dem gerundeten Orderpreis übereinstimmen. Die bisherigen strengen
Positionsvergleiche werden nicht gelockert.

Der neue additive Journalbefehl `recover_entry` bindet das ursprüngliche
Book, den dauerhaft gespeicherten Attempt und dessen unveränderten
nativen Vorherbeleg. Eine bereits gespeicherte unbestätigte Beobachtung
darf nur mit identischer nativer Orderidentität, Updatezeit, vollständiger
Menge, Status und Gebühr präzisiert werden. Der alte gerundete Befund
bleibt unverändert im bisherigen Journalpräfix erhalten.

Vollständige native Bills, Wallet und alle Positionen müssen Kaufgebühr,
Cashsaldo, Mengen, Durchschnittspreise, Margin und Fundingzähler gemeinsam
bestätigen. Die Stufenmargin stammt aus der belegten nativen
Marginänderung, korrigiert um das nachgewiesene isolierte Funding.
Der native Quote-Gesamtwert bei fest2× dient zur unabhängigen Gegenprüfung.
Auf dem Zielbasket wird ausschließlich vollständiges isoliertes negatives
Funding nach der terminalen Ausführung unterstützt. Credits, Walletabzug
anstelle isoliertem Abzug, Funding vor Abschluss, Teilfüllungen und fremde
Geldbewegungen bleiben in diesem zusätzlichen Pfad unbestätigt.
Bestehende andere Settlementpfade bleiben erhalten.

Bei verspäteter Erkennung liefert der ursprüngliche native Marktreader
vor der Detailabfrage echte aktuelle Handels-/Markkurse aller Assets.
Sie werden innerhalb desselben Recoveryereignisses vor dem Fill gebucht.
Orderantwort und spätere Billantwort liefern getrennte wirkliche
Erkennungszeitpunkte. So werden weder Quellenzeiten erfunden noch
alte Kurse als frisch ausgegeben; insbesondere entstehen keine
künstlichen `entry_fill_without_fresh_mark`-Schutzverkäufe.

Eine weitere native Besonderheit: Tatsächlich gebuchtes früheres Funding
hat die isolierte Balance bereits vermindert. Beim Nachkauf prüft das
native Profil deshalb das tatsächlich eingesetzte Eigenkapital gegen den
anfänglichen Marginbedarf. Ein bereits belegter Fundingabzug ist kein
fehlendes Einstiegskapital. Die unveränderte Liquidations-/Maintenance-
Prüfung verwendet weiterhin die wirkliche verminderte Balance.
Kein Auffüllen, keine simulierte Überweisung und kein Löschen alter Halts.
Research-/Paperprofile behalten ihre bisherige Prüfung.

Kauf und anschließendes Funding werden in einem Journalereignis mit den
vorhandenen Finanzreducern abgeschlossen. Funding-Bill-IDs und originaler
Abdeckungszeitraum werden atomar übernommen. Nach dem neuen Ereignis
nur kompatible Workerimages verwenden; kein Rollback auf ältere Decoder.
Kein Wiederholen von POST, keine neue Freigabe und keine Journalumschreibung.

Unveränderte unbestätigte Polls mit gleicher nativer Identität/Updatezeit
verbrauchen künftig keinen weiteren Journaleintrag. Echte neue Fakten
werden weiterhin gespeichert; ursprüngliche Quelluhren bleiben erhalten.

## Abnahme

94 finale gepinnte Pythonfälle grün, einschließlich9 neuer Recoveryfälle
und unverändertem Order-/Margin-/Funding-/Ledgerpfad. Build des finalen
Workers grün. Kein Frontend-/API-/Datenbank-/Keywechsel nötig.
Die native Offline-Abnahme ist bestätigt: vollständiger Originalpräfix-
Restore, atomare Recovery und erneuter vollständiger Restore ergeben
152LINK, zwei Stufen,664,1345USDT tatsächliches eingesetztes Kapital,
27 bekannte Funding-Bill-IDs, unverändertes Rangebudget3333,30349287USDT
und nächste Preisgrenze8,167. Kein Ledgerhalt und keine künstlichen
Ausstiegsgründe; SOL/XRP behalten ihre Mengen. Beleg:
`infra/local/demo-link-reconciliation/acceptance-20261203T214815Z/`.
Private Kopien werden im finalen Image
ohne Netzwerk vollständig wiederhergestellt, das neue Ereignis angewendet
und anschließend erneut vollständig replayt. Das laufende Originaljournal
wird ausschließlich lesend kopiert; kein zweiter Original-Journalwriter
und keine Änderung seiner Einträge.

Gezielter Worker-only-Rollout abgeschlossen:
`infra/local/demo-link-reconciliation/rollout-20261203T215409Z/`.
Sieben andere Dienst-/Image-IDs, acht Overlays, ursprüngliche private
Hashes/Control/Key active1/revision1/storage1 und technisches Journal8
erhalten. Paketquellhashes inklusive Ledger/Plan geprüft. Unveränderter
Original-Journalpräfix, genau ein `recover_entry` Revision8268 und kein
neuer Orderversuch nachgewiesen. Native H1-Historie anschließend regulär
aufgeholt; Running/execution true/Revision8281 und frische signierte
Positionskarten bestätigt. Tatsächlicher Cockpit-UID liest den Bericht;
TLS200, Control-/Kontoabruf anonym401.

LINK152/Stufen2/Eigenkapital664,1345USDT/allokiert3333,30349287USDT/
Nachkaufgrenze8,167, SOL8,7 und XRP636 jeweils Stufe1 bestätigt.
Aktueller Status aller drei `waiting_rsi`; keine Schutzverkäufe.
Originale Browserabnahme nach Neuladen bleibt beim Nutzer.

## Verbleibende Ausführungsbeobachtung

Der tatsächliche Demo-Nachkauf wurde zu einem schlechteren Preis als dem
ursprünglichen Planungspreis8,347 ausgeführt. Der Einstieg war bei Planung
unter der5%-Preisgrenze8,480 zulässig; Market garantiert diesen Preis
nicht. Die tatsächliche Stufenmargin liegt mit374,007 über dem Planbetrag.
Der bestehende Reducer führt dafür `market_fill_above_planning_price` und
`actual_stage_margin_overrun`; tatsächliche Kosten und der letzte echte
Fill werden erhalten. Ausführungsqualität im Demomarkt gesondert
untersuchen, ohne stillschweigend auf Limitorders umzustellen.
