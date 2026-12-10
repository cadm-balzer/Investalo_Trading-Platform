# Technische Fallstricke

- Bitget setzt den Positionsmodus produktweit. Der Wechsel von Hedge zu
  One-Way betrifft auch manuelle USDT-M-Trades. Eine Momentaufnahme ohne
  Positionen und Orders dient zur Abnahme. Vor einer freigegebenen
  Einstellung erneut aktuelle Brokerbelege einlesen.

- Im gemeinsamen Bitget-Futures-Konto beeinflussen eigene Orders und
  Positionen die verfügbare Margin. Ein Kontrakt kann zudem manuelle und
  automatische Mengen in derselben Brokerposition enthalten. Der spätere
  Live-Worker muss vor Eröffnung beide Arten fremder Aktivität prüfen und
  bei Bestandsabweichungen anhalten. [Kapitalregeln](../bitget-live-read.md).

- Beim Paper-Rollout zuerst das Cockpit aktualisieren. Es versteht das alte
  und das neue API-Format und filtert Legacy-Paperdaten. Bei einem Rückfall
  die API zuerst zurücksetzen. [Compose-Abfolge](../../infra/README.md).

- Authelia kann neue Identitäten in einer atomar ersetzten JSON-Datei
  nachladen. Den umgebenden Ordner einbinden, damit der Dienst neue Inodes
  sieht. OIDC-Bindung erst nach MFA mit `iss` und `sub` speichern.
  Der bestehende Cockpit-Mailversand und der Authelia-Notifier haben getrennte
  Konfigurationen. [Benutzerverwaltung](../user-management.md).

- Native Positionsdurchschnitte können über mehrere Teilfüllungen mehr
  als eine berichtete Dezimalstelle vom exakten Quote-VWAP abweichen.
  LINK-Kauf3 verursachte nur0,000000000432USDT Gesamtabweichung, blieb
  aber vor Funding/Kartenprojektion hängen. Ein gemeinsamer Vergleich
  erhält die native Einheit, begrenzt zusätzliche Drift durch die schon
  vorhandenen vier Geldquanten und immer durch einen Preistick.
  Entry, Baseline, Funding, Exit und Stop müssen denselben Vertrag nutzen;
  exakten Ledger-VWAP niemals durch den gerundeten Brokerwert ersetzen.
  [Beleg und Regressionen](../bitget-demo-native-rounding.md).

- Interne gewichtete Positionsdurchschnitte können nach exakten nativen
  Teilkäufen mehr Nachkommastellen als HTTP-Eingabezahlen enthalten.
  Nicht den nativen Wirevalidator auf interne Eigenpositionsbelege
  anwenden: LINK blockierte dadurch den gesamten Margin-Vorherabgleich
  vor neuen Käufen. Eigener begrenzter interner Vertrag, keine Rundung des
  Ledgers und keine Lockerung nativer Preis-/Mengenparameter.
  Ein späterer `waiting_for_h1_signal`-Status schließt einen vorherigen
  Fehler innerhalb des30-Sekunden-Versandfensters nicht aus.
  [Abnahme](../bitget-demo-owned-average.md).

- Native isolierte Fundingabzüge müssen in Kaufzulassung und Fillprüfung
  gleich behandelt werden. Die vorhandene native Eigenkapitalbasis im
  Fillpfad allein genügte nicht: XRP wurde schon vor Versand abgelehnt,
  weil die Zulassung bezahltes Funding als fehlendes Erstkapital ansah.
  Tatsächlich gebundene Kaufmargin prüfen; Funding weiter vollständig in
  realer isolierter Balance, Kosten, Equity und Liquidationsprüfung lassen.
  Kein Nachschuss oder Löschen eines echten Halts. Forschung behält ihren
  bisherigen Vertrag. [Beleg](../bitget-demo-owned-average.md).

- Dockerstatus `running` bedeutet noch keinen gebundenen mTLS-Listener.
  Nach Executor-Recreation vor dem tatsächlichen negativen mTLS-Probe
  begrenzt die Listenerbereitschaft abwarten; temporäres ECONNREFUSED ist
  kein Beleg für einen Authfehler. Dabei keine Brokeranfrage wiederholen.

- Ein Orderconsent-Marker wird vor AEAD/POST create-only angelegt.
  Auch bei fsync-/Readbackfehler, Ablauf oder unvollständiger Datei nach
  Prozessabbruch nicht löschen und dieselbe Freigabe nicht neu ausstellen.
  Private Datei und Root synchronisieren, Originalinode separat nachlesen.
  Ein internes Approvalobjekt ersetzt keinen tatsächlichen Consentissuer.

- `None != Decimal(0)` ist wahr, beweist aber keine belegte Margin.
  Unbekannte Coupon-/Grantwerte oder fehlenden Assetmodus als unbekannt
  melden; bekannte Nichtnullwerte/Union gesondert als Abweichung.

- Native Demo-Pendinglisten liefern bei leerem Bestand tatsächlich
  `entrustedList:null,endId:null`. Startupadapter akzeptiert ausschließlich
  diese exakte zweifeldrige Variante als leere Abschlussseite; Originalclock
  erhalten, fehlende Felder/Zusatzfelder/ein echter Cursor weiterhin ablehnen.
  Alte strikte Read-/Cursorverträge nicht pauschal lockern.

- Die Startprüfung mit15 seriellen nativen GETs passt praktisch nicht in5s:
  tatsächlich5265ms schon nach10 erfolgreichen Anfragen. Unabhängige
  Konfigurationen/Familien begrenzt überlappen, Starts trotzdem pacing-
  geschützt und Actor/Storage nach jeder Wartezeit frisch prüfen. Cursorseiten
  derselben Familie nicht parallelisieren. Worker vor UID-Lockfreigabe joinen;
  bei Fehlern keine Teilfreigabe. [Fix](../bitget-demo-startup-check.md).
  Getrennte `pool.map`-Gruppen erzeugen eine weitere Wartebarriere;
  zwölf unabhängige Jobs durchgehend zulassen, Ergebnisse stabil projizieren.

- Native Demo-Kontrakte können `maxOrderQty=""` liefern. Eine öffentliche
  Testvorschau darf daraus keine native Höchstmenge erfinden und benötigt
  einen eigenen unvollständigen Previewrastertyp. Ein Order-ACK ist kein Fill;
  `cTime` muss außerdem nach dem tatsächlichen Dispatchmarker liegen.
- Docker-Unittests mit Kindprozess-Imports brauchen die originale relative
  Struktur `/app/tests/bitget` und `/app/integrations/bitget/src`, nicht
  verkürzte `/checks`-Mounts. [Beleg](../bitget-demo-order-dispatch.md).

- Classic-Auftragslisten dokumentieren drei Monate als maximales/default
  Fenster. Leere Abschlussseite nach `endId`-Pagination beweist keine
  Abdeckung älterer offener Aufträge. `isolatedLongLever` ist laut Typ String,
  im aktuellen offiziellen Beispiel Integer; beide exakt unterstützen,
  Booleans/Floats ablehnen. Mehr GETs erfordern trotzdem aktuelle Credentials,
  Quotaabstand und die ursprüngliche 5s-Kohorte. Bericht ohne Abweichungen
  erteilt keine Orderfreigabe. [Beleg](../bitget-demo-startup-check.md).

- SMTP-Bootstrap darf Mailbestätigung nicht aus einem Chat-Ja oder erfolgreichen
  SMTP-Login ableiten. Erst der tatsächliche Code erzeugt Evidence für das
  Ticket. Der erste freigegebene Provider ist fest gebunden, damit ein anderer
  Admin-SMTP-Server keinen selbst abgefangenen Code als Mailboxbesitz ausgibt.
  Rootissuer bleibt explizit freigabepflichtig, ohne automatischen Retry.

- Operativer Demo-LOGIN braucht eine eigene exakte SCRAM/TLS-HBA-Regel auf
  `investalo`; die vorhandene Credentials-Gruppenregel gilt nur für die Fixture.
  `API_PASSKEY_ORIGIN` explizit setzen, sonst verweigert der Purpose-Prüfer die
  Freigabe. Beim Publicrollout bestehenden Paper-Overlay/Envfile beibehalten.
- FastAPI kapselt inkludierte Routen als `_IncludedRouter`; ein flaches
  `app.routes`-Pathset liefert keinen zuverlässigen Aktivierungsnachweis.
  Tatsächliche HTTPS-Endpunkte statt dieser internen Aufzählung prüfen.

- Der mTLS-Peerpin ist SHA256 des DER-Zertifikats; der private Node-Dateipin
  dagegen SHA256 der ursprünglichen PEM-Datei. Nicht vertauschen. Demo-IP-
  Bindung ist laut Nutzer nicht einrichtbar: nur ausdrücklich installierte
  operative Variante mit fehlender/leerer Whitelist zulassen, nie im strengen
  alten Readprofil umgehen oder als verifizierte IP-Bindung verbuchen.
- Next-Routen müssen denselben prozessweiten Demo-Ablaufstore nutzen.
  Asynchrone Provider erst beim tatsächlichen Aufruf laden, damit fehlgeschlagene
  Konfigurationsprüfungen keinen unbeobachteten Promise-Reject hinterlassen.

- Read- und Trading-Abnahme temporär binden denselben Fixture-LOGIN. Trotz
  eigener Runtime-/Netz-/Root-/Schema-Domains denselben Fixturelock benutzen;
  keine weiteren Credentials-Fixturetests parallel starten. Neue Trading-
  Secretspec verlangt tatsächliche kanonische Rechte auch beim unabhängigen
  Entschlüsseln; alte Read-AAD nicht verwenden oder umetikettieren.

- Handels-BFF-Readback nach Registrierung ergänzt native Rechte; nach Widerruf
  muss die ursprüngliche Liste exakt bleiben. Parse und WeakMaps aus dem alten
  Read-Flow nicht für neue Consenttypen benutzen. Eigene Prefixe auch beim
  privaten HTTP-Applicationtyp und Identityschema erzwingen; Requestfelder
  dürfen keine Normal-/Read-/Trading-Domain auswählen.

- Handelsmetadaten haben acht Felder inklusive `key_authorities`. Fehlende
  Connection verlangt null-Rechte; vorhandene Connection verlangt exakt
  sortierte/verschiedene018-Rechte. Alte siebenfeldrige Read-Projektion nicht
  lockern oder wiederverwenden. Rechtecopy getrennt veröffentlichen, damit
  Responseänderungen keinen Alias in den geprüften Snapshot erzeugen.

- Handelsregistrierung wechselt auch `key_authorities` von null zu den nativ
  bestätigten erlaubten Rechten. Der Post-Write-Abschluss muss diese erlaubte
  Änderung ausdrücklich berücksichtigen; beim Widerruf bleibt die genaue
  ursprüngliche Liste unverändert. Ungeprüftes Metadatenrelabelling oder
  Importieren alter Read-Consent-/Assertiontypen ist keine Handelsfreigabe.

- Profilübergreifende Demo-UID-/Kontoslots müssen in einer gemeinsamen
  unveränderlichen Registry bleiben. Alte Owned-/Passkey-/Viewhelper müssen
  fremde Profile abweisen, statt neue Ciphertexts freizugeben oder falsche
  freie Slots auszugeben. Neue Tabellenfelder sind vom generischen
  Immutable-Rowguard automatisch eingeschlossen.
- PL/pgSQL-Recordvariable und SQL-Tabellenalias verschieden benennen:
  `DECLARE p record` plus `FROM pg_proc p` kann vor Zuweisung55000 auslösen.
  SQLSTATE genügt als Diagnose; private Statement-/Rowdetails nicht ausgeben.

- Classic Read-Write für Futures/Spot meldet coow/cpow/stow; native Replies
  müssen nicht zusätzlich coor/cpor/stor enthalten. Bekannte Lesecodes dürfen
  vorhanden sein. Niemals die Liste auf Lesecodes umschreiben, um den alten
  Parser/Store zu passieren; eigenes Profil/Purpose/MAC-/AEAD-Domain verwenden.
  Ein geteiltes festes GET ist keine Freigabe für POST oder Spotstrategie.

- Operator-Probe: `getpass`-Warnung als Fehler behandeln, sonst kann eine
  sichtbare Fallbackeingabe entstehen. Alle drei Streams als TTY verlangen;
  tatsächliche Echoabschaltung mit frischem Pythonprozess am Linux-PTY prüfen.
  Dockerlogging aus, Keys nie als Argument/Env/Datei. Ein unbekannter fsync-
  Ausgang kann einen Ergebnisbeleg hinterlassen: keine automatische
  Autorität daraus ableiten und keinen Netzwerkaufruf wiederholen.

- Demo-Provisioning: `paptrading:1` plus passende UID beweisen nicht die
  Erstellung im Demo-Modus. Private Betreiberattestation separat halten,
  vollständiges Triple und Metadaten nur mit eigenem MAC-Schlüssel binden.
  Native Frische nach dem letzten File-/Keyguard erneut prüfen; dessen IO
  darf eine anfangs noch frische Antwort nicht nachträglich legitimieren.
  KEKRing erwartet den bestehenden Tuplevertrag, keine Dict-Testfixture.
  Gemeinsame UID-Quota und tatsächliche Endpointunterstützung bleiben
  native Betriebsabnahme, nicht aus synthetischen Replies ableiten.

- Gemeinsame Demo-Abnahme: Testkonten ausdrücklich `ready` anlegen.
  Kurzlebige Test-CA/-Leaves brauchen KeyUsage und SKI/AKI für die strenge
  Python-TLSprüfung. HTTPclient sendet auch für GET eindeutig Content-Length0;
  Credentialcommands werden niemals bei einem Timeout wiederholt.
  `open_demo_secret` liefert bereits `Credentials`, keinen zweiten zu
  decodierenden `SecretPayload`. Normal-/Demo-Zwecktabellen haben keinen
  eigenen tenant_id: für Kontrollen über007-Proof joinen.
  Eigene Fixtureläufe serialisieren; Test-LOGIN-Bindung per CAS wiederherstellen.
  Absichtlich fehlende Antwort erst nach bestätigtem Executorabschluss
  auslösen; abgeschlossene016-Zeile nicht in `failed` umschreiben.
  [Gemeinsame Abnahme](../bitget-demo-local-acceptance.md).

- Private Demo-Identität benötigt explizite vertrauenswürdige Spec und
  Originaldateien0400/Root0700; keine Umgebungsvariable installiert sie.
  `/proc/self/fd` ist nur Linux-FD-Anker, jede echte Pfadkomponente nofollow/
  lstat prüfen. Inodes/Zeiten als BigInt/Nanosekunden lesen; byteidentische
  Ersatzdateien nicht adoptieren. Aktuelle User-ID unabhängig aus APIkontext,
  niemals JWT ableiten. Ausschlussfingerprints benötigen vollständige
  vertrauenswürdige Provisioningdeklaration. Tatsächliches Node-mTLS beweist
  noch keinen laufenden PG/Python-Executor oder native Demo-Keyherkunft.
  Öffentliche TLS-Testcanaries niemals operativ installieren.
  [Vertrag](../bitget-demo-private-identity.md).

