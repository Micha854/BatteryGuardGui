# BatteryGuardGui v0.23 – Overlay für das bestehende GUI-Repository

In das bestehende Repo BatteryGuardGui kopieren, NICHT dessen Inhalt löschen.
FileSets/PatchSource/PageSettings.qml.patch, patchOptions, setup,
services/BatteryGuardStatus, gitHubInfo und packageDependencies aus der
funktionierenden v0.22 bleiben erhalten. Dieses Update liefert neue QML-Dateien,
aktualisierte Dateiliste, status_service.py und log_views.py.
Keine Änderung an deinem funktionierenden PageSettings-Patch.

## Neu in v0.23
„VRM-Status / Meldungen“: opt-in-Schalter für den separaten Dienst
BatteryGuardVrm (Core-Paket v0.43), Status und lokale Erläuterung.
Die VRM-Alarmregel wird im VRM-Portal eingerichtet. Keine lokalen
Hardwarealarme werden ausgelöst. Details im Core-Paket VRM.txt.

## Neu in v0.22

- Separates Menü für manuelles Aufheben einer aktiven BatteryGuard-Sperre.
  Erst BatteryGuard im Hauptmenü ausschalten, dann im Untermenü nach Lesen
  der Warnung verbindlich bestätigen. Kein automatischer Eingriff allein
  durch das Öffnen des Menüs. Das vorherige ESS-Limit und die Rückmeldung
  werden angezeigt. Eine manuelle Freigabe ist auch im Debug-Modus real.
- Die Systemzeitzone des Raspberry Pi (UTC) wird nicht mehr für Logs genutzt.
  Die konfigurierte Venus-Zeitzone wird lesend abgefragt; Sommer-/Winterzeit
  automatisch, UTC-Fallback bei fehlender Zone sichtbar gekennzeichnet.
  Bestehende Ereignisse werden beim Anzeigen korrekt umgerechnet.
  Zeitumstellung ändert die Logdaten selbst nicht.

## Weitere Funktionen
- Netzstatus, Zeitpunkt der letzten Schutzanforderung, Schutzdetails.
- Virtuelle Quellen separat freigeben und erst dann überwachen. Nicht bei
  aktivem Schutz ändern; mindestens eine physisch klassifizierte Batterie muss
  überwacht bleiben.
- Ereignisprotokoll: bis zu 200 wichtige Ereignisse, gespeichert unter /data.
- Technische Logs: letzte 100 Zeilen der aktuellen runit-Datei, ggf. weniger
  bei großen Logzeilen. TAI64N-Zeitstempel in lokaler Zeit.
- Beide Ansichten bleiben auch bei fehlendem Core-Heartbeat abrufbar, sofern
  der separate Statusdienst läuft und die Dateien verfügbar sind.

BatteryGuard v0.43 ist für die VRM-Erweiterung erforderlich. Zuerst Core
aktualisieren und kontrollieren, dann diese GUI aktualisieren und ggf. GUI
neu starten lassen.

    git add -A
    git update-index --chmod=+x setup services/BatteryGuardStatus/run services/BatteryGuardStatus/log/run
    git commit -m "BatteryGuard GUI v0.23"
    git push origin main

    svstat /service/BatteryGuardStatus
    tail -n 40 /var/log/BatteryGuardStatus/current
    dbus -y com.victronenergy.batteryguard /GridStatus GetValue
    dbus -y com.victronenergy.batteryguard /EventLogState GetValue
    dbus -y com.victronenergy.batteryguard /TechnicalLogState GetValue

18 lokale Python-Tests erfolgreich. QML kann hier nicht auf dem echten Venus
OS geprüft werden; der lokale Qt-Linter ist nicht installiert. Dynamische
Loglisten verwenden die bereits auf v0.40 bestätigte Geräte-Listenstruktur.
Bei GUI-Fehler nur BatteryGuardGui zurücksetzen, nicht SetupHelper oder den
Kern deinstallieren. Die Anzeige verändert keine ESS-Einstellungen.
