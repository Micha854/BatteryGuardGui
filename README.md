# BatteryGuardGui v0.20 – DELTA für bestehendes GUI-Repository v0.11

WICHTIG: Diesen Ordner in das bestehende Repository BatteryGuardGui
KOPIEREN (Datei-Overlay). Nicht den vorhandenen Repository-Inhalt löschen.
Insbesondere FileSets/PatchSource/PageSettings.qml.patch, patchOptions,
setup, services/BatteryGuardStatus, gitHubInfo und packageDependencies
bleiben aus deiner funktionierenden v0.11 unverändert.
Der neue GUI-Patch für PageSettings.qml ist bereits auf deinem GX vorhanden;
dieses Update ändert ihn NICHT.

Neu: dynamische D-Bus-Batterieliste mit echten Namen, Anzahl der
überwachten Batterien, ein generisches Einstellungsmenü für jede
identifizierte Batterie. Native VeQItemTableModel-Struktur wie in der
v3.67 PageSmappeeDeviceList.qml. Automatisch erzeugte Einstellungswege
für die dauerhaften Geräte-IDs. Kein festes Pylontech-/Daly-Menü mehr.

BatteryGuard v0.40 ist erforderlich. Vor Update des Kerns darf die alte
v0.11-GUI nicht zur Konfiguration verwendet werden (alte feste Pfade).
Empfohlene Reihenfolge: neue GUI v0.20 auf GitHub veröffentlichen,
installieren und prüfen, danach Core v0.40 bei ausreichend geladenen
Batterien und eingeschaltetem Debug-Modus aktualisieren. Bei Anzeige
'Core-Update erforderlich' läuft bis zum Update der bisherige Core weiter.

    git add -A
    git update-index --chmod=+x setup services/BatteryGuardStatus/run services/BatteryGuardStatus/log/run
    git commit -m "Dynamic battery list v0.20"
    git push origin main

Dann im Package Manager Download und Install of v0.20, GUI-Neustart falls
angefordert. Nach Kernupdate Statusservice und Batterieanzeige prüfen.

    svstat /service/BatteryGuardStatus
    tail -n 40 /var/log/BatteryGuardStatus/current
    dbus -y com.victronenergy.batteryguard /BatteryCount GetValue
    dbus -y com.victronenergy.batteryguard /MonitoredCount GetValue

Bei aktuellen 4 D-Bus-Batteriediensten und 2 aktiven physischen Geräten
werden 4 Einträge und 2 überwachte Batterien erwartet.

9 lokale Python-Tests erfolgreich, dynamische GUI ist am echten GX zu
testen. Der Statusdienst ist read-only bzgl. ESS; bei dessen Ausfall
bleibt der getrennte Schutzdienst aktiv. Die ursprüngliche QML-Patchdatei
ist bewusst nicht enthalten, da diese auf dem Pi individuell erzeugt wurde.
Bei GUI-Fehler nur BatteryGuardGui zurücksetzen, nicht SetupHelper oder den
Kern deinstallieren.