- Demo-Browserruntime bleibt fest `false`; APIflags installieren keine
  Signing-/TLS-/Provisioningidentität. Eigene Pfade, Revision1 und
  `demo-credential-write` strikt erhalten. Continuationkapazität vor Await
  reservieren; Inflightplätze nicht bei Expiry freigeben. Fremde Sitzung
  darf Originalhandle nicht verbrauchen; eigener Dispatch verbraucht vorher.
  Nach ungewissem Execute keine Wiederholung. Browsercontracts dürfen keine
  Node-/Sessioncryptomodule importieren. In-Process-P256/SSR ist keine
  kombinierte laufende oder physische Browserabnahme.
  [Vertrag](../bitget-demo-browser-flow.md).

- Eigener Demo-Metadaten-GET benötigt `API_DEMO_CREDENTIAL_METADATA=1`;
  Proofflag/Normalmetadata reichen nicht.017 selektiert ausschließlich sichere
  Felder und prüft echte aktuelle Runtime-/Actor-/Owner-/Epoch-/OIDCbindungen.
  Signing-/Executoridentität bleibt explizites vertrauenswürdiges Serversetup,
  kein Browser-/Flag-Fallback. FastAPI inkludiert Router nicht als flache
  App-Routenliste: Endpointunit über den Router, Aktivierung über echtes HTTP
  prüfen. Simuliertes `checked_at` für erfolgreichen Finish nach committed
  Claim erfassen; früherer Fixturezeitpunkt scheitert an einer Sekundengrenze.
  [Vertrag](../bitget-demo-metadata-provider.md).

- Demo-BFF braucht eigene Metadata-/Proof-/Receiptparser; der Normalparser
  akzeptiert `bitget_demo` nicht. Gemeinsame Session-/Factorhelper sind passiv.
  Im TLSlistener wählt ausschließlich der exakte konfigurierte Applicationtyp
  die feste Pfaddomain. Keine requestgewählte Variante oder Domainkonversion.
  Keyrevision1 ist auch beim Transportresultat verbindlich; eigene Consentart
  `demo-credential-write` und eigenes Audience/Kind/HTTP-Ziel beibehalten.
  mTLS allein beweist weder durable Consent noch Demo-Keyherkunft.
  [Vertrag](../bitget-demo-bff-flow.md).

- Eigene Demo-Proof-/Consent-API ist ausschließlich über
  `API_DEMO_PASSKEY_AUTHORIZATIONS=1` registriert. Das Normalflag genügt nicht.
  Neue Freigabe nach geänderten Kontometadaten benötigt eine neue Challenge:
  bestehende006/007-Registry und RP/Challenge-Uniqueness bleiben geteilt.
  Ein503 nach echtem Claim-/Consentcommit ist keine Retryfreigabe. BFF darf
  unbekannte Bestätigungen nicht als Grant/Consent oder erneuten Claim behandeln.
  [Vertrag](../bitget-demo-passkey-api.md).

Stand 2026-11-15. Befunde sind dokumentiert, nicht automatisch im Altsystem behoben.

- **Recovery ist kein Refund und kein neuer Quote:** vollständiges neues
  eigenes Budget einschließlich anderer finanzierter Ranges/alter Nachkäufe/
  manuellem Puffer prüfen. Nur das Kostenbudget des nächsten Zielbaskets
  neu beginnen; alte Gebühren und Verluste bleiben gebucht. Quote-/Quellenbasis
  und Archivcursor beim manuellen Commit behalten, sonst scheitert der
  nächste native Quellenübergang. Vollrestore rekonstruiert alte Liquidationen.
  Aktiver Feedwriter wird nicht für eine APIaktion gestoppt:503/Readback,
  keine automatische Wiederholung. Zwei echte DBreads unterscheiden sich
  regelmäßig nur in observed_at; aktuelle Settings/Berechtigung vergleichen,
  ohne ihre echte fortschreitende Erfassungsuhr als Änderung auszulegen.

- **Sieben Quellenkandidaten sind keine sieben finanzierten Ranges:** Neue
  explizite AVAX/BNB/BTC/ETH/LINK/SOL/XRP-Genesis startet mit drei vollen Ranges.
  Poolreihenfolge wie Ledger alphabetisch, eigener Quellendigest /2; alte
  Fünf-Coin-Journale nicht umdeuten. Funding benötigt vollständig native
  Raten/Minuten; bei wechselnden Terminen stoppen statt Rateslots erfinden.

- **Aktueller RSI ist keine Kaufzusage:** Ein frischer Quote verlängert nicht
  das30s-Einstiegsfenster des geschlossenen H1-Signals. Eigene Assetanzeige
  trennt Datenfrische, nächsten H1-Check und konkrete RSI-/Preisbedingungen.
  Nachkaufgrenze vom letzten tatsächlichen Fill, am Tick abgerundet; niemals
  vom Durchschnittseinstieg. Fehlender Runtime-Reader bedeutet unbekannte
  Positionen, nicht bestätigte Nullpositionen.

- **Classic-Fundinghistorie hat keinen Settlement-Markpreis:** Rate/native Zeit
  und aktueller Forecast reichen nicht für eine exakte Fundingbewertung.
  Mit offenem Kapital den vorigen bestätigten Forecast behalten; beim
  überschrittenen Termin auch ohne publizierten Historyeintrag stoppen.
  Keine Rate weglassen oder späteren Mark mit früherem Timestamp versehen.
  Neuer Quellenadapter sperrt diese Grenze bis zur eigenen Reconciliation.
- **Falsche Großschreibung kann stille Tradepreise erzeugen:** Die aktuelle
  native Probe mit `candles?kLineType=MARK` lieferte Trade-OHLC; dokumentiert
  sind `market/mark/index`. Der neue Collector verwendet den separaten
  `history-mark-candles`-Endpunkt. Quote-`ts` kann wenige Millisekunden nach
  `requestTime` liegen; eigene native Uhren und Empfangszeit behalten.

- **Terminale Slots begrenzen die Aussage eines Hebelvergleichs:** IP-08610×
  verliert alle fünf Slots bis2022-10-13; danach flache Equity trotz komplett
  verarbeiteter Dreijahresquelle.18,15% Drawdown ist keine fortlaufende
  Risikobestätigung. Nicht verbrauchtes Stufenkapital bleibt im Konto, aber
  IP-088 Prüf-/UI-Kern existiert; dauerhafte Runtime-Recovery/Reconciliation
  ist weiterhin nicht angeschlossen. Neukapitaldeckung bleibt zwingend.
  Keine stille Slotlöschung oder hypothetische spätere Rettungskäufe.

- **Rastervergleich braucht adverse Preise und vollständige Genesis:** Käufe
  zum nächsten Tick auf-, Verkäufe abrunden; sonst erzeugt die Quantisierung
  günstige Fakefills. Nur die Menge wird im Eigenkapital-/Nominalrahmen
  abgerundet. Übersteigt der volle Exit das deklarierte Marketmaximum,
  stoppt der Full-Fill-Forschungsjob statt unbekannte Splitorders zu erfinden.
  Neue Grid-Policy im Kapitalstart, Signalprofil und Journaldecoder explizit
  zulassen; alle Raster-/Quellendetails müssen im Genesisdigest stehen.
- **Classic-Vertragsraster ist keine Geldpräzision:** `sizeMultiplier` und
  `volumePlace` betreffen Mengen; `priceEndStep ×10^−pricePlace` den Preistick.
  Aktuell XRP1/SOL.1 statt Forschungsraster1E−8. USDT-Margin-/Fee-/Funding-
  Rundung daraus nicht ableiten. Classic-Long-Eröffnungsverlust hat
  Order>Mark als Vorzeichen; UTA-Formeln und aktuelle2026-Bitget-Metadaten
  sind keine historischen2022–2025-Binance-Zulassungsregeln.
- **Auditmargin braucht eigene begrenzte Dezimalpräzision:** IP-083-Derivate
  behalten mehr Stellen als der API-Preiscodec. Eigener nur lesender
  Auditcodec; den allgemeinen Preisparser deshalb nicht lockern.
  Rasterfloor kann Nanoreste decken, beweist keine Ausführung/Mehrperformance.
- **Authelia/TLS:** Sessiondomain weder localhost noch reine IP.
  Private Domainauflösung, Browserhostname und TLS müssen zusammenpassen;
  interne CA auch in den OIDC-beteiligten Containern vertrauen.
- **Notifier/Recovery:** File-Notifier nur Tests, SMTP mit TLS für echte Nutzer.
  Elevation verlangt zweiten Faktor nicht per Default; ausdrücklich absichern.
- **IdP-Migrationen:** Authelia braucht eigene begrenzte DDL-Rechte für automatische
  Migrationen. Keine Übertragung dieser Ausnahme auf Trading-Runtime.
- **Compose-Secrets:** Dateimounts sind kein verschlüsselter Tresor.
- **IdP-Neustart:** Memorysessions verschwinden, BFF-/Tokens werden dadurch nicht
  automatisch widerrufen.
- **E-Mail-Recovery:** Gewünschte Mail-only-Identitätsprüfung hängt am Schutz
  des Postfachs. Strenge normale Elevation bedeutet keinen fertigen Mail-only-
  Selbstservice; administrativer Reset und anschließende MFA sind gesondert.
- **Authelia-Logout:** RP-/Front-/Backchannel-Logout laut aktueller Tabelle
  nicht unterstützt. BFF-Authentifizierungsgeneration, Streams, Tokenrevocation
  und IdP-Sessions ausdrücklich behandeln; Codewiderruf beendet keine Elevation.
- **SMTP-Startupcheck:** Kein Nachrichtenversand und kein Zustellungsnachweis.
- **Privatpilot:** Privater Nutzerkreis kann einen öffentlichen zentralen
  HTTPS-Einstieg haben. Nicht mit öffentlicher Registrierung gleichsetzen.

- **Identitybedarf:** Ein großer IdP kann allein den 2-GB-Host beanspruchen.
  Auch leichtes Authelia benötigt zusätzliche Argon2-Ressourcen pro Login.
- **Authelia-Passkeys:** Stabile Zwei-Faktor-Policy wählen; experimentelle
  Interpretation von User Verification nicht als belegte MFA voraussetzen.
- **Cloud-Free-Recovery:** ZITADELs eingebauter SMTP ist nur Evaluation.
  Produktiven Mailweg und Datenverarbeitung vor Auswahl klären.
- **Docker/Firewall:** Veröffentlichte Ports können UFW umgehen. Interne Dienste
  nicht öffentlich publishen, externen Zugang nachweisen.

- **Git-ignore wirkt nicht auf getrackte Dateien.** `secrets/secrets.keys` war
  bereits versioniert. Indexentfernung schützt neue Snapshots, keine alten Commits.
  Kein Secret-Diff ausgeben; Rotation und Historybereinigung separat behandeln.
- **Sandbox und Git:** Projektdateien sind schreibbar, `.git` ist geschützt.
  Bei Gitmutation Tooleskalation nutzen; nicht die Berechtigungsgrenze umgehen.
- **Legacy-RiskGuard:** `max(configured_risk, 1.0)` lässt Risiken über kleineren
  konfigurierten Grenzen zu. Kein pauschales Übernehmen; Nachweis im neuen Kern.
- **Backtestkosten:** Nachträglicher Gebührenabzug auf unveränderten Fills ist
  nicht dasselbe wie Ausführung mit Kosten/Margin. Swap/Slippage und Brokerlots
  fehlen in geprüften Referenzteilen.
- **Multi-Timeframe-Kausalität:** Legacy Trend/Pullback verschiebt H1 um −1 Stunde,
  die EA liefert Bar-Startzeiten. Möglicher Look-ahead; mit abgeschnittenen
  Zukunftsbars und expliziter Open-/Close-Timestampsemantik verifizieren.
- **Gold-CBS ist nicht Trend/Pullback.** Bildvarianten sind nicht als CBS-Plugin
  implementiert; im Registrycode ist Gold mit H1/M15 Trend/Pullback freigeschaltet.
- **Kaufstaffel:** Sechs 1,25×-Quote-Budgets bei 5%-Preisabständen verbrauchen das
  Budget schon nach etwa −22,62 %, nicht erst −50 %. Nach Q16 dient dieses
  Beispiel nur als Vergleich; sechste Tranche ist ausschließlich Notfallreserve.
  Stress jeden Füllstand, auch dauerhaft ausbleibendes Rearm.
- **Notfallreserve:** Einsatz senkt Einstand, erhöht aber Verlustexposition
  gegenüber Cash. Q23 macht den Einstieg manuell; der −40%-Automatikvorschlag
  ist verworfen. Bei beibehaltenem 5%-Abstand kann das Kaufpreisfenster
  oberhalb des −55%-Exit leer sein; keine Ausnahme von Risk-/Schutzgates erzwingen.
- **Diskretionärer Backtest:** Keine rückblickend günstigen manuellen Käufe
  erfinden. Fünf automatische Stufen plus Cash sind der Referenzpfad;
  tatsächlich protokollierte manuelle Paperaktionen getrennt auswerten.
- **Hebel:** Nominal, Margin, Basketbudget und Kontoequity nicht verwechseln.
  Vereinfacht reicht 2× bei −50 % gegenüber Einstand mit Maintenance nicht aus.
- **Supertrend:** Ein Stop ab +5 % kann trotzdem unter Nettobreakeven liegen.
  Linie, Kosten, Stopabstände und Gaprisiko prüfen.
- **Orderannahme ist kein Fill.** `OrderSend=true`, HTTP-Erfolg und Ack nicht als
  endgültige Position verbuchen. Timeout kann bereits ausgeführte Order bedeuten.
- **Idempotenzgrenzen:** Bitget `clientOid`, MT5-Magic und lokale Leases liefern
  keine pauschale Exactly-once-Garantie.
- **Restore:** Alte DB plus reale Brokerfills kann Replay erzeugen.
  Execution erst nach vollständigem Abgleich wieder starten.
- **Doppelte Kontoverbindungen:** Kanonische Brokeridentität und gemeinsame
  Marginpools berücksichtigen; sonst können mehrere Writer/Risikobudgets
  denselben realen Bestand unbemerkt überlasten.
- **Backupverschlüsselung verhindert keine Löschung.** Ältere Generationen vor
  Runtime/Backupwriter schützen, unabhängige Löschrechte und Offline-/Immutablekopie.
- **RLS:** Owner/Superuser/`BYPASSRLS` umgehen Schutz. Tenantkontext transaktionslokal;
  ein kompromittiertes Backend ist mit frei setzbarem Kontext nicht voll isoliert.
