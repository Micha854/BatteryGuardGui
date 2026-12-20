import QtQuick 2
import com.victron.velib 1.0

MbPage {
    title: "Manuelle Freigabe"
    property string settingsPath: "com.victronenergy.settings/Settings/BatteryGuard"
    property string statusPath: "com.victronenergy.batteryguard"
    property VBusItem online: VBusItem { bind: statusPath + "/Connected" }
    property VBusItem activeHold: VBusItem { bind: statusPath + "/GuardActive" }
    property VBusItem guardEnabled: VBusItem { bind: settingsPath + "/Enabled" }
    property VBusItem request: VBusItem { bind: settingsPath + "/ManualReleaseRequest" }
    property VBusItem ready: VBusItem { bind: statusPath + "/ManualReleaseReady" }
    property VBusItem previous: VBusItem { bind: statusPath + "/PreviousLimit" }
    property VBusItem result: VBusItem { bind: statusPath + "/ManualReleaseResult" }
    property bool onlineNow: online.valid && online.value === 1
    property bool activeNow: onlineNow && activeHold.valid && activeHold.value === 1
    property bool disabledNow: guardEnabled.valid && guardEnabled.value === 0

    model: VisibleItemModel {
        MbItemText {
            show: !onlineNow || !request.valid
            text: "Freigabe nicht verfügbar. Dienst und Version prüfen."
        }
        MbItemText {
            show: onlineNow && activeHold.valid && activeHold.value === 0
            text: "Keine aktive BatteryGuard-Sperre."
        }
        MbItemText {
            show: activeNow && !disabledNow
            text: "Zuerst BatteryGuard im Hauptmenü deaktivieren."
        }
        MbItemValue {
            show: activeNow
            description: "Vorheriges ESS-Limit"
            item {
                value: !previous.valid ? undefined : (previous.value < 0 ? "Unbegrenzt" : previous.value + " W")
            }
        }
        MbItemText {
            show: activeNow
            text: "Achtung: Die zusätzliche SOC-Sperre wird aufgehoben. Die Batterie kann weiter entladen werden. Nur bei sicherem Ladezustand bestätigen."
        }
        MbItemText {
            show: activeNow
            text: "Dies ist eine echte Änderung, auch im Debug-Modus. BatteryGuard bleibt aus. BMS-Einstellungen bleiben unverändert."
        }
        MbSwitch {
            name: "Freigabe verbindlich bestätigen"
            bind: settingsPath + "/ManualReleaseRequest"
            show: activeNow && disabledNow && request.valid
            enabled: userHasWriteAccess && activeNow && disabledNow && ready.valid && ready.value === 1 && request.valid
        }
        MbItemText {
            show: request.valid && request.value === 1
            text: "Freigabe angefordert. Warte auf Bestätigung des Dienstes."
        }
        MbItemText {
            show: result.valid && result.text !== ""
            text: result.text
        }
    }
}
