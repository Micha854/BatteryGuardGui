import QtQuick 2
import com.victron.velib 1.0

MbPage {
    title: "VRM-Status / Meldungen"
    property string settingsPath: "com.victronenergy.settings/Settings/BatteryGuard/Vrm"
    property string statusPath: "com.victronenergy.batteryguard/Vrm"
    property VBusItem enabledSetting: VBusItem { bind: settingsPath + "/Enabled" }
    property VBusItem registered: VBusItem { bind: statusPath + "/Registered" }
    property VBusItem state: VBusItem { bind: statusPath + "/State" }
    property VBusItem detail: VBusItem { bind: statusPath + "/Status" }

    model: VisibleItemModel {
        MbSwitch {
            name: "VRM-Status übertragen"
            bind: settingsPath + "/Enabled"
            enabled: userHasWriteAccess && enabledSetting.valid
        }
        MbItemText {
            show: !enabledSetting.valid
            text: "BatteryGuard v0.43 und der VRM-Statusdienst sind erforderlich."
        }
        MbItemValue {
            description: "Virtueller Eingang"
            item {
                value: registered.valid && registered.value === 1 ? "BatteryGuard Protect (230)" : "Nicht verbunden"
            }
        }
        MbItemValue {
            description: "Schutzsignal"
            item {
                value: !state.valid ? "Unbekannt / aus" : (state.value === 1 ? "Aktiv (High)" : "Inaktiv (Low)")
            }
        }
        MbItemText {
            show: detail.valid && detail.text !== ""
            text: detail.text
        }
        MbItemText {
            text: "In VRM eine Alarmregel für BatteryGuard Protect, Digital input state, High erstellen."
        }
        MbItemText {
            text: "Die Übertragung erfolgt im VRM-Logintervall. Keine echte Hardware, kein lokaler Alarm, kein Relais."
        }
        MbItemText {
            text: "Vor dem Abschalten die zugehörige VRM-Alarmregel entfernen, damit dort keine alte Warnung stehen bleibt."
        }
    }
}