- **Free-Datenfeeds:** Quoten, Entitlements und Mehrnutzerrechte separat prüfen.
  TradingView Essentials ist kein allgemeiner Datenfeed für automatischen Handel.
- **MT5:** Pythonintegration hängt an einem laufenden Terminal.
  Terminalkonto fest binden, Journale und Geräteauth vorsehen.
- **Heimnetz-Bridge:** Ausgehendes HTTPS braucht keine Routerportweiterleitung.
  Maschinenendpoint benötigt eigene Authentifizierung statt Browser-MFA.
- **MT5 WebRequest:** Synchron, URL-Allowlist nötig, nicht im Strategy Tester.
  Lange Requests blockieren den EA; OnTimer holt Timer nicht unbegrenzt nach.
- **Demoaccount:** Server/Login/Demomodus beim Start und vor Dispatch prüfen;
  kein automatischer Kontowechsel als Fehlerbehebung.
- **FTMO:** Kontotyp/Phase/Vertragsdatum verändern Regeln. Tageswechsel mit
  IANA-Zeitzone; fremde Konten nicht ohne Vertragsprüfung zentral handeln.
- **Bitget Docs:** Alte URLs können auf neue API-Familien umleiten.
  Classic/UTA und aktuelle Endpoint-/Changelogsemantik gezielt prüfen.
- **Builds:** Floating Images und `npm install || true` aus Referenzrepos nicht
  übernehmen. Lockdateien müssen tatsächlich vom Build verwendet werden.
- **Host:** 1,9 GiB RAM ohne Swap; parallele Builds/Research können kritische
  Dienste verdrängen. Ressourcen messen und getrennt begrenzen.
- **Adminskill:** Lokale Anleitung ist für Ubuntu 24.04, Host ist 26.04.
  Keine unverifizierten Kernel-/Paket-/SSHkommandos übertragen.

## Lokales Fundament

- **Docker 29:** Container ausschließlich an internen Netzen veröffentlichen
  hier keinen Hostport. Caddy braucht zusätzlich ein eigenes Bridge-Netz;
  die Anwendungen behalten ausschließlich interne Netze.
- **PostgreSQL 18:** Datenpfad `/var/lib/postgresql/18/docker`; Parent-Bindmount
  passend zur Nonroot-UID anlegen. Alte Major-PGDATA-Pfade nicht übernehmen.
- **Konfigurationsmounts:** Geänderte Caddy-Konfiguration allein löst keinen
  Containerneustart aus; explizit validieren und neu laden/starten.
- **Logdaten:** Caddy-Fehlerlogs können Request-URI inklusive OAuthcode enthalten.
  Ganzes `request`-Feld herausfiltern. PG-Fehlerstatement-/Parameterlogging
  unterbinden; `log_statement=none` allein reicht nicht bei Passwort-DDL.
- **Authelia-Flow:** `max_age=0` erzeugt in 4.39.28 einen Consentloop;
  gleichwertiges `prompt=login` plus signierte Flowstart-Prüfung verwenden.
  HTTP 200 allein bedeutet bei Provider-JSON nicht Erfolg; `status=OK` prüfen.
  Nach Faktorprüfung denselben gespeicherten OAuthflow weiterführen.
- **Testprovisionierung:** CLI-TOTP für `.invalid` ist ein lokaler Testshortcut,
  keine Abnahme normaler Faktorregistrierung oder administrativen Recoverys.
  Exactformat-Guard verhindert versehentliche Anwendung auf reale Nutzer.
- **Argon2/kleiner Host:** Wiederholte Passwort-/Clientprüfungen brauchen
  RAM-Spielraum. Ein IdP-Neustart wurde beobachtet, Ursache nicht nachgewiesen;
  Limit auf 320 MiB erhöht. Keine belastbare Produktionslastabnahme daraus ableiten.
- **Sandboxtests:** Native Testisolation und AnyIO/TestClient können im
  eingeschränkten Runner hängen. Named Node-Tests mit `--test-isolation=none`;
  API-Integration im gepinnten Docker-Checks-Target mit echter DB verifizieren.
- **Frische Simulationstage:** UTC-Mitternachtsbaseline benötigt aktuelle
  Quotes aller gehaltenen Assets; fehlende Baseline sperrt neue Käufe.

## Snapshot- und Researchintegration

- **Bitget-V3-Zeitgrenzen:** `endTime=H4-Grenze−1ms` wird in tatsächlich
  geprüften öffentlichen Antworten abgerundet und überspringt bei Rückwärts-
  pagination eine Kerze. Exakte Intervallgrenzen verwenden; Lückenprüfung nie
  abschalten. 90 Tage pro Request sind kein garantierter Gesamthistorienumfang.
- **Coverage:** Ohne ausdrücklich gewünschtes Fenster ist Vollständigkeit
  unbekannt (`null`), nicht falsch. `true` gilt nur für genau dieses Fenster.
- **Zwei Hashes:** Datenhash lässt Abrufzeit und gewünschtes Fenster aus;
  vollständiger Contenthash bewahrt das Auditobjekt. Derselbe Datenhash mit
  geändertem Auditobjekt darf nicht unbemerkt einen bestehenden Import ersetzen.
- **Statusvertrag:** DB/API liefert `queued/running/succeeded/failed`, Cockpit
  normalisiert ausschließlich bekannte Werte auf sein Großbuchstabenenum.
  Legacyjobs ohne Snapshot müssen weiter als fehlgeschlagen sichtbar sein.
- **Worker-HBA:** Rollenmitgliedschaft allein reicht nicht; die TLS/SCRAM-HBA
  muss die NOLOGIN-Researchgruppe vor dem allgemeinen Reject berücksichtigen.
  Bestehende PG-Konfiguration nach geprüfter Änderung explizit neu laden.
- **Provisionierung:** Rollenflags und fremde Rollenmitgliedschaften vor GRANT
  atomar prüfen. Ablehnung darf keine vorherige Rechtevergabe zurücklassen.

## Bitget-Classic-Kontozugang

- **Classic versus UTA:** V2-Accountinfo liefert `authorities`; UTAs
  `permType/permissions` dürfen nicht als Classicantwort verarbeitet werden.
  Alte `api-doc`-Links können auf UTA umleiten. Detailquellen und Familie
  ausdrücklich prüfen; kein automatischer Kontomoduswechsel.
- **API-Key ist ein Triple:** API-Key, Secret und Passphrase gehören zur
  Verbindung. Der Keyname allein ermöglicht keine signierten privaten Abfragen.
  Providerrechte und feste Endpointallowlist bilden unterschiedliche Grenzen.
- **Wallet-/Equitygrößen:** Finanziertes Futureskapital ist kein Spotbudget.
  Futures-Equity kann unrealisierte PnL bereits enthalten; nicht doppelt addieren.
  Fehlende Werte unbekannt lassen, mögliche negative Futuresgrößen erhalten.
- **Kontoinfo-Quota:** Classic-Accountinfo ist mit 1 Request/s/UID dokumentiert.
  Mehrere Keys derselben UID teilen diese Grenze. Eine lokale Clientpace
  ersetzt keine Schedulerkoordination über mehrere Clients/Worker.
- **Decimalgrenzen:** `abs(Decimal)` kann mit aktueller Contextpräzision runden.
  Validierungsgrenzen mit `copy_abs()` exakt prüfen; Wirezahlen nur ASCII.
- **Coin-Schreibweise:** Providerassetnamen können gemischte Groß-/Kleinschreibung
  tragen. Wirebezeichner erhalten statt durch pauschales Uppercase zu verändern.
- **Headerredaktion:** Ein gewöhnliches Mapping kann Authheader im `repr` ausgeben.
  Credential- und Requestobjekte samt Headermapping redigieren; keine generische
  Serialisierung oder rohe Providerexceptions in Logs übernehmen.

## Credential-Envelopes

- **AEAD ist keine Autorisierung:** Authentifizierte Tenant-/Kontobindung ersetzt
  weder serverseitige Nutzerrechte noch DB-RLS oder eine getrennte Schlüsselidentität.
- **Revision und Restore:** Ein alter Ciphertext bleibt mit seinem alten Kontext
  kryptografisch gültig. Aktuelle erwartete Revision aus autoritativer DB beziehen;
  lokale Wiederherstellung mit Testkeys ist kein externer Backup-/Restorebeleg.
- **KEK-Wechsel:** Vor Rewrap auch den Payloadtag prüfen. KEK-ID darf historisch
  nicht auf anderes Material zeigen; gleiche KEKbytes unter mehreren IDs abweisen.
  Alte Schlüssel erst nach geprüfter Migration und Recoveryretention ausmustern.
- **Nonces und Speicher:** Zufällige 96-Bit-Nonces haben ein Kollisionsrisiko;
  Nutzungslimits/Rotation gemeinsam pro KEK überwachen. Python bietet keine
  garantierte Speicherlöschung; redigierte Objekte verhindern keine Prozessinspektion.
- **Psycopg-Rowfactory:** Der Credentialclient prüft einen festen 13-spaltigen
  Tuplevertrag. `dict_row` ist für administrative Fixtures erlaubt, nicht für
  seine Connectionfactory. Frische Nonautocommit-Verbindungen verwenden.
- **Versionskonflikt:** Credentialrevision ändert sich bei Payloadwechsel,
  Speicherversion zusätzlich bei Rewrap/Widerruf. Beide prüfen; unbekannten
  Commitausgang zunächst abgleichen, keine blinde Wiederholung.
- **Fixture-DB und Adminrechte:** Getrennte Testdatenbank begrenzt Daten,
  nicht die Rechte eines mit Migrationscredentials laufenden Prüfcontainers.
  Credential-Testlogins selbst nur per HBA/CONNECT zur Fixture-DB zulassen.
- **Delegationstest:** Ein 42501 allein beweist keine Rollen-Driftabwehr.
  Zuerst erlaubte aktuelle Nutzerbindung nachweisen, Setupabschluss markieren
  und nach abgebrochener Testtransaktion ursprüngliche Membership prüfen.
- **Widerruf:** Sperrt künftige DB-Abfragen, löscht keinen bereits ausgegebenen
  Klartext. Brokerdispatch braucht erneute Autorisierung. UID bleibt reserviert;
  keine automatische Wiederanbindung oder Benutzerübertragung.
- **Actionassertion:** Normales BFF-Login-JWT genügt nicht. Eigene Signaturidentität,
  Ziel/Bodybindung und frische Authzeit ab gespeichertem Schrittflowstart brauchen
  einen echten Browsernachweis. SQL prüft diese JWT-Signatur nicht.
- **Freigabezeit:** `now()` bleibt innerhalb einer Transaktion konstant.
  `clock_timestamp()` auch nach blockierenden Sperren und vor der finalen
  Rückgabe prüfen. Ein abgelaufenes Token darf keine Speicherung abschließen.
- **Konsumierte JTI:** Vor der Probe separat committen. Fehler/Crash kann einen
  autorisierten, aber unvollständigen Datensatz hinterlassen; dessen JTI bleibt
  konsumiert. Unbekannte Commits abgleichen, keine automatische Wiederholung.
  Retention darf alte Tokens nicht erneut freischalten.
- **Datei-KEK:** Fingerprintkonfiguration muss unabhängig vertrauenswürdig bleiben;
  Modus0700/0400 und NOFOLLOW ersetzen weder externe Schlüsselisolation noch
  Schutz gegen VM-root. Keine Entwicklungsschlüssel für reale Nutzerkeys verwenden.
- **Authelia-Faktorfrische:** Passwort-Reauth erhält den alten zweiten Faktor.
  `auth_time`/`amr=mfa` und `prompt=login` beweisen keine neu verwendete MFA.
  Sensitive Aktionen benötigen zusätzlich die bestätigte Cockpit-Passkeyprüfung.
  Erzwungener Browserlogout ist kein serverseitig belastbarer Nachweis.
  Native `/api/firstfactor` setzt die Sitzung neu auf; zum Nachweis bestehender
  Faktorwiederverwendung den dedizierten `/api/firstfactor/reauthenticate` prüfen.
  Bei sofortigen CLI-Flows kann die Sekundenpräzision der Authzeit vor der
  gebrochenen OIDC-Requestzeit liegen; im Test die Sekundengrenze überqueren.
- **Mehrere Tabs:** Session-CSRF allein bindet eine Bestätigung nicht an die
  angezeigte Aktion. Grant-eigenen Token vor Consume vergleichen; ein alter
  Tab darf den neuen Cookie-Grant nicht bestätigen.
- **Passkeystore:** Session-TTL-/Sweepstore ist nicht für dauerhafte Publickeys
  und Counter geeignet. CAS/Ownerbindung/Widerruf und Audit atomar halten,
  niemals Credential consume→verify→put. Synced-Counter0→0 ist zulässig;
  Replay verhindern einmalige Challenge und persistierte Version.
- **Passkeyclaims:** UV und UP serverseitig erzwingen, Beispiele können UV
  ausschalten. Lokale Passkeyzeit niemals als OIDC-`auth_time` ausgeben.
  RP-Hostname ohne Port, HTTPS-Origin mit Port; andere Domain erfordert Enrollment.
- **Enrollment und Counter:** `fmt=none` enthält keine Signatur; eine gespeicherte
  Registrierung ist kein privater Besitznachweis für sensitive Grants.
  RP-weite Credential-ID maximal1023 Byte, einschließlich terminaler Tombstones.
  SQL-Counter0→0 mit Versions-CAS verhindert keinen erneuten Gebrauch desselben
  Belegs; Challenge vor Kryptoprüfung einmalig konsumieren.
  Beim späteren Assertionflow verifiziertes `deviceType` zusätzlich mit
  gespeicherter Backup-Eligibility vergleichen; das SQL-CAS-Argument enthält
  nur den neuen Backupzustand und beweist diese Übereinstimmung nicht.
- **Laufende Anmeldung:** Auch nach einem API-/Krypto-Await die aktuelle
  Sitzungsfrist und konfigurierten HTTPS-Origin prüfen. Gleicher RP-Hostname
  erlaubt keine Verwendung eines inzwischen veralteten Origins/Ports.
- **FastAPI-Router:** Gepinnte0.162.0 kann `include_router` als
  `_IncludedRouter` ohne `.path` führen. Tests gezielter Routen müssen darauf
  filtern oder tatsächliche ASGI-Requests prüfen.
- **Lokaler TestClient:** Sandbox-Socketgrenzen können AnyIO-TestClient hängen
  lassen. Die identische Prüfung außerhalb der Sandbox bestand; gepinnten
  Compose-Prüfcontainer verwenden, keine Sandboxgrenzen umgehen.
- **Öffentliche TLS-Namen:** Zertifikat allein migriert keine Anwendung.
  OIDC-Issuer/Callback/Cookiedomain, BFF-Origin und Passkey-RP gemeinsam prüfen;
  `(oidc_issuer,oidc_subject)` ist eine persistierte Identitätsbindung.
  Interne BFF-Netze brauchen kontrollierte öffentliche Namensaliasse zum Proxy.
  Gemeldeten Browserzugang gegen DNS und tatsächliche Hostlistener abgleichen.
