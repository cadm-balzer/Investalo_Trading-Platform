# Entscheidungsprotokoll

## Separate Bitget-Worker für weitere Nutzer · 10.12.2026

Die Host-Einrichtung startet die vorhandenen Demo- und Echtgeld-Worker
mit eigenen Konten, Logins und Journaldaten. Das Cockpit wählt den
privaten Zugang anhand des bestätigten Mandanten und Nutzers. Der
Host-Timer erstellt keine Startfreigaben. Die Demo-UID und die Herkunft
des Demo-Schlüssels werden weiterhin bei der Kontozuordnung bestätigt.
Siehe [Bitget-Worker pro Nutzerkonto](../bitget-managed-workers.md).

## Bitget Echtgeld im H1-Dauerbetrieb · 10.12.2026

Coin-Kandidaten, Basket-Obergrenze und Start/Pause folgen der Demo-Steuerung.
Die Echtgeldfreigabe bestätigt der Nutzer einmal mit dem Cockpit-Passkey.
Frühere pilotgebundene Nachweise behalten ihren ursprünglichen Umfang.
Ein abgeschlossener Basket gibt seine Reservierung frei. Weitere Zyklen
und parallele Baskets verwenden die H1-Signale der bestehenden Strategie
und jeweils eigene Stopps. Überlappende native Füllungen werden gemeinsam
gegen die tatsächliche Wallet und Positionsmargin abgeglichen.
Siehe [Bitget Echtgeld](../bitget-live-trading-core.md).

## Echtgeld-Wiederanlauf und Journal · 10.12.2026

