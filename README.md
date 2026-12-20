# BatteryGuardGui v0.21 – Overlay für das Mains-Repository

In das bestehende Repo BatteryGuardGui kopieren, NICHT dessen Inhalt löschen.
FileSets/PatchSource/PageSettings.qml.patch, patchOptions, setup,
services/BatteryGuardStatus, gitHubInfo und packageDependencies aus der
funktionierenden v0.20 bleiben erhalten. Dieses Update liefert neue QML-Dateien,
aktualisierte Dateiliste, status_service.py und log_views.py.
Keine Änderung an deinem funktionierenden PageSettings-Patch.

## Neu
- Netzstatus, Zeitpunkt der letzten Schutzanforderung, Schutzdetails.
- Virtuelle Quellen separat freigeben und erst dann überwachen. Nicht bei
  aktivem Schutz ändern; mindestens eine physisch klassifizierte Batterie muss
  überwacht bleiben.
- Ereignisprotokoll: bis zu 200 wichtige Ereignisse, gespeichert unter /data.
- Technische Logs: letzte 100 Zeilen der aktuellen runit-Datei, ggf. weniger
  bei großen Logzeilen. TAI64N-Zeitstempel in lokaler Zeit.
- Beide Ansichten bleiben auch bei fehlendem Core-Heartbeat abrufbar, sofern
  der separate Statusdienst läuft und die Dateien verfügbar sind.

BatteryGuard v0.41 ist für alle neuen Funktionen erforderlich. Zuerst Core
aktualisieren und kontrollieren, dann diese GUI aktualisieren und ggf. GUI
neu starten lassen. Die alte v0.20 zeigt zwischenzeitlich mehr Kandidaten an,
aber nicht alle neuen Freigabeinformationen: in dieser Übergangsphase keine
virtuelle Batterie konfigurieren.

    git add -A
    git update-index --chmod=+x setup services/BatteryGuardStatus/run services/BatteryGuardStatus/log/run
    git commit -m "BatteryGuard GUI v0.21"
    git push origin main

    svstat /service/BatteryGuardStatus
    tail -n 40 /var/log/BatteryGuardStatus/current
    dbus -y com.victronenergy.batteryguard /GridStatus GetValue
    dbus -y com.victronenergy.batteryguard /EventLogState GetValue
    dbus -y com.victronenergy.batteryguard /TechnicalLogState GetValue

12 lokale Python-Tests erfolgreich. QML kann hier nicht auf dem echten Venus
OS geprüft werden; der lokale Qt-Linter ist nicht installiert. Dynamische
Loglisten verwenden die bereits auf v0.40 bestätigte Geräte-Listenstruktur.
Bei GUI-Fehler nur BatteryGuardGui zurücksetzen, nicht SetupHelper oder den
Kern deinstallieren. Die Anzeige verändert keine ESS-Einstellungen.