- **Compose-Overlay:** Ports ohne `!override` können zum bestehenden Satz
  hinzugefügt werden; Volumeersatz erfolgt nach Zielpfad. Zusammengeführtes
  Ergebnis prüfen, keine automatisch erzeugten Secret-/State-Bindverzeichnisse.
- **PEM-Platzhalter:** Beliebiges Mehrzeilenmatching erlaubt zusätzliche YAML-
  Einstellungen im Signaturkey-Platzhalter. Nur exakt eingerückte PEM-Grammatik
  zulassen; Quellkonfiguration vollständig gegen die vertrauenswürdige Vorlage
  prüfen und hinzugefügte Einstellungen nach dem Footer als Regression abweisen.
- **Aktives öffentliches Overlay:** Default-Compose-`up` ersetzt öffentliche
  Ports/Origins durch lokale Werte. Bei laufender Vorschau immer ausdrücklich
  `--file infra/compose.public-preview.yaml` angeben; Operatorprüfcontainer mit
  `--no-deps` starten, um Runtime nicht unbeabsichtigt zu verändern.
- **Issuer und vorhandene Researchdaten:** Provisionierung allein anhand des
  Tenantnamens kann einen neuen Tenant erzeugen. Genau eine bestehende aktive
  synthetische Ownerbindung ermitteln und deren konkrete Tenant-ID übergeben;
  Workerbindung und Credential-/Passkey-Eigentum nicht umschreiben.
- **DNS und ACME:** Während DNS-Verteilung kann die erste Challenge fehlschlagen.
  Caddy wiederholt automatisch; nach gültiger Auflösung war die Ausstellung
  erfolgreich. Keine CA-Prüfung abschalten oder Ausgabedateien löschen.
- **Proxyheader:** Upstream und Edge können gleiche Securityheader mehrfach
  senden, mit unterschiedlichen Referrer-Policies. Der Edge entfernt die drei
  upstreamseitigen Policyheader und liefert je einen geprüften eigenen Wert;
  CSP-/Cacheheader bleiben erhalten.
- **Fehlende Verbindungszeile:** `FOR SHARE` auf Konto und fehlender Verbindung
  verhindert keinen parallelen003-Registrierungsinsert. Der007-Registrierungsnachweis
  nimmt zuerst `FOR UPDATE` auf das bestehende Konto; der alte Writer verlangt
  dessen SHARE-Lock. Für Replace/Revoke bleibt die vorhandene Connection-
  SHARE-Sperre, um keine gegenläufige Reihenfolge zu003 einzuführen.
- **Aktionsnachweis und OIDC-Zeit:** Die ursprüngliche `oidc_auth_time` für den
  gesamten Versuch einfrieren; ein Test-JWT mit je neuer Zeit pro Phase ist
  eine andere Sitzungsbindung. `checked_at` getrennt halten. API-Confirm liefert
  den exakten Wrapper mit `execution_enabled:false`; BFF prüft ihn vor Veröffentlichung.
- **Counter0 und Challenge-ID:** Eine neue Proof-ID darf nicht dieselbe Challenge
  wiederverwenden. RP-weite Challenge-Eindeutigkeit auch für terminale Zeilen
  erhalten; ein unbekannter Commit öffnet keinen automatischen Wiederholungsweg.
- **Zeitabhängige Testparameter:** `time.time()+60` bei pytest-Collection kann
  während einer längeren PG-Suite zu einer gültigen Gegenwartszeit werden.
  Future-Claims erst bei Ausführung erzeugen; die produktive Zukunftsprüfung
  bleibt unverändert. Der erweiterte84s-Lauf hat diese alte Testschwäche sichtbar gemacht.
- **SSH-Agent nach Wiederverbindung:** Git/SSH warteten ohne Ausgabe am
  Agent-Socket; `ConnectTimeout` begrenzt diese Agentabfrage nicht.
  Mit vorhandenem Deploy-Key und `IdentityAgent=none` gelang der Push sofort.
  `IdentitiesOnly`, `BatchMode` und strikte Hostkeyprüfung erhalten; nur die
  eigenen hängenden Verbindungen beenden, keine Schlüssel ausgeben oder ersetzen.
- **HTTP-Sitzung und asynchrone Adapter:** Nach CSRF-Prüfung nicht erneut eine
  beliebige aktuelle Sitzung als Ausgangsautorität erfassen. Den eingefrorenen
  autorisierten Snapshot bis zum Adapter weiterreichen; Bodylesen, API/Krypto
  und Ergebnisveröffentlichung prüfen auch Rotation, Originalfrist und Origin.
  Alte Enrollmentversuche ohne eingefrorene `sessionExpiresAt` nach dem Update
  geschlossen abweisen; sie gelten ohnehin höchstens120 Sekunden.
- **Synthetische BFF-Prüfung:** UID10003 darf den vorhandenen0400-Sitzungskey
  von UID10002 nicht lesen. Keine ACL der Vorschau lockern: drei eigene
  Testsecrets für Sitzung/BFF/OIDC und vollständig getrennten Zustand verwenden.
  Sandbox-Metadaten können durch UID-Remapping65534 zeigen; tatsächlichen Owner
  nur mit freigegebener Host-Metadatenprüfung beurteilen, keinen Key ausgeben.
- **Privilegierte Fixturevorbereitung:** `lstat` plus spätere Pfadoperation
  ist bei ersetzbaren Elternverzeichnissen nicht ausreichend. Deskriptoren
  mit `O_DIRECTORY|O_NOFOLLOW` halten, `dir_fd`/`fstat`/`fchmod`/`fchown`
  verwenden und Besitz erst nach Vorbereitung übergeben. Marker/Keys vor Lesen
  auf reguläre Datei, Owner, Rechte, Größe und Einfachlink prüfen. Ein Regressionstest
  ersetzt den Elternpfad während der Vorbereitung; fremdes Ziel bleibt unverändert.
- **HTTP-Teststatus:** Die neue Proofgrenze liefert bei Origin/CSRF/Fetch-
  Verstoß403, die bestehende Enrollmentgrenze400. Assertions der tatsächlichen
  Verträge verwenden, die Produktionsgrenze nicht an falsche Testerwartungen anpassen.
- **Isoliertes Compose im gemeinsamen Projekt:** Zusätzliche `browser-proof-*`
  Dienste veröffentlichen keine Ports. Nur ihre Namen stoppen, kein `down`.
  Imagebuild ersetzt noch keinen laufenden Container; öffentliche Dienste weiter
  ausschließlich mit ihrem ausdrücklich aktiven Overlay bedienen.
- **Credentialübergabe und ursprüngliche OIDC-Zeit:** Der alte Credentialvertrag
  verlangt eine frische IdP-Zeit;007 bewahrt ursprüngliche Claims. Frische
  Passkeyzeit niemals in `oidc_auth_time` einsetzen oder nicht vorhandenes AMR
  erfinden. Neue Audience/Zweckkind mit unabhängigen vertrauenswürdigen
  Kontexterwartungen verwenden; alte Prüfregeln nicht lockern.
- **Receipt und dauerhafte Autorität:** Strukturelle Receiptprüfung/HS256
  belegen keinen DB-Aussteller und keinen Einmalverbrauch. Neues JWT/JTI kann
  denselben Nachweis erneut signieren.007-Proofbestätigung nicht nachträglich
  als Credentialzustimmung behandeln; eigener Zweck/Consent und globale
  dauerhafte Consumegrenze vor Probe sind weiterhin erforderlich.
- **TS-/Python-Bodygleichheit:** JS parst `1.0`/`1e0` als Ganzzahl, Python als
  Float. CAS verlangt Integer-Wireform und sichere JS-Grenzen. Unveränderte
  UTF8-Bytes einschließlich Whitespace hashen, Größen in Byte messen und
  Secrets nicht Unicode-normalisieren. Metadatendigest gehört zur späteren
  DB-Autorität; nicht sprachabhängig aus JSON neu ableiten.
- **Neue Migration vor Festschreibung:** PL/pgSQL akzeptiert nicht jede
  unparenthesierte CASE-Bedingung in IF.008-Vorprüfung fand dies vor Anwendung;
  Korrektur vollständig zurückgerollt geprüft. DDL und echte Runtimevorbereitung
  vor dem ersten Checksum-Eintrag prüfen, angewendete Migration nie nachträglich
  ändern. Fixture-DB008 bedeutet nicht, dass investalo008 besitzt.
- **Zweckreceipt und007-Zeit:**007 erlaubt bis fünf Sekunden Future-Checkskew,
  IP038 verlangt checked_at<=authorized_at<=now.008 muss vor und nach Bestätigung
  monotone aktuelle Zeiten prüfen und ungültige Ausstellung atomar zurückrollen.
  Authorization-/Proof-/Grant-IDs paarweise verschieden halten.
- **Consume und finaler Lock:** Frisches JWT/JTI erzeugt keine zweite Freigabe.
  Consume muss vor Probe committed sein; finaler Lock darf nicht in derselben
  Transaktion oder mit anderen Claims erfolgen. Terminalen Lockcommit nicht
  wiederverwenden, unbekannten Commit abgleichen. IP-040 verbindet den separaten
  privaten Executor; Write und Audit gehören in dieselbe Locktransaktion.
- **Prüfung nach Credentialmutation:**008 vergleicht die alte eingefrorene
  Connectionmetadata. Nach erfolgreichem003-Write würde ein erneuter008-Lock
  deshalb die beabsichtigte Änderung ablehnen.009 verlangt stattdessen exakt
  den erlaubten neuen CAS-Zustand; Account/Actor/Faktor bleiben unverändert
  gebunden. Ablauf nach dem letzten Audit-/FK-Warten mit `clock_timestamp()`
  prüfen; dies garantiert keine Uhrzeit der späteren WAL-/Commitantwort.
- **Verschachtelte Connectionfactory:** Der bestehende CredentialStore erkennt
  `StoreRejected`; beliebige `OnboardingRejected` aus einer inneren Factory
  würden zu `unavailable`. Der neue Executor überführt statische Fehlercodes
  an dieser Grenze gezielt, ohne Treibertext oder Secretparameter weiterzugeben.
- **Verlorene Commitantwort:** Testfactory erst nach echtem Commit werfen lassen,
  um einen unbekannten Commit von einem Rollback vor Commit zu unterscheiden.
  Unbestätigter Consume startet keine Probe; unbestätigter finaler Commit liefert
  kein Erfolgsresultat und darf nicht mit `failed` überschrieben werden.
- **Zeitparameter bei Testcollection:** `int(time())+10` in Parametern wird
  bereits beim Einsammeln der Suite berechnet. Bei längeren Builds/Läufen ist
  ein vermeintlicher Zukunftszeitpunkt beim Test schon Vergangenheit. Relative
  Parameter beim Testaufruf auswerten und die Uhr der zu prüfenden Projektion
  auf denselben Zeitpunkt fixieren; Frist-/Ablehnungsregeln nicht lockern.
- **008-Zustimmung konsumiert007:** Nach erfolgreichem Authorize ist der
  bisherige Grant bestätigt und `read_grant` lehnt ihn korrekt ab. Der private
  BFF vergleicht danach den gespeicherten unveränderlichen Grant mit aktuellen
  Actor-/Faktor-/Accountdaten sowie dem exakten008-Receipt; keinen neuen Grant
  auslesen und keine007-Prüfbestätigung als Credentialzustimmung umdeuten.
- **Private Bodybytes im BFF:** Zielabhängigen Request einmal erzeugen,
  strikt validieren und exakt als UTF8 hashen. Rohbody nur beim vertrauenswürdigen
  Aufrufer im Speicher halten; Fortsetzungen speichern Hash/Korrelation.
  Das neue Resultat gegen den beabsichtigten CAS-Fortschritt prüfen, da
  Credentialmetadaten nach erfolgreichem Write absichtlich verändert sind.
- **Neustart und Fixtureablage:** `/tmp/investalo-passkey-browser-state` und
  temporäre Prüfprotokolle können beim Hostneustart verschwinden. Geschützte
  Fixtureablage ausschließlich mit `prepare-passkey-browser-checks.py` neu
  erzeugen. Fixture-API-Container mit neuen Secretmounts gezielt neu erstellen;
  öffentliche Dienste behalten ihre persistente Vorschaukonfiguration.
- **HTTP-Pfadnormalisierung:** `BaseHTTPRequestHandler.parse_request` macht
  aus einem Rawtarget mit `//` einen Pfad mit `/`. Den ASCII-Requesttarget
  vor und nach dem Parser vergleichen; sonst gilt eine kanonisch gebundene
  Assertion auch für einen anderen Rawpfad. Headergrammatik separat prüfen,
  da der Standardparser ungültige Zeilen teilweise ignorieren kann.
- **Unabhängiger Credentialkontext:** TLS authentifiziert den BFF, der JWT
  autorisiert die konkrete Aktion. Erwarteten Actor/Sitzungs-/OIDC-Kontext
  separat aus der autorisierten Sitzung beziehen; nicht aus Tokenclaims
  rekonstruieren. Eine gemeinsame CA ohne festen Peerfingerprint könnte
  anderen gültigen Dienstzertifikaten die Transportgrenze öffnen.
- **Statische HTTP-Fehler:** Exceptionattribute sind veränderlich und
  Subklassen können `CODES` überschreiben. Nur die feste Whitelist der
  Basisklasse zulassen; sonst könnte ein Wrapper private Fehlerdetails
  als vermeintlichen Fehlercode veröffentlichen.
- **Strikte synthetische TLS-Zertifikate:** Python3.14 prüft auch AKI/SKI,
  BasicConstraints, KeyUsage und Server-/ClientAuth-EKU. Testzertifikate
  vollständig erzeugen; strikte Zertifikatsprüfung nicht abschalten.
- **Timeout nach Write:** Ein HTTP-Deadline schließt den Socket, beendet aber
  nicht zwingend den laufenden DB-Commit. Fehlende Antwort bleibt unbekannt;
  kein automatischer erneuter Probe-/Writeversuch und kein `failed`-Audit
  über einen bereits bestätigten Abschluss.
- **Libpq-Umgebung im festen Launcher:** `PGOPTIONS`, `PGSERVICE` und weitere
  geerbte Parameter können Verbindung und Sitzung beeinflussen. Der isolierte
  Entwicklungslauncher weist alle `PG*`-Variablen ab und setzt Verbindung/TLS/
  Timeouts ausschließlich fest. Nicht das PG-Environment des administrativen
  Fixturecheckers in die Credentialruntime übernehmen.
- **Rollenprüfung ohne Migrationledger:** Der gebundene Credential-LOGIN darf
  `schema_migrations` nicht lesen. Notwendige008-/009-Funktionen und EXECUTE-
  Rechte über feste `pg_catalog`-Abfragen vor dem Listener prüfen; angewendete
  Migrationen/Prüfsummen bleiben Sache der getrennten Administration.
