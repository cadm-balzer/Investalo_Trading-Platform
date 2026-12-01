# Brokerseitige Demo-Trailing-Sicherung

Stand 01.12.2026; auf PR132/main `15f47ea`.

Der Nutzer bestätigt die Positionskarten und verlangt Aktivierungspreis,
aktuellen Kursgewinn sowie tatsächlich bei Bitget hinterlegte und nachgezogene
Stops. Dies gilt für die bereits autorisierten isolierten Long-Demo-Baskets
mit festem 2×-Hebel. Kaufstaffel und reserviertes Eigenkapital bleiben erhalten.

## Anzeige und Ausführung

Die Aktivierungsschwelle ist der tatsächliche Durchschnittseinstand ×1,05,
auf den nativen Preistick aufgerundet. Der aktuelle Kursgewinn ist
Markpreis/Durchschnittseinstand −1, ausdrücklich ohne Hebel.
Der bestehende Kernel entscheidet unverändert über Aktivierung und
Supertrend-/Break-even-Stop. Vor der Aktivierung wird kein zusätzlicher
Stop erfunden, der die Nachkäufe verhindern würde.

Der Worker überträgt den aktiven Stop als vollständigen Positions-SL
`pos_loss`, `holdSide=buy`, `triggerType=fill_price`, Marketausführung
`executePrice=0`. Höhere Stops ändern denselben Plan mit `modify-tpsl-order`
und leerem `size`; kein vorheriges Löschen und kein Absenken.
[Offizielle Bitget-Parameter](https://www.bitget.com/docs/catalog/classic-contract-plan/classic-contract-plan).
Der feste Trigger bleibt bei Worker-Ausfall beim Broker bestehen; weiteres
Nachziehen benötigt den Worker. Eine Market-Ausführung garantiert weder
den Triggerpreis noch den angezeigten geschätzten Nettogewinn.

Die Karte unterscheidet internen Strategie-Stop und frisch durch nativen
GET bestätigten Broker-Stop. Nur Letzterer heißt bestätigt; nach 30 Sekunden
ohne erneuten Beleg wird er als unbestätigt dargestellt. Die Netto-Schätzung
verwendet gegebenenfalls den tatsächlich bestätigten Brokerpreis, reale
Zyklusgebühren/Funding und die vorhandenen vorsichtigen Ausstiegskosten.

## Dauerhaftigkeit und Abgleich

Eigene private `native-stops.json`, Modus600, HMAC-Domäne
`investalo-demo-native-stops/1`, ursprüngliche Journal-ID, deterministische
Client-ID pro Asset/Zyklus. Vor jedem POST wird der unbestätigte Zustand
atomar/fsync gespeichert. Bei Timeout, ACK-Verlust oder Neustart erfolgt
nur GET-Wiederherstellung; kein automatisches Wiederholen des POST.
Der bisherige Stop bleibt während einer unbestätigten Änderung erhalten.

Alle Requests verwenden die ursprüngliche Trading-AEAD, aktuelle
Actor-/Keyfreigabe und `paptrading:1`. Die Transportklasse erlaubt nur die
festen Place-/Modify-/Pending-/History-/Child-Detailpfade. Keine Cancel-,
Short-, Live- oder beliebige Orderfähigkeit.
Nur exakt registrierte eigene Positions-SL passieren die bestehende
Profit/Loss-Auftragsprüfung; fremde Pläne sperren weiter.

Ein bestätigter oder bereits versuchter Broker-SL unterbindet einen zweiten
Host-Verkauf. Tatsächliche Ausführung erfordert Planhistorie, vollständige
native Market-Verkaufsorder, exakte eigene Menge, Gebühren, vollständige
Bills und tatsächliche Wallet-/Positionsbelege. Erst dann bucht
`native_stop_exit` den Vollabschluss. Gleichzeitiges nachgewiesenes Funding
verwendet den vorhandenen gemeinsamen Settlement-Reducer und dieselben
Bill-ID-Digests. Kein Fill aus ACK, keine erfundene Marginfreigabe.
Teilfüllungen, fremde Geldbewegungen und unvollständige Belege bleiben
unbestätigt; sie lösen keinen zweiten Verkauf aus.

Das additive Journalereignis erhält die bisherigen `/7`-Präfixe und deren
Restore. **Nach einem tatsächlichen `native_stop_exit` nur noch kompatible
Workerimages verwenden.** Ein älteres Image kann das neue Ereignis nicht
replayen. Technisches BTC-Testjournal8 bleibt getrennt.

## Zusätzlich behobener echter Ausstiegsblocker

Ein unveränderter, bereits ausgelöster Ausstiegsgrund wurde zuvor nicht
mit einem neuen Kurs im Journal versehen. Tatsächlicher Readonly-Vollrestore
von Revision914 belegt den AVAX-Stop6,538825675… und einen bereits7,65s alten
Kursbeleg: `prepare_exit` lehnt ihn korrekt ab. Der Worker schreibt nun
auch für solche fälligen Ausstiege echte frische Kurse und erneuert sie
gegebenenfalls vor der Vorbereitung.

Die ursprüngliche vollständige native Zulassung darf innerhalb ihrer
unveränderten fünf Sekunden für exakt denselben Intent/Receipt/Key erneut
verwendet werden. Actor und Credential werden trotzdem erneut geprüft.
Die Quelluhren werden nicht verlängert; danach ist ein neuer Abruf nötig.
Worker-CPU1 statt0,5 vermindert zusätzliche Wartezeit bei Restore/Prüfung;
alle Frischegrenzen bleiben bestehen.

Ein bereits fälliger Ausstieg ohne nativen Plan wird nicht nachträglich
durch einen noch nicht ausgelösten Broker-SL ersetzt. Er folgt dem bestehenden
Reduce-only-Market-Ausstieg. Ein neuer Broker-SL benötigt einen tatsächlich
geschützten Basket mit noch nicht überschrittenem Stop.

## Prüfung und operative Abnahme

126 betroffene gepinnte Pythonfälle grün; finaler Native-Stops-Nachlauf9
grün, einschließlich korrigierter Funding-Bill-ID. 48 gepinnte Nodefälle,
volle Typprüfung und beide Produktionsimages grün. Synthetische native
Antworten prüfen Vollabschluss mit echten Reducern/AEAD/Journalrestore,
ACK-Verlust vor/nach Finanzcommit, Neustart ohne zweiten POST, Nachziehen
ohne Cancel, unbekannte Gebühren, Funding und unverlängerte Zulassung.

Cockpit und H1-Worker ausgerollt; sechs andere Dienst-/Image-IDs, ursprüngliche
private Hashes, Key active1/revision1/storage1, acht Overlays, technisches8 und
vollständiger bisheriger Journalpräfix erhalten. Paketquellhashes, tatsächlicher
Cockpit-Lesezugriff, TLS200 und anonyme Control-/Konto401 bestätigt.
Private Before-/Active-/Imagebelege:
`infra/local/demo-native-stops/rollout-20261201T184747Z/`.

Der bereits fällige AVAX-Ausstieg wurde regulär über den vorhandenen
Reduce-only-Marketweg ausgeführt: echte vollständige92,7AVAX zu6,602USDT,
Verkaufsgebühr−0,36720324USDT, tatsächlicher Preis-PnL26,1414USDT und
freigegebene Margin292,51004814USDT; `observe_exit` Revision924.
Vollständiger Restore einer privaten Kopie im finalen Image, ohne Netzwerk
und bei unverändertem Dateihash, bestätigt einen geschlossenen Basket,
**25,00072650USDT realisierten Nettozyklusgewinn** und ausschließlich die
verbleibende XRP-Position636@0,9203.
Zwei neue Vorbereitungen vor dem tatsächlichen Versuch wurden vor Versand
wegen inzwischen abgelaufener Kursfrische abgelehnt und regelkonform
verworfen; genau ein tatsächlicher Ausstiegsversuch. Frischeprüfung bleibt
streng. Aktueller Worker Running/waiting_for_h1_signal bestätigt.

XRP636 bleibt offen; Aktivierung ab0,9664USDT. Kein aktiver interner Stop,
daher noch kein neu angelegter nativer Stopplan. **Erste tatsächliche
Place-/Modify-/native Stopausführungsabnahme bleibt signalabhängig offen.**
Keine künstlichen Signale, kein manueller Testauftrag und keine erfundene
Dashboard-Sitzung zur Abnahme.