Der native Guthaben- und Positionsstand vor dem Orderversuch gehört zum
dauerhaften Outbox-Eintrag. Der Abschluss benötigt unabhängige
Ausführungen, vollständige Bills und die bestätigte spätere Cash-/Marginlage.
Migration 028 bindet die Journalprojektion an eine eigene Worker-Identität.
[Geldabgleich und Tradingjournal](../bitget-live-trading-core.md#finanzieller-wiederanlauf-und-tradingjournal).

## Ein Schlüssel für Bitget Echtgeld · 10.12.2026

Der Nutzer wünscht die direkte Einrichtung des Futures-Read-Write-Schlüssels.
Die Kontoabnahme verwendet denselben Schlüssel über GET. Passkey-Freigabe
zum Speichern und Freigabe zur Orderausführung bleiben getrennt.
[Einrichtung](../bitget-live-futures-key.md).

## Bitget-Echtgeldkapital pro Nutzer · 09.12.2026

Der Nutzer setzt in USDT ein eigenes Cockpit-Limit für neue CBT-Baskets.
Bereits laufende Baskets behalten ihre vollständige Reservierung. Sinkt
das Limit darunter, beträgt das Budget für zusätzliche Baskets 0 USDT.
Die Berechnung zieht auch offene Eröffnungsversuche und die von aktuellen
Baskets noch benötigte freie Margin ab. Der erste installierbare Schritt
verbindet den Echtgeld-Leseschlüssel per Passkey mit der USDT-M-Walletprüfung.
Der Lesezugang ist ausgerollt. Für den späteren Wiederanlauf nutzt die
Statusabfrage den getrennten Leseschlüssel. Ein offener Orderversuch bleibt
auch nach Verlust seiner Antwort über den ursprünglichen Auftrag gebunden.
[Kontoabgleich und Orderkern](../bitget-live-trading-core.md).

## Demo und Echtgeld im Cockpit · 07.12.2026

Der Nutzer beendet Paper Trading als Produktmodus. Demo und Echtgeld
verwenden Brokerkonten mit getrennten Freigaben. Backtests, historische
Paper-Daten und isolierte Regressionstests bleiben verfügbar. PR 142
entfernt die Paper-Anzeige und den regulären Zugriff auf deren Daten.
[Betriebsabnahme](../project-info.md#arbeitsstand-und-ergänzende-dokumentation).

## Benutzerverwaltung im Privatpilot · 06.12.2026

Der Nutzer zieht die Benutzerverwaltung vor FTMO vor. Nur eingeladene
Personen erhalten Zugang. Admin und Member sind Plattformgruppen.
`manage_users` berechtigt zum Admin-Menü, zu Einladungen und zur
Gruppenzuordnung. Der Pilot ist der erste vorgesehene Admin. Neue Nutzer
erhalten beim MFA-bestätigten OIDC-Login einen eigenen Mandanten.
Der Admin teilt den einmalig angezeigten Link persönlich.
[Ablauf und Installation](../user-management.md).

## D-152 — Genehmigten einzelnen Demotest operativ anschließen

Nach PR114 verlangt der Nutzer den tatsächlichen Start. Die notwendige
Installation erhält eigene abgeschaltete Prepare-/Submit-/Observe-Routen
und persistente Testverzeichnisse. Die bestehende Originalsession,
CSRF/Actor/Metadaten und eigene HMAC-Zwecke bleiben maßgeblich; keine
erfundene Session oder Umdeutung eines Readtokens. Der Chat autorisiert
Testumfang und notwendiges Deployment, ersetzt aber nicht den für den
Versand benötigten aktuellen Dashboard-Kontext. Nach dem einmaligen
Versandversuch bleibt ausschließlich der Abgleich des ursprünglichen
Commands erlaubt, einschließlich Neustart und verlorenem ACK.
[Umsetzung](../bitget-demo-market-runtime.md).

## D-151 — Begrenzten Demotest freigegeben und Market gewählt

Der Nutzer bestätigt PR113 und genehmigt den kleinen technischen Demotest
mit den konkret genannten fehlenden Brokerangaben. Er wählt Market statt
Limit-IOC, da auch die spätere Strategie Market handeln soll.
Fehlendes Grantguthaben/Market-Höchstmenge, tatsächliche Kosten und ältere
Pendingabdeckung dürfen ausschließlich für diesen virtuellen BTC-Test
unbestätigt bleiben. Andere aktuelle Konto-/UID-/Rechte-/Zeit-/Quotaguards
bleiben verbindlich. Die feste BTC-Menge wird konservativ mit1% Puffer
berechnet; der tatsächlich ausgeführte Preis/Wert ist bei Market nicht
garantiert auf den20-USDT-Schätzwert begrenzt. Eigenes Intent-/Consent-
Format und native Marketmaximalmenge; kein erfundener DemoGrid-Maximalwert.
Diese Entscheidung löst die offene Testprofilfrage aus D-150 ab und
aktiviert keine automatische Basketstrategie oder Echtgeld.
[Freigabeumfang](../bitget-demo-small-test-policy.md),
[Implementierung](../bitget-demo-btc-market-test.md).

## D-150 — Eigene kurze exakte BTC-Orderzustimmung

Nach PR112 bindet eine eigene BFF/Python-Domain Original-HTTPbestätigung,
CSRF/Session/aktuelle Rolle und Metadaten an den exakten BTC-Intent und
Outboxbeleg, Konto und Key-/Speicherversion.15s-Gültigkeit und unabhängiger
aktueller Trading-Snapshotvergleich, dann dauerhafter Verbrauch vor AEAD.
Lese-/Keygrants und synthetische interne Approvalobjekte werden nicht
als Zustimmung umgedeutet. Kein neuer WebAuthn-Nachweis behauptet.
Native unbekannte Felder bleiben offen. Ein separates begrenztes Testprofil
ist nur zur Entscheidung vorgeschlagen, nicht beschlossen oder aktiviert.
[Vertrag](../bitget-demo-btc-order-consent.md), [Vorschlag](../bitget-demo-small-test-policy.md).

## D-149 — Orderfreigabe vor Decrypt dauerhaft verbrauchen

Der Nutzer möchte den kleinen BTC-Demo-Test starten. Der vorhandene
Versandkern erhält einen privaten create-only Consumer für die exakte
Freigabe eines eigenständigen vertrauenswürdigen Issuers.
Datei-/Verzeichnis-fsync und eigener Readback erfolgen vor AEAD und POST;
Konkurrenz, Neustart und unvollständige Marker erlauben keinen erneuten
Verbrauch. Es wird keine Konto-Leseassertion zur Orderfreigabe umgedeutet.
Operativer Issuer, Accountguard, native Limits/Kosten und Route bleiben
Voraussetzungen. [Umsetzung](../bitget-demo-order-consumer.md).

## D-148 — Bestätigtes Grant-Feld aus bestehender BTC-Abfrage

Nutzer bestätigt BTC isoliert/einseitig/2×; Bonusguthaben bleibt in der
Kontoliste unbestätigt. Beide offiziellen Kontoendpunkte dokumentieren
`grant`. Der gezielte BTC-Lesepfad kann das bestätigte Einzelkontofeld
verwenden, ohne weitere Anfrage oder Änderung der Quellzeit.
Bekannte Widersprüche verwerfen den Bericht, positive Werte bleiben
Sicherheitenwarnungen und fehlende Werte unbekannt. Dies verändert weder
die allgemeine Startprüfung noch die Orderfreigabe.
[Umsetzung und Quellen](../bitget-demo-btc-test-preview.md).

## D-147 — Gezielte BTC-Testvorschau mit produktweiter Kontoprüfung

Der Nutzer meldet BTC auf das geplante Profil eingestellt und möchte
fortfahren. Ein gezielter BTC-Test verlangt die passenden BTC-Einstellungen;
Positionen und Pendingfamilien werden weiterhin für das gesamte Konto
geprüft. Die bestehenden öffentlichen Demo-Quotes liefern die kleine
20-USDT-/2×-Vorschau. Fehlende Walletfelder und native Maximalmengen bleiben
sichtbar, und eine Vorschau erteilt keine Orderfreigabe.
[Umsetzung](../bitget-demo-btc-test-preview.md).

## D-146 — Native Startprüfung überlappen, Schutzzeiten behalten

Der tatsächliche Nutzerabruf erreicht native200/00000, überschreitet jedoch
nach zehn seriellen GETs5s. Maximal drei Worker lesen unabhängige Coin-
Konfigurationen bzw. Auftragsfamilien überlappend, mit110ms-Zulassung und
frischen Prüfungen vor/nach jedem GET. Originale UIDprüfung zuerst,
Cursorreihenfolge und finale älteste Quelle≤5s bleiben verbindlich.
Keine Schutzzeitverlängerung oder Handelsfreigabe. [Fix](../bitget-demo-startup-check.md).

Weiterer Originalabruf belegt native200/00000 mit expliziter
`entrustedList:null,endId:null`-Leerantwort. Nur der Startupadapter unterstützt
diese exakte zweifeldrige Endseite; alte Read-/Cursorverträge und originale
Quellezeit bleiben erhalten. Unklare Antworten bleiben abgelehnt.
Nachfolgende15 GETs brauchen5246ms; eine gemeinsame Warteschlange statt
zweier `pool.map`-Gruppen entfernt die verbleibende Konfiguration/Pending-
Barriere bei derselben Dreiergrenze.

## D-145 — Einmaliger Demo-Orderkern mit getrenntem Freigabeadapter

Bestehende registrierte Outbox und Trading-Provider werden für den privaten
Versandkern verwendet. Eigener dauerhafter genauer Orderconsumer und native
Kontobasis sind mandatory trusted adapters; alte Key-/Readgrants reichen nicht.
Unklare Sendungen werden nur abgefragt. Preview20USDT ist ein technischer
Vorschlag, kein Basketprofil. Native Demo-Maximalmenge ist im tatsächlichen
Publicabruf leer und bleibt unbekannt. [Vertrag](../bitget-demo-order-dispatch.md).

## D-144 — Manuelle Demo-Startprüfung vor dem ersten Auftrag

Nach bestätigtem10k-Demoguthaben zeigt das Cockpit Einstellungen pro Coin
und produktweite Auftragszahlen über den bestehenden privaten Readpfad.
Der Bericht umgeht den Walletcache, ändert keine Kontoeinstellung und
aktiviert keinen Orderversand. Die Nutzerbestätigung liefert die originale
Startbasis; laufender Handel braucht anschließend seine eigene dauerhafte
Outbox-/Cashbasis. Native3-Monats-Fenster und ungeprüfte Kosten bleiben
explizit offen. [Umsetzung und Folgeschritte](../bitget-demo-startup-check.md).

## D-143 — Demo-Kontodaten über eigenen lesenden Privatpfad

Der Nutzer bittet nach erfolgreicher Keyregistrierung um Konto-Sync im
Dashboard. Die erste Umsetzung zeigt echte USDT-Futures-Walletwerte und
Positionen beim Öffnen, alle30s und manuell; kein Paperwert wird als
Brokerkontostand verwendet. Eigene15s-Leseassertion über vorhandenes mTLS,
originale Sitzung/aktuelle SQL-Rolle/Epoche/aktive Keymetadaten, numerischer
25s-Cache und eigener begrenzter öffentlicher Antwortvertrag.

Der vorhandene Demo-Handelskey bleibt im privaten AEAD-Executor. Drei
fest signierte native Demo-GETs, gemeinsame Registrierungslimits, keine
Orders, Migration oder neue Dependency. Sourcezeit und unbekannte Felder
bleiben sichtbar. Native Vorabprobe stoppt vor HTTP am abgelaufenen
ursprünglichen Sitzungskontext; keine Sitzung erfunden. Erster tatsächlicher
Abruf folgt nach gesondertem Rollout und gültiger Anmeldung.
[Vertrag und Betrieb](../bitget-demo-account-sync.md).

## D-142 — Native Demo-Identität korrigiert, erste Registrierung erfolgreich

**Status: abgeschlossen, 2026-11-21.** PR102/20e3885 gemerged. Neuer Key
zunächst coow/stow; Benutzer-Screenshot zeigt Futures Orders und Spot Trade.
Fehlendes cpow heißt in Bitget **Futures Holdings**. Nach dessen Aktivierung
native Rechte korrekt, verbleibender UID-Mismatch belegt.
Frischer strenger Nativebeleg verknüpft native Demo-UID mit der bestätigten
angezeigten Konto-UID als Parent. Actor/Tenant/Konto korrekt, Ziel-UID/eigenes
Konto unbesetzt und ursprünglicher Versuch failed. Originalmanifest gesichert,
ausschließlich broker_uid/parent_uid korrigiert; übrige private Identität/
KEK/TLS und DB unverändert. Neuer Benutzer-Passkeyversuch erfolgreich.
Actual active/revision1/storage1 plus passender completed019-Beleg/Envelope
vorhanden, Native200/00000 accepted mit UID/Parent true. Sechs failed behalten.
mTLS405/API/Cockpit gesund, keine Orders/Entschlüsselung/Code-/Migrationsänderung.
Screenshots aus Git/Docker-Buildkontext ausgeschlossen. Whole-account-/Kosten-/
Quotaabnahme bleibt vor Demo-Orders erforderlich.
[Betrieb](../bitget-demo-trading-runtime.md).

## D-141 — Tatsächlichen Demo-Rechtefehler diagnostizieren

**Status: Diagnose aktiv, Nutzer vertagt Fortsetzung, 2026-11-21.**
Vier ursprüngliche Versuche als failed abgeschlossen, keine Verbindung
gespeichert. Passkey/Consume bestanden; öffentliche Brokerzeit/TLS geprüft.
Native Fehler wurden bisher zu unavailable reduziert. Additive Opt-in-Diagnose
mit numerischen Statuscodes, festen Prüfschritten und bekannten Rechtecodes;
unbekannte Werte/Headers/Antworten/Keys bleiben verborgen. Privates0600-Tmpfs.
Tatsächlich HTTP200/00000, Rechte coow/cpow/stow plus unzulässiges smow,
UID/Parent-Match false. Keine Lockerung/Replays/Auditänderung.
Streng geparste/frische native Identität kann separat privat zum Operator-
Abgleich gelesen werden, ohne Registrierung oder automatischen Rebind.
37 gepinnte Offlinefälle/Build grün, nur privater Executor aktualisiert;
API/Cockpit gesund, keine Orders. Nutzer legt später einen neuen Demo-Key mit
Futures-/Spot-RW ohne Margin/weitere Writes an; danach genaue UID/Parent prüfen.
[Betrieb](../bitget-demo-trading-runtime.md).

## D-140 — Erstes Ticket aus tatsächlicher E-Mail-Bestätigung

**Status: ausgestellt/SMTP angenommen, 2026-11-21.** Nutzer bestätigt Einrichtung
und fordert Ticket an. Aktuelle epochgebundene verschlüsselte Bestätigung
und fehlenden ersten Passkey tatsächlich geprüft. Initialer Versuch erzeugte
keine Ticketartefakte: Dockerstdin war nicht weitergeleitet.
`--interactive` korrigiert und realen Offline-Node-Proofread geprüft.
SMTP-Erfolg erfordert exakten Handoff-ACK; stiller Rücklauf erhält pending,
vier offline Issuerfälle grün. Original600s-Ticket anschließend tatsächlich
ausgestellt/SMTP angenommen, private Belege erhalten. Registrierung durch
Nutzer folgt. Keine Geheimnisse in Output/Git; keine automatische Wiederholung.
[Betrieb](../admin-email-settings.md).

## D-139 — Genehmigter Admin-SMTP-Rollout

**Status: ausgerollt, 2026-11-20.** PR99/055e624 per GitHub/fetch bestätigt.
Nutzer bestätigt „Ja bitte alles live schalten“ auf die konkrete Freigabe
für Adminrollout und erstes Ticket/Email nach echter Codebestätigung.
Nur Cockpit mit vorbereitetem geprüftem Image neu erstellt; öffentliche
Paper-/Demo-Overlays, API und privater Executor erhalten.
Tatsächliche TLS200/Admin401/Demo401, gesunde Dienste, Adminmount readonly,
private Vorher-/Aktivbelege geprüft. Keine SMTP-Settings/Mails/Tickets.
Nutzer erledigt Zugangseingabe und Codeprüfung im Dashboard; anschließend
ist die erste Ticketausstellung bereits genehmigt. Keine Live-Tradingfreigabe.
[Betrieb](../admin-email-settings.md).

## D-138 — Geschützter Admin-SMTP und tatsächliche E-Mail-Bestätigung

**Status: vorbereitet, 2026-11-20.** Nutzer lehnt die Chat-Ausnahme ab und
verlangt reguläre Mailbestätigung sowie Adminbereich für allgemeine Settings.
SMTP-Host/SSL und Bestätigungsadresse geliefert; Passwort ausschließlich im
Dashboard. Ein administrativ zugeordneter UID/Subject/Issuer/Tenant mit aktuell
bestätigtem Owner/Epoch und frischer MFA, kein pauschaler Owner-Admin.
Eigene SMTP-AEAD/privater CAS-Store; bestätigter Providerhostname/public-IP/
TLS465/AUTH, kein unsicherer Fallback. SMTP-Bootstrap erfordert vorhandene MFA,
damit der noch fehlende erste Passkey kein Zirkelhindernis erzeugt.
Tatsächlicher8-stelliger Mailcode/10min/5 Versuche, durable pending vor SMTP,
kein Retry bei Ungewissheit. Original600s-Passkeyissuer nutzt ausschließlich
frische tatsächliche verschlüsselte Evidence; echte Ausgabe separat autorisieren.
25 Node/3 rein gemockte Issuerfälle/Typecheck/Build grün; native Provider TLS220
und private UID10002-Dateien geprüft. Live-Issuer-Denialtest automatisch
abgelehnt wegen möglicher echter Ticketausgabe/Mails, nicht ausgeführt.
Keine SMTPpasswörter/Mails/Tickets/normalen DB-/Dienste/Broker geändert.
[Ablauf](../admin-email-settings.md).

## D-137 — Genehmigter öffentlicher Demo-Rollout

**Status: ausgerollt, 2026-11-19.** PR97 gemerged7e5bb9a, Nutzer bestätigt
„ja bitte den zugang freischalten“. Frisches privates Backup; normale013–019
angewendet und alle19 Checksums geprüft. Exaktes Demo-Konto/restringierter
LOGIN gebunden. Im Betrieb fehlten dessen HBA-Regel und die öffentliche
Passkey-Origin; eng korrigiert und PostgreSQL-Konfiguration neu geladen.
API/Cockpit neu erstellt, ursprünglichen Paper-Overlay beibehalten.
Tatsächliche private mTLS405, öffentliche TLS-Seite200/Next401 und sechs
geschützte HTTPS-API-Endpunkte geprüft. Kein tatsächlicher Key/Bitgetrequest/
Order; der Nutzer hat noch keinen Passkey und bestätigt fehlende manuelle
E-Mail-Freigabe. Erste Pilot-Ausnahme abgelehnt; Nutzer verlangt reguläre
E-Mail-Bestätigung/Admin-SMTP. Private alte Image-/Rolloutbelege erhalten.
[Betriebsablauf](../bitget-demo-trading-runtime.md).

## D-136 — Operative Demo-Einrichtung direkt verdrahten

**Status: vorbereitet, 2026-11-19.** PR96 gemerged4f664f6. Nutzer verlangt
einfacheren Fortschritt; bestehende geprüfte Komponenten werden direkt installiert.
Separate operative Runtime statt Lockerung synthetischer Intakeguards:
private BFF-Identität, vorhandener Passkey-/Consent-/mTLS-/019018-Store und
ein nativer fester Demo-Kontoinfo-GET. Der Nutzer liefert UID und berichtet
fehlende Demo-IP-Option. Explizite installierte Variante unavailable_in_demo
akzeptiert nur fehlende/leere Whitelist und behauptet keine geprüfte IP-Bindung.
Strenger Single-IP-Pfad/alte Profile und AEAD-/Purpose-Strukturen unverändert.
Rechte tatsächlich nativ lesen, erlaubte Reads zulassen, andere Writes/UTA
ablehnen. Private Konfiguration vorbereitet; normale Migrationen013–019 an
vorhandenen Daten geprüft und vollständig zurückgerollt. Keine echte Keyaufnahme,
Brokerrequests, normalen DB-/Dienständerungen oder Orders.81 Node/10 neue
Python21 Unterfälle/37 bestehende PG-/Transportfälle, Typecheck/Build grün.
Konkreter Backup/Migrate/Bind/Overlay-Rollout nach Merge und Produktionsfreigabe;
native Keyregistrierung und Konto-/Order-/Kostenabnahme danach.
[Ablauf](../bitget-demo-trading-runtime.md).

## D-135 — Gemeinsame isolierte Handelskey-Abnahme

**Status: bestanden, 2026-11-19.** PR95/05a7f0a gemerged. Eigener zusätzlicher
Compose-/Host-/Node-/Runtimepfad verbindet tatsächliche HTTPS-BFF/P256/API/
PG018019/AEAD-/Private-Executorprozesse. Drei vollständige Schreibphasen mit
Parallelität, tatsächlichem Prozessneustart, Widerruf und bewusst verlorener
Bestätigung nach erfolgreichem Commit. Unabhängige JTI-/Body-/OIDC-/Finalxid-/
Profil-/Rechte-/UID-/Decryptprüfung; Read kann mit demselben KEK nicht öffnen.
449 Prüfungen (Node246/Audit71/Host132),48 gezielte Fälle/57 Unterfälle und
gepackte Typprüfung grün. BelegSHA977070ea72698a33cf1b9f261788922cf6a3948b9b25a98727ac9797cab02fa9,
run eddf1d23-811d-4793-8c47-e16f0f3eb5da. Original-Test-LOGIN-Bindung per CAS
wiederhergestellt, Evidenz/Root erhalten, nur eigene Container beendet.
Read/Trading teilen denselben Fixturelock. Fixture001–019/Entwicklungsset
unverändert; keine normalen Dienste/Dependencies/Migrationen/native Keys/
Brokerrequests/Orders/Backtests/Public/Live/AI geändert. Sitzung/Key-/UID-/
Parent-/IP-/Rechteherkunft synthetisch; keine physische Browser/Next/OIDC-
oder native Abnahme. Synthetische Guards nicht für echte Intake entfernen.
Separater operativer Runtime und native Abnahme folgen.
[Vertrag](../bitget-demo-trading-acceptance.md).

## D-134 — Eigener geschützter Handelskey-Dashboardablauf

**Status: lokal umgesetzt/geprüft, 2026-11-19.** PR94/f1b376a gemerged.
Eigene Seite/Formular/drei Next-POSTs und BFF-P256-/Consent-/Signing-/
Browserfortsetzung samt eigener Private-Identityfactory und mTLS-Client
über018/019. Originalsession/Actor/Faktor/Metadaten vor/nach Asynchronarbeit
gebunden; Kapazität vor awaits, Handles einmalig, keine Key-/Body-/JWT-
Persistierung im Handle. Eigene achtfeldrige Rechteprojektion; Widerruf
erhält die genaue Liste. Beide Python-Listener erkennen den Handelspurpose
nur am exakten vertrauenswürdigen Applicationtyp; alte Domains unverändert.
352 neue Node/9 neue Python,1388 verschiedene Fälle plus121 Interopassertions
grün; echte P256/Jose/SSR/Originaldateien/Loopback-mTLS/PG/AEAD mit
synthetischen Identitäten/Keys/APIurteilen. Typecheck/gepinnter Build grün.
Keine gemeinsame laufende Trading-API/PG/BFF/Executor- oder native Abnahme.
Publicruntime fest aus; Schema001–019/Entwicklungsset/Dienste unverändert.
Gemeinsame isolierte Tradingabnahme und operative/private/native Einrichtung
vor Publicrollout folgen. [Vertrag](../bitget-demo-trading-dashboard.md).

## D-133 — Eigene Handelskey-API mit sicheren Rechteprojektionen

**Status: lokal umgesetzt/geprüft, 2026-11-19.** PR93/3cb3fdc gemerged.
Eigene Metadaten- und fünf Passkey-Endpunkte unter `/v1/bitget-demo-trading`,
separate standardmäßig falsche Schalter; alte Flags/Purposepfade bleiben
unverändert. Projektion erfordert genau acht Felder und kanonische018-Rechte;
fremde Profile/Owner, unerlaubte Rechte und private Felder werden verworfen.
Aktuelle ursprüngliche Session, Runtime-LOGIN/Nonce und019-Factor-/Metadata-
checks bleiben verbindlich; Consent atomar, Veröffentlichung erst nach ACK
und erneuter Ablaufprüfung.107 neue/427 verschiedene gepinnte Fälle grün.
API-/Check-/Migrationsimages gebaut, abgeschaltete Runtime ohne Secrets/
Netzwerk/Mounts geprüft. Fixture001–019/Entwicklungsset unverändert.
Keine Keytriple, Executortokens, Credentialwrites oder Brokerrequests in
dieser API. Eigene BFF-/Browser-/private HTTP-Anbindung und operative
Abnahme folgen. [Vertrag](../bitget-demo-trading-api.md).

## D-132 — Eigene Handelsfreigabe und atomarer Speicherabschluss

**Status: lokal umgesetzt/geprüft, 2026-11-19.** PR92/f8cd152 gemerged.
019 ergänzt einen eigenen Handels-Passkey-/Consent-/Consumeledger und
Post-Write-Abschlussvertrag;001–018 unverändert. Faktor-/Counter-/Session-
helpers bleiben gemeinsam, Audience/Kind/Pfade/Assertions/Handles getrennt.
Der private Executor konsumiert bestätigt vor Provisioning/KEK und
verbindet018 AEAD-Schreiben und019 Abschluss in einer finalen Transaktion.
Registrierung ergänzt nur native018-Rechte; Widerruf erhält diese exakt.
Unbekannte Commits führen zu keinem Retry oder falschem Fehlerabschluss.
67 neue/206 verschiedene gepinnte Fälle grün; echte Transaktionen/Verschlüsselung,
synthetische Identitäten/Keys/Faktorurteile. Fixture019 nach vollständigem
Rollbackpreflight; keine normale Schema-/Dienst-/Key-/Orderaktivierung.
Eigene API-/BFF-/Browseranbindung und operative Abnahme folgen.
[Vertrag](../bitget-demo-trading-passkey.md).

## D-131 — Gemeinsame Demo-Registry, getrennte Handelsstore-Zugriffe

**Status: lokal umgesetzt/geprüft, 2026-11-18.** Nach PR91 erhält das
Handelsprofil private dauerhafte CRUD-/Providerfunktionen. Gemeinsame
Demo-UID-/Kontoslots bleiben auch nach Widerruf gebunden; kein Profilreset.
018 kapselt Profile/Rechte und schließt alte Lese-/Passkeymetadatenzugriffe
auf Trading-Datensätze. Eigene metadata-only Projektion ist keine Freigabe.
27 neue/212 verschiedene gepinnte Fälle grün; echte PG/AEAD/Fork mit
synthetischen Keys/Identitäten. Voller Rollbackpreflight vor Fixture018,
001–017 und tatsächliches Entwicklungsset unverändert. Eigener Trading-
Passkey-/Consent-/Executor-/Dashboardpfad und operative Abnahme folgen.
[Vertrag](../bitget-demo-trading-store.md).

## D-130 — Eigener Demo-Purpose für Futures-/Spot-Handelskeys

**Status: Nutzerprofil bestätigt; Kern lokal umgesetzt/geprüft, 2026-11-17.**
Nutzer bestätigt Demo-Erstellung und Read-Write für Futures/Spot.
Eigener Rechteparser erfordert coow/cpow/stow; bekannte Leserechte erlaubt,
andere Schreibrechte/UTA/Unknown abgewiesen. Separate Originalfreigabe/
MAC- und AEAD-Domains, eigener Resulttyp und fester signierter Demo-GET.
50 neue/160 gezielte gepinnte Fälle/38 Unterfälle grün.
Keine Keyaufnahme/Orders/DB-/Dienstaktivierung. Eigener dauerhafter Purpose
und Dashboardanbindung folgen; alten Lesepurpose nicht konvertieren.
[Vertrag und nächste Schritte](../bitget-demo-trading-profile.md).

## D-129 — Sichtbare Demo-Einrichtung und tatsächlicher Betriebsstand

**Status: im Repository umgesetzt, 2026-11-17.** Nutzer meldet fehlenden
Demo-Keybereich. Eigener Einstieg auf Sicherheit/Kontozugängen, auch ohne
Overview-Antwort, und konkrete gesperrte Einrichtungshinweise ergänzt.
Read-only Prüfung zeigt öffentliche Container vom09.11., fehlende kompilierte
Demo-Route und DB001–012. Merge ist kein Deployment. Reine Leserechte bleiben
der vorhandene native Prüfvertrag; tatsächlicher Keymodus/Rechte noch offen.
Echte Schlüsseleingabe/operative Anbindung und Produktionsrollout ausstehend.
58 gezielte gepinnte Node-Fälle, Typecheck und Cockpit-Build grün.
[Betriebsstand und nächste Schritte](../bitget-demo-dashboard-setup.md).

Entscheidungen erhalten Status und Begründung. Ein dokumentierter Vorschlag ist
keine Nutzerfreigabe. Quellen: [Interview](../interview.md), [Auftrag](../project-info.md).

## 2026-11-06 — D-001: Planung vor Implementierung

**Status: beauftragt.** Originalauftrag vollständig gelesen. Zuerst
Projektstruktur, Konzept, Roadmap, Tickets und grill-me-Interview.
Alle vorgeschlagenen Technologie-/Strategiedetails ausdrücklich kennzeichnen.

## 2026-11-06 — D-002: MVP und Nutzerkreis

**Status: bestätigt, Q1/Q2.** Privates Cockpit mit Backtests und Paper zuerst.
Mandantenmodell von Beginn an, späteres Kundenangebot als eigener Ausbau.
Echte Ausführung und Produktionsdeployment bleiben separate Freigaben.

## 2026-11-06 — D-003: Unabhängige Risikopolicy

**Status: bestätigt, Q3.** Verbindliche Risikogrenzen werden außerhalb von
Strategie/AI durchgesetzt. Konkrete Zahlen nach Markt-/Kontotypwahl.
Die −50%-Assetanforderung ersetzt keinen Kontodrawdownlimit.

## 2026-11-06 — D-004: Kontrollierte Selbstoptimierung

**Status: bestätigt, Q4.** AI bewertet und schlägt vor; Strategie-/Parameteränderung
nach Backtest, unabhängiger Validierung und Freigabe. Keine AI-Risikoerhöhung.

## 2026-11-06 — D-005: Vorhandener Host und Free-Angebote

**Status: bestätigt, Q5.** Vorhandenen Server verwenden; externe Tools/Accounts
zunächst kostenlos. TradingView Essentials bereits bezahlt.
Gratisstatus ersetzt weder Nutzungsrechte noch ausreichende Betriebsqualität.

## 2026-11-06 — D-006: Architekturvorschlag

**Status: bestätigt, Q7.** Modularer Monolith, getrennte Worker,
Python/FastAPI, Next.js/TypeScript, PostgreSQL samt persistenten Jobs.
Begründung: vorhandene Bausteine, gemeinsame Transaktionen und kleiner Betriebsumfang.
Konkrete Pins und Prozess-/Identitywahl bleiben gesonderte Detailentscheidungen.

## 2026-11-06 — D-007: Erster Strategiepfad

**Status: bestätigt, Q6.** Nutzer wählt Bitget und MT5 gemeinsam für den ersten
Release. Die Empfehlung einer nacheinander erfolgenden Brokerintegration ist
damit verworfen. Konkrete Assets, Spot/Derivate und Strategievarianten folgen.

## 2026-11-06 — D-009: Eigene Anmeldung

**Status: bestätigt, Q8.** Eigene MFA-Anmeldung für das Cockpit.
Website-SSO ist späterer Ausbau; kostenloser Provider/Eigenbetrieb noch offen.

Provider konkretisiert durch Q14/D-012, Deployment durch Q13/D-011.

## 2026-11-06 — D-008: Secretcontainment

**Status: Sicherheitsmaßnahme im beauftragten Repository.** Vorhandener
Credentialpfad wird ignoriert und aus neuen Snapshots entfernt, lokale Datei
erhalten. Keine Inhalte gelesen. Rotation falls echte Keys und Historyrewrite
sind getrennte Arbeit; keine ungeprüfte Veröffentlichung.

## 2026-11-07 — D-010: Startstrategien und Crypto-Vorlage

**Status: bestätigt, Q9–Q12.** BTC/ETH USDT Spot ohne Hebel auf H4.
MT5 startet mit vorhandenem XAUUSD Trend/Pullback H1-Regime/M15-Entry nach
Risk-/Kosten-/Kausalitätsprüfung. Schriftlicher Crypto-Prompt maßgeblich:
Quote-Beträge wachsen 25 %, 5%-Preisabstand zum letzten tatsächlichen Fill,
−50%-Stress zum ersten Fill. Bildabweichungen werden nicht übernommen.

## 2026-11-07 — D-011: Compose statt systemd

**Status: bestätigt, Q13.** Docker Compose von Beginn an.
Der systemd-Vorschlag ist verworfen. Nonroot, interne Ports, exakte Pins
und gemessene Ressourcen bleiben Anforderungen; keine Installation erfolgt.

## 2026-11-07 — D-012: Lokales Authelia

**Status: bestätigt, Q14.** Lokale MFA der angebotenen Authelia-OIDC-Variante
mit administrierten Privatnutzern und Passwort plus TOTP/WebAuthn.
Kein Cloud-Identityprovider zum Start. Damals offene Zugangs-/SMTP-/
Recoveryentscheidungen werden durch D-015 und D-016 konkretisiert.

## 2026-11-07 — D-013: Signale, Gewinnschutz und gesonderte Notfallreserve

**Status: bestätigt, Q15–Q17.** RSI14/Wilder aus geschlossenen H4-Kerzen,
zwei `<30`-Kerzen erster Kauf, anschließend Rearm `>30` und eine `<30`-Kerze
plus 5%-Preisabstand. Genau 30 kein Trigger; höchstens eine Stufe je Kerzenereignis.
Supertrend ATR10/Wilder ×3, Schutz ab +5 % verkaufbarem Kurs zum Einstand,
Netto-Untergrenze und monotones Trailing, keine Käufe nach Schutz, kein Flipexit.

Q16 verwirft den regulär ausgelösten sechsten Kauf: ausschließlich Notfallreserve.
Der damalige −40%-Vorschlag war nicht bestätigt und wird in Q23/D-017
durch die manuelle Reserve ersetzt.

## 2026-11-07 — D-014: Paper-/Demoprofile

**Status: bestätigt, Q18/Q19.** Crypto 10.000 virtuelle USDT, BTC/ETH je
500 Kaufprincipal +5 Kostenreserve, 6 % Tagesverlust gegen Equity 00:00 UTC,
8 % Verlust gegen Startkapital; offene Ergebnisse/Kosten inklusive.
Zusätzlicher −55%-Exit relativ zum ersten Fill; Limits schließen simulierte
Positionen und sperren neue Käufe bis bewusster Wiederaufnahme.

MT5 getrenntes Brokerdemo, 0,25 % modelliertes Risiko je Idee einschließlich
Kosten, maximal eine offene Idee; 1 % Tagesverlust gegen Equity 00:00
Europe/Prague und 5 % gegen Startdemoequity. Lots abrunden, unter Mindestlot
auslassen. Keine Echtgeldfreigabe und keine Garantie gegen Gapüberschreitungen.

## 2026-11-07 — D-015: Öffentlicher Einstieg für den Privatpilot

**Status: bestätigt, Q20/Q21.** Nutzer verwirft tunnel-only Pilotzugang:
öffentlichen zentralen HTTPS-Einstieg bereits im Privatpilot planen.
Nutzerkreis bleibt eingeladen, DB/Worker intern. Vorhandenen kostenlosen
SMTP mit TLS vorsehen. Keine öffentliche Selbstregistrierung, tatsächliche
Veröffentlichung und Mailversand bleiben gesondert geprüfte Aktionen.

## 2026-11-07 — D-016: E-Mail als gewünschter Recoverynachweis

**Status: Präferenz bestätigt, Q22; Ablauf später in Q24/D-018 bestätigt.** Nutzer möchte
E-Mail als ausreichenden Nachweis statt verpflichtendem unabhängigem Ersatzfaktor.
Best-Practice-Abweichung festhalten: Die Postfachübernahme könnte dann den
MFA-Reset ermöglichen. Authelia erlaubt kontobezogene administrative Faktorresets;
bei normaler Pflicht zum vorhandenen Faktor kein fertiger Mail-only-Selbstservice.
Der zunächst vorgeschlagene Ablauf wird durch D-018 konkretisiert.

## 2026-11-07 — D-017: Puffer ausschließlich manuell

**Status: bestätigt, Q23.** Nutzer behält den Puffer für einen manuellen
Einstieg und möchte darüber informiert werden. Kein automatischer −40%-Kauf
und keine daraus abgeleitete Alarmgrenze. Ursprüngliches Quote-Budget und
unabhängige Risk-/Schutzgates bleiben verbindlich.

Freigaberegeln und Meldekanal später in Q29/Q30/D-023 bestätigt.
Der deterministische Referenzbacktest lässt den Puffer Cash; tatsächliche
diskretionäre Entscheidungen separat journalisieren und auswerten.

## 2026-11-07 — D-018: Administratives E-Mail-Recovery

**Status: bestätigt, Q24.** Kurze Einmalchallenge an bestehende Adresse,
kein gleichzeitiger Adresswechsel; administrativer kontobezogener Faktorreset,
Sitzungs-/Tokenentzug, erneute Passwortanmeldung und MFA-Neuregistrierung.
Normale Faktoränderungen weiterhin mit MFA. Postfachabhängiges Restrisiko
aus D-016 bleibt bestehen; Laufzeitabnahme vor Pilotbetrieb.

## 2026-11-07 — D-019: MT5 auf separatem Heimnetzserver

**Status: Nutzerangabe und Integrationsauftrag, Q25.** MT5 läuft auf einem
anderen Server im Heimnetz. Neue Bridge ausgehend per authentifiziertem HTTPS
zu diesem System, keine eingehenden Routerports. Getrenntes Brokerdemo,
Tenant-/Geräte-/Kontobindung, ein Writer und persistentes lokales Journal.
Konkretes OS/Terminalbuild/Instanz nicht remote geprüft. Keine Hoständerung erfolgt.
Plan: [mt5-bridge.md](../mt5-bridge.md).

## 2026-11-07 — D-020: Validierungsmaßstab

**Status: bestätigt, Q26.** Mindestens drei Jahre Crypto und zwei Jahre
brokerpassendes Gold als Datenziel; chronologische getrennte Fenster und
ungeöffneter unabhängiger Holdout. Wirtschaftlicher Filter im Holdout:
positiver Nettoertrag, PF ≥1,2, mindestens 30 geschlossene Baskets je
Crypto-Asset beziehungsweise 100 Goldtrades. Historienlücken und zu geringe
Stichprobe sind kein bestandener Nachweis; technische Paperbeobachtung möglich.
Verfahren vor Optimierung einfrieren. Kein statistischer Gewinnbeweis.

## 2026-11-07 — D-021: Pilotbackupziele

**Status: bestätigt, Q27.** RPO 24 Stunden/RTO vier Stunden; tägliche
verschlüsselte externe Sicherung auf kostenloses kontrolliertes Ziel,
zusätzliche geschützte Offlinekopie und getrennte Schlüsselaufbewahrung.
Konkretes Ziel und Restoretest vor Pilotfreigabe; noch kein Laufzeitnachweis.
Echtgeldanforderungen an späterem Gate gesondert entscheiden.

## 2026-11-07 — D-022: Erster Release und Ausbaugrenzen

**Status: bestätigt, Q28.** M1 Cockpit/MFA/Tenants/Portfolio/Journal/Backtests
und beide Paper-/Demopfade. Echte KI-Bewertung und vollständige News-/
Kalenderfeeds folgen als Ausbau, Schnittstellen vorsehen.
Echtgeldbudgets, FTMO-Kontoregeln, externe AI-Provider und Kundenbetrieb
ausdrücklich erst vor ihrem späteren Gate entscheiden.

## 2026-11-07 — D-023: Manuelle Pufferfreigabe und Nutzerinformation

**Status: bestätigt, Q29/Q30.** Nach fünf abgeschlossenen regulären Stufen
maximal eine manuell bestätigte zusätzliche Stufe innerhalb ursprünglicher
Reserve; kein RSI-Signal erforderlich, Kaufpreis höchstens 95 % des letzten
regulären Fill-VWAP. Vorschau und frische MFA; Kontolimits, −55%-Exit,
Gewinnschutz, Datenfehler und ungeklärte Orders können den Kauf sperren.
135,53 USDT gerundete Reserve im 500-USDT-Kaufprincipal, 5 USDT Kostenreserve
für den ganzen Basket. Einmalige Cockpitmeldung plus einschaltbare E-Mail;
keine automatische Order oder −40%-Alarmgrenze.

Alle M1-Sachentscheidungen sind damit geklärt. Q31 bestätigt anschließend das
gemeinsame Verständnis und den Übergang zur lokalen Implementierung (D-024).

## 2026-11-07 — D-024: M1-Umsetzung und lokale Autonomie

**Status: bestätigt, Q31 und anschließende Nutzeranweisung.** Implementierung
beginnen und lokale Tasks/Kommandos selbstständig ausführen; konkrete
Zwischenabnahmen melden. Kein erneutes Warten auf Routinegenehmigungen.
Produktionsrollout, externe Nachrichten und Echtgeld behalten ihre eigenen
Grenzen. Lokaler Featurebranch `feat/m1-foundation`; vollständiger M1-Pilot
und erstes überprüfbares Fundament sind unterschiedliche Abnahmen.

## 2026-11-07 — D-025: Reproduzierbares privates Fundament

**Status: umgesetzt innerhalb bestätigter Architektur.** Fünf gepinnte
Compose-Dienste mit Nonroot, Ressourcenlimits und dienstbezogenen Secrets.
Nur Caddy veröffentlicht Loopback-HTTPS; interne API/DB/IdP-Verbindungen
mit CA-Prüfung/TLS. PostgreSQL trennt Migration, Runtime und IdP, FORCE RLS
und zusammengesetzte Fremdschlüssel begrenzen Mandantenzugriffe.
Cockpit verwendet OIDC-Codeflow/PKCE und verschlüsselte serverseitige
Sitzungen; Browser erhält keine Broker-/IdP-Tokens. Pins:
[runtime-pins.md](../runtime-pins.md). Testidentitäten und CA sind lokale,
ignorierte Entwicklungsdaten, keine Produktionscredentials.

## 2026-11-07 — D-026: Crypto-Riskstop und Referenzsimulation

**Status: implementierte Auslegung bestätigter Schutzregeln.** Der −55%-Exit
sperrt den betroffenen Basket bis zu bewusster Wiederaufnahme nach Flat/
Abgleich; gewöhnlicher Gewinnexit setzt diese Risikosperre nicht.
Kostenannahmen der Referenzsimulation sind explizite Forschungsparameter,
noch keine kalibrierten Bitget-Gebühren/Spreadwerte. Manuelle Reserve bleibt
im automatischen Referenzlauf Cash; Domainvorschau ersetzt keine reale
MFA-Schrittbestätigung und keinen brokerseitigen Fill.

## 2026-11-07 — D-027: Frischer OIDC-Login mit Authelia

**Status: Kompatibilitätsfix im bestätigten MFA-Ablauf.** Authelia 4.39.28
behandelt `max_age=0` im Consentformular dauerhaft als erneuten Loginbedarf.
Das laut OIDC Core gleichwertige `prompt=login` wird verwendet; zusätzlich
muss die signierte `auth_time` mindestens dem gespeicherten Flowstart
entsprechen. Frühere Authentifizierung wird auch innerhalb der Uhrtoleranz
abgewiesen; `amr=mfa`, Nonce, PKCE und Signatur bleiben verpflichtend.
Quellen: [OIDC Core](https://openid.net/specs/openid-connect-core-1_0.html#AuthRequest),
[Authelia util.go](https://github.com/authelia/authelia/blob/v4.39.28/internal/oidc/util.go).

Späterer Befund D-036: Dies beweist eine frische Anmeldung, keine erneute
Verwendung des zweiten Faktors. Sensitive Actionfreigaben bleiben zusätzlich
an den bestätigten Cockpit-Passkey gebunden.

## 2026-11-07 — D-028: GitHub-Zwischenstände

**Status: ausdrücklich beauftragt.** Geprüfte Zwischenstände committen und
auf GitHub pushen, bestehende Host-Deploy-Identität verwenden. Foundation
`5fe3a2e` auf `feat/m1-foundation` gesichert. Remote-Historie vor Push live
abgeglichen; der historische Credentialpfad war bereits auf remote main.
Neue lokale Testsecrets sind ausgeschlossen. Rotation/Historyremediation
bleibt IP-005; keine daraus abgeleitete Rewrite-/Force-Push-Freigabe.

## 2026-11-07 — D-029: Eingefrorene Daten und tenantgebundener Researchworker

**Status: umgesetzt im bestätigten PostgreSQL-/Workerentwurf.** Streng validierte
`marketdata-snapshot/1`-Artefakte speichern Datenhash und vollständigen
Contenthash. Jobs frieren Dataset, Strategie und Kosten bei Annahme ein;
Snapshot und terminales Ergebnis bleiben immutable. Operatorimport nutzt die
Migrationsidentität, der Offlineworker eine eigene LOGIN-Rolle je Tenant.
`SESSION_USER`-Bindung, eingeschränkte Security-Definer-Funktionen und
Attempttoken/Lease/Heartbeat verhindern fremde Tenantwahl und veraltete
Abschlüsse. Keine API-/BFF-/Brokersecrets, kein Internetimport im Worker.
Bestehende Jobs ohne Snapshot sind ausdrücklich `dataset_missing` fehlgeschlagen.

## 2026-11-07 — D-030: Forschungsresultat und Validierungsstatus

**Status: konservative Anzeige innerhalb bestätigter Nachweisregeln.**
`backtest-result/1` enthält Netto-PnL, Drawdown, geschlossene Baskets, nullable
Profitfaktor, Equitykurve sowie Daten-/Simulations-/Konfigurations-/Kostenhash.
Kostenannahmen und synthetische Daten sind sichtbar; automatische Referenzläufe
lassen den manuellen Puffer als Cash. Keine künstliche Schließung am Datenende.
Öffentliche 90-Tage-BTC-Daten dienen dem Funktionsnachweis, nicht dem
Dreijahres-/Holdoutgate. `validation=not_evaluated` bleibt verpflichtend;
Holdouts sind im gewöhnlichen Researchpfad weder lesbar noch ausführbar.

## 2026-11-07 — D-031: Nutzergebundener Bitget-Key und Classic-Konto

**Status: ausdrücklich präzisiert nach Q31.** Nutzer besitzt finanziertes Spot-
und Futureskapital; Folgefrage bestätigt Classic mit getrennten Wallets.
Jeder Plattformnutzer erstellt einen eigenen dedizierten API-Key im eigenen
Bitget-Konto. Erste private Integration nutzt Classic V2 mit UID-/Parentbindung
und strikt getrennten Walletgrößen. M1 liest echte Konten und handelt Paper;
Futures-/Echtgeldaktivierung wird aus Guthaben oder Keyeinrichtung nicht abgeleitet.
Keine automatischen Transfers oder UTA-Migration. Geschützte Triple-Eingabe und
Credentialverschlüsselung sind vor echter Keyannahme erforderlich.
Plan und Quellen: [bitget-connection.md](../bitget-connection.md).

## 2026-11-07 — D-032: Isolierter Classic-Readkern vor echter Keyannahme

**Status: umgesetzt innerhalb der bestätigten M1-Lesegrenze.** Stdlib-Adapter
erlaubt ausschließlich Kontoinfo, Spotassets und Futureskonten als feste
signierte GET-Pfade. Eine Kontoinfoprobe prüft Rechte und erwartete IP, lernt UID
und ermöglicht die anschließende feste Nutzer-/UID-/Parentbindung.
Walletdaten benötigen diese Bindung und frische Kontoinfo; getrennte Modelle
erzeugen kein gemeinsames Handelsbudget. 24 erfundene Offline-Tests und
unabhängiger Review bestanden. Kein echter Key angenommen oder Konto verbunden.
Vault, API/UI, tatsächliche Egress-IP, atomare DB-Bindung und gemeinsame UID-Quota
bleiben Integrationsvoraussetzungen. Keine neue Paketabhängigkeit.

## 2026-11-07 — D-033: Isolierte AEAD-Envelopes im Credentialentwurf

**Status: umgesetzt innerhalb des bestätigten AEAD-/Tenant-/Kontoplans.**
AES-256-GCM aus exakt/hashgepinntem `cryptography==50.0.2`, eigene zufällige
DEKs pro Credentialpayload und versionierte KEKs. Getrennte AAD-Domänen binden
Tenant/Nutzer/Konto/Verbindung/Broker-UID/Parent/Classic-Leseprofil/Revision;
die KEK-ID gehört zusätzlich zur Wrap-AAD. Rewrap prüft beide alten AEAD-Schichten
und erhält Payloadciphertext/-nonce. Nur explizite Ciphertextserialisierung;
keine eigene Kryptografie und keine Entschlüsselung in Research.
20 Tests und unabhängiger Review bestanden. Separater Hashlock/Offline-
Checkcontainer; keine API-/Researchdependencyänderung. Betriebsschlüsselprovider,
DB-/Serviceautorisierung, Antirollback und externer Restore sind noch offen.

## 2026-11-07 — D-034: Persistenter Credentialstore mit gebundener DB-Identität

**Status: umgesetzt im bestätigten Credential-/PostgreSQL-Entwurf.**
Migration003 trennt Credentialtabellen von API und Research; FORCE RLS und feste
Security-Definer-Funktionen mit `pg_catalog`-Suchpfad. Eine schmale LOGIN-Rolle
bindet tatsächlichen SESSION_USER an einen aktiven Tenant/Nutzer mit owner/trader-
Mitgliedschaft. Gefährliche Rollenflags, fremde Mitgliedschaften und
Delegationsrechte sperren den Zugriff. Caller-GUCs begründen keine Rechte.
Pythonstore authentifiziert aktuelle persistierte Bindung; Revision und
Speicherversion verhindern veraltete Änderungen. KEK-Rewrap erhält Payloaddaten.
Widerruf ist terminal, auch bei pausiertem Konto oder fehlendem alten KEK möglich.
Globale Broker-UID- und Kontoeindeutigkeit bleibt nach Widerruf erhalten;
kontrollierte Wiederanbindung folgt BL-023.

37 Client-/PG-Tests, vier Provisionierungstests und eine tatsächliche
zurückgerollte Driftprobe bestanden; unabhängiger Review eingearbeitet.
Migration003 nur in separater Fixture-DB angewendet,001/002 unverändert.
Das administrative Prüfprofil besitzt Migrationscredentials; nur die drei
Credential-Testlogins sind auf die Fixture-DB begrenzt. Keine neuen Paketversionen,
CI/CD-Tools, Betriebskeys oder Brokerkontakte. KEK-Provider, HTTP/MFA-Anbindung,
vollständiger DB-Rollbackschutz und externer Restore bleiben IP-009/BL-022.
Grundlagen: [PG18 Definerfunktionen](https://www.postgresql.org/docs/18/sql-createfunction.html),
[RLS](https://www.postgresql.org/docs/18/ddl-rowsecurity.html),
[Zeilensperren](https://www.postgresql.org/docs/18/explicit-locking.html).

## 2026-11-07 — D-035: Einmalig autorisierte private Bitget-Einrichtung

**Status: umgesetzt innerhalb des bestätigten Credential-/Classic-Entwurfs.**
Der private Python-Ablauf verbindet die bestehende Classic-Probe mit einem
kanonischen verschlüsselten Keytriple und dem gebundenen Store. Eine gesonderte
BFF-to-Credential-Assertion bindet Aktion, POST-Ziel und unveränderten Bodyhash;
feste Claims verlangen MFA und Authzeit ab Schrittflowstart. Migration004
konsumiert die globale JTI vor der Probe und hält einen statischen privaten Audit.
Aktuelle Identität/Auth-Epoch, Reauth, Konto, Ablaufzeit und beide Versionen
werden nach der Probe erneut geprüft. Finaler Write und Abschlussaudit teilen
eine Transaktion; auch nach Sperrwartezeiten wird die tatsächliche Uhr geprüft.
Fehler oder Crash öffnen keinen Replayweg; unbekannte Commits werden abgeglichen.
Keywechsel erhält UID/Parent; Widerruf braucht weder Probe noch alten KEK.

SQL verifiziert keine JWT-Signaturen und beweist keine Browser-MFA; direkte
003-Funktionen bleiben vertrauenswürdige Serverprimitiven. Der bestehende
BFF-Login ist keine solche Actionfreigabe. Echter Schrittflow, eigene
Signaturidentität/CSRF, HTTP-Keyeingang und Betriebsschlüsselprovider folgen
BL-021/BL-022. Explizite Entwicklungsdateien prüfen Eigentümer, Modus, Größe und
unabhängig vertrauenswürdige feste Fingerprints; VM-root bleibt außerhalb dieser
Grenze. Annahme-/Retention-/Crashabgleich folgt BL-024. Keine neue Abhängigkeit,
echte Keys, Brokerkontakte oder Produktionsänderung.

120 Tests im gepinnten Python3.14.10-/PG18.6-Prüfablauf bestanden (19 Client,
41 Units, 60 echte PG-Fälle), unabhängige Reviews ohne Restblocker.
004 nur Fixture-DB, gewöhnliche Entwicklungsdatenbank nachweislich weiter002;
001/002/003 unverändert und Migrationschecksummen/idempotenter Lauf geprüft.

Grundlagen: [OWASP Transaction Authorization](https://cheatsheetseries.owasp.org/cheatsheets/Transaction_Authorization_Cheat_Sheet.html),
[PG18 Uhrfunktionen](https://www.postgresql.org/docs/18/functions-datetime.html),
[OWASP Secrets Management](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html).

## 2026-11-07 — D-036: Metadaten und Faktorfrische getrennt prüfen

**Status: implementierter Schutzbefund.** Additive005 erlaubt nur dem geprüften
Runtime-LOGIN eine feste Konto-/Verbindungsmetadatenprojektion für aktive
owner/trader mit aktueller Identität/Epoch. Andere Nutzerverbindungen bleiben
auch im selben Tenant403; private Credentialtabellen/-funktionen bleiben gesperrt.
001–005 sind jetzt in beiden lokalen Datenbanken angewendet und immutable.
Vorbereitete Actionzustände binden Sitzung/CSRF/Actor/Tenant/Epoch und eingefrorene
Ziele/Versionen; eigene Bestätigungskennung verhindert Mehrtabverwechslung.

D-027 gilt für frische Anmeldung, nicht für frische Zweitfaktorverwendung:
Authelia4.39.28 erhält beim Passwort-Reauth den alten zweiten Faktor und nutzt
die letzte Faktorzeit für `auth_time`. OIDC-`prompt=login` plus `amr=mfa` reicht
für sensitive Actionfreigaben nicht. Der tatsächliche lokale HTTPS-Test prüft
diese Wiederverwendung. Server und UI bleiben für solche Änderungen gesperrt.
Quellen und Gates: [Passkeys](../passkey-step-up.md).

## 2026-11-07 — D-037: Zusätzlicher Cockpit-Passkey

**Status: ausdrücklich vom Nutzer bestätigt nach D-036.** Kostenlose zusätzliche
Passkey-Bestätigung für Kontoänderungen mit einmaliger Registrierung je Nutzer.
Authelia bleibt der Loginprovider; lokale Prüfzeit ersetzt keine IdP-Claims.
Der isolierte Assertionkern nutzt SimpleWebAuthn14.1.0 mit UV/UP, festem
HTTPS-Origin/RP und serverseitiger Challenge. Aktivierung erst mit dauerhafter
gebundener Registrierung, administrativem Erstzugang, CAS/Counter/Widerruf,
Audit und echtem Browsernachweis. Diese technischen Gates folgen IP-033.
Keine echte Keyannahme, Brokerkontakte oder Pilotveröffentlichung.

## 2026-11-07 — D-038: Dauerhafte Registry und administrativer Erstzugang

**Status: lokale Umsetzung der bestätigten Passkeyergänzung.** Additive006
speichert einen unveränderlich gebundenen Publickey je Tenant/Nutzer/RP unter
FORCE RLS; Credential-ID bleibt RP-weit auch nach Widerruf reserviert.
Ein manuell E-Mail-bestätigter Operator stellt ein32-Byte-Einmalticket aus;
DB speichert nur Hash, CLI nur geschützte neue Datei. Ticket maximal600s,
Claim/Enrollment maximal120s. Claim committed vor Browser-/Kryptoprüfung;
Fehler, Crash oder unbekannter Commit geben ihn nicht frei.
Registry-/Versions-/Counterupdate und Audit bleiben atomar. Sperrfolge
Actor → Tenant/Nutzer/RP-Slot → Ticket/Key vermeidet fehlende-Zeilen-Races.
Adminwiderruf sperrt den Nutzer zuerst exklusiv und erhöht seine globale
Auth-Epoch/`reauth_after`; damit sind alle Tenant-Sitzungen ungültig.
Terminaler Ersatz-/Recoveryweg bleibt BL-025.

Lokales BFF-Enrollment bindet Sitzung/CSRF, Identität/Epoch, RP und aktuellen
HTTPS-Origin. ES256/UV/UP/`fmt=none`-Registrierung ist ein Kandidat ohne
Attestierungssignatur. Erst eine separate frische Assertion darf später
eine sensitive Freigabe ermöglichen. SQL-CAS allein beweist bei Counter0
keinen Challenge-Replayschutz; kein HTTP-CAS, Actiongate bleibt geschlossen.
Browser-/Geräteabnahme und zielgebundene Grants bleiben IP-033.
Abschlussbelege:528 automatisierte Tests,48 tatsächliche HTTPS-Prüfpunkte,
Typecheck, gepinnte Builds und beide idempotenten Migrationsläufe grün.
Unabhängige SQL/API- und Cockpitreviews ohne Restblocker. Positiver vollständiger
BFF-Enrollmentablauf und reale Geräteabnahme bleiben ausdrücklich offen.
[W3C](https://www.w3.org/TR/webauthn-3/#sctn-registering-a-new-credential),
[PG18-Sperren](https://www.postgresql.org/docs/18/explicit-locking.html),
[Definerfunktionen](https://www.postgresql.org/docs/18/sql-createfunction.html).

## 2026-11-07 — D-039: Öffentliche TLS-Konfiguration getrennt vorbereiten

**Status: geprüfter Vorschlag, Aktivierung nicht freigegeben.** Nutzer meldet
Browserzugang mit SSL-Fehler. Tatsächliche Prüfung zeigt DNS auf diesem Host,
nurLoopback8443, abgewiesene80/443 und fehlende Anmeldedomain.
Eine bereits laufende öffentliche TLS-Terminierung ist hier nicht nachgewiesen.

Separates opt-in Overlay verwendet den gepinnten Caddy mit einzigem
Let’s-Encrypt-Issuer, zentralen expliziten80/443, getrenntem ACME-/Sessionzustand
und passenden Origin-/Issuer-/Cookie-/RP-Werten. Standardprofil bleibt lokal.
Geschützter Renderer übernimmt nur unveränderte synthetische Quellkonfiguration,
kein automatischer DNS-/Dienst-/Identitäts-/DB-Eingriff.

Sechs Tests, Compose-Grenzprüfung und gepinnte Caddy-/Autheliavalidatoren grün;
unabhängiger Review nach PEM-Grammatikkorrektur ohne Restblocker.
Neue Issueridentität und RP benötigen bewusste Provisionierung/Registrierung;
alte Bindungen bleiben erhalten. Keine Zertifikatsanfrage oder Aktivierung.
[Befund und Freigabegates](../https-entry.md).

## 2026-11-07 — D-040: Öffentliche Entwicklungsvorschau freigegeben und aktiviert

**Status: ausdrücklich bestätigt und umgesetzt.** Nach Einrichtung der
Anmeldedomain bittet der Nutzer um Freischaltung zum Betrachten des Fortschritts.
Die Freigabe umfasst die synthetische Entwicklungsvorschau über den zentralen
Edge; vollständiger Privatpilot, Produktion und Echtgeld bleiben separate Gates.

Beide Domains lösen auf5.45.96.83 auf. Caddy liefert gültige Let’s-Encrypt-
Zertifikate bis2027-02-05; nur80/443 sind veröffentlicht. Separate ACME- und
Cockpitsitzungsordner, interne TLS-Prüfung und eingeschränkte Dienstrechte bleiben.
Neustart erhält Zertifikate; automatische Erneuerung/Ablaufalarm/externes Restore
bleiben BL-026.

Der öffentliche Issuer erzeugt bewusst einen weiteren synthetischen Nutzer,
gebunden an genau den bereits vorhandenen Entwicklungstenant. Alter Nutzer,
Faktoren, Workerbindung und Datasets bleiben erhalten; keine Übertragung von
Credential-/Passkey-Eigentum. Passwort und TOTP bleiben erforderlich.
Zwölf Helpertests und48 öffentliche HTTPS-Prüfpunkte einschließlich tatsächlicher
Backtestausführung/SVG/Logout bestanden; unabhängiger Review ohne Blocker.
IP-035 erledigt. [Zugang und Betrieb](../https-entry.md).

## 2026-11-07 — D-041: Dauerhafter interner Passkey-Aktionsnachweis

**Status: Umsetzung der bereits bestätigten zusätzlichen Passkeyprüfung.**
Der Nutzer bestätigt den öffentlichen Browserlogin mit Google Authenticator,
meldet den HTTPS-Branch als gemerged und beauftragt Fortsetzung.
Merge `35960f3` in Main `e741c6b` verifiziert; neuer Checkpoint IP-036.

Additive007 speichert zielgebundene Einmalnachweise mit eingefrorenen
Kontometadaten/CAS, Faktorversion und Sitzung/CSRF/Origin. RP-weite
Challenge-Eindeutigkeit schützt auch Counter0; höchstens acht gültige Nachweise
je Actor/Tenant/RP. Claim committed vor Kryptoprüfung, Counter und Grant
atomar, Bestätigung nur mit der eigenen Vorschaukennung. Ablauf und Bindungen
werden nach Sperrwartezeiten erneut geprüft; Registrierungsinsert wird über
die bestehende Kontozeile serialisiert. Unbekannte Commits öffnen keinen Replay.

Originale OIDC-Claims und Loginzeit bleiben unverändert; `checked_at` beschreibt
separat die tatsächliche Passkeyprüfung. API/SQL vertrauen dem signierten BFF
und dessen Kryptoverdict. Der interne Nachweis meldet `execution_enabled:false`.
Browserintegration und003/004-Credentialfreigabe bleiben separate geprüfte
Schritte; dieser Checkpoint öffnet keine Keyannahme oder Brokeraktion.

724 Prüfungen grün:461 API/Worker (70 neue tatsächliche PG),143 Cockpit
(28 neue synthetische P256-Abläufe),120 Credentialregressionen. Typecheck,
gepinntes Imagebauen und unabhängige Reviews ohne Restblocker.
Beide DBs001–007 immutable; Vorschaucontainer nicht neu erstellt.
Vollständiges BFF-Enrollment und reale Geräteabnahme bleiben IP-033,
Retention/Ratenbetrieb BL-017 und Recovery BL-025.
[Vertrag und Prüfbelege](../passkey-action-proofs.md).

## 2026-11-08 — D-042: Passkey-Prüfseite und synthetischer vollständiger BFF-Ablauf

**Status: Umsetzung der bestätigten Passkeyprüfung; keine neue Konto-/Betriebsfreigabe.**
Der Nutzer bestätigt den Merge und beauftragt Fortsetzung. `9b47ae1` und
`4c9f63f` in Main `2c996d5` verifiziert; IP-037 auf eigenem Featurebranch.

Die separate Seite zeigt Konto/Aktion, fordert eine frische Assertion und
bestätigt genau die eigene Vorschau einmalig. Vier POST-Routen und Oberfläche
verlangen `COCKPIT_PASSKEY_PROOF_PREVIEW=1`; Default und öffentliche Vorschau
lassen das Flag aus. `execution_enabled:false`, Credentialrouten503 und
keine003/004-Verbindung. Die Sitzung, deren Origin/CSRF den HTTP-Aufruf
autorisierten, wird unveränderlich an den Adapter übergeben und nach allen
asynchronen Grenzen erneut geprüft. Originale OIDC-Claims bleiben erhalten.
Browser erhält nur sichere Projektionen; Vorschaukennung bleibt im Seitenzustand.

Vollständiges Enrollment ist als injizierbare Orchestrierung getrennt,
behält ursprüngliche Sitzungsfrist und atomaren verschlüsselten Versuchsspeicher.
Nach Speicherung verlangt es eine aktuelle autoritative Faktorlesebestätigung.
90 reale isolierte HTTPS/BFF/API/PG-Prüfpunkte mit synthetischen P256-Schlüsseln
und ausdrücklich synthetischer administrativer Freigabe schließen den bisher
offenen positiven BFF-Durchlauf.9 deaktivierte Prüfpunkte ohne Mutation,
265 Cockpittests, Typecheck/Build und8 Vorbereitungstests bestanden.
Unabhängiger Review nach Sitzungs-/Dateivorbereitungskorrekturen ohne Restblocker.

Prüfdienste verwendeten eigene Testkeys und feste geschützte Fixtureablage,
keine Hostports; nach Prüfung angehalten. Öffentliche Dienste unverändert,
gesund und TLS200.001–007 bleiben immutable, keine neuen Abhängigkeiten.
Physischer `navigator.credentials`-Aufruf, echte E-Mail-Attestierung, öffentliche
Aktivierung, Credentialintegration, Recovery und Betrieb sind nicht abgenommen.
[Ablauf/Gates](../passkey-browser-proof.md),
[SimpleWebAuthn14.1.x](https://simplewebauthn.dev/docs/packages/server),
[W3C Assertionprüfung](https://www.w3.org/TR/webauthn-3/#sctn-verifying-assertion).

## 2026-11-08 — D-043: Separater Passkey-Credential-Vertrag vor dauerhafter Integration

Nutzer bestätigt Merge und beauftragt Fortsetzung. Checkpoint84f7633 in
Main512c096 verifiziert; IP-038 auf eigenem Featurebranch. Der bisherige
Credentialvertrag/004 setzt eine frische IdP-Zeit voraus, während007 die
ursprüngliche Loginzeit bewahrt. `checked_at` ersetzt diese Zeit nicht.
Ein neuer isolierter Vertrag erhält deshalb getrennte Audience und Zweckkind,
eigene Authorization-ID und unveränderliche Actor-/Sitzungs-/Ziel-/CAS-/
Metadaten-/Bodybindung. Keine erfundenen AMR-Claims, keine Änderung alter
Prüfregeln und keine neue Strategy-/Betriebsfreigabe.

Signer/Verifier sind wiederholbare vertrauenswürdige Primitive. Ein strukturell
gültiger Zweckreceipt beweist hier keine DB-Ausgabe oder aktuelle Autorität.
Die007-Funktionsbestätigung ist keine Schreibzustimmung. Eine künftige008 muss
ausdrückliche Credentialautorisierung global einmalig vor Probe konsumieren,
aktuellen Actor/Epoch/Reauth/Faktor/Metadaten bei Annahme und Write prüfen
und Mutation/CAS/Audit atomar abschließen. Unbekannte Commits abgleichen.
001–007 bleiben immutable; keine neue HTTProute oder Credentialausführung.

Reale TS/Jose-/Python-Interop mit synthetischen Keys/Receipts ist offline geprüft.
Ein optionales gehärtetes Offlineprofil nutzt das bestehende gepinnte
Prüfimage ohne Netzwerk/Secrets/Mounts/DB; bestehende Dienste bleiben unverändert.
[Vertrag/Gates](../passkey-credential-assertions.md),
[RFC8725 §3.12](https://www.rfc-editor.org/rfc/rfc8725.html#section-3.12),
[OWASP Transaction Authorization](https://cheatsheetseries.owasp.org/cheatsheets/Transaction_Authorization_Cheat_Sheet.html).

## 2026-11-08 — D-044: Dauerhafte Zweckfreigabe vor separater Credentialausführung

Nutzer bestätigt Merge8bb64db/Main13ba2e2 und erneut autonome lokale Befehle.
IP-039 ergänzt008 auf eigenem Featurebranch. Zweck, Origin und Bodydigest werden
bereits bei Vorbereitung atomar mit007 eingefroren. Eine ausdrückliche
Credentialzustimmung bestätigt den noch lebenden Grant und stellt einen
eigenen Receipt aus; eine007-Funktionsbestätigung wird nicht nachgerüstet.

Der private Pythonclient prüft den30-Claim-Vertrag vor DB-Zugriff.008 konsumiert
die eigene Freigabe global einmalig, bevor ein späterer Probeexecutor starten
darf. Erst ein bestätigter Commit erzeugt den privaten Handle. Eine andere
Transaktion prüft dieselben Claims sowie aktuellen Actor/SESSION_USER/Epoch/
Reauth, Faktor, Metadaten/CAS und Fristen unter geordneten Sperren erneut.
Ihr erfolgreicher Lockcommit ist terminal. SQL vertraut der Python-/BFF-
Signaturprüfung; keine universelle MFA-Garantie für direkte003-Primitive.
Unbekannte Commits werden nicht automatisch wiederholt.

008 zunächst nur Fixture-DB; investalo001–007 und öffentliche Dienste bleiben
unverändert. Keine HTTProute, Brokerprobe, echte Keyeingabe oder003/004-Ausführung.
Vorprüfung mit vollständigem Rollback prüft DDL und echte Runtimevorbereitung,
bevor der neue Checksum in der Fixture-DB festgeschrieben wird. Frühere
Migrationen bleiben immutable. [Zweckgrenze/Prüfbelege](../passkey-credential-authorizations.md),
[PG18-Sperren](https://www.postgresql.org/docs/18/explicit-locking.html),
[PG18-Definerfunktionen](https://www.postgresql.org/docs/18/sql-createfunction.html#SQL-CREATEFUNCTION-SECURITY).

## 2026-11-08 — D-045: Private Passkeyausführung mit atomarem Abschluss

Nutzer bestätigt Merge `389082a` und beauftragt Fortsetzung. Main `be13145`
verifiziert; IP-040 auf `feat/m1-passkey-credential-execution`.
Der neue private Executor verbindet008-Verbrauch vor Credentialread/Probe
mit einer separaten finalen Transaktion aus008-Lock,003-AEAD-Mutation und
009-Abschlussaudit. Ursprüngliche OIDC-Zeit und alle neuen Zweckbindungen
bleiben erhalten. Der alte004-Vertrag wird nicht als Brücke verwendet.

009 ergänzt eine immutable FORCE-RLS-Terminaltabelle. Abschluss verlangt
identische authentifizierte Claims, SESSION_USER und aktuellen Lock-XID
sowie den exakt erlaubten neuen Connectionzustand. Die bisherige Prüfung
alter Metadaten kann nach der gewollten Mutation nicht erneut verwendet werden;
Account/Actor/Faktor bleiben aktuell gebunden. Frist nach Auditwartezeiten
prüfen, dann an den Commit übergeben. Widerruf benötigt weder Broker noch
Entschlüsselung und bleibt für pausierte Konten verfügbar.

Fehler rollen Lock, Write und Abschluss zurück; der vorherige Verbrauch bleibt.
Fehleraudit ist best effort und verleiht keine neue Autorität.
Verlorene Commitantworten erlauben keine automatischen Wiederholungen und
überschreiben keinen bereits bestätigten Erfolg. SQL vertraut weiterhin dem
privaten Verifier/BFF/Probe; direkte003-Primitive bleiben vertrauenswürdig.
009 nach vollständig zurückgerollter DDL-/echter Failure-Abschlussvorprüfung
nur Fixture-DB,001–008 unverändert. Keine HTTP-/öffentliche/echte Brokeraktivierung.
[Ablauf/Grenzen](../passkey-credential-execution.md),
[PG18-Sperren](https://www.postgresql.org/docs/18/explicit-locking.html),
[OWASP Transaktionsfreigabe](https://cheatsheetseries.owasp.org/cheatsheets/Transaction_Authorization_Cheat_Sheet.html).

## 2026-11-08 — D-046: Privater Cockpitablauf mit ausdrücklichem Credentialzweck

Nutzer bestätigt Merge `3476f74`; Main `0fd25b6` verifiziert.
IP-041 verbindet die vorhandenen007/008/009-Grenzen über einen injizierten
Cockpitkern und zwei standardmäßig deaktivierte interne API-Routen.
Die vollständige ursprüngliche `ProofSession` wird vom bereits autorisierten
Aufrufer übergeben und nach Await-Schritten erneut verglichen.

Ziel aus eigener aktueller Metadata ableiten; private Bodybytes genau einmal
erzeugen und hashen.008 friert Zweck, Origin und Digest vor WebAuthn ein.
Fortsetzungen enthalten nur Korrelation/Digests und sichere Snapshots.
Eine separate Credentialzustimmung führt über008 zum23-Feld-Receipt;
007-Funktionsbestätigung bleibt unverändert. Nach008 keine erneute007-
Grantabfrage, sondern gespeicherter Grant plus aktuelle Bindungen prüfen.
Der separate Signer stellt den exakten Token für den privaten Executor aus.

Die integrierte Prüfung benutzt echtes SimpleWebAuthn/Jose, HTTPS/API/PG und
den Python-/AEAD-/009-Executor mit synthetischen Schlüsseln und Brokerantworten.
Ein gehärtetes Opt-in-Profil mit interner Testnetwork, ohne Hostports und
ohne Logs, reicht bounded Daten ausschließlich durch Prozesspipes weiter.
Nur der administrative Pythonchecker besitzt Fixture-DB-Credentials.
Dieser Prüfaufbau ist kein Runtime-Credentialdienst.

Keine neue Migration oder Änderung angewendeter001–009. `investalo` bleibt
001–007. Browser-Keyeingabe, provisionierte Signatur-/Betriebsidentität,
realer Credentialdienst/Transport/Egress und physische Geräteabnahme bleiben
gesondert; öffentliche Dienste/Flags werden nicht aktiviert.
[Vertrag und Prüfbelege](../passkey-credential-cockpit.md),
[OWASP Transaktionsfreigabe](https://cheatsheetseries.owasp.org/cheatsheets/Transaction_Authorization_Cheat_Sheet.html),
[OWASP CSRF](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html).

## 2026-11-08 — D-047: Getrennte lokale Credential-Transportidentität

**Status: umgesetzt innerhalb der bestätigten lokalen Anbindung.** Nutzer
bestätigt Merge `cd66c3a`; Main `c573ab3` verifiziert und Fortsetzung beauftragt.
IP-042 verwendet gegenseitiges TLS mit einer eigenen CA und festem
BFF-Clientzertifikatsfingerprint unabhängig vom vorhandenen Passkey-JWT.
Der erwartete ursprüngliche Sitzungskontext kommt separat vom
vertrauenswürdigen BFF; Claims dürfen diesen Kontext nicht selbst begründen.
Tenant/User und Credential-LOGIN bleiben feste Serverkonfiguration.
Keine Änderung der bestehenden AEAD-/Signatur-/SQL-Strukturen.

Nur injizierte Entwicklungsadapter ohne neue Abhängigkeiten, Provider oder
Produktionslauncher. Python warnt vor `http.server` in Produktion; der
zusätzlich begrenzte Adapter bleibt daher ein lokaler Prüfstand. Die
synthetische administrative Fixture beweist kein Least-Privilege-Runtime-
Deployment oder physischen Besitznachweis. Tatsächliche Keyannahme,
Betriebsprovider, geeigneter Produktionsserver und Browserabnahme bleiben offen.
Keine öffentlichen Flags, laufenden Dienste oder Migrationen aktiviert.

Der Nutzer weist erneut auf den kurzen Bitcoin-Zeitraum hin. Dies bestätigt
D-020/D-030:90 Tage prüfen den Ablauf; mindestens drei Jahre BTC/ETH-Historie,
chronologische Fenster und unabhängiger Holdout bleiben IP-011/IP-013/BL-018.
[HTTP-/TLS-Grenze](../passkey-credential-https.md),
[Python Servergrenzen](https://docs.python.org/3.14/library/http.server.html),
[Node HTTPS](https://nodejs.org/api/https.html).

## 2026-11-08 — D-048: Synthetischer Credentialdienst mit eigener Runtimeidentität

**Status: lokal implementiert und geprüft.** Nutzer bestätigt Merge `94fb73b`;
Main `6300971` verifiziert und Fortsetzung beauftragt. IP-043 konkretisiert
die bestehende Entwicklungsgrenze durch einen getrennten Container.
Der administrative Checker provisioniert und prüft Testdaten; ausschließlich
der Dienst konsumiert008 und führt003/009 aus. Runtime erhält weder
Migrations-/API-Credentials noch den privaten BFF-Clientschlüssel.

Feste Fixture-DB und LOGIN, tatsächliche Rollen-/Actor-/Funktionsprüfung
vor dem Listener, explizites `--development`, owned0400-Dateien und
separate32-Byte-Identitäten mit festen Pins. Umgebungsdaten und Requests
wählen keine Rolle oder Schlüssel; `PG*`-Umgebung wird abgewiesen.
Nur exakte synthetische Credentials werden vor Verifier/Consume akzeptiert.
Keine Änderung an AEAD-, Signatur-, SQL- oder Strategieverträgen.

Jeder Lauf erstellt neue UUID-Ablagen einmalig und prüft die tatsächlichen
Container-Mounts/Härtung mit begrenzten Metadaten. Kein neuer externer
Schlüsseldienst, keine Abhängigkeiten oder Migrationsaktivierung.
Der stdlib-HTTP-Server bleibt Entwicklungsprüfstand. Produktionsserver,
Betriebsidentitäten/-provider, reale Broker-/Egressprüfung und Browserabnahme
bleiben eigene Arbeit; öffentliche Dienste und Flags werden nicht aktiviert.
[Dienstgrenze](../credential-development-service.md),
[Docker Compose Services](https://docs.docker.com/reference/compose-file/services/),
[PostgreSQL Verbindungsparameter](https://www.postgresql.org/docs/18/libpq-connect.html#LIBPQ-PARAMKEYWORDS).

## 2026-11-08 — D-049: Kontrollierte Socketübergabe an den gepinnten ASGI-Stack

**Status: lokal implementiert und geprüft.** Nutzer bestätigt Merge `998bb90`;
Main `9f2a9a5` verifiziert und Fortsetzung beauftragt. IP-044 übernimmt
Uvicorn 0.54.0/h11 0.16.0 aus den vorhandenen API-Pins für den isolierten
synthetischen Credentialdienst. Keine neue Version oder CI-Werkzeuge.

Ein kontrollierter Listener begrenzt Verbindungen einschließlich Handshakes
und übergibt Sockets über dokumentiertes asyncio an das gepinnte Protokoll.
Peerfingerprint vor Parser, absolute Frist seit Accept und Rawheader-Guard
vor h11-Normalisierung. Kein kopierter Uvicorn-Serverlebenszyklus.
Die Protokoll-/ServerState-Anbindung bleibt versionsspezifisch und benötigt
bei Upgrades echte TLS-/Framing-/Kapazitätsprüfungen.

Verbindungen und laufende Credentialarbeit getrennt begrenzen. Timeout oder
Disconnect können einen Socket schließen, während ein Commit weiterläuft;
Arbeitsslots erst nach tatsächlichem Worker-Future-Ende freigeben. Ein begrenzter
Threadpool allein verhindert keine unbegrenzte Queue. Keine Wiederholung
oder nachträgliches Failureaudit über unbekanntem Commit.

Launcher, synthetische Guard, Dateiprovider, feste DB-Rolle und unveränderte
Freigabe-/AEAD-Verträge bleiben erhalten. Keine Migration, echte Schlüssel,
Broker-/öffentliche Aktivierung oder Produktionsabnahme.
419 gepinnte Credentialtests/52 Subtests und451 tatsächliche Dienstprüfpunkte
bestanden; beide Pythonbuilds und unabhängiger Review grün. Alle aktuellen
Migrationsprüfsummen normal007/Fixture009 unverändert; Testcontainer beendet,
öffentliche Dienste gesund und reguläres TLS HTTP200.
[ASGI-Vertrag](../credential-asgi-transport.md),
[Python Socketübergabe](https://docs.python.org/3.14/library/asyncio-eventloop.html#asyncio.loop.connect_accepted_socket),
[ASGI TLS-Erweiterung](https://asgi.readthedocs.io/en/latest/specs/tls.html).

## 2026-11-08 — D-050: Browserfortsetzungen ohne gespeicherte Credentialbytes

**Status: lokal implementiert und geprüft.** Nutzer bestätigt Merge `9555624`;
Main `dcb9feb` verifiziert und Fortsetzung beauftragt. IP-045 verbindet
Schlüsseleingabe, zweckgebundene Vorschau, Passkey und ausdrücklichen
Credentialconsent im isolierten synthetischen Prüfstand.
Register erzeugt die neue Connection-ID serverseitig. Gemeinsamer Serializer
erzeugt beim Start im BFF und danach auf der Seite identische private Bytes;
die Antwort enthält nur das sichere Ziel, keine zurückgespiegelten Keys.

Eigener begrenzter Prozessspeicher hält die originalen Core-/Portsbezüge,
weil WeakMap-Fortsetzungen nicht serialisiert werden können. Keine Triples,
Rohbodys, Schlüssel oder JWTs in Session-/Fortsetzungsstorage. Admission vor
Await, Ownerprüfung vor Take, frischer Token nach Finish und ursprüngliche
Frist. Laufende Arbeit bleibt bis Promise-Ende belegt; Unknowncommit nie retry.
Lokale32/2-Limits sind Prüfvorgaben, keine produktiven Quotenentscheidung.

HTTP prüft ursprüngliche Sitzung nach langsamem Body/Origin und nach Execute,
liest UTF8 fatal und projiziert geschlossene sichere Antwortschemas.
Die Seite hat keinen nativen GET-Submit, behält nur private Seitenreferenzen
und verwirft verspätete Antworten nach Abort/Ablauf/Identitätswechsel.
Öffentliche Routes bleiben wegen fehlender BFF-Betriebsprovider gesperrt;
kein Flag erschafft eine Schlüsselidentität. Physische Geräte/Next-Sitzungen,
Keybetrieb, Recovery und echte Brokerabnahme bleiben separate Gates.
540 Cockpittests, Typecheck, gepinnte Cockpit-/Nodebuilds,481 synthetische
Controller-/HTTPS-/Dienstprüfpunkte und sechs tatsächliche gesperrte Next-
Routenchecks bestanden. Unabhängiger Review ohne verbleibenden Blocker;
keine Abhängigkeiten/SQL-Migrationen geändert.
[Browservertrag](../credential-browser-flow.md),
[OWASP](https://cheatsheetseries.owasp.org/cheatsheets/Transaction_Authorization_Cheat_Sheet.html).

## 2026-11-08 — D-051: Tradingpriorität und mehrjährige Forschung

**Status: lokal implementiert und geprüft.** Nutzer bestätigt IP-045-Merge;
0a0751b ist Vorfahr von Main073c474 (verifiziert). Er fragt ausdrücklich nach
dem eigentlichen Trading-/Backtestsystem. Schwerpunkt jetzt IP-011/012/013
und Paper; weitere Credentialbetriebsaktivierung zurückgestellt. Öffentliche
historische Daten und Simulation brauchen keine privaten Kontoschlüssel.

IP-046 übernimmt die vorhandene öffentliche Bitgetpagination:90 Tage gelten
pro Anfrage, keine Gesamtgrenze. BTC/ETH jeweils vier Jahre2022-08-01 bis
2026-08-01 lückenlos,8766 H4-Kerzen. Vor Leistungsberechnung gefrorenes
technisches Protokoll: erste drei Jahre6576 Kerzen Forschung; anschließend
2190 Kerzen ausschließlich reservierter Holdout. Das bereits ausgewertete
90-Tage-Demo liegt außerhalb. Kein voller Vierjahresimport als Research,
keine Holdoutjobs/Leistungslektüre. Diese konkreten Fenster sind eine
explizite technische Umsetzung, keine Q26 zugeschriebene Splitentscheidung.

Exakte Fensterbildung erhält Preise/Provenienz; vorhandene API-/SQL-/Worker-
Isolation bleibt unverändert. BTC und ETH tatsächlich über HTTPS/MFA/BFF/
Offlineworker gespeichert, jeweils eigene10.000-USDT-Simulation. Read-only-
Audit und direkter Kernreplay reproduzieren wirtschaftliche Werte exakt.
Positive Forschungszahlen sind kein Netto-Holdoutnachweis; Kostenkalibrierung,
Training-/Validierungsauswahl,30 Holdoutbaskets je Asset und PF>=1,2 bleiben
separate wirtschaftliche Abnahme. Keine automatische manuelle Reservetranche.

66 gepinnte Markt-/Tradingtests mit33 Subtests, fünf neue ETH-Clientmetadaten-
Fixturetests,572 API-/Workerfälle gegen Fixture009 und je48 reale HTTPS-
Prüfpunkte bestanden. Unabhängiger Review ohne Blocker. Keine neue Dependency,
Migration oder öffentliche Containerneuerstellung. DB-Prüfsummen normal007/
Fixture009 unverändert; sechs vorhandene Dienste gesund/TLS200.
Nächster konkreter Schritt IP-047: persistentes Paper mit denselben Handels-/
Risikoregeln, simulierten Orders/Fills und Journal, kein Echtgeld.
[Protokoll und Ergebnisse](../long-history-backtests.md),
[Bitget offizielle Historiengrenze](https://www.bitget.com/docs/catalog/market/market-data#get-klinecandlestick-history).

## 2026-11-09 — D-052: Begrenzter inkrementeller Papercheckpoint

IP-046eb62176 ist in Maindd1903b verifiziert. Nutzer verlangt ausdrücklich
sparsamere LLM/API-Nutzung. Scoped Reads, knappe Ausgaben und passende gezielte
Tests; keine zusätzlichen Agentaufrufe für Routine, keine unbelegten Kostenwerte.
IP-048 erweitert den vorhandenen Kern um schrittweise Quotes/H4-Signale und
gebundene Restorecheckpoints mit Journalreceipt. Käufe erst nach späterem
frischem Quote des Assets; kein automatischer manueller Puffer/Resume.
Historische Simulatordefaults/Strategie/Kosten unverändert.84 gezielte gepinnte
Tests/48 Subtests bestanden; keine Migration/Dependency/Dienstaktivierung.
DB-Persistenz muss Zustand und append-only Journal mit Revision-CAS atomar
schreiben. Writer, Feedworker und Cockpitstatus bleiben IP-047; der isolierte
Runner ist noch kein betriebener Paperdienst. [Vertrag](../paper-runner.md).

## 2026-11-09 — D-053: Atomare Paperpersistenz mit eigener Kontorolle

Nutzer bestätigt IP-048-Merge; fe6309a in Maindc60c19 verifiziert.
IP-049 speichert Checkpoint und append-only Journal mit Revision-/Checksum-CAS
in einer Transaktion. Eigene LOGIN-Gruppe und SESSION_USER-Kontobindung,
keine direkten Tabellen-/Credentialrechte oder neuen Runtime-/Researchrechte.
SQL vertraut Python für Handels-/Wirtschaftssemantik; keine Strategieveränderung.
Client verlangt frische Verbindung ohne Autocommit/laufende Transaktion;
Commitverlust wird durch Readback geklärt, nie automatisch erneut geschrieben.

010 nach vollständig zurückgerolltem DDL-/Worker-/Failurepreflight nur in
Fixture angewendet. SHA256:
`812a0a1f1702f09ef3b9410640eae7b60498320326888a86c494a83f8f3f5797`.
Normal007/Fixture010 und sämtliche angewendeten Prüfsummen verifiziert.
HBA nur Fixture-TLS/SCRAM für Papergruppe; PostgreSQL configreload.
Synthetisches Testpasswort aus anfänglichem Verbindungstrace rotiert,
Trace bereinigt, Factoryfehler sanitisiert; keine echten Credentials betroffen.
78 gepinnte Tests/15 Subtests,29 echte PG-Fälle und unabhängiger Review grün.
Keine Builds/Dependencies/öffentliche Dienstneuerstellung; Cockpit TLS200.
Kostenpräferenz bleibt: gezielte Checks, keine breiten Auth-Regressionsläufe.
IP-047 nächster Schritt Marktfeed/laufender Worker/Cockpitanzeige.
[Speichervertrag](../paper-postgres-store.md).

## 2026-11-09 — D-054: Öffentlicher Feed und begrenzte Paperworkerabnahme

Nutzer bestätigt IP-049-Merge; e0cfb45 in Main1a805e5 verifiziert.
IP-050 bindet echte unsignierte BTC/ETH-Spotquotes und geschlossene H4-Kerzen
an denselben Runner/Store.40 Vorlaufkerzen pro Asset, danach lückenlose
Fortsetzung mit revidiertem Overlapcheck; keine historischen Fills.
Realer aktueller Kerzenendpunkt schließt startTime aus: ein vorheriges Intervall
anfragen und Sollabdeckung weiter streng prüfen, keine Strategieänderung.
Konflikt/Fehler => frisches Readback und neue Daten; Unknowncommit beendet
Prozess sofort. Eingeschränkter synthetischer LOGIN/Fixture010, eigene
Entwicklungs-Egressbridge ohne Hostports, keine Admin-/Brokercredentials.

Drei tatsächliche öffentliche Feedzyklen committed82/84/86, Prozessneustart88;
zero fills, kein Profitabilitätsbeleg.151 gepinnte Tests/48 Subtests mit30 echten
PG-Fällen; integrierter synthetischer Signal-/Fill-/Restartfall genau einmal.
Review ohne Blocker für begrenzte Abnahme. Exakte Mitternachtsbaseline aus
bestehendem Runner wird durch REST-Polling nicht zuverlässig erreicht.
Neue Käufe bleiben folglich gesperrt; Dauerbetrieb im CLI ausdrücklich
abgewiesen, nur --once/--cycles1..100. BL-028 verfolgt sichere Tageswechsel-
und Betriebsabnahme. Keine nachträglich erfundene Equity oder Risikowechsel.
Keine Migration/Build/Dependency, normal007/Fixture010-Prüfsummen unverändert.
Einmalcontainer beendet, sechs öffentliche Dienste unverändert/TLS200.
Nächstes IP-047: sichere Tagesbaseline, dauerhafte Entwicklungsidentität und
Paperstatus-/Journalanzeige. [Vertrag](../paper-market-worker.md).

## 2026-11-09 — D-055: Lesender Paperstatus vor Betriebsaktivierung

Nutzer bestätigt Merge; af65c51 in Mainb9d4b41 verifiziert. IP-051 ergänzt
eigene Paperkonten/Status/Journal über restricted Runtimefunktion011,
authentifizierte API und standardmäßig ausgeschaltetes Cockpitpanel.
SQL vertraut der API und transaktionslokalen Identität, recheckt aktiven
Actor/Mitgliedschaft/Epoch/originale OIDC-Zeit. Keine Tabellen-/Writerrechte.
API/TS projizieren erlaubte Felder; Journal enthält nur feste Meldungen.
Gespeicherter Input ist kein Worker-Lebenszeichen. Historische/fehlende
Bewertung, ungestarteter Zustand und Tagesbaseline-Kaufsperre ausdrücklich.

011 nach vollständig zurückgerolltem Preflight und gezieltem unabhängigem
Review nur Fixture-DB angewendet; normal007/Fixture011 und alle Ledger
geprüft.170 gepinnte Tests/48 Subtests (37 tatsächliche PG/API),
16 Cockpit-Vertrags-/SSR-Paneltests, Typecheck/gepinnter Build grün.
Keine neuen Dependencies/breiten Wiederholungen; öffentliche Container
unverändert/gesund, Cockpit TLS200, beide Anzeigeflags aus.

Q32 fragt ausdrücklich nach gekennzeichneter H4-Modellbewertung ausschließlich
für die00:00UTC-Tagesbasis, unverändertem6%-Limit und tatsächlichen Bid/Ask-Fills.
Antwort ausstehend; keine Risk-/Strategieänderung implementiert. Nächstes
IP-047/BL-028: Entscheidung, Tageswechsel, permanente Entwicklungsidentität
und gesonderte Betriebs-/Anzeigeabnahme. [Vertrag](../paper-status-readmodel.md).

## 2026-11-09 — D-056: Q32-Mitternachtsbewertung freigegeben und umgesetzt

Nutzer bestätigt Merge05ea009; Main5d5c61e verifiziert. Er folgt ausdrücklich
der Q32-Empfehlung und erinnert an RSI als Einstiegskriterium.
IP-052 friert die Paper-Tagesbasis um00UTC aus vorherigem Cash/Beständen und
beiden exakt abgeschlossenen H4-Closes ein. Eigener Input/Policy
paper-h4-close/1, atomarer Commit vor neuen Quotes/Fills; kein nachträglicher
Ersatz durch veränderte Tages-Equity. Fehlende/unbelegte Basis sperrt Käufe.
RSI14/Wilder/geschlossene-H4-Einstiege, spätere echte Quotes/Fills,6%/8%,
manuelle Ausnahme Q29 und latched Halts unverändert. Bewertungsinput erzeugt
keine Indikatorfortschreibung. Historische Researchresultate unverändert.

012 erhält Tagesbeleg/Fingerprints über Quotecommits/Neustart und verhindert
geänderte Mitternachtskerzen bei späterer RSI-Verarbeitung. SQL vertraut dem
gebundenen Pythonwriter, keine zweite Berechnungs-/Riskimplementation.
Getrennter Modellhinweis in weiterhin ausgeschaltetem Statuspanel.
Vollständig zurückgerollter tatsächlicher Writer-/Replaypreflight,
unabhängiger Review grün;012 ausschließlich Fixture angewendet.
190 unterschiedliche Fälle/48 Subtests (43PG/API) und17 Cockpitfälle/
Typecheck/gepinnter Build grün; ein ungültiger Test-OHLC korrigiert,
gezielte Wiederholung3. Normal007/Fixture012 und alle Ledger bestätigt,
öffentliche Dienste unverändert/gesund, Cockpit TLS200.
Keine neuen Dependencies/normalen Migrationen/öffentlichen Flagänderungen.
Permanenter Entwicklungsdienst und Betriebs-/Anzeigeabnahme bleiben
IP-047/BL-028. [Vertrag](../paper-midnight-basis.md).

## 2026-11-09 — D-057: Stabile lokale Paperbeobachtung

Mergec1703c1 in Maina996bf2 verifiziert. IP-053: separater fixer Fixture-LOGIN,
synthetisches Konto und geschütztes prepared/bound Manifest; prüfen oder ablehnen,
keine Wiederbindung/Rotation/Unpause. Autocommit-Session-Advisory-Lock vermeidet
Doppelstart, Write-/Healthguards; CAS bleibt atomarer Schutz. Strict feste PG-
Konfiguration, sechs Fehler terminal,24h für neue Zyklusstarts, restart:no.
Keine Änderung RSI/Q32/Risk, keine Dependency/Migration/öffentliche Aktivierung.

44 gepinnte Workerfälle/3 Dateischutzunits und tatsächliche Provisionierungs-
Idempotenz, vier zurückgerollte Driftprobes, TLS/Singleton/Sessionverlust/normale
DB-Verweigerung bestanden. Feed82/84/86, Prozess88 ohne Fills. Lokaler Dienst
healthy, Doppelprozess abgewiesen, kontrollierter Neustart100→102+.
Normal007/Fixture012/hash und öffentliche sechs Dienste/TLS200 unverändert.
Scoped Review ohne Blocker; keine breite Wiederholung oder neuer Build.
Nächste IP-047: Nutzer-/Cockpitanbindung. BL-028 echte Mitternachtsbeobachtung,
Retentions-/Quota-/Egress-/Recoverybetrieb vor längerem Pilotlauf.
[Vertrag](../paper-development-runtime.md).

## 2026-11-09 — D-058: Eigene lesende Paper-Entwicklungsvorschau

03fee1e in Mainb0827ba verifiziert. IP-054: eigenes normales simuliertes Konto
unter bestehendem geschütztem öffentlichen Owner-Tenant, fester LOGIN und
Prepared/Bound-Manifest, keine Fixturekopie oder bestehende Bindungsänderung.
Bewusst begrenzter Einmal-Kurslauf und lesende Anzeige; weiter kein dauerhaft
bestätigter Previewworker. RSI/Q32/Risk/Kosten unverändert,82/zero fills.

008–012 im vollständigen normalen Runtime-/Kontextpreflight zurückgerollt,
danach atomar normal angewendet; beide012-Ledger unverändert. Private008/009-
Capabilities jetzt vorhanden, tatsächliche Flags/Routen bleiben gesperrt.
Exact TLS/SCRAM-HBA nur neue Rolle; Fixture/directtables/otherdefiners denied.
Prepared-Recovery prüft bestehende Rolle vollständig vor Grants; kein Repair.
34 pinned Python/5 stdlib/17 Cockpit und29 tatsächliche HTTPS/MFA/BFF-Prüfpunkte,
pinned builds/scoped Review grün. Eigener Stand auf drei Seiten/no-store,
sensitive Routen503, Prüfsitzung sauber abgemeldet, kein Researchjob.
Nur API/Cockpit der ausdrücklich freigegebenen Entwicklungsvorschau aktualisiert.
Weiter beide Public/Paperoverlays verwenden; nacktes Publicoverlay schaltet
Anzeige aus. Übrige Dienste und ursprüngliche Faktoren/Identitäten unverändert.
Nächste IP-047: eigener begrenzter Preview-Beobachtungsworker; Betrieb BL-028.
[Vertrag](../paper-preview-integration.md).

## 2026-11-09 — D-059: Gemeinsames Basketportfolio und spätere KI-Prüfung

**Status: Planungsziel und Kontolimits bestätigt, Q33.** Nutzer plant3–5
gleichzeitig gehandelte Coins, volle Kontokapitalzuordnung und später eine
Marktanalyse nach RSI-Signalen: Marktphase/Wall Street Cheat Sheet,
Fear & Greed, News und Crypto-Vierjahreszyklus. Hebel und weniger Einstiegs-
stufen im Aufwärtstrend sind mögliche spätere Varianten.

Nach ausdrücklicher Rückfrage bleiben6% Tages-/8% Startkapitalverlust bindend.
Volle Zuordnung ist keine Vollinvestitionsfreigabe. Baskets teilen Equity,
Liquidität, Reservierungen und Risikogates. Bei korreliertem −50%-Stress
verlöre die bisherige beispielhafte5%-Staffel nach fünf regulären Stufen
31,49% eines vollständig als Principal zugeordneten Kontos vor Kosten;
drei statt fünf Coins ändern diese Quote nicht. Risk Gates können daher
Stufen verhindern oder Baskets vorzeitig schließen; Gaps bleiben ein Risiko.

IP-055 bereitet eine gemeinsame versionierte Portfoliosimulation vor.
Zusätzliche Coins, genaue Budgets/Reservierungen und Signalpriorität werden
vor Leistungsläufen festgelegt; vorhandene Einzelassetjobs bleiben immutable.
KI zunächst Shadow Mode, kein Override harter Limits, keine verspäteten
Schutzaktionen und keine heutige News/Modellkenntnis als historischen Beweis.
Varianten/Derivate, Provider und tatsächliche Aktivierung bleiben eigene
konkrete Freigaben. Kein Code-, Schema-, Profil- oder Deploywechsel.
[Plan und Quellen](../multi-basket-ai-plan.md).

## 2026-11-09 — D-060: Gemeinsame Baseline vor erweitertem Basketprofil

**Status: IP-056 umgesetzt, Q33 fortgeführt.**9455bfe in Mainef18d74
verifiziert. Neuer Offline-Portfolio-Simulator mit unveränderten BTC-/ETH-
500+5-Budgets auf gemeinsamem10k-Konto. Atomare Quote-Batches verhindern
Zwischenbewertungen vor Riskprüfung; historische Mitternachtscloses prüfen
alten Tagesverlust vor neuer Basis. Einzelquote-/Paperpfade unverändert.

Eigene eingefrorene Policy, identische H4-Fenster und passive kostenvergleichbare
Referenz. Reale Forschung: net228,72 USDT, zeitgewichteter gehaltener
Einstand72,56 USDT. Benchmark2577,90 netto/12,1145% Peakdrawdown; Verluste
zum Start/Tagesbasis3,4806%/3,1921%, keine beobachtete8%/6%-Verletzung.
Peak-/Start-/Tagesbezug getrennt prüfen; keine Strategie-/Holdoutabnahme
aus dem passiven Vergleich. Erweiterte Coins erfragt, Budget-/Reservierungs-/
Stressablehnungs-/Prioritätsregeln bleiben IP-055. Kein DB-/Holdout-/Broker-
zugriff, keine öffentliche Aktivierung. [Vertrag](../portfolio-reference.md).

## 2026-11-10 — D-061: Allokation als prüfbarer Offlinevorschlag

**Status: IP-057 umgesetzt; größeres Forschungsprofil zur Entscheidung gestellt.**
698146f in Main3bb0d0c verifiziert. Separater stdlib-Kern plant gleiche3–5
Slots mit expliziter Kostenquote; bestehendes Strategieprofil bleibt unverändert.
Käufe teilen Cash, verbrauchte Slotbudgets, Kostenreserven und min6%/8%-
Verlustspielraum. Vorgeschlagener korrelierter50%-Stress zählt positive
Holdingverluste, halbes offenes/neues Principal und ungenutzte Kosten einmal.
Weitere Käufe benötigen Maximalpreis ≤ erster Fill. Keine Gewinnkompensation,
stilles Orderresizing oder Budgetfreigabe durch Exit.

Immutable Reservierung bindet Identität/Plan/Revision; unklare/Storno-
angeforderte Orders bleiben reserviert und sperren neue Käufe. Kein dauerhafter
CAS-/Ausführungs-/Release-/Retry-/Zyklusresetvertrag. Vollständige authentifizierte
Kontoevidenz ist Aufgabe der späteren Anwendung. Bei10k/1% Reserve anfangs
rund1002 USDT Kaufprincipal; fünf erste Stufen passen. Die zusätzliche
Stressregel kann Kapitalnutzung begrenzen; Vergleich erst nach Profilentscheidung.

85 gepinnte Fälle/65 Subtests,81 Hostfälle und gezielter Abschlussreview grün.
Coins/Profil erfragt; Wiederbelegung, Priorität und Researchadapter offen.
Kein DB-/Holdout-/Brokerzugriff oder Deploy. [Vorschlag](../portfolio-allocation.md).

## 2026-11-10 — D-062: Forschungsprofil bestätigt, Nachkäufe integriert

**Status: Q34 bestätigt, IP-058 umgesetzt.** Nutzer akzeptiert das konkrete
Forschungsprofil und erinnert ausdrücklich an Nachkäufe zur Senkung des
Durchschnittspreises. d31dcf3 in Main1f44b7f verifiziert. Gleiche3–5 Slots,
1% Principal-Kostenreserve und zusätzliche gemeinsame50%-Stressablehnung
sind für Offlineforschung freigegeben;6%/8% bleiben bindend.

Eigene `allocated-rsi-research/1` verbindet den Allokator mit unveränderter
CryptoEngine-/PaperSimulator-/PortfolioSimulator-Logik. Alle fünf regulären
RSI-Stufen und manuelle sechste Stufe; keine Verkleinerung einer abgelehnten
Stufe. Prüfung vor Intentaufnahme und unmittelbar beim simulierten Dispatch;
eigene Reservierung dort nicht doppelt rechnen. Immutable Lifetime-Ausgaben
enthalten tatsächliche Buyprincipal-/Buy-/Sellfees auch nach vollständigem
Abschluss. Keine automatische Wiederbelegung/Resetfreigabe. Baseline v1 und
deren Runtime-Snapshotloader/Whitelist bleiben unverändert.

97 gezielte gepinnte Fälle/65 Subtests,93 Hostfälle und Abschlussreview grün;
zwölf Adapterfälle nach Reviewergänzung nochmals gepinnt/Host bestanden.
Test mit vorhandenem synthetischem Gewinn führt fünf Stufen und ausdrücklich
bestätigte sechste samt Fill aus; Durchschnitt sinkt. Keine Leistungs-/MFA-
Hardwareabnahme daraus. Coins und feste Slotwiederbelegung nach normalen
abgeglichenen Exits konkret erfragt, vor erweitertem Mehrjahreslauf offen.
Keine neuen Abhängigkeiten/DB-/Broker-/Holdout-/Runtimeaktivierung.
[Vertrag und Zyklusvorschlag](../staged-portfolio-research.md).

## 2026-11-10 — D-063: Verfügbarkeitsprüfung vor Assetentscheidung

4f56024 in Main7ec9b41 verifiziert. Nutzer bittet erneut um Erklärung der
offenen Coins-/Wiederbelegungsfragen; beide konkret erläutert und erfragt.
Keine Freigabe aus Mergemeldung abgeleitet. Unabhängiger öffentlicher Vorcheck
bestätigt BTC/ETH/SOL/BNB/XRP online, heutige Spotregeln und je zwei H4-Kerzen
am Forschungsbeginn. Responsehashes/Providerzeiten im eigenen Record.
Kein vollständiger Historien-, Leistungs- oder Holdoutnachweis.

ETH-Mindestmenge0,0005 ist im bisherigen v1-InstrumentRules nicht repräsentiert.
Neuen Researchvertrag vorbereiten; kein Defaultfeld in alte Digestrecords
einfügen oder heutige Metadaten als historische Regeln ausgeben. Fünf
Antworten/zehn OHLC-Kerzen und JSON-Roundtrip geprüft; keine Runtime-, DB-,
Privatadapter- oder Strategieänderung. [Vorcheck](../portfolio-history-preflight.md).

## 2026-11-10 — D-064: Bestätigter Kandidatenpool und fixe Slotzyklen

Q35: Nutzer ergänzt BTC/ETH/SOL/BNB/XRP um neun Kandidaten und bestätigt
feste Wiederbelegung.14 Kandidaten, unabhängig3–5 Slots; frische RSI-Signale,
vollständiger normaler abgeglichener Exit, unveränderte nominale Budgets,
kein automatischer Riskneustart. Main bleibt7ec9b41; neuer Branch enthält
noch ungemergten IP-059b944be1.

Separate Researchversion projiziert dynamisch belegte Slots auf den bestehenden
Allokator. Aktuelle Zyklusausgaben begrenzen Käufe, Lifetime-/Abschlussbelege
erhalten bezahlte Kosten. Ungeklärte Orders halten Slots, Risiko-/unklassifizierte
Exits quarantänisieren. Technisch kanonische Signalpriorität eingefroren.
Mindestmenge separat, gerundete Mindestquote/Slippage am Dispatch geprüft.
Reportkapital nach Kapazität; Benchmark vorerst explizit nicht berechnet, weil
die alte passive Vollbudgetreferenz14 Slots finanzieren würde.

Öffentlich13 Spotmetadaten online, XMR40034; ZEC/HYPE/XLM ohne2022-08-01-Sample.
Keine Historien auffüllen oder aktuelle launchTime als damaligen Beleg ausgeben.
Vor Leistungsauswertung vollständige Daten und berechtigte Kohorten einfrieren.
114 gepinnte Fälle/65 Subtests,17 neue Poolfälle/Review grün. Synthetisch drei
natürliche RSI-Zyklen/15 Käufe/10 Exits mit Wiederbelegung; finale Sellfee am
Kontolimit separat getestet. Kein Profitabilitäts-/Holdoutnachweis oder
Runtime-/Broker-/DB-/Dependencywechsel. [Vertrag](../candidate-pool-research.md).

## 2026-11-10 — D-065: Gewinnetappen statt unbegrenztem Sofortwachstum

22534b7 in Mainab928ee verifiziert. Nutzer erweitert die fixe Budgetpräferenz:
Gewinne geschlossener Baskets sammeln und ab einer vollständigen Basketstaffel
für weitere Slots oder höhere künftige Budgets nutzen. Drei profitable
Abschlüsse sind ausdrücklich ein Beispiel. Konkreter Modus/Schwelle/Rhythmus
erfragt; noch keine stille Strategie-/Budget-/Risikobasisänderung.

Reviewbarer Vorschlag: Nettogewinne inklusive geschlossener Verluste/Kosten,
bereits zugeordnetes Gewinnkapital nicht doppelt verwenden; Schwelle ein
ursprüngliches Vollbudget inkl. manueller und Kostenreserve. Nach drei
abgeglichenen Abschlüssen prüfen, zunächst bis fünf Slots, danach neue Budgets
erhöhen; alternativ feste Kapazität. Offene Baskets ihre eingefrorene Staffel
behalten lassen. Planungskapital und ursprüngliche8%-Risikobasis trennen.
Keine sechste Position, Holdout-/Runtime-/Livefreigabe. Rechenbeispiele mit
bestehendem PoolPlan geprüft; reine Dokumentationsänderung, keine neuen Tests.
[Vorschlag](../profit-etapes.md).

## 2026-11-10 — D-066: Bestätigte Gewinnetappen bis sieben Slots

Q36-Antwort bestätigt Option1 und erweitert die Kapazität auf maximal sieben:
zuerst weitere Slots, danach größere neue Baskets. Mindestens drei neue
abgeglichene Abschlüsse und ein ursprüngliches Slotvollbudget je Freigabe,
Nettoverluste/Kosten und vorherige Zuordnung mitzählen. D-065-Vorschlag
damit entschieden; offene Baskets und ursprüngliche6%/8%-Basen erhalten.

IP-061 ergänzt separate `seven-slot-profit-rsi-research/1`, immutable
Budgetepochen und `variable-slot-stress-research/1`. Epochen halten
Abschlusspräfixhash, Netto-/zugeordneten Gewinn und damalige Cash-/Equitydeckung.
Belegte ältere Slots behalten eigene Budgets; noch nicht nutzbare Erhöhungen
bleiben reserviert. Keine Cashgutschrift, automatische Quarantänefreigabe,
ungeklärte Orderwiederholung oder künstliche manuelle Historienfills.
Defaultneutrale Budgethooks erhalten alte Strategiekonfigurationen/Digests.

143 Hostfälle/147 gepinnte Fälle mit87 Subtests bestanden;33 neue Fälle
einschließlich sieben simultaner Baskets, blockiertem achten Kandidaten,
alter/neuer gemischter Staffel, expliziter Reserve, fehlender Cash-/Equity-/
Stressdeckung und einmaliger kausaler H4-Freigabe. Unabhängiger Review ohne
Blocker, ergänzte Deckungsfälle grün. Gemeinsame echte Dreijahresbaseline
BTC/ETH vollständig exakt gegen eingefrorenen Report reproduziert.
Keine Aussage zur Marktleistung des Gewinnprofils; Vollhistorien/Kohorten/
Benchmark und echter Vergleich bleiben IP-055. Kein Holdout-, Dependency-,
DB-, Runtime-, Broker- oder öffentlicher Dienstwechsel.
[Vertrag](../profit-etapes.md).

## 2026-11-10 — D-067: Futuresziel mit isoliertem Budget und erhaltenem Stress

Q37: Nutzer nennt AVAX/HBAR/TRX/BGB/BAT/RENDER als Alternativen und plant
später Futures mit marktphasenabhängigem2×–10× statt Spot. Auf konkrete
Fragen bestätigt er isolierte USDT-M-Long-Baskets, echtes Budget inklusive
Kosten/Marginpuffer, keine automatischen Nachschüsse anderer Baskets und
weiter−50%-Stress/6%/8%. Hebel reduzieren oder Einstieg sperren statt
Rückgangstoleranz still zu verkleinern. Exakte Regime-/Hebel-/Budgetaufteilung
noch nicht definiert; keine Live-/Kontoänderung.

IP-062 misst öffentliche Classic-V2-Daten:20 normal Perpetuals,40 kleine
Trade-/Markproben,52 validierte frühe OHLC-Kerzen für13 Kontrakte. Alle sechs
Alternativen aktuell verfügbar; nur AVAX/TRX mit2022-Proben. XLM hat
Futuresproben trotz Spotlücke, XMR hat heutigen Kontrakt; heutiges Listing
beweist keine Vollhistorie. RENDER aktuelles Fundingintervall4h, andere
Alternativen8h. URLs/Responsehashes/Providerzeiten/Metadaten/OHLC gespeichert,
JSON-/Identitäts-/Decimal-/UTC-Abnahme und fachlicher Review.

Neue Entscheidung überschreibt späteres Spotziel, nicht alte frozen
Strategie-/Daten-/Ergebnisrecords. Wirtschaftlich getrennte Futuresökonomie
mit Nominal, Margin, Reserven, Markpreis, Funding und Maintenance/
Liquidation in IP-063; keine Spot-PnL-Multiplikation. Früher−55%-Stop
kann sonst hinter der Liquidation liegen. Keine Holdoutauswertung, neue
Abhängigkeiten, DB-/Runtime-/Broker-/Publicaktivierung. Branch enthält
noch ungemergten IP-06154d2a7d, Mainab928ee erneut verifiziert.
[Vertrag und Daten](../futures-research.md).

## 2026-11-10 — D-068: Getrennte Futuresrechnung ohne fiktiven Hebelgewinn

Nutzer bestätigt alle Merges;54d2a7d/f6617b6 in Main168219f verifiziert.
IP-063 ergänzt zwei pure Offlineversionen für lineare USDT-Longökonomie
und gemeinsame Kaufstressprüfung. Nominal, tatsächliche Nettomargin,
unposted Cash und übrige Slot-/Costreserven getrennt; Margintransfer kein
Equitygewinn, Funding signed, Fees nicht doppelt abbuchen.

Maintenance bewusst als konservative Whole-tier-Annahme, keine exakte
historische Bitgetliquidation. Vollständige begrenzte monotone Stufen, Source-
Assumptionsdigest und Kosten/Precision gebunden; fehlende Deckung blockiert.
First-fill−50% auch nach Durchschnittssenkung, reale gestellte Margin und
gesamte3–7-Basketverluste gegen original6%/8%; kein ungeposteter Gapschutz.
Aktuelle Halts/Liquidationsgefährdung vorher prüfen. Alle ungeklärten Orders
und Fillbound unter Mark im ersten Rechner blockieren.

Erster Fill ohne Buchgewinn benötigt >50% Nominal als Margin; effektiver
Entryhebel<2, auch wenn Broker10× eingestellt ist. Diese Konsequenz der
bestätigten Q37-Regeln erklärt, warum bloßes Einstellen10× keinen zehnfachen
PnL ergibt. Noch keine Uptrend-/Marginaufteilung oder Strategiepromotion.

44 neue Fälle,187 Host-/191 gepinnte Fälle mit135 Subtests grün.
Unabhängiger Review ohne verbleibenden wirtschaftlichen/Accountingblocker.
Reviewfix verhindert Sofortgewinn aus theoretischem Kaufpreis unter Mark.
Nur neue Module, keine Spotexports/-Schemas/-Digests verändert; alte
Trading-/Workerfälle bestanden, echter alter Dreijahresreplay diesmal nicht
wiederholt. IP-063 bleibt bis Ereignisledger/Teilfills/Funding-/Gapabnahme offen,
IP-064 eigene Futures-/Preisartdaten vor langem Nettovergleich.
Kein Holdout-, Dependency-, DB-, Runtime-, Broker- oder Publicwechsel.
[Rechenvertrag](../futures-economics.md).

## 2026-11-10 — D-069: Futureshistorien mit gebundener Preisart

IP-063`0cf8a2b` in Main`6d06ec5` verifiziert; Nutzer erlaubt Fortsetzung.
Frage nach2×-Start und höheren Nachkaufhebeln beantwortet: kein fester
effektiver2×-Start unter bestehendem−50%-Stress, keine automatische Leiter
oder geänderte Risikofreigabe. Jeder Fill braucht gesamte Basket-/Kontoprüfung.

IP-064 ergänzt eigene H4-/Fundingversionen, explicit Classic-V2 USDT-M
perpetual und trade/mark/index in Quelle/Digest/Candleidentität gebunden.
Spotkern kann markierte Candles nicht ausführen; alte Contracts unverändert.
Funding signed und tatsächliche UTC-Zeitpunkte, ohne angenommene Kadenz,
Nullergänzung oder Vollständigkeitsbehauptung. Öffentlicher OHLCimport bounded,
ohne Redirect/Retry; Fundingtransport wegen fehlendem Datumsfilter offen.

Vorab eingefrorenes reines Datenprotokoll BTC/ETH2022-08-01–2025-08-01,
keine PnL-/Kosten-/Regimeauswahl.198 öffentliche Pages, alle sechs Streams
je6576 lückenlose H4-Kerzen,39.456 insgesamt. Identische UTC-Achsen,
strict Roundtrips, Datei-/Datendigest und Protokollhash geprüft.
Messrecord bindet perpage kanonische dekodierte Responsehashes.
Originale ignoriert lokal, Protokoll/Quittung im Git. Kein Holdout angefragt.

23 neue Hostfälle,81 gepinnte Daten-/Workerfälle mit147 Subtests bestanden.
Testhelper nur um zwei readonly Script-/Protokollmounts ergänzt; keine
Dependencies, Migrationen, Runtime-/Privatebroker-/Publicänderungen.
IP-064 abgeschlossen; Fundingarchive/andere Kandidaten/historische Kontrakt-
annahmen BL-030/IP-055, Ereignisledger/Teilfills/Gaps IP-063 weiter offen.
[Datenvertrag](../futures-marketdata.md).

## 2026-11-10 — D-070: Abgeglichene Futuresbuchungen ohne Kaufautorität

IP-0647007e90 in Mainab2b6bb verifiziert. Nutzer erläutert2× als Minimum;
Brokerprofil2–10 bleibt, effektiver Hebel mit bereits gestelltem Puffer
separat. Keine Hebelleiter oder schwächere−50%/6%/8%-Regel daraus ableiten.
Broker muss Puffer vor unmittelbarem First-fill-Gap wirksam nachweisen;
zwei sequenzielle API-Aufrufe sind keine atomare Marginbereitstellung.

IP-065 ergänzt pure Ereignisbuchungen mit3–7 Budgets, Tenant/Plan/Revision/
Hashkette. Tatsächliche Teilkäufe, Teil-/Vollschließungen, signed Funding,
eigene Marginpostings, komplette Marks und explizite Vormutations-Tagesbasis.
Gross Marginzuordnung von Fundingnettostand getrennt; Kostenbudget je Epoche
nicht beim Abschluss erneuern. Signed Defizite korrekt buchen, keine
fiktiven Stop-/Liquidationsfills oder automatischen Nachschüsse anderer Baskets.
Halts bleiben nach Kurs-/Margin-/Tageserholung; normale Verlustabschlüsse
erzeugen gegebenenfalls Reserveshortfall, nicht allein einen permanenten Halt.

Versionierte konservative Gleichzeitigkeit Mark/Tag/Funding/Margin/Entry/Exit.
Fundingzeitpunkt je Symbol einmal verbrauchen; genaue Revision verhindert
identischen Commandreplay. Globale Broker-Fill-Dedupe/Journal-CAS/Orderabgleich
fehlen; keine Kaufgenehmigung. Proportionale Teilclose-Marginfreigabe bewusst
Forschungsannahme, keine historische Brokerformel oder Strategiepromotion.

31 neue Fälle,218 Host-/222 gepinnte Trading-/Workerfälle mit157 Subtests grün.
Eigenprüfung korrigiert Reserveshortfall-vs-Halt und doppelte Fundingtimestamps;
vollständiger deklarierter Fill entspricht bisheriger Kaufprojektion3/5/7 Slots.
Keine neue Agentdelegation nach ersetzten Nutzer-AGENT-Anweisungen; obsolete
automatische Delegations-/CLI-Modelldirektiven im Repository entfernt.

Offizielle V3-Fundingquelle90 Tage/cursor statt Zeitraum; öffentlicher
Downloadcenter nennt keine vollständige Fundinghistorie. Keine Marktarchive/
Holdoutabfragen oder Ersatzraten verwendet. Fundingarchive/historische Regeln
BL-030/IP-055, Intent-/Pending-/Riskadapter IP-066, IP-063 weiterhin offen.
Keine bestehenden Kernänderungen, Dependencies, Migrationen, DB-/Runtime-/
Broker-/Publicaktivierung. [Ledgervertrag](../futures-event-ledger.md).

## 2026-11-11 — D-071: Ledgerbasierte Kaufprüfung mit begrenztem Orderabgleich

Nutzer bestätigt IP-065;12c2b6c in Mainffd4211 verifiziert. IP-066 ergänzt
einen reinen versionierten Researchwrapper über unveränderte Futureskerne.
Bruttomarginkapital, signed Fundingnettostand, verbrauchte Kosten und
unwiederhergestellte Fundingprincipaldebits separat prüfen.
Originale6%/8%/First-fill−50%, eigene Budgetgrenzen und3–7 Slots unverändert.

Ein ausstehender Kaufintent sperrt neue Käufe. Reservierung bewegt kein Cash,
Teilfills vermindern nur tatsächlich verbrauchte Restreserven. Attempt
zeichnet Unsicherheit auf, erteilt keine Ordergenehmigung; keine Timeout-
Freigabe/automatische Wiederholung. Exakte abgeglichene Terminalsummen
erforderlich; bekannte ungeplante/überreservierte Fills dennoch buchen und
dauerhaft im Wrapper sperren, ursprüngliche Ledgerhashkette erhalten.

Fill-/Order-/Eventidentitäten im bewahrten State dedupliziert, nicht dauerhaft
im Brokerbetrieb.1024 Einträge je Liste; nie automatisch leeren/evicten.
Neuer Wrapper ist kein Restore-/Herkunftsbeweis. Chronologische Evidence und
Terminaldigest bleiben vertrauenswürdige Callerannahmen; keine DB-CAS.

Eigenprüfung hält zusätzlich unterschiedliche First-fragment-Preispfade fest:
Maximalpreis-Vollfill ist kein Beweis sicherer restlicher Fills. Nach
tatsächlichem günstigerem First Fill wird der nächste Kauf am echten
Stressanker gesperrt. IP-067 muss Restfillhülle/Gaps vor kausalem
Signal-/Replayadapter prüfen; keine ursprüngliche Freigabe wiederverwenden.

28 neue Fälle;246 unterschiedliche Host-/250 gepinnte Trading-/Workerfälle
mit167 Subtests grün: Vollsuite245/249, neuer Grenzfall anschließend gezielt.
Keine neue Delegation oder Broadcredential-/DB-/Publicchecks, keine
Dependencies/Migrationen/alten Kerne/Daten-/Holdout-/Runtimeänderungen.
Funding-/historische Regeln und Brokerpuffertiming BL-030 weiterhin offen.
[Vertrag](../futures-pending-research.md).

## 2026-11-11 — D-072: Kausale Restfill-/Gapstresshülle ohne Dispatch

IP-06640d8ba6 in Main1d06dd3 verifiziert. IP-067 ergänzt continuation/1
als separaten reinen Rechner über unverändertem Ledger-/Pendingstand.
Echter First Fill und bereits gestellter signed Nettostand decken aktuelle
Position sowie volle Restmenge am eingefrorenen Preis-/Fee-/Hebelmodell.
Alle Plansymbole, strikte volle Maintenance,6%/8%/−50%, Bruttobudgets,
gebuchte Kosten/Funding und ausstehende Principalrestoration bleiben geprüft.
Keine ungepostete Reserve, zukünftige Wiederauffüllung oder andere Baskets
als Gaprettung vorwegnehmen.

Endpunktprüfung deckt lineare Zwischenmengen bei festem tatsächlichem
First Fill und innerhalb der deklarierten abwärts gerichteten Markhülle.
Volle restliche Entryfee schon am Nullmengenendpunkt vorsichtig abziehen.
Eigenprüfung ergänzt Kostendeckung an beiden Endpunkten: ein im Stress
günstiger hypothetischer Restfill darf fehlende freie Kostenreserven vor
weiteren Fills nicht heilen. Echte Tageswechsel-/Markfolge bildet den
Gegenbeispieltest; ursprünglicher günstiger First Fill sperrt schon seine
restlichen teureren Fragmente.

Keine Ordergenehmigung: risk_covered bezeichnet nur ökonomische Research-
deckung; requires_reconciliation=true/execution_enabled=false unveränderlich.
Mindestmargin/Fehlbetrag nur Anzeige, kein Posting oder Haltreset.
Keine First-fill-Puffertiming-, Zukunftskosten-/Markupper- oder dauerhafte
Broker-/Restore-/Strategiezyklusautorität. Chronologische Callerannahmen
und begrenzte Pending-IDs bleiben; IP-068 muss ursprünglichen Zyklus binden.

31 neue Fälle;277 unterschiedliche Host-/281 gepinnte Trading-/Workerfälle
mit219 Subtests grün (Vollsuite276/280, danach alle31 aktualisierten
Modulfälle gezielt).45 Zwischenmengen-/Preis-/Feekombinationen,3/5/7 Slots.
Keine Delegation/Broadregressionen/alten Versionen/Daten-/Holdout-/DB-/
Dependency-/Runtime-/Broker-/Publicänderungen. IP-068 RSI-/Staffel-/Zyklus-
Replay unter expliziten Forschungsannahmen folgt; Fundingarchive/historische
Kontrakt-/Regime-/Budgetregeln IP-055/063/BL-030 offen.
[Vertrag](../futures-continuation-stress.md).

## 2026-11-11 — D-073: Kausaler Futures-RSI-/Staffelreplay ohne Performancebehauptung

Nutzer bestätigt IP-067;f18188d in Mainf844b66 verifiziert. IP-068 verbindet
bestehende Wilderindikatoren mit nativen vollständigen H4-Trade-/Markframes,
fünf regulären Stufen, tatsächlichem abgeglichenem Teilfill-VWAP und bindet
jede Order an Profil/Signal/Intent/Basketzyklus. Manuelle sechste Stufe und
eigener Marginpuffer bleiben getrennt.2× konstant als begrenzte Forschungsbasis;
keine neue bestätigte Regime-/Budgetaufteilung oder automatische Hebeltreppe.

Explizit eingefrorene Forschungsannahme: volle eigene Intentmargin mit erstem
Fragment, ohne Broker-Timing-/Atomizitätsbeweis. Bekannte abweichende/alte oder
nach Gewinnschutz eintreffende Fills korrekt buchen und global quarantänisieren.
Unbekannte Orders behalten Reserven, terminaler Abgleich erhält seit letztem
Fill beobachteten RSI-Rearm. Vollständiger normaler Close startet neuen Zyklus
mit alter Indikatorhistorie; Risiko-/Quarantänesperren bleiben.

+5%-Close aktiviert Schutz mit fee-/funding-/Teilexitbereinigtem Nettofloor;
kein vorheriger Close als erfundener Nachfillgewinn oder garantierter Stopfill.
Negative Gap-Equity bleibt gebucht, keine positive Mitternachtsbasis erfinden.
36 neue Fälle/313 unterschiedliche Host-/317 gepinnte Fälle mit228 Subtests
grün; Eigenprüfung ohne Delegation. Keine alten Module/Exports, Daten/Holdouts,
Dependencies, Migrationen oder öffentlichen Dienste verändert.
IP-069: historische Fundingquelle und langes eingefrorenes Replayprotokoll;
noch keine neue wirtschaftliche Futuresperformance. IP-055/063/BL-030 offen.
Vertrag: `docs/futures-signal-replay.md`.

## 2026-11-11 — D-074: Fundinglücken belegen statt kostenlose Finanzierung erfinden

Nutzer bestätigt IP-068;91a1547 in Main56877b0 verifiziert. IP-069 erster
Quellencheckpoint ergänzt reinen öffentlichen Classic-V2-Fundingimport,
expliziten erwarteten Settlementkalender und create-only gepinntes CLI.
Bestehende Funding-/Futures-/Spotformate und Tradingkerne bleiben unverändert.

Offizielle aktuelle V3-Dokumentation nennt90 Tage, ältere Legacyseite nicht.
Native V2-Abnahme: BTC/ETH je270 Ereignisse2026-08-13T16Z..2026-11-11T08Z,
je vier Pages einschließlich leerem Abschluss, insgesamt8 protokollierte
GETs/540 Beobachtungen. Angefragtes2022–2025-Fenster hat jeweils0 Ereignisse;
gegen deklarierte8h-Annahme je3288 Missing, keine Nullsubstitution. Jüngste
Raten bleiben im eigenen Snapshot. Historischer Kalender bleibt unbelegt.

25 neue Hostfälle/102 unterschiedliche gepinnte Marktdatafälle/187 Subtests
grün (101 Regression, finale25 Modulchecks). Vier echte Datei-/Datendigests
und acht Pagehashes geprüft, Receipt mit Protokollchecksum committed; rohe
Snapshots ignored. Keine Delegation/Trading-/Credential-/DB-Wiederholung,
Dependencies, Migrationen, Holdoutjobs oder öffentliche Aktivierung. Nur
zwei Fixturemounts readonly ergänzt. Eigenprüfung.

IP-069 bleibt offen für vollständige historische native Quellen, konkrete
wirtschaftliche Forschungsannahmen und Langlaufjournal ohne ID-Verwerfen.
Optional Nutzerpräferenz zu getrenntem kostenlosem Binance-Futuresvergleich
erfragt, noch unbeantwortet; keine Venue-/Fundingumwidmung oder Handelsänderung.
Bitget bleibt Tradingziel. `docs/futures-funding-availability.md`.

## 2026-11-11 — D-075: Zusätzliche Binanceforschung ausdrücklich bestätigt

Nutzer beantwortet die konkret erläuterte Binancefrage mit „Ja können wir
gern machen“. Q38: eigene Binance-Kurs-/Fundingdaten für separaten kostenlosen
Dreijahresvergleich; Bitget bleibt Handelsziel, keine Konto-/Livefreigabe.
IP-06957b2858 in Mainf37be4b verifiziert.

IP-070 eigene immutable Venue/Preisart/Fensteridentität und bounded unsigned
Transport/Importer. BTC/ETH je6576 H4-Trade/Mark/Index und3288 signed Fundingraten
2022-08-01..2025-08-01 exklusiv,52 GETs. Acht Snapshots erneut geladen/Datei/
Datasetdigests/Achsen geprüft, H4 vollständig, null fehlende/doppelte/fremde
deklarierte8h-Buckets. Originaloffsets bis29ms, je1369 fehlende native
Settlement-Markpreise None. Keine Rundung/Null-/Venueersatzdaten.

25 neue Hostfälle,127 gepinnte Marktdatafälle/229 Subtests zunächst grün;
final28 Binancefälle/44 Subtests nach Grenzprüfungen grün.130 unterschiedliche
gepinnt insgesamt, keine Addition überlappender Läufe. Eigenreview, kein Agent,
nur zwei readonly Testmounts, keine Dependencies/DB/Migration/Paper/Publicänderung.
Initialer Sandbox-DNS-Lauf ohne Receipt erhalten, neuer autorisierter
Netzwerklauf im ignorierten20261111-native-network. Checksumprotokoll vor
Import/create-only. Receipt behauptet weder Nettoergebnis noch Holdout/
Gebühren/Maintenance/Settlementpreisvalidierung.

Nächstes IP-069: wirtschaftliches Profil mit ausdrücklich benanntem Fundingpreis
und Langlaufjournal jenseits1024 IDs ohne Eviction, dann Nettovergleich.
`docs/binance-futures-research-data.md`.

## 2026-11-11 — D-076: Langes Journal hält alle IDs und offene Orderzustände

Nutzer bestätigt IP-070-Merge;0ebb98b in Main629901b verifiziert.
IP-071 eigener Long-Pending/2-Modus mit immutable vollständigen vier ID-
Historien, default50000/max100000. Vorheriger Pending/1-Standard1024 und
bestehende Wirtschaftlichkeits-/RSI-/Risikoprüfungen bleiben identisch.
Logarithmischer Insert/Lookup, Root/Count/Namespace/Kapazität im expliziten
Snapshotprimitive; allein kein Restore. Kein Convert/Reset eines bereits
fortgeschrittenen Ledgers als angebliche Historienübernahme.

Eigenes create-only lokales JSONL-Journal; genesis/Profil/Plan/Actor/Kosten/
Protokoll/Datasets gebunden, Inputs typisiert, Sequence/Head/States geprüft.
Write+fsync vor Ack; Unknown sperrt Reads/weitere Writes bis Close/Fullreadback,
kein Retry/automatische Tailreparatur. Separat behaltene `minimum_receipt`
erkennt auch ganze verlorene letzte Records; ohne extern behaltenen Anker
keine Erkennung gültiger früherer Präfixe/keine Broker-/Manipulationsautorität.
Restore faltet vollständige Inputs inklusive Unknownorder/Teilfill/Terminal/
Wilder/Quarantäne, kein Snapshotshortcut. Linux-Owner0600/Regular/no leaf
symlink/hardlink/Writerlock und256KiB/128MiB/100000Commands explizit begrenzt.

25 neue Fälle,337 ursprüngliche gepinnte Trading-/Workerfälle/253 Subtests,
25 Journalfälle/26 Subtests, finale53 Pending-/Journalfälle/37 Subtests nach
Halt-Typprüfung grün;342 unterschiedliche Fälle insgesamt.
Voller synthetischer6576-H4-/1096-Mitternachtslauf,7672 IDs/9.544.108 Bytes,
exakter vollständiger Restore und zusätzliche vollständige Ankerprüfung.
59,228s Schreiben/62,707s ursprünglicher Restore auf diesem Host.
Keine Marktperformance, reale Orders, Holdout-/Fundingkosten-/Profitvalidierung.
Eigenreview/keine Agents/Dependencies/PostgreSQL/Migrations-/Publicänderung.

Nächstes IP-069: wirtschaftliches Forschungsprotokoll mit Fundingpreisbezug
und echter passender Kohorte, dann Nettovergleich. Native Binanceartefakte
bislang BTC/ETH,3–7-Symbol-Profil braucht echte weitere Daten; keine synthetische
dritte Coinperformance. `docs/futures-long-replay-journal.md`.

## 2026-11-11 — D-077: H1/H4 mit größeren festen Basketbudgets vergleichen

Nutzer beauftragt ausdrücklich H1-Test und H4 mit korrekter größerer
Basket-Kapitalplanung. Q39/IP-072 verwendet zunächst den vorhandenen Spotkern,
ein10.000-USDT-Konto und dieselben fünf bestätigten BNB/BTC/ETH/SOL/XRP-
Kandidaten in drei/fünf Slots; kein synthetischer Coin und keine Futuresrendite.
RSI/Rearm/5%-Abstand/25%-Staffel/manuelle Reserve und6%/8%/−50% unverändert.
Native Binance-H1 bildet auch H4; vier Grundfälle plus zwei vorab bestimmte
doppelte Kostenfälle, kein Holdout/Parametersuchen/Runtimewechsel.

Native Unterbrechung2023-03-24:13h fehlt,12h verkürzt. Gemeinsamer12–16h-Block
vor erster Marktperformance ausdrücklich ausgeschlossen, Indikatoren danach
neu starten, Kaufpending stornieren; echte Holdings/Stopps/Halts/Belege erhalten.
Erste streng lückenfreie Quelle wurde vor Leistung verworfen/archiviert,
kein Forwardfill/Lookahead. Quelle/Dateien im create-only Manifest versiegelt.
Vertrag und vollständige Ergebnisse: `docs/h1-h4-basket-comparison.md`.

Sechs echte Marktläufe beendet. H1/H4 drei Slots+725,04/+1251,79 USDT;
fünf Slots+985,30/+1064,30; DD H1 höher. Nachkäufe fünf Slots66/47,
zusätzliche Stressprüfung sperrt1740/186 Versuche, Stufe5 nie ausgeführt.
Doppelte Kosten fünf Slots+1015,72/+1554,99: tatsächliche höhere Gebühren
geprüft, Handelspfad ändert sich durch Fill-/Stoppschwellen; kein Beweis
Kostenrobustheit/höhere Gebühren vorteilhaft. H4 als Referenz behalten,
keine automatische Promotion; Ausführungs-/Stoppsensitivität vor Holdout.
135GETs, je26303 native H1/26300 evaluierte H1/6575 H4, sechs volle Kurven
geprüft.18 neue/356 unterschiedliche gepinnte Fälle, alte228,7169/56-
Baseline exakt reproduziert. Keine DB/Dependencies/Public-/Runtimeänderung.

## 2026-11-11 — D-078: Futuresvergleich und H1-Supertrend priorisieren

Q40: Nutzer ordnet Basketstrategie ausdrücklich Futures zu; separate spätere
Spot-Investingstrategie, alte Spotreferenzen unverändert. Vorschlag als
Forschungsvariante aufnehmen: geschlossene H4-RSI-Einstiege/Nachkäufe,
geschlossener H1-Supertrend für Schutz. +5%-Aktivierung, Nettofloor,
aufwärts ratcheted Stop/Kaufstopp, manuelle Reserve und−55%/−50%/6%/8%
erhalten; Nachfrage zu Kontolimits ist keine Lockerungsfreigabe.
Auf identischer feinerer Futurespreisachse H4- und H1-Supertrend vergleichen,
Indikatoränderung nicht mit veränderter Stopausführung vermischen.
IP-069 priorisiert; native H1-Kohorte und eingefrorene Funding-/Kosten-/
Marginannahmen fehlen noch, keine Runtime-/Livefreigabe.

Zusätzlicher lesender Replay des veröffentlichten H4-Fünf-Slot-Spotfalls
reproduziert+1064,3000798076551643529605 USDT exakt:
49 positive Abschlüsse zusammen+1360,2861442755689801642355,
38 negative zusammen−295,986064467913815811275.
37 negative Trailing-Stop-Abschlüsse und ein SOL−55%-Notausstieg
mit−160,5093522835841240205 USDT. Coarse OHLC-Stopausführung kann Verluste
überschätzen; keine reale Stopfillqualität aus diesen Abschlüssen ableiten.
Maximaler Equitydrawdown3,813586%:10542,6314058 am2024-07-22 02:00Z
zu10140,5790659 am2024-08-05 13:00Z, weiterhin über10000 Initialkapital.

## 2026-11-12 — D-079: Kontogates dürfen volle geplante Staffel nicht sperren

Q41: Nutzer bestätigt vollständige Tabelle und verlangt, dass Schutzgrenzen
ihre Ausführung nicht verhindern. Für nächste getrennte Futuresvariante
frühere6%/8%-Hardgates durch Warnschwellen und gemeinsamen−50%-Kontostress
durch Diagnose ersetzen; keine Behauptung schon aktivierter Codeänderung.
Die Erklärung nahezu unmöglicher sofortiger−50%/immer nutzbarer Erholung
ist keine gemessene Marktgarantie. Auch langsamer Rückgang kann ohne erneutes
RSI-Rearm/unterschrittenem Netto-Breakeven zum Notausstieg/Liquidation führen;
späterer AI-Filter hebt Budget/Margin/Orderwahrheit nicht auf.
−55% und übrige Signal-/manuelle Reserve-/Liquidationsbedingungen erhalten.
Offen per Nutzerfrage: Tabellenbeträge eigenes Einstiegskapital oder Nominal.
Keine konkrete Futures-Marginaufteilung vor Antwort; alte Rechenkerne und
gefrorene Marktresultate bleiben unverändert, keine Live/Publicaktivierung.

## 2026-11-12 — D-080: Eigenkapitalstaffel mit akzeptierter Liquidation

Q42:293,13 erste Stufe ist eigenes Kapital; Kaufnominal=Kapital×Hebel.
Späterer AI-Agent soll2×–10× marktphasenabhängig wählen. Nutzer akzeptiert
bei höherem Hebel Liquidation vor allen fünf Käufen, damit frühere
−50%-Überlebensgarantie je Fillstand für neue Variante aufgehoben.
Keine tatsächlichen marginlosen Käufe/Weiterkäufe nach Liquidation;
ungenutzte Stufen bleiben getrennt, manuelle Stufe6 und keine Fremdbasket-
Nachschüsse erhalten. Hypothetische spätere Liquidation diagnostisch.
Fixierung je Basket oder Neubewertung je Nachkauf ist noch gefragt;
keine rückblickende perfekte AI/garantierte profitable Erholung.

Lesende Modellrechnung vorhandener Kern,10000/drei Slots, feste2/5/10×,
Kaufpreise100/95/90,25/85,7375/81,450625, angenommene RSI-Signale,
Maintenance0,5%/Closefeeschutz0,1%, keine Puffer/Funding:
2×/5× erreichen fünf Käufe, letzte Modellgrenzen44,282902/70,852643.
10× nach vier Käufen Grenze82,534159 vor fünftem Preis81,450625;
gestellte Stufenmargin1690,09875224, ungestellte Reststaffel1610,23128073.
Keine historische Liquidationshäufigkeit/Nettoleistung/Brokerpreis.
Kapitalprofil und Grenzen `docs/futures-capital-ladder.md`.
Keine Rechenmodule/Dependencies/DB/Public geändert; Entscheidung und
arithmetisches Beispiel, Marktleistung weiterhin eigenes eingefrorenes Profil.

## 2026-11-12 — D-081: AI-Hebel für gesamten Basket beim Start festlegen

Q43 bestätigt explizit: AI-Profil bewertet Marktphase/Risiko vor dem ersten
Kauf und friert den Hebel für den kompletten Basket ein. Alle regulären
Nachkäufe und bestätigte manuelle Stufe6 verwenden denselben Hebel.
Keine stufenweise Erhöhung oder Regimeanpassung offener Baskethebel.
Neue Baskets erhalten neue Bewertungen.2×–10×-Rahmen und Q41/Q42 erhalten.
Exakte Kriterien/kausale Regimevalidierung noch offen, keine aktive AI,
Renditebehauptung oder Runtimeänderung. Die bisher offene Hebelfixierungsfrage
ist damit beantwortet; Kapital-/Hebelprofil und Navigation aktualisiert.

## 2026-11-12 — D-082: Separater Futures-Kapitalkern setzt Q41–Q43 um

Nutzer beauftragt weitere Implementierung. Main bleibtd749081;49c93b6
noch nicht gemerged, daher bestehender Branch fortgesetzt.
IP-073 CapitalPlan/State/Assessment im eigenen Modul, bestätigte sechs
Eigenkapitalgewichte, feste2×–10×-Zyklusentscheidung, nur fünf automatische
Kapitaladmissions. Keine AI-/RSI-/Brokerautorität aus diesen Methoden.
6%/8% Warnungen und−50%/hypothetische Liquidation Diagnosen, tatsächliche
Deckung/Fees/Raster/Tag/Revision weiter verbindlich.
Initialmarginbasis im neuen Modell aus tatsächlichem Einstand/Mark,
First-fill-Anker ausschließlich Stress; deklarierte Modellannahme.

Neue explizite volle Liquidation mit Restmargin/Fees/Versicherungsbeleg,
Abgleich in einem reinen Ledgerübergang; kein angenommener Nullreststand.
Liquidierter Zyklus gesperrt, ungestellte Reserven getrennt; verlorene Margin
nicht erneut finanzieren und andere korrekt gedeckte Baskets nicht deswegen
sperren. Altplan-Hooks defaultidentisch, neue Pläne explizit aus Legacy-
Pending/RSI-Adaptern ausgeschlossen. Sieben akzeptierte Legacyzustände
gegen HEAD exakt gleiche Digests. Normale Abschlüsse erneuern das
Kostenbudget pro Zyklus, ohne bezahlte Gebühren zu erstatten; tatsächliche
Überschreitungen bleiben Budgetfehler.35 abgeschlossene Zyklen belegt.
Neue24 synthetische Fälle grün;
293 gepinnte Futuresfälle/379 Subtests im ersten Lauf inkl22 neuer,
danach87 Kapital/Pending/Signal mit34 und21 Langpending/Journal mit17
Subtests grün. Abschließend55 Kapital/Ledger mit37 Subtests und erneut
identischen sieben Legacydigests:295 unterschiedliche Fälle insgesamt,
24 neue, keine Summenaddition.
Keine Dependencies/DB/Migrationen/Credential-/Runtime-/Publicänderungen.
Nächstes IP-074: RSI/H1-Schutz/nativer Marktvergleich inklFunding und
vollständigem Langrestore; heutige Hashwurzel allein kein Restore.

## 2026-11-12 — D-083: H4-RSI und kausaler H1-Schutz am neuen Kapitalkern

Nutzer bestätigt Merge und erlaubt eigene Pull Requests zur Nutzerfreigabe.
`b9a9c0e` als Ancestor von Main`452c9d8` verifiziert; neuer Featurebranch
`feat/m1-futures-rsi-h1-protection`. Keine eigenständige Mergefreigabe.
GitHub-PR-Integration gesucht/vorgeschlagen; Deploy-SSH kann pushen, besitzt
keine automatisch abgeleitete API-/PR-Authentifizierung.

IP-074 eigener `futures_capital_signals.py`: vollständige geschlossene H1-
Trade-/Markachsen, vier Stunden exakt zu H4-RSI14/Wilder aggregiert; strikt
zwei Unter30-Erstwerte, tatsächlicher Rearm und5%-Abstand für fünf Stufen.
Die sechste bleibt manuell. Feste Basketentscheidung vor Erstkauf; keine AI.
Getrennte H1/H4-Supertrendindikatoren auf derselben Preisachse, alte Stopprüfung
vor neuer geschlossener Linie; explizite Intrabarbeobachtungen statt OHLC-Pfadfantasie.
6%/8% nur Warnungen, echte Deckung/Integritätsconstraints bleiben.

Liquidation ist vor neuen Einstiegen terminal abzugleichen; eine Erholung
löscht die bereits beobachtete Pflicht nicht. Mark-only-Evidence vor Funding
erfindet keine Tradebeobachtung. Netfloor berücksichtigt signed Funding und
Teilverkaufs-PnL; normale Zykluswechsel erhalten Indikator-/Gebührenhistorie.
Genesis-only-Start, kein frischer Wrapperrestore über fortgeschrittener Ökonomie.

27 neue Host-/gepinnt synthetische Fälle,105 gezielte Kapital/Legacy-Signal/
Timeframefälle mit46 Subtests grün. Eigenreview, keine Agentdelegation.
Keine bestehende Modulmutation, Dependencies, Migrationen oder Publicänderungen.
Native H1-Kohorte mit mindestens drei echten Coins, Fundingnominal-/Kosten-/
Margin-/Liquidationsannahmen und neuer vollständiger Journalrestore bleiben
IP-074/IP-069. Keine neue native Futuresrendite oder Holdoutauswertung.

## 2026-11-12 — D-084: Native H1-Kohorte und bestätigte GH-CLI

Nutzer bestätigt Merge;2d7878f als Ancestor von Main507cb87 verifiziert.
GitHubplugin meldet installiert, Werkzeuge noch nicht in Sitzung verfügbar.
Nutzer richtet Konto ein und provisioniert anschließend GH CLI auf dem Host.
GH2.46.0 ist als cadm-balzer mit repo/read:org angemeldet. Ein sandboxbedingtes
„invalid token“ wurde durch erlaubte externe Statusprüfung widerlegt; keine
Authänderung, kein Tokenoutput. Nutzer erlaubt eigene PRs und genehmigt sie
selbst; keine eigenständige Merge-/Deployfreigabe.

IP-075 eigener H1-/Fundingvertrag für die bereits erklärte Fünf-Coin-Kohorte:
BNB/BTC/ETH/SOL/XRP,2022-08-01..2025-08-01. Protokoll vor Netzwerk eingefroren,
sha3b3ecdd1b9c630a59e0b5f33f1255b0012c73dce7274bba81ee3435224336c57.
Create-only Import mit gleicher nativer Trade-/Markachse; alle15 tatsächlichen
Dateien unabhängig zurückgelesen und Hash-/Datasetdigest-/Fensterabgleich.
263040 native Kerzen,16515 Fundingevents,295 öffentliche GETs. Erster
sandboxgesperrter DNS-Lauf ohne Receipt, ausdrücklich autorisierter neuer
Netzwerklauf in eigenem Ziel erfolgreich. Kein Holdout oder anderer Markt.

SOL:75 zusätzliche einzigartige native Abrechnungen in den erklärten8h-
Buckets2022-11-09..18; behalten, keine Dedupe/Zeitrundung/Nullersetzung.
Alle8h-Buckets sind belegt, aber Kalenderdiagnose „alle gleich“ korrekt false.
6920 ältere native Settlement-Markpreise fehlen weiterhin; Raten vorhanden.
BTC/ETH-Funding identisch zur alten Quelle. Je Coin zwei H4-Trade- und eine
H4-Markabweichung zwischen H1-Aggregation und alter nativer H4-Quelle, vollständige
Preise/Hashes dokumentiert. Ursache offen, keine stillen Quellkorrekturen.
Beide neuen Schutzvarianten verwenden dieselbe H1-Achse.

22 neue Hostfälle; zunächst49 gepinnte Quellenfälle/78 Subtests, abschließend
17 H1-Fälle/34 Subtests inkl zusätzlichem SOL-Kalenderfall.50 unterschiedliche
geprüfte Fälle, Überschneidungen nicht addiert. Eigenreview, keine Delegation.
Keine neuen Dependencies, Migrationen, privaten Calls oder Runtimeaktivierung.
Nächster Nettojob benötigt erklärte Kosten/Fundingnominal-/Margin-/Liquidations-
annahmen sowie vollständigen Restore/Kapazität des neuen Kapital-/Signalprofils.

## 2026-11-12 — D-085: Vollständiger Kapital-/Signalrestore mit größeren ID-Historien

Nutzer bestätigt erfolgreichen GH-CLI-PR und Merge; Weiterarbeit autorisiert.
IP-075`fd99018` als Ancestor von Main`d0fa375` verifiziert; Featurebranch
`feat/m1-futures-capital-journal`. Eigene PRs zur Nutzerfreigabe, kein Selfmerge.

IP-076 ergänzt eigenes `futures_capital_journal.py`, ausdrücklich neue
Genesis mit vollständigem Kapital-/Kostenplan, H1/H4-Schutz, ursprünglichen
Trade-/Markpreisen, UTC-Mitternacht, Protokoll-/Datasetdigests und Grenzen.
Alle typisierten Stunden/feineren Beobachtungen/Leverageentscheidungen/
Assessment-Vollkäufe/Funding/Mark-only/Marginrestoration/Teil-/Vollexits/
Liquidationsbelege werden durch den vorhandenen Kern gefaltet.
H4-Puffer, RSI-Rearm, fünf Stufen, feste Hebelzyklen, Tagesbasen, alle Kosten,
Trailings und terminale Verluste bleiben erhalten. Kein automatischer Stufe6-
Input oder Neustart über fortgeschrittener Ökonomie.

Eigene `CapitalIdentityHistory` mit separater Hashdomäne/balancierten immutable
Knoten; Default250000, explizit1..1000000 IDs. Alter100000-Maximalvertrag und
alle bestehenden Module/Exporte/Codec unverändert. Largerpolicy nur in neuer
flat Journalgenesis, niemals ID-Verwerfen oder Bestandskonvertierung.
Record256KiB/Datei512MiB/Commands250000; Ressourcenerschöpfung ohne Erfolg.
0600/Owner/Regular/Leaf-Symlink-/Hardlinkschutz/exklusiver Writerlock,
vollständiger Write/fsync und Parentfsync. Unknownwrite sperrt Reads/Appends;
vollständiger Readback mit bestätigtem Mindestanker statt Retry/Tailreparatur.

22 erste gepinnte neue Fälle/28 Subtests,77 direkt angrenzende Fälle/
45 Subtests einschließlich ergänztem Funding-/Marginfall. Abschließend
Mark-only-Variante dieses Falls einzeln Host/gepinnt grün:23 neue/
99 unterschiedliche gepinnte Fälle, überlappende Läufe nicht addiert.
Synthetischer Fünf-Coin-Lauf1200 Stunden/vier feinere Quotes je Stunde:
6000 Commands,6050 retained IDs; vollständiger Restore mit gleichem State,
Receipt und ursprünglicher ID. Baumtest prüft alle100005 IDs jenseits
Legacymaximum und alte immutable Präfixe. Kein nativer Renditebefund.
Eigenreview, keine Delegation/breiten Wiederholungen/Dependencies/Migrationen/
DB-/Runtime-/Publicänderungen oder weiteren Markt-/Broker-/Holdoutzugriffe.
Nächster Nettojob: wirtschaftliches Profil vor Auswertung einfrieren,
Fundingnominalreferenz/Fees/Slippage/Intrabarweg/Maintenance/Liquidations-
abrechnung samt Kostenstress; gemeinsamer nativer H1-/H4-Schutzvergleich.

## 2026-11-12 — D-086: Eingefrorene Wirtschaftsannahmen und native Fundinggrenzen

Nutzer bestätigt IP-076-Merge;29d76d9 als Ancestor von Mainef2aa9b verifiziert.
Featurebranch `feat/m1-futures-economic-profile`. GH-CLI-PR zur Nutzerfreigabe;
keine eigene Merge-/Deploy-/Livefreigabe.

IP-077 vor erster Marktleistung eingefroren:
futures-capital-economics-20261112.json,
shaeb9a278513facb4f7560413c6ae269dc2fd44adf917eec00ebec9925ddcc8c06.
Fünf feste native Slots BNB/BTC/ETH/SOL/XRP,10000 USDT, bestätigte Staffel
mit1%-Costreserve. Sechs Basisfälle2×/5×/10× und H1/H4-Schutz; zwei2×-
Kostenstress- und zwei2×-Reihenfolgefälle. Feste deklarierte Baskethebel,
keine AI-/Gewinnetappenwahl. Normale Slotreuse, liquidierte Slots terminal.
Gebühren/Slippage/Maintenance/Lot/Insurance sind deklarierte Modelle,
keine historischen Binance-/Bitgettarife oder Brokeracceptance.

NativeFundings unverändert, vorhandene Marks oder explizite H1-open-Näherung;
Kostenstress verdoppelt nur positive Raten. Quellheader bleibt nativer Ticker,
Kerzen BINANCE:<ticker>:USDT-M:<kind>, neue Ledgeridentitäten BINANCE:<ticker>.
10937 native Ereignisse exakt auf voller Stunde brauchen valued_hour-
Markbewertung vor Tagesbasis, keine Markphase0 nach Tagesphase1/Zeitenverschiebung.
Gleichzeitige Settlements als kanonischer atomarer Fundingbatch, einzeln
behaltene IDs und vollständiger Journalrestore; spätes Scheitern ohne halben
Append. Unveränderte normale Hour-Replays bleiben geprüft.
Gapexits können unter Nettofloor verlieren; Liquidation inklusive ausdrücklich
angenommener isolierter Versicherung separat abgeglichen. Erholung ersetzt
ursprüngliches unsicheres Preisbild nicht; unveränderter Preis plus fälliger
Fundingcredit benötigt ursprünglichen unsicheren Zustand als trusted Input.

Create-only nativer Quellenpreflight: alle15 Hash-/Datasetbindungen/
Fenster/Achsen und sämtliche Fundingreferenzen für zehn Profile geprüft.
263040 Preise,16515 Settlements,3363 Zeitgruppen/max5, je Profil9595 native
Marks/6920 Open-Näherungen. Kostenstress verändert11335 positive Raten.
Receiptsha2252c6f78054a482a2eb67ecdc344d517aeb46083ce518141ccf0c00b549064c.
Erster Lauf ohne Receipt am fehlenden Venuepräfix abgewiesen; nächster eigener
Lauf wegen unnötiger vollständiger Datasetdigest-Neuberechnung pro Referenz
gezielt beendet. Nach Cache pro Stream neuer eigener Output erfolgreich;
keine Rohdaten-/Receiptüberschreibung oder performancebasierte Protokollwahl.

53 erste gepinnte Fälle/26 Subtests,16 korrigierte Profilfälle, drei neue
Preflightfälle/finale Identität sowie drei verschärfte Liquidationsevidenzfälle:
27 neue/56 unterschiedliche gezielte gepinnte Fälle bestanden, keine Addition
überlappender Läufe. Native readback/Hashes zusätzlich erfolgreich.
Eigenreview, keine Agentdelegation/breiten Wiederholungen/Dependencies/
Migrationen/DB-/Runtime-/Publicänderungen oder zusätzlichen Netzwerkimporte.
Noch kein Nettoleistungslauf; nächstes IP-074/IP-069 ist vollständiger nativer
Marktjob mit allen eingefrorenen Fällen, Funding/Costs/Exits/Liquidation/
Endbewertung und Journal. Holdout und tatsächliche Broker/AI bleiben aus.

## 2026-11-12 — D-087: Vollständiger nativer Marktjob und Modellbremsen

Nutzer bestätigt PR48-Merge und erwartet den Backtest. `ca98561` ist Ancestor
von Main`ab3b4ab`; neuer Branch`feat/m1-futures-market-backtest`. Umsetzung
und GH-PR bleiben autorisiert, ohne eigene Merge-/Deploy-/Livefreigabe.

IP-078 verwendet die unveränderten zehn eingefrorenen IP-077-Varianten und
dieselbe native Fünf-Coin-Kohorte2022-08-01..2025-08-01. Create-only Ausgaben:
vollständiges Journal, stündliche Equity samt Ereignis-Min/Max, geschlossene
Basketbelege, realisiertes/offenes Netto, Gebühren/Funding/Insurance, Kaufstufen,
Kapitalablehnungen und Marginbindung. Erfolg erst nach vollständigem Fold ab
Genesis gegen bestätigten Mindestanker. Alle zehn Fälle vor Gesamtreceipt.

Offener Modellpreis bei+1s, bestehende Exitpflichten zuerst; bei+2s vollständige
Bewertung desselben frischen Open, eigene Costrestoration und mögliche Käufe.
Erster synthetischer Job hatte wegen unvollständiger same-time Markevidenz
nur den ersten Slot zugelassen; Ursache korrigiert, fünf gleichzeitige Baskets
geprüft. Native Fundings inklusive0/18ms unverändert, keine zwischenzeitlichen
Käufe im Batch. Keine Auto-Stufe6, Liquidation vor Erholung/Nachschuss,
Endbestände ausschließlich MTM. Wirtschaftlich leere Intrabarquotes entfallen;
Vergleich mit vollständigen Quotes erhält alle wirtschaftlichen Kennzahlen.

Eigene gecachte kanonische Kapital-JSON-Fragmente sind byteidentisch zum alten
Snapshotdigest, einschließlich aller Ereignisse/Staffelbelege. Begrenzte
Dataclass-Schemata und unveränderliche Digestproperties gecacht. Keine neuen
Hashfelder/Versionen oder Historyverkürzung. Original335-Command-Journal mit
gleichem Receipt restauriert; zusätzlich alle57044 native Commands plus
Genesis und26305 Equitypunkte vor/nach Optimierung bytegleich.
115 unterschiedliche gezielte gepinnte Tests/166 Subtests bestanden, sieben
neue Marktjobfälle; überlappende Läufe nicht addieren.

Paralleler Prozesskanal zuerst von Sandbox verweigert; freigegebener Hostpool
verlor anschließend einen Prozess. Ursache nicht endgültig bewiesen. Auf dem
2-GB-Host nur eine geladene Kohorte/Variante gleichzeitig. Erster sequenzieller
Lauf nach Hashnachweis während Restore gezielt beendet; sämtliche gescheiterten/
unterbrochenen Outputs ohne Erfolgsreceipt erhalten. Aktueller tatsächlicher
Lauf: `infra/local/futures-capital-research/20261112-market-canonical`.

Erste vollständig restaurierte Basisbefunde:2× H1+687,70 USDT,
Drawdown6,83%,51 geschlossene Baskets/eine Liquidation; Käufe51/18/7/1/1.
2× H4−7,28 USDT/fünf geschlossene Baskets;5× H1+1670,50 USDT/
Drawdown9,53%/zwei Liquidationen. Alle zehn Varianten inzwischen abgeschlossen:
451193 vollständig restaurierte Commands,40 Artefakthashes/907593935 Bytes.
Basis-H4 netto−7,28/−213,35/−725,44 USDT bei2×/5×/10×; H1−625,65 bei10×.
Kostenstress H1/H4+406,00/−11,88; alternative Reihenfolge+659,81/−7,28.
Erfolgsreceiptsha9e7802ecbc7d99bb44d8430ae4b9200c37633cfab5d276c0f8ec5c3e31bc5897.
Host-Python3.14.4; Checks gepinnt3.14.10. Kopierte Einzelreports stimmen mit
Gesamtreceipt überein, Marktjob-Implementationshash geprüft. Keine offenen
Endbaskets im realen Kohortenlauf; offene End-MTM synthetisch belegt.

Wichtige Modellbremsen statt Leistungsfreigabe: BNB2× H1 stoppt am2023-10-27
wegen19,94285425 kumulierter Brutto-Kosten gegen19,80198020 Reserve trotz
+38,63514762 Fundingnetto und nur0,27569574 Costrestoration. Gutschriften
vermindern den historischen Brutto-Kostenzähler nicht. H4 reserviert alle
ursprünglichen Ranges auch für leere Slots; kleiner realisierter Verlust
blockiert deshalb weitere Einstiege (887 Cashablehnungen). Keine6%/8%-Gates.
Vor Rendite-Feintuning separates neues Forschungsprofil mit echten eigenen
Cash-/Fundingkosten und vollständiger Rangebindung für aktive/neu aufzunehmende
Baskets prüfen. Keine rückwirkende Änderung der eingefrorenen Varianten oder
Zusage verbesserter Rendite; bisherige Stufen/Manualreserve/Finanzierungs-/
Margin-/Liquidationsconstraints bleiben zu sichern.

Eigenreview, keine Agentdelegation, Dependencies, Migrationen, DB-/Public-
Änderungen, neuen Marktimporte, Holdout, private Broker oder aktive AI.
Cockpit/auth reguläres TLS/HTTPS200 nach vollständigem Lauf. IP-074/IP-078
technisch abgeschlossen; IP-069 wirtschaftliche Broker-/Kalibrierungsprüfung
offen, nächste Modellkorrektur IP-079 separat. Results:
`docs/futures-market-results-20261112.md`.

## 2026-11-12 — D-088: Nachgewiesene Basket-Budgetbremsen korrigieren

**Status: beauftragt; Implementierung geprüft, Marktvergleich läuft.** Nutzer
beanstandet die geringe Dreijahresperformance und vermutet blockierte Baskets.
IP-079 korrigiert die zwei IP-078-Nachweise in separatem
`isolated-usdt-capital-cash/2`, statt die alten Ergebnisse umzudeuten:
alle Gebühren plus max(Restoration, negatives Nettofunding,0) als eigene
Kosten; Fundingcredits bleiben isoliert und decken spätere Belastungen.
Cash muss nur aktive/beantragte vollständige Ranges sowie gestoppte Reserven
decken, keine hypothetischen unbeanspruchten Leerslots.

Eigenkapitalstaffel/Manualreserve/fester Zyklushebel und reale Margin-/
Liquidations-/Kosten-/Orderregeln bleiben verbindlich; 6%/8% Warnungen.
Originalauftrag ausdrücklich erneut abgeglichen: RSI-Rearm und 5%-Abstand
bleiben auch für reguläre Nachkäufe erhalten. Kein automatischer Kauf nur
wegen Kursrückgang; keine KI-/Live-/Holdoutaktivierung oder Kostenkalibrierung.

Vor erneutem Lauf bytegebundenes Protokollsha
1dfc67d29dcc5f89e72a610d43823b7041470810f10e3757d7fd2d135effb4fa,
identische zehn Wirtschaftsfälle/nativer Quellenbestand. 160 unterschiedliche
gezielte gepinnte Tests/101 Subtests grün, einschließlich vollständigem
neuem Marktjournalrestore. Finanzielle Ablehnungen und frische H4-Signalfilter
getrennt gezählt. Eigenreview ohne Agentdelegation; kein breiter DB-/UI-Testlauf.
Codecheckpoint4146877; PR49 noch OPEN, Korrektur wird dort ergänzt.
`docs/futures-cash-budgets.md`.

IP-079 Abschlussbeleg der technischen Korrektur: beide vollständigen nativen
2×-Jobs/Restores bestanden, H1/H4 netto+2507,71/+2410,79USDT statt
+687,70/−7,28;107/106 geschlossene Baskets, je eine Liquidation, keine
Budgethaltes/offenen Endbaskets. Reguläre Stufen107/38/16/6/2 und106/38/16/6/2;
mittlere Eigenmargin605,87/701,74USDT. Acht geprüfte Artefakthashes;
Zwischenreceiptsha9ee1731f5859ead3edbd577e6d0f519b71df002c1a3c5f468a2c8b2b93dd33a9.
All-ten-Gesamtauswertung läuft lokal unter IP-069 weiter, nicht abgeschlossen.
Kein weiterer LLM-/Agentaufruf innerhalb des Python-Datenjobs.
Nächster bereits autorisierter H1-RSI-Einstiegsvergleich IP-080; keine
Änderung der laufenden acht gebundenen Implementationsdateien bis Jobende.
`docs/futures-cash-interim-20261112.md`.

## 2026-11-12 — D-089: H1-Futuresvergleich und bestätigte eigene Abschlusskostendeckung

**Status: beauftragt, Q44 bestätigt.** PR49-Merge verifiziert:
head0cd45d5 in main0c0c7ce. Alle zehn IP-079-Jobs/Restores fertig;
666180 Commands/40 erneut geprüfte Artefakthashes, Receiptsha
979880a5b9fdcadc1a8aa8f11f23e7e1af158c86b68d4ea3d27c2b282470476e.
Neue Arbeit auf feat/m1-futures-h1-entries.

IP-080 vor Leistung eingefroren, neue H1-Signal-/Journalidentität,
gleiche Cashstaffel/H1-Schutz/2×. Native Auswertung vollständig restauriert:
+2643,89 USDT, DD17,62%,43 Abschlüsse, keine Liquidationen, Stufen43/23/15/9/7.
Receiptsha3c6fdfb5b1c5ec6129f9bc7e4c4f1368ec19761f06e0d628707f8b72f12ed130.
Handel endet bereits2023-01-16: profitabler BTC-Zyklus4 (+446,84 netto)
überschreitet Kostenreserve um2,29516530 beim vollständigen Exit und löst
globalen Halt aus. Inputkostenfold/Command17473 deckt sich mit Abschluss.

Nutzer bestätigt Q44 ausdrücklich: „Ja, nur aus dem eigenen abgeschlossenen
Basketgewinn (empfohlen)“. IP-081 separate realized-cash/3-Policy erlaubt
nur vollständigen normalen eigenen Abschlussnettogewinn≥gesamten Überhang.
Alle Gebühren/Funding weiter einmal vollständig netto; keine Zusatzgutschrift,
fremde/unrealisierte Gewinne, Teilverkäufe, Liquidationsexzeption oder
Haltlöschung. Offene Budgets, volle Kaufstaffel und manuelle Reserve bleiben.
174 unterschiedliche gezielte gepinnte Tests/103 Subtests grün,
14 neue Fälle in080/081. Neue Protocolsha
719716bcc813c1fa22de769c2b86ed43d72b4e0d29a9d133065c06cf0cbf339a
vor separatem nativen H1-/2×-Lauf eingefroren.
Nach Daemonrestart2026-11-13 tatsächliche vollständige Receipt geprüft:
64277 Commands, vier Artefakt- und acht Implementationshashes erneut geprüft.
Receiptsha893bfedeb260b9f4b44589c2719a9135e4876ceda72c87f6285a5294b0c952db.
Netto+3928,28 USDT/DD17,62%,98 Abschlüsse/keine Liquidationen,
Stufen98/48/30/16/13. Der vorherige profitable BTC-Abschluss löst keinen
Halt mehr aus. Nächster Halt2023-10-02, XRP-Zyklus21, Fundingbatch43858:
eigene offene Kosten19,94101471 überschreiten19,80198020 um0,13903451.
Dieser offene Fall ist ausdrücklich nicht in Q44 enthalten. Kein
durchgehender Dreijahreshandel. IP-082 bereitet einen separaten konkreten
Funding-/Haltedauerbudgetvorschlag vor; neue offene Limits nicht unterstellen.
Keine Agentdelegation, DB-/Credential-/Frontendwiederholungen oder
AI-/Holdout-/Live-/öffentliche Aktivierung.

IP-080/081-Checkpoint65a5513 gepusht; PR50
https://github.com/cadm-balzer/Investalo_Trading-Platform/pull/50 offen,
kein Draft, mergebar. Nutzer übernimmt Review/Merge. Öffentliche
Cockpit-/Auth-HTTPS-Abfragen beide200, laufende Container unverändert.
Zusätzliche reine read-only Protokollmounts im Prüfscript mit `bash -n`
geprüft; keine weitere wirtschaftliche Codeänderung oder breite Wiederholung.

## 2026-11-13 — D-090: Reserviertes Budget ohne zusätzlichen Fundingquotenhalt

**Status: beauftragt, Q45; Umsetzung separat vor Auswertung eingefroren.**
PR50 gemerged, head6dfde31 Vorfahr von mainbde1cee über GH/Fetch geprüft.
Nutzer verlangt, dass das fest reservierte Basketbudget keine zusätzliche
Handelsbremse erhält. Interpretation: Funding ist bereits aus eigener
isolierter Margin bezahlt; nur tatsächliche Walletgebühren/Restoration
verbrauchen die Kostenbarreserve. Neues reserved-cash/4-Profil,
keine Änderung historischer Policys1–3. Restoration hält Gebühren für
restliche reguläre Käufe/deklarierten vollständigen Ausstieg zurück.
Alle sechs Eigenkapitalbeträge bleiben identisch, keine manuelle/fremde
Reserve oder unrealisierten Gewinne als erfundene zusätzliche Cashquelle.
Echte Initialmargin, Liquidation und Gelddeckung bleiben verbindlich.
Q44 gilt weiterhin für eigenen vollständigen profitablen Normalabschluss.

183 unterschiedliche gezielte gepinnte Prüfungen/108 Subtests bestehen,
neun neue. Ein Test-Fixture erhielt höhere Fundingbelastung, um den alten
Halt tatsächlich auszulösen; nur die betroffenen zwei Markttests wiederholt.
Full-Genesis-Restore des neuen Profils synthetisch geprüft. Rootreview,
keine Delegation, breiten DB/Credential/UI-Suites oder neue Abhängigkeiten.
Protokollsha b1892df1eac4a66f157b0576b1efef7017f0e62bccc10c2bedb110441316be21
vor nativer Leistung eingefroren. Eigene acht Startimplementationshashes
in /tmp/investalo-reserved-implementation-start.json;
Job20261113-h1-reserved-cash läuft, unveränderte fünf native Coins/
Dreijahresquelle/2×/H1-Signal und Schutz. Keine aktive AI, Live, Holdout,
Reinvestition, öffentliche Profiländerung oder Migration.

Nativer Job/Vollrestore abgeschlossen und vor weiteren Implementationsänderungen
exportiert:109440 Commands, vier rehashte Artefakte und acht Start-/End-
Implementationshashes stimmen. Receiptsha
4e7d902c7127b317932c75e3b3878ffcaa3971c7863f077f477d2ca490713cec.
Netto+9579,93 USDT/DD17,62%,269 Abschlüsse/keine Liquidationen/Kontohaltes,
Stufen271/126/72/37/24. Letzter tatsächlicher Einstieg2025-07-29,
letzter Abschluss2025-07-28; zwei Endpositionen zum Markkurs, keine erzwungenen
Profitabschlüsse. Keine Budget-/Cashablehnung;29 deklarierte Initialmargin-
und32 Fillbound-Ablehnungen bleiben für separate IP-083-Diagnose.
Keine stillen Änderungen der Margin-/Preisgrenzen oder neuen Geldquellen.

## 2026-11-13 — D-092: Aktuelle Classic-Raster getrennt von Geldrundung sichern

**Status: IP-084 abgeschlossen, keine wirtschaftliche Policyänderung.**
Nutzer bestätigt PR52 gemerged; head8d71aeb ist Vorfahr von main5a89712.
Eigener Featurebranch feat/m1-futures-broker-calibration.
Ein fixer unsigned Bitget-Classic-USDT-Contract-GET;685029 Antwortbytes
lokal hashgebunden, fünf originale Objekte im Repository gesichert.
Aktuelle Mengenraster BNB.01/BTC.0001/ETH.01/SOL.1/XRP1,
öffentlicher Takertarif.0006, nicht individuelles Konto oder historische Regel.
Diese2026-Bitget-Quelle wird nicht als2022–2025-Binance-Brokerregel ausgegeben.
Receiptsha61c50ac6bc85b86ee176f1c7d926153d899f16c4b4cbeec35437a1a1a37d6e5c.

Alle51 hashgebundenen IP-083-Ablehnungszeilen statisch geprüft, keine Menge
bereits auf aktuellem Raster. Nur vorgeschlagene Menge heruntergerundet,
altes Basis-/Mark-/Preis-/Kapitalmodell unverändert. Alle19 reinen XRP-
Marginreste dadurch unter alter Formel gedeckt; Headroom.0037758872 bis
1.1089281855 USDT. Kein neuer Fill/Journalfold/PNL-Nachweis; Preisraster,
Gebührenfreeze und weitere Brokerzulassung werden nicht behauptet.
Probereceiptshad95eb94d18a46e67f67fd6e0f31de59cfd6186905715028de4be5cba64a22ab1.
Zehn Referenzmodule unverändert, neue drei Implementationshashes gebunden.

Classic-Marginguide beschreibt Long-Eröffnungsverlust bei Order>Mark.
Das bestätigt nicht den bisherigen pauschalen Mark>Maxfill-Guard.
Keine UTA-Formelübertragung, keine Ableitung von USDT-Buchungspräzision
aus Preis-/Mengenstellen und kein ungeprüftes Money-Epsilon.
Geldquantum/Rundungsrichtung, historische Tiers und Kontotarife bleiben offen.
IP-085 plant eine eigene vorab eingefrorene rastergerechte Forschungsvariante.

16 unterschiedliche fokussierte gepinnte Fälle/20 Subtests bestehen.
Der erste Netzwerksandboxversuch scheiterte ohne Receipt; ein bewusster
neuer Capture außerhalb der Sandbox erfolgreich. Erste lokale Proben
stoppten an der größeren audit-internen Dezimalpräzision. Begrenzter eigener
Auditcodec plus reale XRP-Referenz beheben dies ohne bestehenden Codec zu
ändern. Fehlordner erhalten. Eigenreview, kein Subagent/breiter unveränderter
Regressionstest/neuer Marktjob/AI-/Live-/Holdout-/Public-/DB-/Dependencywechsel.
Siehe docs/futures-broker-calibration.md.

## 2026-11-13 — D-091: Verbleibende Ablehnungen vollständig erklärt

**Status: IP-083 abgeschlossen, wirtschaftliche Regeln unverändert.**
PR51 head7c239a2 ist Vorfahr von main165c5f4; GH/Fetch verifiziert.
Eigener nur lesender Journalabgleich auf feat/m1-futures-admission-audit.
Alle109440 Commands, exakter Endreceipt,530 echte Käufe/581 Kandidaten,
vier ursprüngliche Artefakte und zehn Start-/Endimplementationshashes
bestätigt. Erfolgsreceiptsha
4e4b5bf91f13cd8771c0f18b051d28b79305a34e4e8695ea90f3d0faa8d5c86b;
Evidence198c9a3ac87b92f141b6583113731842980ade9f989a62601c86940ebb9ee305.

51 abgelehnte Versuche:22 nur Preis,19 nur Margin,zehn beide.
34 Coin-/Zyklus-/Stufenkombinationen;33 wurden später tatsächlich ausgeführt,
entsprechend50 Versuchen.530 Entrycommands gelesen,271 tatsächliche
Zyklusidentitäten gegen269 Abschlüsse/zwei Endbaskets bestätigt.
Einzige nicht später ausgeführte Stufe: XRP49/Stufe5 am2025-04-09,
nur Preisbound. Keine hypothetische Mehrgewinnrechnung.

Alle19 reinen Marginablehnungen sind XRP-Rundungsreste:
3,76911191307543E−10 bis7,376838495785480E−9 USDT, unter Quantum1E−8;
eigene Restorationkapazität7,7667–14,0104 USDT, also nicht erschöpft.
Abgerundete Restoration plus Mengenraster und exakt-dezimale Marginregel
verursachen die kleine Modellbremse. Ein weiterer XRP-Fall kombiniert
Rundungsrest und Preisbound. Die übrigen neun Marginablehnungen sind
erste Käufe mit Markpremium, höchstens0,89987382 USDT. Alle später gefüllt.
32 Preisbounds: Mark liegt0,04394–51,16403bp über Trade×1,0005.
Diese Regel ist nicht als historische Brokerablehnung belegt.
Nächster Schritt: Geldquantisierung/Broker-/Kosten-/Mengenregelkalibrierung
mit eingefrorenem Referenzanker; keine neue Kapitalquelle/Grenzaufhebung.

Neun unterschiedliche gepinnte Tests/zehn Subtests bestehen. Der erste
Abgleich wurde durch Daemonneustart unterbrochen. Der nächste bestätigte
Kette/Zähler, aber der neue Export scheiterte an flachem dict-primitive und
Text-/Bytegrenze. Explizite Dezimalstrings/UTF8-Bytes, zusätzlicher vollständiger
Exporttest und drei gezielt nachgeprüfte Fälle beheben dies. Erfolgreicher
finaler Lauf20261113-native-export-corrected; fehlgeschlagene Ordner ohne
Erfolgsreceipt erhalten. Keine breite Regression oder Marktperformance
wiederholt, kein Agent, neue Abhängigkeit/DB/Public-/AI-/Live-/Holdoutänderung.
IP-082 bleibt netto+9579,93/DD17,62% ohne Kontohalt/Liquidation.


## 2026-11-13 — D-093: Separaten aktuellen Rastervergleich vollständig auswerten

**Status: lokale Umsetzung und Forschung im fortgesetzten M1-Auftrag.**
PR53 headfa993f5 ist Vorfahr von main174ac6f; GH/Fetch verifiziert.
IP-085 auf feat/m1-futures-grid-comparison friert vor Performance das eigene
Protokollsha8f24a3f0d9a7ba0af3daf497bf5ed2925a5478db35da138ed96a2b95afe84a8d
und die aktuelle Bitget-Quelle ein. Eigene current-grid/5-Policy mit
vollständiger Genesisidentität: Menge ab-, Kaufpreis auf-, Exitpreis abrunden,
aktuelle Minima/Marketmaxima. Übergröße beim vollständigen Exit stoppt den Job.
Alle sechs Eigenkapitalbeträge/2×/RSI-Rearm/5%-Nachkäufe, eigenes Funding,
Cash-/Liquidations-/Margin-/Preisguards und Modellgebühren bleiben erhalten.
Keine Broker-USDT-Präzision oder vollständige Classic-Orderfreeze behauptet.
Alte Defaultprofildigests bleiben identisch; vier IP-082-Artefakte unverändert.

Ein nativer Job und voller Restore erfolgreich:108427 Commands/122675 IDs,
vier Artefakte/elf unveränderte Start-End-Implementationshashes. Unverändert
exportierter Erfolgsreceiptsha
727911a2f49e9814c9aa488ad365a4e451dc7ae86bd933d0d522acb9f95debfd.
Netto+9596,82 USDT/95,97%, DD18,01%,273 Abschlüsse/233 positive/40 negative,
keine Liquidationen oder Kontohaltes.275/128/72/37/24 tatsächliche Stufen;
536 Käufe und273 Exits zusätzlich direkt auf eingefrorenen Rastern geprüft.
Letzter Einstieg2025-07-29, zwei Endbaskets zum Mark bewertet.
Gegenüber IP-082 nur+16,90 Netto und+0,40 Prozentpunkte Drawdown;
29 Marginablehnungen entfallen,28 bisherige Preisguards verbleiben.
Ein ETH-Notausstieg−1243,66 netto und39 negative Schutzausstiege−443,86
sind im Nettogewinn enthalten; kein Versprechen ausschließlich positiver Exits.

13 neue/122 unterschiedliche gezielte gepinnte Fälle/88 Subtests bestehen.
Nach korrigierter expliziter Genesis-Whitelist24 betroffene Legacyfälle erneut,
Fundingfixtures um notwendige gleichzeitige Marks ergänzt; Produktionsschutz
unverändert. Zusätzlicher synthetischer Gaptest bestätigt fünf terminale
Liquidationen und vollen Restore. Kein Agent, kein breiter Suite-/Marktjobrerun.
Keine DB-/Dependency-/Public-/AI-/Live-/Holdoutänderung. Aktuelle2026-Bitget-
Raster auf2022–2025-Binance-Daten sind keine historische Brokerzulassung.
Nächster Schritt: getrennte vollständige Classic-Orderfreeze-/Margin-/
Preisguard-Kalibrierung vor weiteren Hebelvergleichen.
[Ergebnisse](../futures-current-grid-results-20261113.md).


## 2026-11-13 — D-094: Gewünschten direkten Hebelvergleich auf gleicher Modellachse priorisieren

**Status: fortgesetzter lokaler M1-Forschungsauftrag.** Nach Merge von PR54
wünscht der Nutzer Vergleiche anderer Hebel. Head0bcdcd2 ist Vorfahr von
main9999671; GH/Fetch verifiziert. IP-086 auf feat/m1-futures-grid-leverage
vergleicht feste ganze Baskethebel2×/5×/10×, ohne zugleich unbestätigte
Classic-Orderfreeze-/Margin-/Preisregeln einzuführen. Vollständige
Brokerkalibrierung bleibt separat; keine historische Brokerzulassung behauptet.

Protokollsha c2d458f9a62331e94c96865fa7bc4a78039a3996e7de89180abc716edc2a2ac3
vor jeder Performance eingefroren. Neue explizite Auswahl/Digestbindung;
originaler2×-Griddefault/Digest und bisherige Einschränkungen bleiben erhalten.
2×-IP-085-Receipt und vier Originalausgaben erneut gehasht; Wiederverwendung
statt eines erneuten nativen Baselinejobs. Nur5×/10× neue native Jobs und
vollständige Restores, eine Kohorte/ein Szenario zur Zeit. Eigenkapitalstaffel,
Kosten/Funding/Cash-/Liquidations-/Margin-/Preisguards unverändert; keine AI.
35 gezielte gepinnte Fälle/58 Subtests, sechs neue, bestehen. Zwei vollständige
synthetische Markt-/Gapfälle nach zusätzlicher Fremdgenesis-Ablehnung erneut
geprüft (vier Subtests). Elf Implementationsdateien während des nativen
Laufs eingefroren; Ergebnisse erst nach vollständigen Restores/Hashabgleich.
Keine neue DB-/Dependency-/Paper-/Public-/Live-/Holdoutaktivierung.
[Vergleichsvertrag](../futures-grid-leverage-comparison.md).


IP-086 vollständig abgeschlossen:5×96344/10×34545 Journalcommands,
insgesamt130889, acht neue Artefakte/elf unveränderte Start-End-Hashes.
Erfolgsreceipt unverändert exportiert, SHA256
`a1c7c03a0e6487f22024edf586d5a0378e88fe16beed764e4af4de1e00786dde`.
Alle252 neuen Käufe/126 normalen Exits/neun Liquidationen auf Raster und
sämtliche Kauf-/Leverageentscheidungen auf festen Szenariohebel geprüft.
2×-Referenz+9596,82/DD18,01% bleibt unverändert.
5×+6434,15/64,34%/DD29,44%,116 Abschlüsse/vier Liquidationen,
117/60/28/11/7 tatsächliche Stufen; am Ende nur BTC offen/verfügbar.
10×−1151,95/−11,52%/DD18,15%,19 Abschlüsse/fünf Liquidationen,
19/7/3/0/0 Stufen. Letzter tatsächlicher Kauf2022-10-11, letzter Slot
liquidiert2022-10-13: kein durchgehend aktiver Dreijahreshandel.
Kein globaler Kontohalt; Slots bleiben terminal ohne Recovery. Unverbrauchte
Eigenkapitalstufen bleiben erhalten, keine fiktive Verlust-/Rettungsbuchung.
Deklarierter isolierter Insurancecredit568,82/270,10 ist Modellannahme,
keine historische Brokerdeckung.105/4 Initialmarginablehnungen nach
unveränderten Regeln; Einzelursachen nicht erneut vollständig auditiert.
Feste höhere Hebel sind hier schlechter als2×; selektive AI-/Regimewirkung
unbewiesen. Separate kausale Regimekriterien und echte Recovery-/Kapitaldeckung
vor anderen Varianten, keine implizite Terminalregelaufhebung.
[Vollständige Ergebnisse](../futures-grid-leverage-results-20261113.md).


## 2026-11-13 — D-095: 3×/4× ergänzen und manuelle Liquidationsfreigabe

Nutzerauftrag: gleicher Hebelvergleich zusätzlich3×/4×; spätere AI-Range
aus Forschung ableiten, noch keine kausale AI-Wirkung. Separate Protokollachse
sha79308ab0b727f848ec1c446b096a1c501392ab8592ae6d67fbbc39a0669b760e
vor Performance.38 fokussierte gepinnte Fälle/66 Subtests bestehen.
Nur zwei neue native Jobs/volle Restores; zwölf alte Artefakte wiederverwenden.
PR55 noch offen, neuer Branch baut auf4ad9a4e auf. Keine Auto-Recovery
in den Vergleichszahlen. Q46 verlangt manuelle Wiederbelebung, Assetdetails
und sichtbaren Startseitenblocker. Verlust bleibt erhalten; eigenes volles
Neubudget und aktuelle Flat-/Order-/Buchungsreconciliation vor Freigabe,
frisches RSI/neuer fester Baskethebel danach. Runtime derzeit Spot-Paper,
Futures offline; produktive Recoveryanbindung separat. Keine DB-/Dependency-/
Live-/Public-/AI-/Holdoutaktivierung. [Vertrag](../futures-moderate-leverage.md).


IP-088 enthält einen reinen manuellen Recoverykandidaten/Receipt und neue
Startseiten-/Portfolio-Komponenten mit Default-off-BFF. Fünf gepinnte
Pythonfälle/13 Subtests, fünf Cockpitfälle und Typecheck bestehen. Atomare
Futures-Persistenz/Reconciliation/API-Anbindung noch ausstehend; kein Live-
oder öffentlicher Rollout. Verlust/alte Zyklen bleiben, frische RSI-Bestätigungen
und neue Hebelentscheidung nötig. [Recoveryvertrag](../futures-manual-recovery.md).

Originale IP-087-3×-Auswertung/Restore fertig;4× kompletter Marktinput,
Exit137 während Restore, Ursache unbestätigt. Originalverzeichnis bleibt
ohne Erfolgsreceipt. Separate nur lesende Journalmetriken/Abschlusshelper
prüfen Checkpointada2029/Quellen/Referenzen und vollständigen4×-Restore.
Synthetic normal/gap liefert exakt gleiche Finanzmetriken. Nicht gespeicherte
Admissionversuche werden ausgelassen statt als0 gemeldet; keine neue
Performancewirtschaft und kein wiederholter Marktjob.

Abschluss IP-087:209512 Commands, acht Artefakte/13 stabile Hashes,
elf native Dateien identischada2029; Quellen15/Referenzartefakte12 rehashed.
Receiptsha0b382391c2fedb92d1c32a3094992a976f049c77b5dd09d769381066d8ad1b7c.
3×+8523,18/85,23%/DD23,54%,208 Abschlüsse/zwei Liquidationen;
4×+9464,20/94,64%/DD29,65%,163 Abschlüsse/drei Liquidationen.
Kein Konto-Halt/keine Auto-Recovery, je ein BTC End-MTM. Keine aktiven Jobs.
2× bleibt beste Referenz;2× Basis und3×/4× Regimeforschung nur Empfehlung,
kein geänderter genehmigter Rahmen und keine aktive AI.
[Ergebnisse](../futures-moderate-results-20261113.md).

## 2026-11-13 — D-096: von Hebelstudien zum Futures-Paperbetrieb

Q47 verlangt einstellbare Basketanzahl/Empfehlung aus aktueller Kontogröße
und priorisiert Handelsimplementierung.2× ist die Basis; höhere stabile
Rendite durch mehr Coins bleibt unbewiesen. IP-089: eigene Paperplanung3–7,
initial5 als ungespeicherte Vorgabe, Owner/Trader, Revision/Audit atomar,
Default-off API/BFF/Portfolio. Anfänglich3–5 finanzierte Slots, Q36-Etappen
bis7 unverändert; offene Budgets nicht umverteilen oder zwangsweise schließen.
Kapazitätskern bindet freie eigene Futurescash-/Restreserve-/Mindest-Range-/
Gewinnetappen-/Kandidatenbelege. Vollrangebetrag aus bestätigter Budgetetappe
beibehalten; mehr freies Cash skaliert ihn nicht still. Mindestbeträge aufrunden.
Aktuelle Futuresruntime und Mindest-Rangeadapter fehlen: recommendation=null.
013 nur Fixture nach Rollbackvorprüfung, Entwicklung unverändert.
PR56 in Vorgängerbranch8ffafea gemerged, PR55 inzwischen in Main51c2f68;
Ancestry per GH/fetch verifiziert. Nächster IP-090 eigener Futures-Paperdienst mit
H1-RSI/fünf Käufen/manueller Reserve/H1-Schutz/Mark/Funding/Journal/Restart,
Einstellungsübernahme für neue Baskets, Cockpitstatus und Q46-Recovery.
Danach Bitget-Demo-/Orderkalibrierung, separate Echtgeld-/AI-Freigabe.
[Vertrag](../futures-paper-settings.md).

IP-089 abgeschlossen:28 neue/56 gezielte gepinnte Fälle/18 Subtests,
neun Cockpitfälle, Typecheck und Next.js16.4.5-Build grün. Echte
restricted-LOGIN-Prüfungen zeigen konkurrierende CAS-Anlage, atomaren
Auditrollback und Readback nach bereits committeter/verlorener Antwort.
013sha78f1c339f6ff8b5bf6827d7eae3d987b6ed6a8bd32b69dcfcc45a88a94753645
bleibt nur Fixture. Entwicklung/Public/Spotdienst unverändert.

## 2026-11-13 — D-097: eigener Futures-Paperkern statt weiterer Hebelstudien

PR57 in Mainf8a2217, Headc196093 per GH/fetch als Vorfahr verifiziert.
IP-090 trennt Kandidatenpool von anfänglich3–5 finanzierten Plätzen.
Alle Kandidaten können ein Signal liefern; tatsächlicher Erstkauf reserviert
dieselbe volle eigene Range. Neue Obergrenze3–7 verkleinert keine offene
Staffel und ersetzt keine Q36-Gewinnfreigabe.
H1-RSI/Rearm/fünf Käufe/H1-Schutz, 2× pro Basket, eigene Funding-IDs,
terminaler Liquidationsverlust und Kostenrestoration verwenden den geprüften
Kern. Eigene Genesis/Batches/Settings im fsync-Journal mit vollem Restore,
CAS/Clock/Writerlock und Unknown-Ack-Readback, eingespeister Worker.
Mitternacht darf die Ledgerphasen nicht umkehren; vor einer bereits
beobachteten früheren Liquidation darf ein neuer erholter Quote keinen
scheinbaren Rückgewinn erzeugen.
139 gezielte gepinnte Fälle/76 Subtests; alle20 eigenen Paperfälle nach
letzten Korrekturen erneut gepinnt. Keine Performancejobs oder Quellenimporte.
Aktueller Provider/Fundingvollständigkeit/Launcher/Archivierung,013-Adapter,
Gewinnetappen, Recovery und Cockpit bleiben offen. Keine DB-/Dependency-/
öffentliche/Livetrading-/AI-Aktivierung. [Vertrag](../futures-paper-runtime.md).

## 2026-11-14 — D-098: aktuelle native Classicquelle mit belegter Fundinggrenze

PR58 (`cd79977`) in Main `2cdb9b7`, GH/fetch-Ancestry verifiziert.
Autorisierter nächster IP-090-Zwischenstand auf feat/m1-futures-public-feed:
öffentliche Classic-V2-GETs für BNB/BTC/ETH/SOL/XRP, exakte geschlossene
H1-Trade/Markachsen und eigene native Quote-/Server-/Empfangsuhren.
Historyraten und kommende Fundingtermine bleiben getrennt.
Create-only fsync-Belege sichern sämtliche25 kanonischen Providerantworten
und den typisiert zurückgelesenen Quellenkorb vor Erfolgsreceipt.
Echte58h-Probe liefert580 Kerzen/fünf Quotes/40 Fundingereignisse/fünf
Forecasts. Receiptsha
dabfaf047fc545357e095670190c1b1df28dcb300375417639c351ee9cfebfeb.

Die Paperübergabe bindet offene Exposure an den letzten bestätigten
Quellen-Digest/Checkpoint. Classic liefert im Fundinghistoryvertrag keinen
Settlementmark: ein überschrittener voriger Forecast oder neuer nativer
Historyeintrag sperrt die Übergabe bis zur passenden Settlementbewertung.
Auch verzögerte Veröffentlichung darf keine Gebührenauslassung erzeugen.
Keine künstlichen Zeitverschiebungen oder Forecast-Abrechnung.
15 neue synthetische Fälle einschließlich Quellen-/Paperjournalrestore.
Vollständiger Fundingbetrieb/Feedcursor/Launcher/Archive,013-Adapter,
Gewinnetappen, Recovery und Cockpit bleiben IP-090. Historische Quellen
und Performanceprotokolle unverändert; keine DB-/Dependency-/Public-/Live-/
AI-Aktivierung. [Vertrag](../futures-paper-feed.md).

## 2026-11-14 — D-099: eigene RSI-/Positions-/Nachkaufanzeige

PR59 (`b6890eb`) in Main `29f6661`, GH/fetch-Ancestry verifiziert.
Q48 beauftragt eine Assetübersicht mit aktuellem RSI, offenen Positionen
und frühesten nächsten Kaufbedingungen. Eigene reine Paperprojektion,
authentifizierte scoped Lese-API mit injiziertem bestätigten Reader und
strict TS-/Dashboardanzeige umgesetzt; Übersicht/Portfolio aktualisieren15s.
Nur bestätigte geschlossene H1-RSI14-Werte/echte Fills; tickgefloorte95%
des letzten Kaufs statt Durchschnittspreis. Nächster H1-Check ist keine
Kaufprognose, Quotefrische ersetzt nicht das30s-Einstiegsfenster.
Stufe6 bleibt manuell; Kapital-/Protektion-/Liquidationssperren sichtbar.
Neun neue Domain-/vier tatsächliche PG+HTTP-/sechs Cockpitfälle;76 verschiedene
gezielte gepinnte Paper/API-Fälle, final13 neue Fälle erneut.32 Cockpitfälle
und Typecheck/gepinnter Cockpit-Build grün. Standardlauncher besitzt noch keinen State-Reader;
beide Opt-ins bleiben aus. Vollständige Funding-/Publikations-/Dienstanbindung
ist weiterhin IP-090. Keine Strategie-/DB-/Dependency-/Performance-/Public-/
Live-/AI-Aktivierung. [Vertrag](../futures-paper-assets.md).

## 2026-11-14 — D-100: native Paperfunding-Abrechnung vor Quellenfortgang

PR60 (`0bda3e4`) in Main `7cc6848`, GH/fetch-Ancestry verifiziert.
Eigener Funding-only-Journalbefehl mit injizierter exakter Settlementbewertung,
nativen Raten und getrenntem finanziellen Ereignis-/Wissenszeitpunkt.
Bis eine Stunde Publikationsverzug, ohne bereits fortgeschrittenen Zustand
zurückzudatieren; höchstens eine neue H1-Stunde. Exakte Mitternachtsbewertung
vor Tagesbasis/Funding, echte Handelsquoteuhr erhalten, keine Modellfills.
Liquidationsbedarf bleibt vor neueren erholten Quotes abzugleichen.
Gesamter bestätigter Settlementbefehl bindet die Quellenfortsetzung;
fehlende/revidierte/frühere/nächste native Abrechnung sperrt weiterhin.
Goldenreceipt sichert alte Paperidentität; Vollrestore/Unknown-fsync-Readback
und Worker mit Archivguard geprüft.18 neue/93 gezielte gepinnte Fälle/57 Subtests
grün nach Korrektur einer Forecast-Fixturefeldbezeichnung.
Classic-History hat weiterhin keinen Settlementmark; die echte unabhängige
Bewertungsquelle/-erfassung ist ausdrücklich noch offen. Kein vollständiger
laufender Fundingdienst behauptet. Cursor/Archiv/Launcher/Statepublikation/
013/Gewinnetappen/Recovery bleiben IP-090/IP-088. Keine historischen
Performance-, DB-, Dependency-, Public-, Live- oder AI-Änderungen.
[Vertrag](../futures-paper-settlement.md).

## 2026-11-14 — D-101: reale Funding-/Mark-Minutenquelle, Modellentscheidung offen

PR61 (`56c1d41`) in Main `50a1fa6`, GH/fetch-Ancestry verifiziert.
Zehn unsignierte Classic-GETs für fünf native Fundingraten und exakt passende
geschlossene Mark-Minutenkerzen. Eigener Minuten-Typ, keine historische
H1/H4-Achsenänderung. Owned0600/create-only/fsync/Readback/Roundtrip vor Receipt.
Reale16:00Z-Probe um18:38Z erfolgreich im neuen `20261114-settlement-1600-2`;
Receiptsha84dd622a8905a00351f4ac191654f0f6efdc9a916b8f51bdefe1bf7ee681a9b0.
Erster Fehlordner ohne Receipt erhalten (ResearchCandle ist nur H1/H4).
Zehn neue/103 gezielte gepinnte Fälle/82 Subtests grün.
Minute-Open ist kein bewiesener Broker-Fundingkurs. Q49 als ausdrückliche
Paper-Modellentscheidung angefragt, unbestätigt; Quelle und Probe aktivieren
keine Referenz oder Abrechnung. Aktuelle Probe überschreitet die bestehende
1h-Publicationlaggrenze und wird nicht als Papercommit verwendet.
Opt-ins/laufende Dienste/Live/AI/Performance/DB/Dependencies unverändert.
[Quellenbeleg und vorgeschlagene Referenz](../futures-settlement-source.md).

## 2026-11-14 — D-102: Q49 bestätigt, eigene Minuten-Open-Paperabrechnung

PR62 (`0f70ff6`) in Main `4b837f1`, GH/fetch-Ancestry verifiziert.
Nutzer bestätigt „Ist gemerged. Ja können wir so wie von dir vorgeschlagen
machen.“ Q49 nutzt ausschließlich den nativen Mark-Open der geschlossenen
Settlementminute als ausdrücklich deklarierte Paper-Modellreferenz.
Eigener Modelltyp/Version/Receipt und additiver Journalbefehl; volle OHLC-,
Quellenhash-, Erfassungszeit-, Policy- und native Rate/ID-Bindung.
Quellenübergabe vergleicht beide nativen Kohorten mit bestätigt eigenem
Vorgänger. Signierter isolierter Cash, gleiche Open-Mitternachtsbasis vor
Funding, echte Quoteuhr und Liquidationslatch erhalten. Keine Orders/Fills
durch Abrechnung, keine Verlängerung des30s-RSI-Fensters für60s-Minutenwissen.
Zwölf neue/115 gezielte gepinnte Fälle/96 Subtests grün: alter exakter
Goldenreceipt byte-identisch, Modellvollrestore/Fortsetzung, native Konflikte,
Unknown-fsync-Readback und Worker-Archivguards.
Quellenschema/-flags und tatsächliche archivierte Belege unverändert; kein
exakter Broker-Fundingkurs behauptet. Reale >2h-Probe bleibt nur Beleg und
überschreitet die unveränderte1h-Commitgrenze.
Cursor/Archiv/Launcher/Statepublikation/013/Gewinnetappen/IP-088-Recovery
bleiben offen. Keine laufenden/public/live/AI-Dienste, Migrationen,
Dependencies oder Performancejobs aktiviert.
[Vertrag](../futures-paper-minute-funding.md).

## 2026-11-14 — D-103: dauerhafte private Futures-Assetpublikation

PR63 (`7aeec8d`) in Main `da3c467`, GH/fetch-Ancestry verifiziert.
Eigener kompakter unveränderlicher RSI-/Positions-/Nachkauflesestand statt
Historykopie oder Journalrestore pro HTTP. Worker publiziert optional nach
bestätigtem warmup/batch/exact/minute funding und erneuter Guardprüfung.
Owned0700-Root/0600-Datei/einzelner Link/Lifetimewriterlock, create-only Temp,
File-fsync/atomic Replace/Directory-fsync/Readback, vollständiger Receipt/hash.
Normaler APIreader nur mit privatem Root und bestehendem Assetopt-in;
authentifizierte aktuelle Konto-IDs, readonly Same-UID-Mount, generische503.
Quote-/H1-Frische und RSI-Fenster/Kontosperren pro Abruf neu; Publikationszeit
macht keine Preise frisch, veraltete Positionen bleiben, unbekannter Stand null.
Unknown-write beendet Publisher/weitere Workerabrufe. Bei Neustart publizierten
Minimumreceipt im vollständigen Journalrestore belegen; Fork/Trunkierung/
fremde Genesis stoppen. Alte Journal-/HTTP-Anzeigeidentitäten erhalten.
Zehn neue Domain/Dateisystem- und drei tatsächliche PG/HTTP-Fälle;
128 gezielte gepinnte Fälle/105 Subtests grün; nach Dateirechte-/Null-Tick-
Grenzprüfung26 betroffene Fälle/14 Subtests erneut gepinnt grün.
Kein laufender Feedlauncher, keine Compose-/Public-/Live-/AI-/DB-/Dependency-/
Performanceänderung. Cursor/Archiv/Launcher/013/Kapital/Gewinnetappen/Recovery
und laufende lokale Cockpitabnahme bleiben IP-090/IP-088.
[Vertrag](../futures-paper-publication.md).

## 2026-11-14 — D-104: native Quellenarchive und journalgebundener Paperworker

PR64 (`5469400`) in Main `4a50081`, GH/fetch-Ancestry verifiziert.
Autorisierter IP-090-Zwischenstand verbindet die bisherigen unsigned Classic-
Collectors und Q49-Minutenabrechnung mit privaten vollständigen Quellenkohorten,
atomarem Quellenfortschritt im eigenen Paperjournal und Statuspublikation.
Native25-/10-GET-Antworten create-only/owned0600/fsync/readback; typed Observation
und Receipt binden URLs/Hashes/Uhren. Vor Erfolg und bei jedem Laden Original-
antworten vollständig offline mit denselben Collectors revalidieren.
2000-Kohortenlimit ohne Evidenceeviction; unbekannter Schreibausgang sperrt
weitere Abrufe derselben Archivinstanz, Teilkohorten bleiben erhalten.
Drei additive Quellenbefehle speichern Archive und Vorgänger im Journalhead;
vollständiges Replay rekonstruiert Cursor und ausstehendes Funding.
Abbruch nach Fundingcommit verlangt frische Quotes, keine doppelte native
Buchung. Unknown-journal/status und publizierter Mindestreceipt binden
Neustart/reparierten Lesestand; kein automatischer Legacyumbau.
Begrenzter expliziter Launcher braucht vorhandene vertrauenswürdige eigene
UUID-/Genesis-/Konfigurationsbindung und erzeugt weder Wallet noch Startkapital.
Unveränderte1h-Publicationlaggrenze,60s-Minutenwissen,30s-RSI-Fenster,
Liquidationslatch und offene H1-Lückenstopps. Keine Echtgeld-/Brokerorders.
Zwölf neue/140 gezielte gepinnte Fälle/109 Subtests grün einschließlich
echtem Archiv-/Journal-/Status-IO und zwei begrenzten Launcherinvokationen.
Alte gewöhnliche/exakte Journalgoldenidentitäten erhalten.
Eigene Konto-/Kapital-/Genesisbereitstellung und013-Settingsadapter folgen,
danach laufende lokale Cockpitabnahme; Q36-Gewinnetappen/IP-088-Recovery offen.
Keine laufenden Dienste/Compose/Public/Live/AI, Migrationen, Dependencies
oder historischen Performancejobs geändert oder aktiviert.
[Vertrag](../futures-paper-source-worker.md).

## 2026-11-14 — D-105: explizites eigenes Paperkapital und013-Workerkontobindung

PR65 (`a22199a`) in Main `f7fb8c6`, GH/fetch-Ancestry verifiziert.
Eigene private create-only/owned0600 SHA-Allokationsdatei erklärt vollständige
Paperconfig/Kapital sowie Tenant/Account/User/Issuer/Subject/Epoche und
administrative Autorisierungszeit. Keine API-/OIDC-Sitzung erzeugt; private
Workerdelegation muss separat vertrauenswürdig vorgegeben sein.
Vorhandenes eigenes ready/Bitget/paper/USDT-Konto und aktuelle Owner-/Trader-
Mitgliedschaft werden mit bestehendem restricted Runtime-LOGIN ausschließlich
in READ ONLY-RLS-Transaktionen gelesen. Epochwechsel, Inaktivität, Reauth,
Foreignscope oder Kontopause stoppen. Keine neuen Rollen/Grants/Nonces.
Native16–39h-Warmupauswahl hält die alte Mitternachtsgenesis und erzeugt keine
historischen Fills. Erst vollständige Quellen-/Planvalidierung, dann neues
eigenes Journal/Warmup/Publikation. Vorhandener Journal- oder Statusstand
verhindert Reinitialisierung und zweite Allokation; kein Spotcash oder
Backtestendstand als Kapitalquelle.
Additiver account_settings-Befehl übernimmt nur die wirklich gelesene
neuere013-Revision; nach Stop übersprungene Einstellungen nicht erfinden.
Rückläufe/Wertwechsel zur gleichen Revision stoppen. Recheck unmittelbar vor
Journalcommits; separat gespeicherte DB- und Dateicommits sind nicht atomar.
Offene Ranges/Staffeln/Reserve/2× erhalten; bloße Obergrenze7 finanziert nichts.
Gebundener expliziter begrenzter Launcher verbindet einmalige Allokation
mit Minimumreceipt-Vollrestore, Quellen-/Fundingcursor und Statuspublikation.
22 neue Fälle, davon13 echte Runtime-LOGIN/PG-Fälle.161 gezielte gepinnte
Fälle/114 Subtests grün; final22 neue Fälle/fünf Subtests erneut geprüft,
162 verschiedene Fälle insgesamt. Alte Goldenidentitäten erhalten.
013 bleibt nur im Fixture, Entwicklungsmigrationsmenge/laufende Dienste/
Compose/Public/Live/AI/Dependencies/Performancejobs unverändert.
Nächster Schritt: eigenes privates Laufprofil und lokale Cockpitabnahme;
kalibrierter Kapazitätsreader/Q36/IP-088 folgen. Planungs-API bleibt bis
Kapazitätsanbindung ausdrücklich runtime_ready=false/recommendation=null.
[Vertrag](../futures-paper-account-binding.md).

## D106 — Native lokale Futures-/Cockpitabnahme (2026-11-14)

PR66 (`218f36f`) ist in `main7ce1be4` enthalten; GH/Fetch/Ancestry bestätigt.
Eigenes explizites10k-USDT-/drei-Ranges-/fünf-Kandidaten-/2×-Laufprofil bindet
aktuelle originale Classic-Vertragsgrids; Gebühren, Maintenance, Geldquantum,
Slippage, Insurance und Fills bleiben erklärte Paperannahmen.
Keine Migration oder öffentliche/Live-/AI-Aktivierung.

Isolierte Fixture013/Owner-/Paperkonten und verschlüsselte synthetische
Sitzungen verbinden echte native GETs und den gebundenen CLI mit dauerhafter
Journal-/Statuspublikation, HTTPS, BFF, API, PG und tatsächlichem Next-SSR.
Wirklicher Settings-CAS5→3 mit atomarem Audit, vollständiger Neustart ohne
zweites Kapital, stale Anzeige nach31s und Kontopause vor neuen GETs/Commits
bestätigt.44 gezielte gepinnte Fälle/15 Subtests und Cockpitbuild grün.
Native43-Punkt-Abnahme, Journal2→4, keine Entries/Closures im kurzen Lauf.
Receiptsha1c5c65b52bce453ab2d767baa23a62d995f420e02889c1a71996695030f2525a.
Erster Lauf nach Workercommit am mehrdeutigen APIalias gescheitert und ohne
Erfolgsreceipt erhalten; neue unabhängige synthetische Allokation für Schlusslauf.
Keine physische Browser-/MFA-Abnahme und keine Performance-/Brokerzulassungsbehauptung.
Prüfdienste anschließend gestoppt; öffentliche Vorschau unverändert.
Kalibrierte Kontogrößenempfehlung, Q36-Gewinnetappen und IP-088-Recovery folgen.
[Abnahme](../futures-local-cockpit-acceptance.md).

## D107 — Eigene Paperkapitalempfehlung mit aktuellen Mindestorders (2026-11-14)

PR67 (`0488d14`) ist in `main9dc351e` enthalten; GH/Fetch/Ancestry bestätigt.
Der bisher fehlende Adapter nutzt eigenes bestätigtes Papercash und alle
offenen regulären/manuellen/Kosten-/Restorationreserven. Feste Rangebudgets,
bestätigte finanzierte Plätze und geeignete Kandidaten begrenzen die Empfehlung;
Obergrenze sieben erzeugt bei drei finanzierten Ranges kein weiteres Kapital.

Bestätigte native Quotekohorte wird aus dem Archiv vollständig revalidiert;
ein zusätzlicher unsigned Classic-Contracts-GET bindet aktuelle Mindestorders,
Status/2× und unveränderte eingefrorene Grids. Aktuelle sechs Stufen mit
adverser Preis-/Mengenrundung und deklariertem Geldquantum prüfen.
Beratung allein, keine neue finanzielle Handelssperre oder Brokerannahmezusage.
Zusätzlichen Rohantwort-SHA/abgeleitete Daten publizieren, keinen neuen
Originalquellenarchivbeleg behaupten. Ausfall hält die Empfehlung zurück.

Gemeinsame eigene atomare Statuspublikation/2 mit Assets/Journalreceipt;
/1 bleibt lesbar und ohne Reader der Standard. Gleiche Revision erneuert
keine Uhr und führt keinen neuen GET aus. Normaler scoped APIreader prüft
Frische, H1, aktuelle Kontopause und tatsächliche Settingsrevision pro Abruf.
Neue gespeicherte Revision bleibt pending bis zur Workerbestätigung.
Cockpit zeigt Empfehlung, finanzierte/offene Plätze, Rangebudget und
freie/reservierte Mittel sowie echte Datenzeiten.

Zehn neue Pythonfälle, davon zwei tatsächliche PG-/HTTP-Fälle;
89 fokussierte gepinnte Fälle/18 Subtests grün. Zwei neue Cockpitfälle,
alle574 Frontendtests, Typecheck und gepinnter Build grün.
Native lokale60-Punkt-Abnahme vollständig grün, drei Quellenkohorten/
Journal2→4/Empfehlung3 bei drei finanzierten Ranges und fünf geeigneten Assets.
Receiptsha5e3cb1378e4d729d40d040056936483563e7d0a5487ffbc90d634b670a7f347f,
anschließend nochmals lesend verifiziert. Null Entries/Closures im kurzen Lauf,
keine Performance-/physische Browserabnahme. Drei isolierte Prüfdienste gestoppt.
Nur privates synthetisches lokales Overlay aktiviert den optionalen Reader.
Keine laufenden öffentlichen Dienste, Finanzjournalcodecs, Migrationen,
Abhängigkeiten, historischen Performanceartefakte oder Live-/AI-Aktivierung.
Q36-Gewinnetappen und Q46/IP-088 manuelle Recovery folgen.
[Vertrag](../futures-paper-capacity.md).

## D108 — Q36 als eigene journalgebundene Futures-Paperpolicy (2026-11-14)

PR68 (`70c93cb`) ist in `main763717b` enthalten; GH/Fetch/Ancestry bestätigt.
Neue ausdrückliche profit/2-Policy behält die anfänglichen3–5 vollen Ranges,
sechs Eigenkapitalstufen/manuelle Reserve, feste2× und Q41-Futuresrisikoökonomie.
Drei zusätzliche vollständige Abschlüsse und kumulierter tatsächlich
realisierter Nettogewinn nach allen Verlusten/Kosten/Funding finanzieren je
genau eine ursprüngliche volle Range. Bereits zugeordneten Gewinn abziehen;
keine Teilverkäufe, Buchgewinne oder doppelte Cashgutschrift.

Zuerst zusätzliche Plätze bis7 bei ausreichendem Pool und UIobergrenze,
danach gleichmäßig höhere Zielbudgets neuer Ranges. Offene und gestoppte
Budgets/Staffeln erhalten ihre tatsächlichen Epochen; verschobene Erhöhungen
und Geldreste reserviert halten. Gemeinsame aktuelle H1-/Quote-/Markbewertung,
tatsächliche Equity und vollständige liquide Deckung aller verbleibenden
offenen und freien finanzierten Ranges nötig. Keine neue harte6%/8%-/
−50%-Spotprüfung, kein Risiko-/Liquidationsreset.

Additiver eigener profit_epoch-Befehl berechnet unter Journal-CAS vollständig
neu, ohne Client-Cash-/Profitbehauptungen. Immutable Finanzpräfix-/Epochenbelege
und Vollrestore erhalten einmalige Zuordnung. Boundworker prüft eigene aktuelle
Kontoberechtigung/Settings vor Commit; nur bestätigte frische Quotendurchläufe,
kein Funding-only/pending-Sourcestand. Minimumreceipt/Unknown-write-Stop/
Readback bleiben erhalten. Genesis/Allokationsdatei verbieten Gewinnimport;
alte feste Profile werden nicht automatisch konvertiert oder neu initialisiert.

Zwölf neue Fälle einschließlich tatsächlichem archiviertem Quellen-/Journal-/
Publikationsneustart und echtem restricted PG-/HTTP-Kapazitätsreader:
224 breiter gepinnter Lauf/118 Subtests sowie final37 Fälle/11 Subtests grün.
Sechs gezielte Cockpit-/SSR-Fälle und Typecheck grün; nur Budgetlabel als
Betrag für neue Ranges präzisiert, kein erneuter Frontendbuild.
Echte API empfiehlt4 bei gespeicherter Grenze7 nach bestätigter synthetischer
Gewinnetappe. Vollständige3→7-/Volumenfolge synthetisch mit echten Reducern
geprüft, keine Marktperformancebehauptung.
Native Classic-Quellen bleiben fünf Kandidaten; echte Erweiterung für6/7
folgt, kein vorgezogenes Volumen bei zu kleinem Pool.
Keine Migration/Dependencies/laufende Dienste/Marktjobs/Public/Live/AI.
[Vertrag](../futures-paper-profit-epochs.md).

## D109 — Ausdrückliches natives Sieben-Coin-Paperprofil (2026-11-14)

PR69 (`06564fa`) ist in `main9210f70` enthalten; GH/Fetch/Ancestry bestätigt.
Die bestätigten LINK/AVAX ergänzen AVAX/BNB/BTC/ETH/LINK/SOL/XRP in
Ledgerreihenfolge. Neue private Genesis/Ökonomie/3, weiterhin10k/drei
finanzierte vollständige Ranges/Limit7/feste2×/H1; Q36 finanziert weitere
Plätze und erst ab7 größere zukünftige Budgets. Alte fünf Defaults/Journale
und Forschungsidentitäten nicht konvertieren oder erneut allokieren.

35 unsigned aktuelle Markt-GETs/14 native Funding-Minuten-GETs mit eigenen
/2-Records, strikt gebundener vollständiger Kohorte und Offlineoriginalreplay.
Launcher leiten die Kohorte aus eigener vertrauenswürdiger Genesis ab;
Contractsberatung und normale scoped API zeigen tatsächlich sieben Assets,
eligible7 und Empfehlung3 bei drei finanzierten Ranges.
Sieben native Funding-IDs/full restore ohne Doppelabrechnung synthetisch
geprüft; neue volle Profilfolge3→7, danach sieben echte synthetische Abschlüsse
und Volumenerhöhung geprüft. Keine Schwellen-/Hebel-/Kaufstaffeländerung.

Sieben neue Fälle,178 gepinnte Regression/130 Subtests,43 gezielt/42 und final
alle7 neuen/7 Subtests grün. Native lokale Abnahme unter eigenem privaten
synthetischen Konto: zwei35-/ein14-GET-Archive und zwei Contracts-GETs,
Warmup22h, Fundingminute16:00Z, Journal2/full restore/status7/eligible7/funded3.
Receiptshaafdbd364c1707176efd27b2a4dc3a9b59152c6915a379a0da42eea62d91e3c68.
Keine Entries/Closures im kurzen Lauf, kein neuer Backtest oder Performancebeleg.
Kein Frontendbuild, DB-/Migrations-/Abhängigkeits-/Dienst-/Public-/Live-/AIwechsel.
Erster Elternpfad vor Erstellung wegen0700 abgelehnt, eigener privater Root
danach verwendet. Fehlende vollständige Fundingkohorte stoppt weiterhin statt
Rateslots/Zeiten zu erfinden. Nächste aktive Aufgabe IP-088 eigene manuelle
Recovery/API/Cockpit, danach getrennte Bitget-Demoausführung.
[Vertrag](../futures-seven-candidates.md).

## D110 — Eigene dauerhafte Paper-Wiederbelebung (2026-11-15)

PR70 (`7649e52`) ist in `main49f92d1` enthalten; GH/Fetch/Ancestry bestätigt.
Q46/IP-088 wird an das eigene Paperjournal gebunden: tatsächliche gebuchte
Liquidation, frische vollständige H1-/Quote-/Markevidenz, Flatposition und
vollständig cashgedecktes neues Budget. Reale finanzierte Ranges statt aller
Kandidaten reservieren; alte Nachkäufe/manuelle/Kosten-/Restorationansprüche
und aufgeschobene Gewinnvolumenerhöhungen erhalten.

Additiver manueller Journalbefehl bindet eigene Actor-/Konto-/Zyklus-/Revision-/
Statedigest-/Event-/Consentidentität. Nur Zielstop und neue RSIbestätigungen
werden zurückgesetzt; nächster Zielkostenbudgetepoch beginnt neu, alte
Kosten/Verluste bleiben im Originaljournal und Ledgernetto. Keine Cashgutschrift,
keine neuen Risikobasen, keine Quellenzeit-/Cursorverschiebung, weiterhin2×.
Volles Restore rekonstruiert die Liquidationshistorie; CAS/exklusiver Writer/
Unknown-write-Stop verhindern doppelte Freigaben.

Optionale Status/3-Publikation und create-only private Originalallocation-/
Journalregistry verbinden normalen scoped GET-/POST-APIexecutor mit bestehender
BFF/Startseiten-/Portfolioanzeige. Aktuelle restricted LOGIN/RLS-Rolle/Epoche/
ready/013 vor Append erneut prüfen. Aktiver Feedwriter wird nicht unterbrochen:
503/unbestätigt, kein Auto-Retry; vollständiger Mindestreceipt-Readback repariert
verlorene Journal-/Statusacknowledgements. Kontoeinstellungen im Übergang und
fehlende eigene Registry bleiben sichtbare Blocker. Kapazitätsberatung nach
manueller Aktion erst beim nächsten kalibrierten Feedcommit wieder bekannt.

Sieben neue Domain-/neun tatsächliche PG/API-Fälle;172 gepinnte Fälle/96 Subtests
und575 Cockpitfälle/Typecheck grün. APIimage enthält Executor und lädt Module
im isolierten Runtimecontainer. Final34 Recovery-/Asset-/Settingsfälle und
gepinntes API-/Cockpitbuild grün. Kein neuer Marktjob/Backtest, keine Migration/
Dependencies/laufenden Dienste/Public/Live/AI. Native lokale HTTPS/Cockpitabnahme
und dauerhafte Writerkoordination bleiben IP-088; danach echte Bitget-Demo-
Reconciliation/Orders. [Vertrag](../futures-manual-recovery.md).

## D111 — Cockpit-Recovery und Übergabe zwischen laufenden Zyklen (2026-11-15)

PR71 (`1fe9a3f`) ist in `main59f8359` enthalten; GH/Fetch/Ancestry bestätigt.
Der bounded eigene Launcher schließt Journal-/Publikationswriter vor jedem
Warteintervall. Der Folgezyklus liest den neuesten tatsächlichen Mindestreceipt
und restauriert vollständig, einschließlich einer zwischenzeitlich bestätigten
manuellen APIaktion. Busy-Lockacquisition verarbeitet weder Quelle noch Befehl;
Fehler nach Acquisition stoppen unverändert, kein Finanzcommand-Auto-Retry.

Veraltete Publikationsrevisionen/Digests/Quoteuhren werden vor Vollreplay
abgewiesen. Aktuelle Publikation erteilt keine Commitzulassung: Gesperrtes
Vollreplay und aktuelle Actor-/Settings-/Cashprüfung bleiben nötig.
Der tatsächliche HTTPS-Test zeigte einen5s-BFF-Timeout beim aufwendigen Restore.
Nur die manuelle Route erhält8s innerhalb der10s-Clientfrist; andere Abrufe5s.
Große Journale/unbegrenzter Betrieb brauchen gesonderte Betriebsabnahme.

Nach Serverneustart getrennte private Fixture neu vorbereitet, anschließend
42 echte HTTPS/BFF/API/PG/SSR-Prüfungen grün. Deklarierte synthetische
Preis-/Contract-/Identitätsquelle erzeugt die tatsächliche Paperliquidation;
kein nativer Markt-/Performance-/physischer Browsernachweis. Zustimmung/
Origin/CSRF/Scope/Stale/Busy/alte Revision und echte APIfreigabe im freien
Intervall geprüft. Revision12 durch Folgezyklus13 voll restauriert;
Cash/Nettoverlust/Tagesbasen/Peerbaskets/Kaufhistorie erhalten,
Ziel-RSI/neues Kostenbudget zurückgesetzt. Startseite/Portfolio entfernen
den Blocker erst nach Bestätigung.

Receipt-SHA24466bf194edb5b9758101316db63d9df1961d1e0fa2736bbf9c6456b1b2491c.
Originalallocation/Journal/Statusabruf/Receipt und finale Logs/Hashes sind
create-only persistent unter `infra/local/futures-recovery-cockpit/20261115-local`.
Temporäre Vorneustart-Fehlläufe wurden durch den Neustart gelöscht; kein
Erfolgsreceipt dafür. Vorneustart82 gepinnte Regressionen/25 Subtests,
final21 Recoveryfälle/7 Subtests erneut grün.575 Cockpitfälle/Typecheck erneut
grün, gepinntes Cockpitimage gebaut; normale APIimage-Module ohne
Netzwerk/Source-Testmount geprüft. Drei Fixturedienste gestoppt; bestehende
normale Dienste nicht ersetzt. Keine Migration/Dependency/Marktjob/Public/
Live/AI-Aktivierung. Separater Bitget-Demoabgleich/Orderjournal folgt IP-015/016.
[Abnahme und Grenzen](../futures-recovery-cockpit-acceptance.md).

## D112 — Separater Classic-Demo-Auftragsvertrag (2026-11-15)

PR72 (`b956064`) ist in `main4d3b326` enthalten; GH/Fetch/Ancestry bestätigt.
Die weitere Handelsimplementierung beginnt mit eigenem Offline-Demokern,
ohne den bisherigen read-only Realkontoadapter oder Paperjournale zu erweitern.
Kontodeklaration/Keyreferenz ersetzt keinen Demo-Key-/UID-/IP-/Rechtebeweis.
Eigener Demo Key und festes `paptrading: 1` laut offizieller Classic-Dokumentation.

USDT/isolierte Longs/fixed2×, sieben Kandidaten; One-way/Limit-IOC sind
vorgeschlagene Adaptervarianten für die spätere native Abnahme, keine
Accountmodeänderung. Exakte basecoin Größen/Grids; volles Basketbudget wird
nicht durch diesen Auftragskern umgeplant. Stabile Commandkennung plus
Payloaddigest verlangt später persistente CAS-Konfliktprüfung.

Reine Unknown-before-send/Ack/Detail/Teilfill-/Stornokandidaten und
kumulierte Positionsmengenprüfung verhindern Ack-as-fill und Blind-Resend.
Teilfill nach IOC-Storno bleibt Exposure. Kein aktueller In-memory-Zustand
ersetzt dauerhafte Outbox/Kontowriter/Crashrestore oder vollständige
Normal-/Triggerorder-/Cashreconciliation. Keine neue Recoveryzulassung.
Classic fill-history ist laut Anbieter im Demo nicht unterstützt;
gemeldete signierte Fee bleibt Quellenwert, fehlende Kosten unbekannt,
kein fiktives Fill-/Funding-/Nettoledger.

24 neue synthetische Offlinefälle plus24 unveränderte Readfälle (48) grün
auf Host Python3.14.4. Eigenreview. Kein HTTPbrokerrequest, Credentialeingang,
laufender Dienst, DB/Migration/Dependency, Frontendbuild, Backtest, Public/
Live/AI. Dauerhafte Outbox/Executionjournal und vollständiger nativer Abgleich
sind der nächste IP-015/016-Schritt. [Vertrag](../bitget-futures-demo.md).

## D113 — Eigene dauerhafte Demo-Outbox und Unknown-Restore (2026-11-15)

PR73 (`11af70a`) ist in `maineac822e` enthalten; GH/Fetch/Ancestry bestätigt.
IP-016 erhält eine eigene bounded private Outbox, ohne Paper- oder
historische Journalformate zu verändern. Ursprüngliche Kontodeklaration,
Outbox-ID, stabile Commandkennung und Intentdigest bleiben beim Vollrestore
gebunden. Gleiches Prepare ist idempotent; geänderte Payload/CAS wird abgewiesen.

Ein exklusiver Pfadwriter samt Threadlock schützt die gesamte Journal-/Receipt-
folge. Descriptorpfade/0700/0600/UID/Inode/Hardlinkkontrollen erhalten den
ursprünglichen privaten Scope. Append/fsync/readback und atomarer
Mindestreceipt müssen vor Rückgabe einer Attemptbestätigung abgeschlossen sein.
Unbekannter Diskwrite stoppt den Writer; Replay übernimmt ausschließlich
vollständig validierbare Suffixe, erneuert deren fsync und Mindestreceipt,
niemals die Versandfreigabe eines Unknown/Ack/Fillauftrags. Beschädigte Tails
werden nicht abgeschnitten. Zusätzlicher separat vertrauenswürdiger Receipt
kann gemeinsames Rollback von Journal/privatem Checkpoint aufdecken.

Der Lock gilt für einen ursprünglichen Pfad. Eine globale Brokerkontoregistry,
alle Keys/Writer und semantische Signal-/Stage-Deduplizierung sind vor echtem
Dispatch separat zu binden. Gespeichert werden nur bereits geprüfte eigene
Orderprojektionen, keine Providertexte oder behaupteten nativen HTTParchive.
Keine Terminalorder als volle Basket-/Cash-/Recoveryabrechnung behandeln.

22 neue echte lokale Filesystemfälle plus48 frühere Demo-/Readfälle (70)
grün auf Host-Python3.14.4. Tatsächlicher Kindprozessabbruch nach Attempt,
neuer Writer/Unknownrestore, konkurrierende CAS/Writer, fsync/Checkpoint-/Ack-
Readbackfehler, Teilfill/Storno, Fork/Tail/Rechte/Symlink/Hardlink geprüft.
Eigenreview; keine Brokerrequests/Keys/Finanzbuchungen/laufenden Dienste/
DB/Migration/Dependencies/Frontendbuild/Backtest/Public/Live/AI.
Vollständiger Account-/Normal-/Triggerorder-/Cash-/Kostenabgleich und
geschützte native Bindung/Transport folgen. [Vertrag](../bitget-demo-outbox.md).

## D114 — Gebundener 14-Achsen-Demoaccountcheck (2026-11-15)

PR74 (`45bf348`) ist in `main8e6a98a` enthalten; GH/Fetch/Ancestry bestätigt.
Der eigene Offline-Accountcheck erfasst Wallet, Gesamtpositionen, sieben
Konfigurationen, beide regulären Pendingstatus und drei Triggerfamilien.
Feste produktweite GETs vermeiden Symbol-/Orderfilter; bounded Pagination
verlangt exakte Cursorfolge bis zur leeren Endseite. Die dokumentierten
Defaultzeitfenster beweisen dennoch keine globale ältere Orderabdeckung.
`pending_scope_verified`, `execution_ready` und `cash_ledger_ready` bleiben false.

Der tatsächliche eigene Outboxreceipt und alle Traces werden unter einem
Lock-/Revisionstand geprüft. Eigene ursprüngliche Positions-/aktuelle
Cash-/Reserveerwartung muss separat vorliegen; keine Ableitung aus dem
aktuellen Prüfungssnapshot oder Paper. Nur tatsächliche beobachtete Mengen
fließen in die Positionsdiagnostik ein. Unklare Orders bleiben unklar,
auch bei leeren Pendinglisten. Sequential Ladder/Teilfill-Storno behalten
Exposure; gleiche Coin-Dispatchuhr und abweichende Vorpositionen bleiben
mehrdeutig. Ältere Snapshots als Journalbelege werden erkannt.

Native Available/Equity/uPnL bleiben getrennt; Equity enthält uPnL bereits.
Unknown/negative Cashwerte, Cross-/Bonus-/Mehrcoin-Collateral, falsche
Symbolmodi/Hebel, fremde Orders/Trigger und fehlende Fees werden nicht
normalisiert. Keine Orderlöschung, Budget-/Stage-/Ledger-/Recoveryaktion.
Der Prüfbericht hält ursprüngliche Responsehashes ohne raw Archiv/Providertext;
Paketscope ersetzt keine tatsächliche Transport-/UID-/Keyprovenienz.

22 neue synthetische Fälle plus70 frühere (92) grün auf Host-Python3.14.4.
Tatsächlicher privater Outboxrestore liefert denselben gebundenen Check.
Eigenreview; keine Brokerrequests/Keys/Services/DB/Migration/Dependency/
Frontendbuild/Backtest/Public/Live/AI. Native ältere Orderabdeckung und
Kontoregistry/Key-/Kosten-/Fundingprovenienz/Transport bleiben nächstes Ziel.
[Vertrag](../bitget-demo-account-check.md).


## D115 — Ursprüngliche private Demo-Kontopfadregistry (2026-11-15)

PR75 (`1825a39`) ist in `maina897926` enthalten; GH/Fetch/Ancestry bestätigt.
Die ursprüngliche Registry wird vor Outboxgenesis create-only/fsync/readback
an Broker-UID/Umgebung/Familie und vollständige eigene Binding/Box/Pfad/Inode
gebunden. Tenant/Nutzer/Credentialref sind kein separater UID-Schlüssel;
alternative Keys/Owner dürfen keine zweite eigene Allocation erzeugen.
Keine automatische Keyrotation, Adoption alter nackter Outboxen oder
Neuanlage nach fehlgeschlagener bestätigter Initialisierung.

Kataloglock serialisiert Prüfung/Claim/gebundenen Zugriff, UID-Lease schützt
die gesamte Sitzung, ursprünglicher Outboxwriter bleibt erhalten.
Originalroot/Locks/Katalog/Claim/Inode werden vor Zugriff erneut geprüft;
Identitätsdrift stoppt dauerhaft bis Close/Vollrestore. Missing Original-
Lockdateien werden nicht automatisch ersetzt; fork-geerbte Sitzung lehnt ab.
Normale Eingabe-/Owner-/CAS-Konflikte bleiben ohne Reset wiederverwendbar.
Mindestreceipt, alte Journalidentitäten und Unknown-before-send unverändert.

Der gemeinsame ursprüngliche Root und Filesystembesitzer bleiben trusted.
Andere Registry oder gemeinsames absichtliches Rollback werden nicht global
bewiesen; keine native UID/Parent/Key/IP/Rechte-Provenienz aus lokaler Deklaration.
Ein tatsächlicher Executor muss den registrierten Zugang verbindlich verwenden.
29 neue echte Filesystem-/Prozessfälle plus92 frühere (121) grün auf Host
Python3.14.4, inklusive konkurrierender Claims/two accounts/Exit23/unknown
full restore und readonly Accountcheck. Eigenreview; keine Brokerrequests/
Credentials/Services/DB/Migration/Dependency/Backtest/Public/Live/AI.
Native Demo-Provenienz/read transport und ältere Order-/Kosten-/Fundingabnahme
folgen. [Vertrag](../bitget-demo-account-registry.md).


## D116 — Getrennter gebundener Classic-Demo-Readtransport (2026-11-15)

PR76 (`0c0df27`) ist in `main5db8f43` enthalten; GH/Fetch/Ancestry bestätigt.
Feste signierte identity+14-Achsen-GETs/paptrading1 sind vom alten drei-Pfad-
Readprofil getrennt. Explicit HTTPS mit CA/Hostname/TLS, ohne Proxy/Redirect,
1MiB je Reply/1–5s Timeout; keine frei wählbaren URLs/Orders oder Retries.
RegisteredDemoOutbox prüft Originalbinding/CAS vor dem Laden von Secrets
und vor/nach jedem Request. Providerdeklaration/Revision/Provenienz/Parent/
IP/Ablaufzeit und tatsächliche Credentialtriple dürfen nicht wechseln.
Native Classic-Readidentity muss Original-UID/Parent, exakt eine Egress-IP
und bekannte Readrechte einschließlich coor+cpor zeigen; kein writable-key-
Profil oder automatische Keyrotation. Fünf-Sekunden-Cohortgrenze unverändert.
Journal-/Providerwechsel verwirft die Antwort; keine wirtschaftliche Buchung.

Private Identity/Sourcehash/Providerdeklarationsdigest bleiben im Resultat;
keine Rawreplypersistenz. Native Abnahmeflag und Accountfreigaben false.
Providerdeklaration ist keine nachgewiesene Demo-Keyerstellung: tatsächlicher
geschützter purposegebundener Provider/Keyeingabe und native Endpoint-/UID-
Quota-/Latenzabnahme folgen. Unsupported bleibt Fehler, kein Livefallback.
22 neue synthetische Provider-/Antwort-/Mock-HTTPS-Fälle plus121 frühere
(143) grün auf Host Python3.14.4, actual private RegisteredOutbox/CAS inklusive.
Eigenreview; keine nativen Brokerrequests/Credentials/Services/DB/Migration/
Dependency/Backtest/Public/Live/AI. Ältere Orderscope/Kosten/Funding und
Ordertransport bleiben offen. [Vertrag](../bitget-demo-read-transport.md).


## D117 — Getrennter verschlüsselter Demo-Providerkern (2026-11-15)

PR77 (`114e888`) ist in `main92140a2` enthalten; GH/Fetch/Ancestry bestätigt.
Nutzer bestätigt geplante eigene Keyerstellung im Bitget-Demo-Modus,
später getrennte Live-Key-/Kontoverbindung. Dashboard-Demo-Keyeingabe ist
noch nicht angebunden; für erste Readabnahme bekannte Readrechte/Server-IP.
Späteres writable Futures-Tradingprofil erhält eigene Abnahme.

Eigenes DemoSecretSpec/AEAD bindet Purpose/Modus, komplette ursprüngliche
DemoBinding, Parent/IP/Provenienz/Keyrevision in getrennten Payload-/Wrap-
Domains. Bestehendes normal real_read_only AAD/Store bleibt bytegleich;
Demo und normal Ciphertext nicht austauschbar. Eigene Seal/Open/KEK-Rewrap-
Primitive mit bestehender gepinnter AES-GCM-Dependency; kein neues Format
für geheime Klartextdateien, kein generischer Serializer.

SealedDemoReadProvider prüft Owner/Scope/Storage/festen kurzen Ablauf vor
Secretread und aktuelle trusted Spec/Berechtigung/Storage/exakten Ciphertext
vor/nach Decrypt. Fehlender/pausierter/widerrufener/geänderter/fremder Stand
liefert keinen alten Key. Provider ist kein neuer DB-/Epoch-/RLS-/Passkey-
Beweis: tatsächlicher Demo-Purpose-Reader/geschützte Einrichtung und native
Key-/Endpointabnahme folgen. Provenienz bleibt erwarteter Einrichtungsbeleg.

18 neue Realcrypto-/synthetische Readerfälle plus19 alte Store/143 Bitget:
180 Fälle/204 Subtests grün im gepinnten Testimage Python3.14.10,
cryptography50.0.2/pytest9.2.0; final18 mit default Fixtureimportpfad grün.
Eigener actual private RegisteredOutbox/15 synthetic GETs behält Revision0.
Eigenreview; keine echten Secrets/Brokerrequests/DB/Migration/Dependencies/
laufenden Services/Frontendbuild/Backtest/Public/Live/AI. Dauerhafter eigener
Demo-Purpose-/Actor-/Passkeyvertrag und Dashboard-Eingabe folgen.
[Vertrag](../bitget-demo-secret-provider.md).

## D-118 — Eigener dauerhafter Demo-Store und aktueller DB-Reader

2026-11-15: PR78/054e117 in maind03a379 per GH/Fetch/Ancestry bestätigt.
Nutzer bestätigt Fortsetzung zur eigenen Demo-Key-/Dashboardeinrichtung.
Additive014 ergänzt eigenen bitget_demo USDT-Modus und getrennte vollständige
Demo-Purpose-/Scope-/Ciphertextmetadaten mit FORCE RLS/festen Definerfunktionen,
ohne bestehende003/008/009-Normalgrants umzudeuten.

Eigener privater Store prüft tatsächlichen Credential-LOGIN/Tenant/User,
aktuelle Nutzer-/Membership-/Epoch-/Reauth-/Ready-/Zeitberechtigung.
Register/KEK-Rewrap/terminaler keyloser UUID-Widerruf verwenden CAS,
unveränderliche Originalmetadaten und atomaren append-only Audit.
Keyrevision1 bleibt fest; kein Keyersatz/Rebinding. Finaler Kontextcheck
vor Commit; unbekannter Ack liefert keinen Erfolg und keinen automatischen
Retry. Provider liest echten eigenen Snapshot über frische DB-Transaktionen
vor/nach Decrypt und folgt keinem veränderten Stand stillschweigend.

Verifizierte Sitzungsclaims, Connectionfactory und KEKs bleiben trusted
Servicegrenzen. SQL ist kein JWT-/Passkey-/Demo-Keyprovenienzbeweis.
014 nach zurückgerolltem Preflight nur Fixture angewendet;
sha4158e3232a104b3f16f61ea83f0fbe387e8bbc12021efd67cb46bb9529f7b586.
001–013/development DB unverändert, check/migrate Images gepinnt gebaut.
31 neue tatsächliche PG-/Crypto-/Providerfälle+18 alte PG/Store+180 Crypto/
Bitget=229 Fälle/204 Subtests grün; final alle31 nach UUID-Widerrufsschnittstelle
nochmals grün.
Eigenreview ohne Delegation; keine echten Keys/Requests/Services/UI/Backtests/
Public/Live/AI. Eigener Demo-Passkey-Purpose und Dashboardeingabe als Nächstes.
[Vertrag](../bitget-demo-credential-store.md).

## D-119 — Eigene dauerhafte Demo-Passkey-Zweckfreigabe

2026-11-15: PR79/959123b in main6410e89 per GH/Fetch/Ancestry bestätigt.
Nutzer beauftragt Fortsetzung zur eigenen Demo-Key-/Dashboardeinrichtung.
Additive015 ergänzt eigene Demo-Metadaten/Proofeingänge und Consentledger;
Normal007/008/009 und014 bleiben byteidentisch. Gemeinsame006-Factorregistry/
Counter-CAS und passive007/008 Clock-/Receiptfunktionen bleiben erhalten.

Demo-Audience/Kind/POST-Ziele und privater Assertiontyp sind eigenständig.
Ausgabe verlangt ausdrücklichen ziel-/body-/sessiongebundenen Consent.
Originale OIDC-Zeit wird nicht durch frische Passkey-Zeit ersetzt.
Privater Verifier prüft genaue Bodybytes vor DB-Zugriff. Consume committen,
erst danach Handle; separater finaler Lock prüft aktuelle Berechtigung,
Factorversion, Metadaten und Ablauf erneut. Unbekannter Ack liefert keinen
Erfolg oder automatischen Retry. Demo-JTI nur im eigenen Ledger eindeutig.

Der jetzige finale Check verlangt ursprüngliche Metadaten. Der geplante
014-Writer benötigt eigenen Post-Write-Completionvertrag und darf nicht
zwischen die unveränderten Locks eingeschoben werden; Normal009 nicht verwenden.
Fixture015 nach vollständig zurückgerolltem DDL-/Scope-/Claim-/ACLpreflight;
sha044e4be6b7c67c39bd6b9c175e5cc102e51efdd8cee3ef0a64bcf99710271cf8.
001–014/development DB unverändert.35 neue/199 unterschiedliche gepinnte
Fälle grün, final35 eigene+31 Store erneut. Alter014-Schematest auf konkrete
ursprüngliche Funktionen begrenzt; neue015-Funktionen separat geprüft.
Trusted Signing-/WebAuthn-/Sitzungsprovider
und privilegierter DB-Betrieb bleiben Grenzen, keine nativen Demo-Keynachweise.
Eigenreview ohne Delegation. Keine echten Keys/Requests/Services/UI/Orders/
Backtests/Public/Live/AI. Eigener Demo-Executor und geschützter Eingang folgen.
[Vertrag und Abnahme](../bitget-demo-passkey-purpose.md).

## D-120 — Eigener privater Demo-Executor und atomarer Abschluss

2026-11-15: PR80/a3dfce7 in main5b7ce1e per GH/Fetch/Ancestry bestätigt.
Nutzer beauftragt Fortsetzung. DemoPasskeyOnboarding verbindet eigene015-
Freigabe mit014-Store und additivem016-Post-Write-Completionvertrag.
Original003/008/009/014/015 bleiben unverändert.

Consume committen, erst danach vertrauenswürdigen Provisioningadapter/KEK
aufrufen. Callback bekommt ausschließlich geprüften eigenen Actor/Account/
Connection und signierten Ablauf; vollständige DemoSecretSpec/Server-IP
werden exakt geprüft. Native Demo-Key-/UID-/Parent-/IP-/Rechteprüfung bleibt
separate vertrauenswürdige Adaptergrenze, hier nur synthetisch.
Eigener Executionlock/014-AEADregister oder keyloser Widerruf/016-Completion
committen gemeinsam. Completion prüft nur erlaubte Metadatendeltas,
aktuellen Actor/Factor/Zeit und dieselbe finale Locktransaktion.
Failed-Tombstone blockiert diesen Executor; unbekannter Consume-/Finalcommit
liefert keinen Erfolg oder automatischen Commandretry. Fehleraudit best effort,
keine Überschreibung eines tatsächlich erfolgreichen unbekannten Abschlusses.
Privilegierter Betrieb und direkte014/015-Primitive bleiben vertrauenswürdig.

016 nach zurückgerolltem DDL-/Claims-/ACL-/Owner-/Searchpathpreflight nur Fixture;
sha8ad398d502a6e3aa4960904259370ebbcecfe0677044984e2e9b7c14814b0e21.
001–015/development DB unverändert, gepinnte Check-/Migrationimages gebaut.
27 neue tatsächliche PG-/Crypto-/Executorfälle+130 bisherige=157 unterschiedliche
gepinnt grün; final27 eigene+35 Demo-Purpose erneut. Unbekannte tatsächliche
Consume-/Finalcommits, Ablauf nach Write und keyloser Widerrufsrollback geprüft.
Eigenreview ohne Delegation; keine echten Keys/Brokerrequests/Services/UI/
Orders/Backtests/Public/Live/AI. Geschützter BFF-/Dashboard-Eingang,
Serverprovider und native Demo-Key-/Readabnahme folgen.
[Vertrag und Abnahme](../bitget-demo-passkey-executor.md).

## D-121 — Eigene interne Demo-Proof-/Consent-API

2026-11-15: PR81/9875525 in main7b804fd per GH/Fetch/Ancestry bestätigt.
Nutzer beauftragt Fortsetzung. Fünf eigene Default-off-POST-Routen verbinden
vertrauenswürdigen BFF mit den unveränderten015-Demoentryfunktionen.
Exakte eigene Metadaten/Receipt/register-revoke Revision1; Originalsession,
Requestnonce, aktuelle DB-Actor-/Factor-/Scope-/Zeitbindungen bleiben verbindlich.
Claim muss vor BFF-Verifikationsurteil committen; Consent und Receipt atomar,
Projektion vor Commit sowie Expiry nach ACK prüfen. Tatsächlich unbekannter
Claim-/Consentcommit liefert503 ohne Commandretry; neue Challenge bei Neustart.
Keine Keytriple/Executorsignatur/Storewrites oder universelle WebAuthnprüfung
durch API/SQL. Normaldomains/001–016 und Services unverändert.
52 neue (27 Vertrag/25 actual PG/API)+111 bisherige=163 verschiedene gepinnte
Fälle grün, final52 eigene erneut. Zwei parallele Claims mit genau einem Gewinner,
aktueller Rechteentzug, crossdomain, fehlerhafte Projektion/echter Rollback und
verlorene Commitacks geprüft; synthetische Verdicts/Keys, kein physischer Browser.
API-/Checkbuilds ohne neue Dependencies; Fixture-DDL/Entwicklungs-DB unverändert.
Eigener BFF-Verifikations-/Consent-/Signingflow/Executortransport folgen,
danach Dashboard/provider/native Demoabnahme. Keine Public/Live/AI-Aktivierung.
[Vertrag und Abnahme](../bitget-demo-passkey-api.md).

## D-122 — Eigener Demo-BFF und privater TLS-Executortransport

2026-11-15: PR82/d4081b7 in maind1aeaa8 per GH/Fetch/Ancestry bestätigt.
Nutzer beauftragt Fortsetzung. Eigene strikte TypeScript-Metadaten-/Proof-/
Receiptverträge verbinden injizierte vertrauenswürdige Serverports mit echter
P256-WebAuthnprüfung, ausdrücklichem Demo-Consent und eigenem Jose-Signer.
Originalsession, aktueller Actor/Factor/Metadatenstand, unveränderte Bodybytes
und bestätigter Claim bleiben gebunden. Opaque Callerhandles nach Dispatch
einmalig; unbekannter Erfolg erlaubt keinen automatischen Retry.
015/016 bleiben die dauerhafte Consume-/Completionautorität.

Eigener Node-mTLSclient und eigene Default-off-DemoApplication auf beiden
begrenzten Pythonlistenern verwenden ausschließlich feste Demo-Register-/
Revoke-Pfade und Revision1. Exakter konfigurierter Applicationtyp bestimmt
die Domain; fremde Pfade, Normalfreigaben und unbekannte Subclasses scheitern.
TLS/Clientleafpinning und unabhängiger ursprünglicher Kontext bleiben nötig;
ein Zertifikat ersetzt keine aktuelle Freigabe.
Normal-TS-Verträge und angewendete001–016 unverändert.

194 neue/434 unterschiedliche gepinnte Fälle und57 Subtests grün:
186 neue+175 bisherige Nodefälle, acht neue tatsächliche TLSfälle+
38 bisherige Transport-/27 tatsächliche Demo-PG-Executorfälle.
Zusätzlich111 gepinnte Offline-TS/Jose/Python-Interopprüfungen grün.
Typecheck und gepinnte Cockpit-/Credentialcheckbuilds bestanden.
Adapter bleiben injiziert; kein kombinierter laufender API/PG/BFF/Executor-
Nachweis, physischer Authenticator oder native Demo-Keyabnahme behauptet.
Eigener scoped Metadaten-/Provideradapter, geschützter Dashboard-Keyeingang
und kombinierte lokale Abnahme folgen. Keine Migration/Dependencies/
Services/echten Keys/Brokerrequests/Orders/Backtests/Public/Live/AI geändert.
[Vertrag und Abnahme](../bitget-demo-bff-flow.md).

## D-123 — Eigene sichere Demo-Metadaten und gebundener Serveradapter

2026-11-15: PR83/c8bb4a2 in maincad4e2d per GH/Fetch/Ancestry bestätigt.
Nutzer beauftragt Fortsetzung. Eigener Default-off-GET und additive017
prüfen tatsächlichen restriktiven Runtime-Actor, Owner/Trader, ursprüngliche
OIDC-Zeit/Epoch/reauth und eigenes USDT-Demokonto unter Sperren.
Nur explizite sichere Metadaten; fremde Connection nicht als freie Registrierung
darstellen, pausierte/widerrufene Verbindungen behalten. Kein privater Read,
Purpose-/Consent-/Storewrite oder neue Freigabe. Original005/015 unverändert.
Aktuelle APIassertion auch nach bestätigtem Commit prüfen; fehlende017 ohne
Fallback503. Signierte Requestnonce bleibt die gemeinsame APIautorität.

Eigener Cockpit-Serveradapter bindet getBoundSession/apiRequest an immutable
ursprüngliche Sitzung, eigenen Metadaten-/Factorparser und fünf feste DemoPOSTs.
Signingkey/privater Executor weiterhin explizit vertrauenswürdig injiziert.
54 neue/348 unterschiedliche gepinnte Fälle grün:205 Node und143 API über
Ausgangs-/gezielten Abschlusslauf, final36 betroffene Fälle. Testfixtures
für Routerinspektion/tenantbezogenen Purposecount korrigiert; bestehender
Replaytest misst erfolgreichen Finish erst nach Claimack, Uhrguard unverändert.
Typecheck/API/check/migration/Cockpitbuilds grün.

017 vollständig zurückgerollt auf DDL/Actor/ACL/Owner/Searchpath geprüft,
ausschließlich Fixture angewendet; sha
a2a0deaeace12172ef922624dbb5edc6c24e773a891e79e7e18644360b2eb5c5.
001–016/development unverändert. Getrennte tatsächliche HTTP/PG- und
Node-Portprüfungen; kein kombinierter HTTPS/BFF/API/PG/Executor-Nachweis
oder native Demo-Keybehauptung. Dashboard/private Identitätsverdrahtung und
kombinierte lokale Abnahme folgen. Keine Dependencies/normalen Services/
echten Keys/Brokerrequests/Orders/Backtests/Public/Live/AI geändert.
[Vertrag und Abnahme](../bitget-demo-metadata-provider.md).


## D-124 — Eigener geschützter Demo-Browserablauf

2026-11-15: PR84/36adb95 in main1661ca3 per GH/Fetch/Ancestry bestätigt.
Nutzer beauftragt Fortsetzung. Eigener Continuationadapter, HTTPboundary,
Browsercontroller/Formular und Next-Routen/Demoseite über bestehenden
Demo-BFF und scoped Metadatenserverports ergänzt. Nur register/revoke,
Revision1/Consent demo-credential-write/exakte eigene Pfade. Originalsession,
CSRF/Origin/OIDC/Tenant/Epoch und aktuelle Readbacks bleiben verbindlich.
Normalmodule außer Navigation unverändert; own metadata contract browser-safe.

Kapazitätsreservation vor Await, Originalbinding, einmalige Handlewechsel,
Inflightleases bis tatsächlichem Abschluss und unbekannter Abschluss ohne
Retry erhalten. Triple/Body/JWT werden nicht in Handles/Browserstorage
persistiert. Passwortfelder sofort nach Prepare/Abbruch leeren, DOM und
Controllerreferenzen freigeben; keine garantierte Heapzeroization behauptet.
Trusted Intakepolicy zwingend; jetzige Fixture ausschließlich synthetisch.
Runtimeavailability fest false, kein Flagfallback oder reale Keyeingabe.

101 neue/881 gesamte gepinnte Cockpitfälle, Typecheck/Build grün.
Zwei vollständige In-Process-Request/Responseprüfungen verbinden tatsächliche
P256-Signaturen, Demo-BFF/Consent und einen synthetischen Executordispatch;
Replay/Fremdsitzung/Abbruch/Expiry/Kapazität/SSR/Page/Routen geprüft.
001–017 immutable und Entwicklungsmigrationsset unverändert bestätigt.
Keine Migration/Dependencies/normalen Services/echten Keys/Brokerrequests/
Orders/Backtests/Public/Live/AI geändert. Kein physischer Browser oder
kombinierter laufender HTTPS/BFF/API/PG/Executor-Nachweis behauptet.
Private Identitäts-/Executor-/Provisioningverdrahtung und isolierte kombinierte
laufende Abnahme folgen, danach native Demo-Key-/Readabnahme.
[Vertrag und Abnahme](../bitget-demo-browser-flow.md).


## D-125 — Eigene private Demo-Dateiidentität und Serverfactory

2026-11-16: Nutzer beauftragt Fortsetzung nach blockierter GitHub-Mergestatus-
Anzeige. PR85-Code93134bf ist tatsächlich in maina1d7175 enthalten, per
Fetch/Ancestry/identischem Dateibaum bestätigt. PRmetadaten meldeten noch
OPEN/CONFLICTING; kein erneuter Merge oder Forcedwrite wurde ausgeführt.

Explizite eigene Linux-Identitätsfactory mit trusted Originalroot/UID/Scope/
Fingerprintspec ergänzt. Gehaltene FDs/nofollow/nlink/0700/0400/bounded Reads,
BigInt-Inodes/Nanosekunden und ursprüngliche Dateibindung bei jedem Zugriff.
Byteidentische Ersatzdateien/Root/Linkadoption oder Hotrotation werden verworfen.
Eigener32-Byte-Signingkey, erklärte Ausschlussfingerprints und tatsächliche
CA-/Client-EKU-/Keyzugehörigkeits-/Gültigkeitsprüfung. Vollständigkeit der
Ausschlussliste bleibt eine trusted Provisioningpflicht, kein eigener Beweis.

Eigener Provider liest aktuellen authentifizierten API-User unabhängig vom
JWT und bindet ihn an die Originalsession. Fester Executororigin/Account/
Revision1/Register-Revoke und unveränderte private Bodybytes; separate
Serverfactory nutzt getBoundSession/apiRequest. Kein Env-/Globalproviderfallback,
Browserruntime bleibt fest false.015/016 behalten durable Autorität.

33 neue/914 gesamte gepinnte Cockpitfälle, Typecheck/Build grün.
Tatsächliche Dateien und Loopback-mTLS, zwei vollständige Request/Response/
P256/BFF/Consent/private-Datei/mTLS/Joseprüfungen mit synthetischen API-/DB-
Receipts/Executorabschlüssen. Nicht als kombinierter laufender PG/Python-
Executornachweis oder physischer/native Demo-Keynachweis berichten.
TLS-Testcanaries sind ausdrücklich öffentlich synthetisch, nie operativ.
Keine Migration/Dependencies/normalen Dienste/echten Keys/Brokerrequests/
Orders/Backtests/Public/Live/AI geändert. Operative Installation und isolierte
kombinierte laufende API/PG/Python-Executorabnahme folgen, danach native
Demo-Key-/UID-/Readabnahme. [Vertrag](../bitget-demo-private-identity.md).

## D-126 — Gemeinsame isolierte Demo-HTTPS/API/PG/Executorabnahme

**Status: lokal umgesetzt/geprüft, 2026-11-16.** Nach bestätigtem PR86-Merge
verbindet der eigene Testpfad tatsächlichen HTTPS-BFF/P256/API/015/016/017
mit einem separat eingeschränkten Python-mTLS-Executor und AEAD-/014-Store.
Registrierung dispatcht bei zwei gleichzeitigen Handles genau einmal,
Executor-Prozessneustart und Widerruf sind geprüft. Eine absichtlich fehlende
Antwort nach erfolgreichem Commit bleibt dauerhaft `completed`/aktiv;
kein erneuter Dispatch oder falscher Failedabschluss.
Unabhängige DB-/JTI-/Original-OIDC-/Body-/xid-/Entschlüsselungsprüfung,
438 gemeinsame Prüfungen und54 gepinnte Python-Fälle/35 Unterfälle grün.
Gepackter Node-Treiber typgeprüft, Fixture001–017/Entwicklungsset unverändert.
Nur eigene One-off-Testservices ohne Hostports, frische private synthetische
Identitäten, CAS-Wiederherstellung der Test-LOGIN-Bindung und erhaltene
append-only Evidence. Sitzung/Key-/UID-/Parent-/IP-Provenienz synthetisch;
kein physischer Browser/Next-/OIDC-/nativer Demo-Nachweis.
Operative Browsersperre bleibt; native Demo-Key-/Readprovenienz und
Installation folgen vor Ordertransport.
[Prüfbeleg](../bitget-demo-local-acceptance.md).

## D-127 — Private Demo-Herkunftsfreigabe vor nativer Identitätsprüfung

**Status: lokal umgesetzt/geprüft, 2026-11-16.** Nach bestätigtem PR87-Merge
erhält der vorhandene Demo-Executor einen ausdrücklich installierbaren
Provisioningcallback. Vertrauenswürdige Einrichtung bestätigt getrennte
Demo-Keyerstellung; eigener MAC bindet Originalactor/Konto/UID/Parent/IP/
Leserechte/Frist und das vollständige Triple. Private Originaldatei wird
vor und nach einem festen signierten Demo-Identitäts-GET erneut geprüft.
Ein Ergebnis braucht exakte native Konto/IP/Rechte und echte Frische auch
nach dem letzten Guard. Keine Herkunftszertifizierung durch Header/UID,
keine Normalumdeutung, kein Retry oder Orderdispatch.
115 gepinnte Fälle/84 Unterfälle grün mit tatsächlichen privaten Dateien
und AES-GCM, synthetischen Keys/Brokerantworten. Kein aktiver Launcher,
DB-/Frontend-/Dependency-/Dienstwechsel. Native Einrichtung/Endpoint-/
Latenz-/UID-Quota-/Readabnahme und vollständige Reconciliation bleiben
Voraussetzungen vor dem Ordertransport.
[Vertrag](../bitget-demo-native-provisioning.md).

## D-128 — Einmaliger privater Demo-Keycheck vor operativer Anbindung

**Status: vorbereitet und lokal geprüft, 2026-11-16.** Nach PR88 erhält
der Operator einen eigenen expliziten TTY-Aufruf mit verdecktem Original-
getpass, striktem privatem Metadatensetup und einem festen signierten GET.
Getrenntes gepinntes Composeprofil ohne Plattform-/DB-/Cookie-/KEK-Mounts,
Ports oder Logging. Directorylock, Originaldateiguards und create-only
private Digests/Zeiten statt Credentialpersistenz oder öffentlicher Daten.
Die MAC-Herkunftsfreigabe bleibt flüchtig; Ergebnisbeleg ist keine neue
Plattformberechtigung, Handelsautorität oder zertifizierte Demo-Herkunft.
20 neue/135 gepinnte Fälle/84 Unterfälle, einschließlich echtem Linux-PTY-
Kindprozess und originaler Echoabschaltung, grün. Transport synthetisch;
noch keine reale Keyaufnahme/native Bitget-Abnahme. Echte private
Metadaten-/Keyvorbereitung folgt vor vollständiger Account-/Order-/
Kosten-/Latenz-/UID-Quotaabnahme und operativer Verdrahtung.
[Bedienung](../bitget-demo-private-probe.md).