- **Zusatzgruppen aus Composeanchors:** Gemeinsame Prüfhärtung kann eine
  administrative Lesegroup enthalten. Die Credentialruntime braucht nur ihre
  UID/GID10003; `group_add: []` ausdrücklich setzen und tatsächliche
  `HostConfig.GroupAdd` neben den exakten Mounts prüfen.
- **Synthetic-only Guard:** Reale Keytriples vor Verifier und dauerhaftem
  Consentverbrauch abweisen. Statische synthetische Brokerantworten allein
  würden versehentliche echte Speicherung nicht verhindern.
- **ASGI-Scheme ist keine TLS-Autorität:** Der gepinnte HTTP-Server liefert
  ohne eigene Anbindung keine verifizierte Clientzertifikatsidentität in den
  Scope. Tatsächlichen TLS-Peer vor Parser prüfen und den Scope an genau dieses
  authentifizierte Protokoll binden; Header oder `scheme=https` reichen nicht.
- **h11 normalisiert vor dem ASGI-Scope:** Gefaltete Header und gleiche
  Content-Length-Duplikate können vor der App normalisiert werden. Strikte
  Rawgrammatik und Duplikatprüfung vor dem Parser beibehalten, Bodybytes danach
  unverändert weitergeben.
- **Disconnect beendet keinen Worker:** Threadpools haben eine unbegrenzte
  Submitqueue. Separate Arbeitsslots bis zum tatsächlichen Future-Ende halten,
  auch wenn Socket oder ASGI-Task beendet wurden. Keine Commitwiederholung
  oder neue Failureaussage aus einem Transporttimeout ableiten.
- **Asyncio-Defaults und geerbtes Debugging:** TLS-Standardfristen können
  deutlich länger als der eigene HTTP-Deadline sein. Handshake explizit
  begrenzen und danach nur die verbleibende absolute Frist verwenden.
  Geerbtes `PYTHONASYNCIODEBUG` kann langsame Callbackreprs mit privaten
  Argumenten protokollieren; für den privaten Loop `debug=False` erzwingen.
- **Bereiter Acceptloop:** Bei einer vollen Acceptqueue kann jedes
  `sock_accept` sofort zurückkehren. Pro Iteration ausdrücklich schedulen,
  damit Frist-/Shutdowncallbacks trotz Verbindungsflut ausgeführt werden.
- **WeakMap-Fortsetzungen über HTTP:** Prepared-/Grantobjekte und Ports nicht
  JSON-roundtrippen. Ein eigener begrenzter, sitzungsgebundener Speicher hält
  Originalreferenzen; keine Credentials in den vorhandenen Sessionstore legen.
  Admission bereits vor Prepare-Await reservieren und laufende Arbeit auch
  nach Ablauf nicht aus der Kapazitätszählung entfernen.
- **Letztes Await vor Autorität:** Erst Konfiguration/Origin lesen, danach
  die ursprüngliche Sitzung erneut vergleichen. Ein langsames Origin-Await
  nach dem Sitzungscheck könnte eine inzwischen rotierte Identität erhalten.
  Auch ein asynchroner Asserthelper erzeugt nach seinem letzten Check eine
  weitere Microtaskgrenze. Letzte Assertion synchron im aufrufenden Handler
  unmittelbar vor Dispatch/Antwort ausführen.
- **UTF8-Replacement verändert geheime Eingaben:** `Buffer.toString("utf8")`
  ersetzt defekte Bytes. Für Credential-HTTP fatal dekodieren; private Bodybytes
  und Unicodewerte weder normalisieren noch erneut beliebig serialisieren.
- **Native Formularnavigation vor Hydration:** Ein Formular ohne feste sichere
  Methode kann Eingaben als GET-Query senden. Credentialformular ohne nativen
  Submit bauen; ausschließlich explizite POST-Buttons mit JS verwenden.
- **Abbruch und späte Antworten:** Abort ist kein Datenbankrollback. Nach
  Execute keine Wiederholung; Controllergenerationen verhindern, dass eine
  späte Antwort verworfene Secrets/Handles erneut aktiviert. Pagehide und
  BFCache-Rückkehr benötigen ebenfalls Verwerfen/Statusneuladen.

- **90 Tage pro Anfrage sind keine Gesamthistoriegrenze:** Bitget V3 kann
  mehrere Jahre rückwärts paginieren. Tatsächliche Coverage prüfen; vier
  Jahre H4 haben8.766 Kerzen und passen in10.000, ohne Grenzen aufzuweichen.
- **Schon ausgewertete Daten sind kein unberührter Holdout:** Das alte
  BTC-Demofenster nicht später umetikettieren. IP-046 reserviert einen
  früheren Jahresabschnitt außerhalb des Demos vor den neuen Leistungsläufen;
  vollständige Vierjahresquellen nicht zusätzlich als Research importieren.
- **API-Tests benötigen die Fixture-DB:** Compose `api-checks` zeigt ohne
  Override auf `investalo` mit001–007. Der aktuelle Gesamtsatz braucht
  `-e PGDATABASE=investalo_credentials_checks` mit008/009; Fehlermeldungen
  wegen fehlender Credentialfunktionen sind kein Grund, die normale DB zu
  migrieren. IP-046 hat den anfänglich falsch zugeordneten Lauf korrigiert.
- **SSR-Datasetoptionen haben ein Standardasset:** Das initiale Backtestformular
  rendert BTC. ETH liegt vor Auswahl in Next-Clientprops. Der HTTP-Prüfstand
  dekodiert nur begrenztes `self.__next_f.push`-JSON und prüft Asset/Digest/
  Researchzweck/Herkunft exakt; keine JS-Auswertung und kein behaupteter
  Browser-Hydrationsnachweis.
- **Separate Forschungsaccounts sind kein Portfolio:** Je Asset10.000 USDT
  nicht zu einer gemeinsamen Rendite addieren. Ohne terminales Zwangsflatten
  enthält Netto-PnL offene markierte Bestände; PF/Basketzahl erfassen nur
  abgeschlossene Baskets. Persistierte SQL-Jobstatus sind kleingeschrieben,
  API-Projektionen großgeschrieben; Read-only-Audit nutzt `succeeded`.

- **Paper-Restore ist kein atomarer Writer:** Snapshot plus letzte Receipt
  ermöglicht Wiederherstellung; vollständiges Journal separat append-only
  und mit Zustand/Revision-CAS in einer Transaktion schreiben. Unknowncommit
  durch Readback klären. Quotezeit muss nach Kaufsignal liegen; ein Quote
  des anderen Assets darf keinen Fill am alten Preis auslösen. Missing
  midnight baseline nicht nachträglich aus aktueller Equity erfinden.

- **Commitklassifikation verlangt frische Transaktion:** Eine Factory mit
  Autocommit oder bereits laufender Transaktion kann Writes vor der erwarteten
  Commitgrenze dauerhaft machen. PaperStore prüft `autocommit=False` und
  `TransactionStatus.IDLE` vor SQL. Unknowncommit nie retry; frisches Readback.

- **Psycopg-Verbindungsfehler können Conninfo preisgeben:** Pytesttrace kann
  Passwortvariablen im internen Frame zeigen. Fixturefactory fängt
  Verbindungsfehler sanitisiert und ohne ursprünglichen Trace; `--tb=short`.
  Anfänglich betroffenes synthetisches Paperpasswort rotiert, lokalen Trace
  bereinigt. TLS/SCRAM-HBA für genau Fixture/Papergruppe vor LOGIN-Test prüfen.

- **Paper010 ist ausschließlich Fixturemigration:** Normale DB bleibt007,
  Fixture jetzt010. Read-only-Ledgerchecker muss beide Stände explizit prüfen.
  Keine normale Migration als Reparatur für Fixturetests; angewendete010
  unveränderlich. Journaltests behalten append-only synthetische Historie.

- **Bitget Current-Candles hat andere Startgrenze als History:** Reale
  SPOT-Abfrage ließ startTime-Kerze aus. Ein vorheriges H4-Intervall anfragen,
  auf exakte geschlossene Sollabdeckung normalisieren; fehlende Kerzen nie
  synthetisieren. Tickerzeit erst nach HTTP-Empfang auf Zukunft/Frische prüfen.

- **Paper-REST-Polling liefert keine exakte Mitternachtsbaseline:** Runner
  verlangt identische exakte00:00-Quote-/Verarbeitungszeit. Fünf-Sekunden-Loop
  erfüllt das nicht zuverlässig; neue Käufe bleiben daily_baseline_required.
  Dauerbetrieb bis BL-028 gesperrt. Keine aktuelle Equity als Tagesstart erfinden.

- **Paperchecks teilen einen festen Fixture-LOGIN:** PG-Tests ändern dessen
  Kontobindung. Nach Tests neue Public-Feed-Fixture/Env vorbereiten; ältere
  Env-UUIDs nicht blind nutzen. Keine Normal-/Research-/Runtimebindung ändern.

- **Statusmigration011 ist jetzt unveränderlich, nur Fixture:** normal007/
  Fixture011 explizit prüfen. Read-only-API benötigt original auth_time,
  aktuellen auth_epoch und aktive Mitgliedschaft; Viewer darf eigene
  Paperkonten lesen. Signaturprüfung bleibt in der API, nicht in SQL-GUCs.

- **Zahlenvalidatoren dürfen Nullbeträge nicht als Fehler behandeln:**
  `decimal` liefert eine Zahl, kein Boolean;0 ist gültiges Paper-Cash/Menge.
  Fehler über Exceptions prüfen. Ein gespeicherter Timestamp beweist keinen
  laufenden Worker; fehlende Kurse ergeben keine bewertbare Equity.

- **Q32 ersetzt die Paper-Quote-Mitternachtsbasis:** Seit IP-052 H4-Modellbasis
  vor dem ersten neuen Tagesquote/FILL committen. Nachmitternächtliche
  Inventaränderungen sind ohne früheren Beleg kein zulässiger Tagesstart.
  Neustart nach day-Commit darf nicht neu bewerten;012 vergleicht eingefrorene
  Kerzenfingerprints auch nach einem ersetzenden Quote-Journaleintrag.
  Normal007/Fixture012; angewendete012 immutable.

- **Modellbewertung ist kein RSI-/Quoteinput:** H4-Kerze danach genau einmal
  im üblichen Indikatorfluss verarbeiten. Positive Prüfung: zweites sub30
  erzeugt nur Intent, späterer echter Ask plus Kostenmodell erzeugt Fill.
  Revidierte OHLC-Testdaten brauchen gültige High/Low, bevor Replay testbar ist.

- **Stabile Paperidentität von Test-Rebinding trennen:** investalo_paper_development
  bleibt fix in Fixture012; prepare-paper-storage/feed-checks binden nur
  investalo_paper_tests neu. Manifest prepared IDs vor DB-Commit speichern,
  bound nur verifizieren; fehlende/abweichende Secrets nie still regenerieren.
- **Session-Advisory-Lock benötigt eigene Autocommitverbindung:** keine lange
  Rowlock-TX. Verlust vor jedem Write und Health prüfen; terminal stoppen.
  Advisorylock ist kooperativ, CAS bleibt im Check/Write-Zwischenraum maßgeblich.
  PGPASSWORD/PGOPTIONS/PGSERVICE und andere zusätzliche PG-Variablen ablehnen.
- **Beobachtungsbudget begrenzt Zyklusstarts:**24h ist kein harter Fetch-/Commit-
  Abbruch. restart:no; sichere Wiederaufnahme nach Unknowncommit mit Readback.
  Zwei Quoteinputs/5s ergeben ca34.560 Journalzeilen/Tag. Logsbegrenzung ist keine
  DB-Retention; unveränderliche Journale nicht automatisch entfernen.

- **Normale Entwicklungsdatenbank seit IP-054012:** alte007-Erwartungen sind
  historische Belege. prepare-paper-preview-schema.py prüft beide012-Ledger.
 008/009-Credentialcapabilities existieren, HTTP-/Dienstgates bleiben aus.
- **Anzeige braucht beide expliziten Overlays:** public-preview + paper-preview
  und eigene paper_preview.env für API/Cockpitupdates. Nur Publicoverlay ist
  Anzeige-Rückfall; keine Schema-/Bindungs-/Journalrücksetzung. Fixturekonto
  nicht kopieren; normale eigene Paperidentität und --once separat.
- **Alte OIDC-Zeit nur gegen tatsächlichen Reauthcutoff testen:** neue User
  haben reauth_after1970 als Default; gestern ist dann gültig. Preflight setzt
  synthetischen Cutoff ausdrücklich aktuell. Fehler blieb vollständig rollback.
- **Existing-role Prepared-Recovery ist Verify, kein Repair:** vor GRANTs alle
  bestehenden Rechte/Bindungen prüfen; verlorene Commitantwort erst lesen.
- **Mehr Baskets vergrößern kein gemeinsames Risikobudget:** voll zugeordnetes
  Kaufprincipal mit korrelierter5%-Staffel verliert im −50%-Beispiel nach fünf
  regulären Stufen31,49% des Kontos, vor Kosten.6%/8% bleiben nach Q33 bindend;
  geplante Budgets, reservierte Stufen und tatsächliche Käufe getrennt prüfen.
- **KI-Backtest braucht damaliges Wissen:** datierte News allein entfernen
  keine Zukunftskenntnis heutiger Modelle. Ohne rekonstruierbare damalige
  Wissensgrenze prospektiven Shadow-/Papernachweis verlangen. Alternative.me
  Fear & Greed ist Bitcoinkontext, kein coinspezifischer Altcoinindikator.
- **Peakdrawdown ist keine Startkapitalverlustgrenze:** Benchmark12,1145%
  vom Hoch verletzt nicht automatisch8% vom Start. Tatsächliche Baseline-
  Verluste hier3,4806% initial/3,1921% täglich. Separat ausweisen/prüfen.
- **Gleichzeitige Researchquotes gemeinsam bewerten:** sequential on_quote
  kann bei gegenläufigen Assets ein gemeinsames Limit vorzeitig latchen.
  Komplette atomare Batches nicht mit asynchronen Brokerquotes gleichsetzen.
- **primitive verarbeitet Dictwerte nicht rekursiv:** Replayreport/Policy
  normalisieren jeden Feldwert. Sonst Tuple/List-Drift beim JSON-Roundtrip
  oder nicht serialisierbares Decimal; globale alte Digestfunktion bewahren.
- **50%-Principalstress braucht gebundenen Kaufpreis:** bei weiterem Kauf
  oberhalb des ersten Fills wäre50% Principal kein ausreichender Verlust bis
  zur Stressreferenz. Maximalpreis tatsächlich durchsetzen; ungültige Bindung
  blockiert den Offlinevorschlag.
