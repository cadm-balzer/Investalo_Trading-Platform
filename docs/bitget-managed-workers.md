# Eigene Bitget-Worker pro Nutzerkonto

Der Host ordnet eingeladenen Nutzern mit aktivem persönlichem Mandanten
ein Echtgeldkonto zu. Im Cockpit hinterlegen sie ihren Bitget-Futures-Key
per Passkey und setzen das CBT-Handelskapital. Nach bestätigter Verbindung
legt der Host einmal das Konto-Journal an und startet den Worker. Käufe
benötigen die bestehende Passkey-Freigabe für den Echtgelddauerbetrieb.

Für Demo ordnet der Betreiber einmal die Bitget-UID und Parent-UID zu und
bestätigt, dass der Schlüssel im Demo-Modus erstellt wurde. Danach kann
der Nutzer den Demo-Key im Cockpit registrieren und den Demo-Start
anfordern. Der Host startet den zugehörigen Demo-Worker, sobald die Aktion
gespeichert und der Schlüssel bestätigt ist. Vor der ersten Order prüft
der Demo-Worker weiterhin das native Konto.

Die bestehenden Demo- und Echtgeldkonten behalten ihre ursprünglichen
Dienste und Dateien. Zusätzliche Accounts bekommen getrennte Datenbank-
Logins, Verschlüsselungs- und Signaturschlüssel und persistente Journale.
Jedes Konto verwendet die Demo- oder Echtgeld-Freigabe aus seinem eigenen
Cockpit. Der Host erstellt keine Handelsfreigaben. Der Echtgeldstatus und
die Tradingjournal-Zeilen sind weiterhin nach Nutzer und Konto gebunden.

## Installation

1. Migration `032_bitget_managed_workers` einspielen. Die zusätzliche
   Regel aus `infra/postgres/pg_hba.conf` in die aktive Konfiguration
   übernehmen und PostgreSQL neu laden. Bestehende Regeln behalten.
2. Das gepinnte Image aus `infra/docker/demo-trading-runtime.Dockerfile`
   bauen. Auf dem kleinen Server die Builds und größeren Tests
   nacheinander ausführen.
3. `/etc/investalo/bitget-managed-workers.json` als root mit
   Dateimodus `0600` anlegen. `local` ist der echte Produktionspfad zu
   `infra/local`. `project` ist der vorhandene Compose-Projektname und
   `image` die lokale Image-ID im Format `sha256:…`. `egress_ip` braucht
   die wirkliche öffentliche Server-IP für das Bitget-IP-Binding.
   `max_containers` begrenzt die zusätzlichen Credential-Executor und
   Worker zusammen. Ein Live- und ein Demo-Setup für dieselbe Person
   benötigen zusammen vier Plätze. Ein Credential-Executor reserviert
   den Platz für seinen künftigen Worker bereits bei der Einrichtung.
4. Einmal `bitget-managed-workers.py --settings /etc/investalo/bitget-managed-workers.json reconcile`
   ausführen. Damit existieren die privaten Volumes. Das Cockpit mit
   `compose.bitget-managed-workers.yaml` zusätzlich zu den bestehenden
   Demo- und Echtgeld-Overlays erneuern.
5. Die Service- und Timer-Dateien aus `infra/systemd` installieren.
   `ExecStart` muss auf das geprüfte Release-Verzeichnis zeigen.
   Dann `systemctl daemon-reload` und
   `systemctl enable --now investalo-bitget-managed-workers.timer`
   ausführen.

Für ein zusätzliches Demo-Konto führt der Betreiber im selben Release
folgenden Befehl aus und übergibt die bestätigte Identität. Die Option
`--without-ip-binding` ist ausschließlich für Demo-Konten vorgesehen, bei
denen Bitget kein IP-Binding anbietet.

```sh
python3 infra/scripts/bitget-managed-workers.py \
  --settings /etc/investalo/bitget-managed-workers.json assign-demo \
  --tenant TENANT_UUID --user USER_UUID \
  --broker-uid BITGET_UID --parent-uid BITGET_PARENT_UID --created-in-demo-mode
```

Der Timer wiederholt unvollständige Schritte und übernimmt die
vorhandenen Verzeichnisse, Schlüssel, Journale und Container. Bei einem
unvollständigen erstmaligen Echtgeld-Journalstart kann er den authentischen
Startdatensatz erneut lesen. Ein anderes Konto oder ein vorhandener
Container mit abweichendem Image muss vor der weiteren Nutzung
überprüft werden. Bei ausgeschöpfter Kapazität warten neue Dienste.
Laufende Worker bleiben aktiv, auch wenn ihr Konto neue Einstiege pausiert
hat. Aufträge und offene Positionen werden weiter abgeglichen, solange
der Schlüssel dafür gültig ist.