- **Kostenreserve einmal zählen:** ungenutzte Slotreserve zählt bereits als
  Stress/Cashbindung; Pending-/Kandidatenfee nicht nochmals addieren.
  Bezahlte Fees stecken bereits in Cash/Equity. Zuordnungsrest nicht ausgeben.
- **Lokale Revision ist keine dauerhafte Reservierung:** immutable View+1
  verhindert lokale Stale-Reuse, beweist keine globale Einmaligkeit.
  Budget-/Orderabgleich und persistente CAS vor Ausführung separat implementieren.
- **Simulator verwendet privaten Dispatchcheck:** nur validate_dispatch zu
  überschreiben schützt PaperSimulator._settle nicht. Sein tatsächlich
  aufgerufener _buy_rejection_for_dispatch muss den Allokator erneut prüfen,
  ohne die eigene Order doppelt zu reservieren; Sells ungehindert lassen.
- **Abgeschlossener Basket löscht aktive Ausgaben:** v1 startet BasketState
  nach vollständigem Exit neu. Eigene Research-Lifetime-Ausgaben separat
  erhalten, sonst erscheinen Kosten/Principal fälschlich wieder unverbraucht.
- **Neue Researchversion nicht als v1-Referenz etikettieren:** gemeinsamer
  Portfolioloop hat harte Referenzlabels. Adapterreport explizit versionieren,
  alle Policy-/Plan-/Config-/Kosten-/Datenbezüge erhalten. Runtime-Restore
  darf neue Zustandsfelder nicht still akzeptieren.
- **Exakte synthetische Quote geteilt durch Preis kann aufrunden:** Fillmenge
  auf echte Fixture-Mengenpräzision nach unten runden. Winzige Überfüllung
  löst sonst zu Recht einen Quote-Budget-Riskhalt im vorhandenen Kern aus.
- **Mindestmenge ist nicht Mindestquote:** heutiges ETH-SPOT hat0,0005
  Mindestmenge neben1USDT Mindestquote. V1-InstrumentRules bildet erstere
  nicht ab. Separaten Researchvertrag verwenden; keine neuen Defaultfelder
  in alte frozen Digests. Aktuelle Metadaten sind keine historischen Regeln.
- **Kandidatenanzahl ist keine Slotkapazität:** 14 beobachtete Coins benötigen
  nur3–5 finanzierte Slots. Alte passive Portfolio-Simulation finanziert jedoch
  len(symbols) Vollbudgets; nicht für Poolreports aufrufen oder still umetikettieren.
  Eigenen Report mit Kapazität und explizitem Benchmarkstatus verwenden.
- **Slotkosten erneuern verlangt echtes Cash:** aktuelle Zykluskosten begrenzen
  Käufe; Lifetimekosten bleiben Auditdaten. Nach normalem Exit volle neue
  Reserve gegen verbliebenes Cash/Equity rechnen, nominales Budget nicht erhöhen.
  Letzte Sellfee vor Freigabe gegen Kontolimits prüfen.
- **Keine Kerzen/kein Instrument ist ein Datenbefund:** V3 liefert XMR40034,
  ZEC/HYPE/XLM am2022-Forschungsbeginn keine Samplekerzen. Aktuelles launchTime
  beweist keine ursprüngliche Notierung. Separates neues Preflightrecord statt
  alte Pending-/Hashbelege nach Nutzerantwort umschreiben; Kohorten vor PnL einfrieren.
- **Gewinnkapital ist kein neuer Kontostart:** erhöhte Budgetplanung darf nicht
  initial_equity/8%-Startbasis neu setzen. Offene Baskets behalten ihre eigene
  Budget-/Kostenepoche; kumulierte abgeschlossene Nettoergebnisse samt Verlusten
  und bereits zugeordnetem Gewinnkapital prüfen. Die ursprüngliche Formulierung
  „z.B. drei“ allein genehmigte keinen Rhythmus; Q36-Antwort bestätigt jetzt die
  konkret erfragte Option1 mit drei neuen Abschlüssen je Freigabe und maximal7.
- **Offene ältere Budgets sperren ihre künftige Erhöhung:** Summe der aktuell
  nutzbaren Slotbudgets kann unter Planungskapital liegen. Differenz als
  Zuordnungsrest weiter reservieren; nicht zusätzlich als freies Cash ausgeben.
  Kostenreserve je tatsächlich aktiver Budgetepoche, nicht global neu skalieren.
- **Realisierter Gewinn beweist weder Liquidität noch aktuelle Deckung:**
  illiquide Positionen können positive Equity, offene Verluste verbrauchten
  Gewinn ergeben. Neue Epoche braucht Netto-, Cash-, Equity- und korrelierte
  Stressdeckung; Intent/Dispatch danach erneut unabhängig prüfen.
- **Synthetische Nachkaufabnahme braucht echten Riskspielraum:** höhere Staffel
  mit zusätzlichen echten synthetischen Abschlussfills finanzieren, ohne
  Grenzwerte zu ändern oder Cash zu erfinden. Große Fixturegewinne zeigen
  Abläufe, keine Marktprofitabilität.
- **Spotbefunde nicht auf Futures übertragen:** XMR kann als Futures verfügbar
  sein, XLM frühere Futureskerzen liefern. Markt-/Kontrakt-/Preisart explizit
  binden, keine Spotkerzen als Futures-Markdaten umetikettieren.
- **Hebeleinstellung ist nicht Nominalexposition:** bei gleicher Position senkt
  höherer Hebel Mindestmargin, multipliziert nicht automatisch den PnL.
  Basketgeld für Margin/Kosten/Puffer getrennt halten; ungepuffert kann
  Liquidation vor der ersten Nachkaufstufe oder dem−55%-Stop eintreten.
  −50% vom ersten tatsächlichen Fill prüfen; ungepostete eigene Reserven
  schützen keinen sofortigen Gap und dürfen nicht vorweg als Margin zählen.
- **Fundingintervall nicht pauschal8h:** aktuelles RENDER-Perpetual4h, andere
  geprüfte Alternativen8h. Historische Zeitpunkte/Raten erforderlich;
  heutige Metadaten weder rückdatieren noch fehlendes Funding mit Null füllen.
- **Erster Fill setzt eine harte effektive Hebelgrenze:**−50% sofortiger
  Marksprung braucht >50% Nominal als tatsächliche Margin inklusive
  Maintenance-/Closefeeschutz. Effektiv<2×, auch wenn Broker10× auswählbar.
  Setting, Nominal und gestellte Sicherheiten getrennt berichten.
- **Geplante günstige Fills sind kein sofort verfügbarer Riskgewinn:**
  maximaler Kaufpreis unter aktuellem Mark kann in einer naiven Projektion
  Equity erhöhen. Erster konservativer Futuresrechner lehnt diese Bounds ab;
  keine aktuelle Liquidation/Kontogrenze durch hypothetischen Kauf heilen.
- **Tiervergleich muss den ganzen Stresspfad decken:** nur Maintenance am
  niedrigeren Stresspreis kann obere schon durchlaufene Stufen unterschätzen.
  Konservativen Maximalsatz zwischen aktuellem/Entry-/First-fill-Mark und
  Stress verwenden, unvollständige Grenzen ablehnen; nicht als historischen
  echten Brokerliquidationspreis etikettieren.
- **Futurespreisart muss Candlegrenzen überleben:** ein neutraler BTCUSDT-
  Candle könnte unbeabsichtigt im alten Spotkern landen. Neue Daten behalten
  USDT-M/Trade-Mark-Index im Symbol und Digest; keine neutrale Konvertierung
  ohne ausdrücklichen Futuresadapter. Snapshotcoverage beweist nur OHLC.
- **Fundingseiten sind kein Datumsexport:** Classic-V2 bietet pageNo/pageSize,
  keinen dokumentierten Zeitraumfilter. Separates Fundingformat allein belegt
  keine vollständige Historie. Fehlende Raten weder mit Null noch aktueller
  Kadenz auffüllen; Preisarchive allein noch kein kompletter Nettobacktest.
- **Messhash benennen:** kanonischer Hash des dekodierten Responseobjekts
  ist kein Rohbytehash. Importquittung hält beide Funktionen getrennt:
  OHLC-Datendigest/Dateihash und ausdrücklich decoded_response_sha256.
- **Hostunittest ist keine pytest-Umgebung:** breite Marketdata-Discovery
  umfasst pytest-Paperfeedfälle. Ohne Hostpytest gezielt unittest-Futuresfälle
  und vollständige Marktdaten-/Workerfälle im vorhandenen gepinnten Container.
- **Marginbudget ist nicht Fundingnettostand:** Kapitalzuordnung getrennt
  von signed isoliertem Saldo halten. Fundingcredit darf nicht scheinbar die
  eigene Marginkapitalgrenze verletzen oder automatisch neue Budgets erlauben.
  Zinsen/Fees einmal buchen; Kostenepoche nicht nach jedem Close zurücksetzen.
- **Ereignisledger darf bekannte Verluste nicht wegvalidieren:** actual Gap/
  Close/Fundingdefizit signed erhalten, keinen Liquidations-/Stopfill erfinden.
  Reine Buchung ist keine nachträgliche Kaufgenehmigung; Kosten-/Riskkontrollen
  vor künftigen Intents bleiben zwingend. Späterer Marginpuffer heilt keinen Halt.
- **Reserveshortfall nicht zu Dauerhalt machen:** kleiner normaler Verlust
  kann zukünftige volle Budgetdeckung verhindern, ohne6%/8% oder aktuelle
  isolierte Equity zu verletzen. Finanzierungs-/Kaufblock separat ausweisen.
- **Neue Revision schützt nicht allein vor semantischen Duplikaten:** gleicher
  Fundingtimestamp braucht own-symbol Once-Prüfung. Globale Broker-Fill-ID-
  Dedupe bleibt zusätzlich erforderlich; Hashkette ersetzt kein persistentes CAS.
- **Broker2× plus Puffer braucht zeitlichen Nachweis:** Zusatzmargin nach dem
  ersten Fill kann vor einem sofortigen Gap zu spät kommen. Ein Ledgerfill mit
  gestelltem Puffer ist deklarierte Evidence, kein Nachweis atomarer Brokerdeckung.
- **Funding-V3 ist aktuell nur90 Tage:** zusätzliche Cursorpages oder heute
  gelesene Raten beweisen keine dreijährige damalige Historie. Downloadcenter
  OHLC/Trades/Depth und persönliche Fundingabrechnungen nicht gleichsetzen.
- **Teilfill braucht keinen zweiten Margintransfer:** ein späteres Fragment
  darf0 Zusatzmargin haben, wenn vorher bereits genug gestellt wurde. Margin
  bleibt als eigener Betrag gebucht, nicht automatisch je Fragment verdoppelt.
- **Testzahlen gezielt ändern:** numerische Stringersetzung kann zufällig
  Git-Hashes oder historische Abnahmen verändern. Ganze aktuelle Testangaben
  mit Abschnittskontext ersetzen und Diff vor dem Commit prüfen.
- **Funding aus Kaufmargin braucht gedecktes Kostenposting:** Debit vom
  isolierten Nettostand plus reduzierte ungenutzte Kostenreserve darf keinen
  ungedeckten Cashspielraum freigeben. Wiederherstellung bis zum tatsächlich
  ausstehenden Principaldebit explizit buchen, ohne Kaufbudget oder Kosten
  nochmals zu erhöhen; kein automatischer Nachschuss.
- **Pending ist kein Timeoutbudget:** ein möglicherweise gesendeter Auftrag
  darf Reserven nicht durch Ablauf/lokalen Storno freigeben. Exakte gebuchte
  Terminalsummen und eigener Orderkontext erforderlich; keine blinden Retries.
- **Forschungs-ID-Listen sind keine persistente Dedupe:**1024er Listen nie
  leeren, bei Kapazität stoppen. Neuer Wrapper über altem Ledger beweist keine
  früheren IDs/Orders; Restart/unklare Commits brauchen echten Journalspeicher.
- **Maximalpreis-Vollfill beweist keine Teilfillfolge:** günstigeres erstes
  Fragment senkt den−50%-Stressanker für spätere höhere Fills. Erste Projektion
  nicht als laufende Restfill-/Dispatchgenehmigung wiederverwenden; kausale
  Restfillhülle/Gaps vor Integration separat prüfen.
- **Wrapperhalt nicht in alte Ledgerhashkette hineinschreiben:** ungeplante
  bekannte Fills normal buchen, separate terminale Abgleichssperre im neuen
  Statehash binden. Ledgertransition und Wrapperledger müssen übereinstimmen.
- **Restfilldeckung braucht gestellten Nettostand:** ungenutzte Intentmargin
  ist kein aktuelles Collateral. Futuretransfer/Fundingrestoration nicht in
  den vorhandenen oder vollständigen Restfill-Gapendpunkt hineinsimulieren.
- **Kosten an beiden Gapendpunkten sichern:** Preislimit unter Stressmark
  kann hypothetischen Restfillprofit ergeben. Dessen Kostendeckung heilt
  nicht die fehlende Reserve vor dem ersten weiteren Fill. Nullrestmenge mit
  voller Feehülle plus freie Kostenreserve separat prüfen.
- **Riskcovered setzt Orderstatus nicht zurück:** ein positiver reiner Befund
  beweist keine erfolgreiche Stornierung, Brokerpuffer-/Restartherkunft oder
  die ursprüngliche Strategiezyklusbindung. Unknown bleibt bis echtem Abgleich.

- **Terminalabgleich ist kein neuer Fill:** echter RSI-Rearm seit dem letzten
  Teilfill bleibt bei bestätigtem Teilstorno erhalten. Neue tatsächliche
  Kauffragmente setzen Rearm zurück, bloßes terminales Ack nicht.
- **Kauffill ist keine neue Tradebeobachtung:** günstiger Fill plus vorheriger
  hoher H4-Close beweist keinen sofortigen +5%-Gewinn. Schutz nur mit später
  beobachtetem Close aktivieren; bekannte Nachschutz-Fills buchen/quarantänisieren.
- **Altorder nach vollständigem Verkauf bindet alten Zyklus:** später bekannter
  Kauf kann den wirtschaftlichen Ledgerzyklus wieder öffnen. Nicht als normale
  neue Kaufstufe zählen und nicht durch Reset globale Quarantäne entfernen.
- **Insolvente Mitternacht nicht positiv erfinden:** DailyBasis braucht positive
  Equity. Bei bereits terminalem Halt bekannte Marks weiter buchen und alte
  Basis behalten; Intraday keinen fehlenden Mitternachtswert nachholen.

- **Jüngste Fundingraten ersetzen kein altes Fenster:** pageNo ohne Datefilter
  kann nur270 aktuelle Ereignisse liefern. Eigenen jüngsten Snapshot speichern;
  angefragtes altes Fenster bleibt leer, keine Nullrates/Zeitenverschiebung.
- **Kalender ist eine Annahme, keine Quellenautorität:** aktuelle8h-Abstände
  beweisen damalige Abrechnungsintervalle nicht. Missing und Unexpected inklusive
  innerer Lücken prüfen; Coverage gegen deklarierte Zeiten ersetzt keinen
  historischen Schedule-/Kosten-/Marginbeleg oder wirtschaftliches Profil.
- **Fundingpages müssen wirklich fortschreiten:** kurze Page nicht schon als
  volle Vergangenheit interpretieren. Gleiche Grenze deduplizieren, widersprechende
  Rates/nicht fortschreitende Pages/Kapazitätserreichung ohne Erfolgsreceipt.
- **Create-only Netzwerkrerun braucht neues Verzeichnis:** fehlgeschlagenen
  sandboxgesperrten Lauf erhalten; getrennt autorisierter Zugriff darf keine
  halbfertigen Artefakte überschreiben oder Fehlreceipt als Erfolg ausgeben.
- **Fundingoffsets sind native Daten:** Binanceabrechnungen2022–2025 teilweise
  bis29ms nach voller8h-Grenze. Originalzeit erhalten; Bucketdiagnose ist kein
  stilles Runden oder Beleg der kausalen Abrechnungsreihenfolge.
- **Vorhandene Rate ist kein exakter Fundingnominalpreis:** je BTC/ETH1369
  alte Binanceereignisse ohne Settlementmark. Native Mark-H4 vollständig,
  aber H4open/close nicht als exakten Millisekundenmark ausgeben. Späterer
  Kostenvergleich braucht deklarierte Nominalreferenz/Kostenhülle.
- **Venuevergleich braucht eigene Preise und Identität:** Q38 erlaubt Binance
  ausdrücklich als separate Forschung; Bitget bleibt Handelsziel. Keine
  Binancefunding-Beimischung in behauptete native Bitgetperformance.
- **Gesamtfenster und Pagefenster unterscheiden:** eine begrenzte1000-H4-URL
  nicht für den gesamten6576-H4-Lauf zur Vorprüfung konstruieren. Gesamtfenster
  vor IO separat prüfen, jede tatsächliche Query auf ihre Pagegrenze begrenzen.
- **Rootreceipt ist kein Dedupe-Restore:** vollständige immutable ID-Historie
  bindet Membership, der kleine Snapshotroot lädt allein keine IDs zurück.
  Langjournal vollständig aus Genesis falten, keine1024-Tuples leeren.
- **Gültiges Präfix kann einen verlorenen ganzen Tail verbergen:** letzten
  bestätigten Receipt separat halten und als `minimum_receipt` beim Restore
  prüfen. Ohne solchen Anker belegt die Dateikette nicht den letzten Ack.
- **Unknownwrite ist kein No-write:** fehlende fsync-Bestätigung kann trotz
  vorhandener voller Zeile auftreten; sperren/close/readback. Kurzwrite
  dagegen bleibt unvollständig; keine automatische Tailreparatur/Retry.
- **Dreijahresmechanik ist keine Futuresrendite:**6576 synthetische Frames
  und7672 behaltene IDs belegen Journal/Restore. Echte Binance-Nettoforschung
  braucht Gebühren/Fundingnominal-/Ausführungskontrakt und passende echte
  Kohorte; BTC/ETH plus synthetischer dritter Coin ist keine native3-Symbol-Performance.
- **Mehr Stundenkerzen sind keine garantierten Nachkäufe:** RSI-Rearm und5%
  Abstand bleiben gleichzeitig erforderlich; gemeinsame−50%-Stressprüfung
  kann größere Stufen sperren. Nur gleicher Kandidatenpool, Kosten und volle
  Slotkapitalplanung ergeben einen brauchbaren H1/H4-Vergleich.
- **Native Spothistorie kann verkürzte Kerzen enthalten:** Binance2023-03-24
  12h vorzeitig geschlossen,13h fehlt. Originalschlusszeit erhalten, denselben
  Vierstundenblock vor Performance für beide Varianten ausschließen; Indikatoren
  neu starten, Holdings/Stopps/Halts/alle Belege erhalten. Keine Ersatzpreise.
- **Liquidation verbraucht gestellte Margin, nicht die ganze Reststaffel:**
  bei Q41–Q43 verlorene Margin nicht als neue volle Slotreserve ansetzen.
  Ungestellte Stufen separat behalten; keine Rettungsüberweisung voraussetzen.
  Terminalreststand/Fees/Versicherungsdeckung ausdrücklich abgleichen,
  Gapminus nicht still nullen. Die1%-Kostenreserve ist nicht automatisch
  bei jedem Hebel ausreichend.
- **First-fill-Stresspreis ist keine aktuelle Initialmarginbasis:** neue
  verbilligte Positionen aus tatsächlichem Einstand/Mark modellieren; alten
  First-fill-Anker nur für getrennte Stressdiagnose verwenden.
- **Kostenreserve pro neuem Zyklus, keine Gebührenerstattung:** bei Q41–Q43
  normale Abschlüsse setzen den Kostenzähler für den nächsten Basket zurück.
  Cash/Nettoergebnis behalten alle bezahlten Gebühren; tatsächliche
  Überschreitungen bleiben Budgetfehler. Keine Wiederbelegung liquidierter Slots.
- **Neuer Kapitalkern ist keine Order-/RSI-/Restoreautorität:** synthetische
  Vollfills/immutable Hashwurzel ersetzen weder Pending-/Teilfillabgleich
  noch geschlossene Signalprüfung oder vollständigen Journalrestore.
- **H1-Schutz ist kein H1-Einstieg:** im neuen Q41–Q43-Signaladapter aggregieren
  ausschließlich vier vollständige H1-Trade-Kerzen einen H4-RSI-Eingang.
  Keine zusätzliche Unter30-Bestätigung oder RSI-Rearm pro Stunde.
- **Markbewertung ist kein neuer Tradepreis:** exakt vor Funding bewerten,
  ohne einen alten Close nach billigem Fill als Gewinnschutz zu interpretieren.
  Erst neue Tradebeobachtung aktiviert+5%; der geschlossene H1-Stop ist kausal.
- **Beobachtete Liquidation verschwindet nicht durch Erholung:** der neue
  Signaladapter hält die Abrechnungspflicht bis zum typisierten terminalen
  Beleg fest, auch wenn eine spätere Markbewertung wieder solvent aussieht.
  Normale Exitfills/neue Einstiege können diese Pflicht nicht umgehen.
- **8h-Fundingbuckets sind keine garantierte native Frequenz:** SOL liefert im
  November2022 zusätzlich75 verschiedene Abrechnungen innerhalb solcher
  Buckets. Behalten, nicht deduplizieren oder auf8h abrunden. Ein falsches
  Kalenderdiagnoseflag beweist hier keine doppelten nativen Timestamps.
- **Native H4 ist nicht immer identisch zu aggregierter H1:** in der neuen
  BTC/ETH-Quelle je zwei Trade- und eine Mark-H4-Abweichung zum alten Import.
  Alte Quellen unverändert lassen; beide neuen Stopvarianten müssen aus
  derselben H1-Achse ihre H4-Signale erzeugen. Ursache nicht attestiert.
- **H1-Langlauf braucht mehr als100000 IDs:** allein26304 Stunden mit vier
  feineren Quotes plus Close überschreiten das alte Maximum. Eigene versionierte
  Politik in neuer Genesis verwenden; alte IDs/Hashes nicht löschen oder
  bestehende Profile still auf größere Grenzen umstellen.
- **CapitalPlan hat einen init=False-Discriminator:** allgemeiner Snapshotdecode
  kann `capital_policy` nicht als Konstruktorargument übergeben. Im neuen
  Journal ausdrücklich prüfen und den unveränderten Basisplan dekodieren;
  weder Legacycodec erweitern noch Policy beim Restore verlieren.
- **JSON-Feldordnung ist keine Funktionsargumentordnung:** Journalargumente
  gemäß fester typisierter Schematabelle lesen, nicht nach der sortierten
  JSON-Dictionary-Reihenfolge an Reducer weiterreichen.
- **Native Binance-Kerzen haben ein Venuepräfix:** H1-Quellen verwenden
  BINANCE:<ticker>:USDT-M:<kind>, Header weiterhin den nativen Ticker.
  Neue Ledgerpläne daher mit BINANCE:<ticker> erzeugen; keine Quellumschreibung.
- **Funding an voller Stunde kollidiert sonst mit Tagesphasen:**10937 native
  Abrechnungen liegen exakt auf H. Vollständige Settlement-Markbewertung vor
  Tagesbasis in valued_hour einfrieren, dann atomaren Fundingbatch;
  kein Markphase0 nach Tagesphase1 oder Millisekunden-Shifting.
- **Datasetdigest einmal pro unveränderlichem Stream berechnen:** property
  serialisiert das ganze Dataset. In jeder Fundingreferenz erneut auswerten
  erzeugt unnötige quadratische Arbeit; validierten Digest vorher binden.
- **Isolierte Versicherung ist im neuen Vergleich eine erklärte Annahme:**
  negatives Terminalsaldo nicht still nullen; Gutschrift separat buchen und
  reporten. Kein historischer Brokerbeleg; kein Preisrecovery vor Liquidationsabschluss.
- **Gleichzeitige Käufe brauchen gleichzeitige vollständige Markevidenz:**
  nach dem ersten Fill ist ledger.as_of verändert. Markbewertung ausdrücklich
  auf den Ausführungszeitpunkt setzen, sonst sperrt incomplete_mark_batch
  den zweiten bis fünften Slot. Ausstiege an +1s, Bewertung/Restoration/Käufe
  an +2s mit denselben frischen Openreferenzen.
- **Große Datenkohorte auf kleinem Host nur einmal halten:** getrennte
  Prozessworker laden den gesamten Bestand erneut. Auf dem2-GB-Entwicklungshost
  sequenziell, ohne Cockpitdienste zu stoppen. Gescheiterte/unterbrochene
  Verzeichnisse ohne Erfolgsreceipt erhalten, nicht überschreiben.
- **Kapitalhashbeschleunigung muss byteidentisch sein:** gecachte kanonische
  JSON-Fragmente nur für validierte tief unveränderliche Records. Keine neuen
  Felder/Hashdomänen, keine Historykürzung; vollständiger alter Journalrestore
  plus Primitive-/Hash-/Ersatzobjektvergleiche vor längerem Lauf.
- **Bruttofunding ist kein tatsächlicher eigener Cashverbrauch:** erhaltene
  Credits können spätere Debits im selben isolierten Basket decken. Neue
  capital-cash/2-Politik separat; alte Budget-/Hashsemantik nicht ändern.
  Bereits bezahlte Restoration bleibt bis Abschluss eigenes ausgegebenes Cash.
- **Leere Slots beanspruchen noch keine vollständige Range:** aktive/neue
  Ranges bleiben voll finanziert, nach kleinem Verlust nicht sämtliche Käufe
  blockieren. Tatsächlich fünfte Range bei Cashmangel weiter verweigern;
  kein Verkleinern anderer Baskets oder Zugriff auf Manual-/Liquidationsreserve.
- **Neue Budgetidentität ist keine neue Fundingannahme:** Fundingreferenzen
  bleiben an eingefrorene Economics gebunden; Cashplan und Journalprotokoll
  binden die Korrektur. declared_exit muss weiterhin das vollständige exakt
  passende Szenarioprofil vergleichen, auch mit explizitem Cashplan.
- **H1-Einstieg braucht eigene Identität:** Keine Standardfelder an eingefrorene
  CapitalSignalProfile anhängen. Eigene H1-Policy/Journalgenesis dekodieren;
  RSI nur aus geschlossenen nativen H1-Kerzen, Nachkaufrearm erst nach echtem
  Fill und anschließendem RSI>30. H4-Schutz/Einstieg nicht verwechseln.
- **Dreijahresfenster beweist keinen Dreijahreshandel:** IP-080 endet durch
  Kontobudgethalt am2023-01-16. Letzten Abschluss/Halt und tatsächlich
  ausgeführte Stufen neben Netto/DD berichten; mittlere Margin enthält
  danach Jahre ohne Positionen. Keine annualisierte Renditehochrechnung.
- **Q44 ist eng:** Nur positiver eigener vollständiger normaler Abschlussnetto
  deckt gesamten Kostenüberhang; keine Extra-Cashbuchung. Vorher offene
  Budgethaltes bleiben terminal, ebenso Teilverkaufs-/Liquidationsfälle.
  Unrealisierte oder fremde Gewinne sind keine freigegebene Finanzierung.
- **Fundingzahlung und Walletbacking unterscheiden:** Q45 reserved-cash/4
  bucht Funding weiter im eigenen isolierten Saldo. Ein darüber hinaus
  belasteter Kostenquotenanspruch ist keine zusätzliche Zahlung.
  Tatsächlich gezahlte Restoration/Fees bleiben jedoch Walletverbrauch.
  Gebührengeld vor Restoration zurückhalten; nie manual/unverbrauchte
  Stufen als Rettungsmargin verwenden. Nur neuer Trigger nutzt die gleiche
  Kapazität wie der neue Restorationbetrag; historische Trigger eingefroren.
  Wegfall des globalen Quotenhalts hebt Initialmargin/Liquidation nicht auf.
- **Rundung ist keine erschöpfte Barreserve:** IP-083 zeigt19 reine XRP-
  Marginablehnungen unter1E−8 bei7,77–14,01 USDT verfügbarer eigener
  Restoration. Abgerundete Restoration plus exakt verglichene Initialmargin
  und Mengenraster erzeugen die Modellbremse. Ein weiterer solcher Fall hat
  zusätzlich Preisbound; größere neun Marginfehlbeträge gehören zu ersten
  Markpremiumkäufen. Vor einer Korrektur echte Geld-/Brokerpräzision belegen;
  keine pauschale Fundingdepletion behaupten oder heimliche Epsilonmargin.
- **Ablehnungsgründe überlappen:**29 Margin- plus32 Preisgrenzentreffer sind
  51 Versuche/34 Coin-Zyklus-Stufen.50 Versuchen/33 Stufen folgt ein echter
  späterer Fill. Geldfehlbeträge aus Wiederholungsversuchen nicht addieren.
- **Evidence wirklich exportieren prüfen:** `snapshot.primitive` rekursiert
  nicht durch Dictionaries; Werte explizit normalisieren. JSON-Texthelper
  nicht an Binärwriter übergeben. Vollständiger Evidence-Byte-Roundtrip gehört
  zur gezielten Prüfung; fehlerhafte Exportordner erhalten keinen Erfolgsreceipt.
- **Paperplanung ist noch kein Futures-Kontostand:** gespeicherte3–7-Obergrenze
  darf weder Spotcash noch historische Backtestendstände in eine aktuelle
  Futures-Kapitalempfehlung umdeuten.7 ist keine Gewinnfreigabe. Alle offenen
  Restkauf-/Manual-/Kostenreserven und verfügbare verschiedene Assets prüfen;
  kleineres Limit wartet auf Abschlüsse. Aktuell recommendation=null bis IP-090.
- **SELECT FOR UPDATE benötigt Tabellenrechte:** Runtime darf Accounts/
  Memberships nicht ändern. Erste Paper-Einstellungsrevision deshalb mit
  kontobezogenem Advisory-TX-Lock serialisieren; keine UPDATE-Grants an
  fremde Kerntabellen hinzufügen. Einstellung/Audit committen vor Erfolg.
- **Fundingwissen ist kein Handelsquote:** verspätete native Raten nur mit
  eigener exakter Bewertung oder dem bestätigten eigenen Q49-Minutenvertrag
  und unverändertem früherem Zustand buchen.
  Neuer geschlossener RSI aktualisiert keine echte Bid/Ask-Uhr. Forecasts und
  spätere Tickerpreise sind kein Ersatz. Quellenfortsetzung bindet den fsync-
  bestätigten gesamten Settlementbefehl und revalidiert native History.
  Liquidationsbedarf bleibt vor erholten neueren Quotes abzugleichen.
  Classic-History liefert keinen Settlementmark; der native Minutencollector
  liefert eine deklarierte Modellreferenz, noch keinen laufenden Fundingdienst.
- **Mark-Minuten-Open belegt keinen Broker-Settlementkurs:** eigener Minuten-
  Typ statt Änderung des eingefrorenen H1/H4-ResearchCandle. Native Kerze exakt
  zum Fundingzeitpunkt auswählen, vollständig archivieren und Unsicherheit
  deklarieren. Reale Minutenquelle ist kein stiller Ersatz für den exakten
  Papervertrag; Q49 ist bestätigt und nutzt einen eigenen Modelljournalbefehl.
- **Minute schließt später als das Einstiegsfenster:** native Fundingminute erst
  nach60s bekannt.30s-H1-RSI-Fenster nicht verlängern, keinen rückwirkenden Fill
  nach Kenntnis simulieren. Abrechnung hält alte echte Quoteuhr; frische Quotes
  erlauben danach nur die weiterhin tatsächlich gültigen Handelsbedingungen.
  Volle OHLC-/Erfassungszeit-/Policy-/Quellenbindung statt bloß nativer IDs
  prüfen; exakte und Modellreceipts sind nicht austauschbar.
- **Statusdatei ist kein neuer Quote:** private Publikation bleibt ein eigener
  Commit hinter dem Journal. Frische und30s-RSI-Fenster bei jedem Lesen aus
  echten gespeicherten Quote-/H1-Uhren berechnen; Republish erneuert sie nie.
  Unknown-write stoppt weitere Workerfetches. Publizierten Receipt als
  minimum_receipt beim vollen Journalrestore belegen, bevor ein zurückliegender
  Lesestand repariert wird; keine Recovery aus bloßem UI-/Statussnapshot.
- **Quellenfortschritt gehört zum bestätigten Journal:** native Funding kann
  bereits committed sein, obwohl Quotes/Status noch fehlen. Beide archivierten
  Quellenreferenzen und vollständigen Modellbefehl im selben Journalhead halten;
  Neustart mit publiziertem Mindestreceipt vollständig replayen, Originalantworten
  offline revalidieren und frische Quotes holen. Keine doppelte Buchung und kein
  Update einer losgelösten Cursordatei vor fsync. Unbekannte Archivacknowledgements
  sperren weitere Abrufe derselben Instanz; Teilkohorten ohne Receipt erhalten.
  Bounded Launcher benötigt eine vertrauenswürdige eigene Kapital-/Genesisbindung;
  weder vorhandene Backtestergebnisse noch UUID-Argumente erzeugen Paperkapital.
- **Neueste DBrevision ist kein erfundener Zwischenwert:** gebundener Worker
  liest aktuelle eigene013-Einstellung per readonly RLS und übernimmt genau
  diese Revision in einem eigenen account_settings-Journalbefehl. Keine
  Rücksetzung auf0 und keine fiktive Kette mit unveränderten2/3-Werten.
  Vor Quote-/Fundingcommit Konto/Epoche/Rolle/Settings erneut lesen; DB und
  Dateijournal sind keine gemeinsame Transaktion. Open-Budgets und finanzierte
  Plätze wachsen nicht mit dem UIlimit. Native Warmupgenesis bleibt Mitternacht:
  für einen beliebigen H1-Handelsbeginn16–39h wählen. Vorhandener eigener
  Status verbietet auch unter anderem Journalpfad eine neue Kapitalallokation.
- **APIalias in mehreren Compose-Netzen ist mehrdeutig:** der lokale
  native Cockpittest ist zusätzlich im Datenbanknetz, in dem die normale API
  ebenfalls `api` heißt. Direkte signierte Fixtureabrufe verbinden explizit
  zum Testservice und behalten Zertifikatsprüfung/SNI `api`; niemals deshalb
  TLS abschalten. Das Cockpit nutzt seinen separaten internen Prüfnetzalias.
  Synthetische Sitzungen gehören ausschließlich in den geschützten bestehenden
  Fixturemount. Ein erfolgreicher nativer Workercommit allein belegt noch
  keine Cockpitabnahme; erst nach SSR/Settings/Restore/Stale/Pause Receipt erzeugen.
- **Empfehlung ist keine Kapitalallokation:** aktuelle native Mindestorders
  und freies eigenes Cash reichen allein nicht. Feste finanzierte Ranges,
  alle offenen regulären/manuellen/Kostenreserven und Liquidationsreste
  berücksichtigen. Settingsrevision und echte Quote-/Instrument-/H1-Uhren
  beim APIlesen prüfen; kein Republish zur Frischeerneuerung. Geänderte Grids
  schließen Kandidaten aus der Empfehlung aus, ändern keine offene Strategie.
  Ausfall des zusätzlichen unsigned Instrumentabrufs hält nur die Empfehlung
  zurück und erzeugt keine neue finanzielle Sperre.
- **Gewinnetappe ist kein neuer Kontostand:** eigenes tatsächliches Ledgernetto
  inklusive aller Verluste/Kosten/Funding und drei neue volle Abschlüsse prüfen.
  Teilverkauf/Buchgewinn zählt nicht. Zugeordneten Gewinn nur planen, niemals
  Cash oder Risikobasen erhöhen. Alte offene Budgetepochen und aufgeschobene
  Erhöhungen reservieren; freie Kandidaten erst nach Abschluss aktualisieren.
  Neue Allokation darf keine alten Gewinnetappen importieren. Ein realer
  Fünf-Coin-Pool finanziert keine Plätze6/7 und erhöht Volumen nicht vorzeitig.

- Recovery während eines bounded Accountlaufs benötigt freie **Journal- und
  Publikationswriter** im Zwischenzyklus. Vor dem Wait beide schließen und im
  Folgezyklus den neuesten publizierten Mindestreceipt vollständig restaurieren.
  Busy-Erkennung nur beim Erwerb; Quelle/Appendfehler danach stoppen, auch
  bei `BlockingIOError`. Unbestätigte Finanzbefehle niemals blind wiederholen.
  Alte Revision/Digest/Quote vor teurem Replay ablehnen; aktuelle Projektion
  ersetzt keine volle gesperrte Actor-/Journal-/Budgetprüfung. Vollreplay kann
  BFF-Fristen überschreiten: Recovery8s/Client10s, sonst5s. Größere Journale
  brauchen eigene Betriebsabnahme. HTTPS/SSR mit injizierter synthetischer Quelle
  belegt weder Browserklick/MFA noch native Marktperformance.
- Classic-Demo benötigt eigenen Demo Key und `paptrading: 1`; der gleiche
  APIhost/Header ist kein Key-/UID-/Betriebsfreigabenachweis. Niemals vorhandene
  Realkonto-Readkeys als Demo-Tradekeys übernehmen. Eine Orderbestätigung,
  fehlende Order-ID oder Not-found nach Timeout ist kein Fill beziehungsweise
  Nichtexistenzbeweis. Command/Unknown-Zustand vor Versand dauerhaft speichern;
  `clientOid` allein legitimiert keine Place-Wiederholung. IOC-Teilfill nach
  Storno bleibt offene Menge. Positionsgleichheit beweist keine Orderfreiheit/
  Nettoabrechnung; Normal-/Triggerorders und eigenes Cash separat abgleichen.
  Classic fill-history ist laut Anbieter nicht im Demo unterstützt: keine
  Paperkosten oder erfundenen Fill-/Funding-IDs als native Abrechnung ausgeben.
- Eine persistente Demo-Attemptbestätigung braucht Journal-fsync/Readback
  **und** privaten atomaren Mindestreceipt vor Rückgabe. Fehler dazwischen
  stoppen den Writer; validen vollständigen Unknownsuffix beim Restore
  erhalten und erneut fsyncen, beschädigten Tail nicht abschneiden.
  Private Checkpoints sind zusätzliche Trunkierungsanker, keine Signaturen
  gegen den eigenen Filesystembesitzer. Separater Mindestreceipt entdeckt
  gemeinsames Journal-/Checkpoint-Rollback. Pfadflock schützt nicht automatisch
  andere Outboxes/Keys derselben UID: ursprüngliche Kontopfadregistry und
  Signal-/Stageidentität vor Brokerdispatch separat binden. Wiederholtes
  Prepare darf eine terminale oder unklare eigene Order niemals zurücksetzen.
- Classic Pending benötigt explizit `live` **und** `partially_filled` plus
  `normal_plan`/`track_plan`/`profit_loss`. Keine Coin-/Orderfilter für
  Kontoabdeckung. Kurze nichtleere Seite ist kein Endnachweis; jeden endId
  korrekt weiterführen, Duplikate/Regressionen ablehnen. Erschöpfte Pagination
  beweist wegen nativer Defaultzeitfenster keine globale ältere Orderfreiheit.
  Eigene ursprüngliche Mengen-/Cashbasis nicht aus der Prüfung selbst ableiten.
  Account-Equity enthält uPnL bereits. Empty-Pending beweist keinen Nullfill
  einer Unknown-Order. Snapshotmatch erteilt keine Ledger-/Versandfreigabe.

- Demo-Registry muss vor tatsächlichem Executorzugriff einen ursprünglichen
  gemeinsamen Root für alle Owner/Keys festlegen. UIDschlüssel ohne Tenant/
  Credentialref; immutable Originalbinding und Journalpfad/Inode erhalten.
  Erfolgreich reservierter Claim plus fehlende Genesis ist kein Anlass für
  Reset/Adoption/zweiten Pfad. Busy schreibt nichts; Originaldateiaustausch
  stoppt bis Close/Vollrestore. Eine andere Registry bzw. trusted-owner-
  Rollback wird dadurch nicht global verhindert. Lokaler Claim beweist keine
  native Demo-Key-/UID-/IP-/Rechteprovenienz und erlaubt keinen Brokerdispatch.

- Demo-Readrequests vom alten dreipfadigen Realkonto-Readvertrag trennen:
  gleicher Brokerhost macht Profile nicht austauschbar. paptrading1 allein
  beweist keine Demo-Keyprovenienz. Provider muss geschützten Purposebeleg
  halten; Revision/Key/Parent/IP/Expiry und Original-Outboxreceipt vor/nach
  jedem GET exakt prüfen. Identity mit UID/Parent/Einzel-IP/Readrechten zuerst;
  kein writable-key-/Livefallback. Langsamer Cohort darf die5s-Frischegrenze
  nicht verlängern. Mock-HTTPS und Hashes ersetzen keine native Abnahme.

- Demo-Credentials benötigen eigene authentifizierte Purpose-/Scopebindung.
  Alten real_read_only Store nicht umetikettieren; Demo/Normal-AAD-Domains
  trennen und tatsächlichen vollständigen Ciphertext/Storage/Spec/Berechtigung
  nach Decrypt erneut lesen. Kein plaintext cache nach Pause/Widerruf/Fork.
  Crypto-Purposebindung ist kein nativer Nachweis der Bitget-Demo-Keyerstellung
  und keine aktuelle DB-/Epoch-/Passkey-Berechtigung ohne tatsächlichen Reader.

- Eigener Demo-DB-Reader muss aktuelles SESSION_USER/Tenant/User, Epoch,
  Reauth und ready-Account prüfen; DB-GUCs und alte erfolgreiche Reads reichen
  nicht. Kurze Servicefreigaben sind vertrauenswürdige verifizierte Claims,
  keine SQL-Signatur-/Passkeyverifikation. Bei Ablauf nach Write müssen Secret
  und Audit gemeinsam zurückrollen; bei unbekanntem Commit niemals blind retry.
  Keyloser Widerruf adressiert die exakte eigene Connection-UUID mit CAS;
  Keyersatz/Rebinding brauchen einen eigenen geprüften Vertrag.
  TRUNCATE mit referenzierter Audittabelle kann bereits vor dem eigenen Trigger
  am Fremdschlüssel scheitern; beide Tabellen im zurückrollenden Negativtest
  adressieren, um den expliziten Truncateguard tatsächlich zu erreichen.

- Demo-Passkey-Purpose braucht eigene Proofeingänge/Metadata, Audience, Kind
  und Ziele; alte007/008-Normalgrants nicht umetikettieren. Factorregistry,
  Slot/Counter-CAS und passive Clock-/Receiptdecoder dürfen unverändert geteilt
  bleiben. Eine JTI-Uniqueconstraint im Demoledger ist keine gemeinsame
  globale Registry beider Ledger. Consume muss vor Handle/Final-Lock committen.
  Der aktuelle Demo-Final-Lock erwartet ursprüngliche Metadaten auch nach dem
  Callerblock; eine014-Mutation braucht einen eigenen Post-Write-Completioncheck,
  sonst verwirft der Check die beabsichtigte Metadatenänderung.

- Demo-Writeabschluss verwendet den eigenen016-Executionlock und Post-Write-
  Check, nicht015s alte-Metadaten-Nachprüfung. Completion nur in derselben
  finalen Locktransaktion; failed-Tombstone beim erneuten Executionlock prüfen.
  Bei unbekanntem finalem Commit keinen Write erneut senden oder erfolgreichen
  Audit überschreiben. Aktueller Stand kann beim Replay bereits den neuen
  Datensatz zeigen und deshalb `concurrent_change` statt `access_denied` melden.
  Bei neuen Completion-FKs Truncatenegativtests auf sämtliche Childtabellen
  erweitern, damit sie den eigenen Trigger tatsächlich erreichen.

- Ein gemergter Cockpit-PR ersetzt keine laufenden Container. Am17.11.
  enthielt der tatsächlich laufende Stand vom09.11. keine Demo-Route;
  die Plattform hatte nur001–012. Route sichtbar machen, native Keyeingabe
  verdrahten und öffentlich ausrollen sind unterschiedliche Voraussetzungen.
  Eine Änderung des Verfügbarkeitsflags installiert keinen privaten Provider.
