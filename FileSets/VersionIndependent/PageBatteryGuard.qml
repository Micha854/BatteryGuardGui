import QtQuick 2
import com.victron.velib 1.0

MbPage {
    title: "BatteryGuard"
    property string settingsPath: "com.victronenergy.settings/Settings/BatteryGuard"
    property string statusPath: "com.victronenergy.batteryguard"
    property VBusItem online: VBusItem { bind: statusPath + "/Connected" }
    property bool statusAvailable: online.valid && online.value === 1
    property VBusItem activeHold: VBusItem { bind: statusPath + "/GuardActive" }
    property VBusItem limit: VBusItem { bind: "com.victronenergy.settings/Settings/CGwacs/MaxDischargePower" }

    model: VisibleItemModel {
        MbItemText {
            show: !statusAvailable
            text: "Kein aktueller Status. Dienst und Log prüfen."
        }
        MbItemValue {
            description: "Status"
            item { bind: statusPath + "/Status" }
        }
        MbItemValue {
            description: "Netzstatus"
            item { bind: statusPath + "/GridStatus" }
        }
        MbItemValue {
            description: "Letzte Schutzanforderung"
            item { bind: statusPath + "/LastProtection" }
        }
        MbSubMenu {
            description: "Schutzgrund / Details"
            subpage: Component { PageBatteryGuardLogEntry {
                entryPath: "com.victronenergy.batteryguard"
                isStatus: true
            } }
        }
        MbSwitch {
            name: "BatteryGuard aktiviert"
            bind: settingsPath + "/Enabled"
            enabled: userHasWriteAccess && statusAvailable
        }
        MbSwitch {
            name: "Debug-Modus (Simulation)"
            bind: settingsPath + "/DebugMode"
            enabled: userHasWriteAccess && statusAvailable
        }
        MbItemText {
            show: statusAvailable && activeHold.valid && activeHold.value === 1
            text: "Deaktivieren allein hebt eine aktive Sperre nicht auf."
        }
        MbSubMenu {
            description: "Schutzsperre manuell aufheben"
            subpage: Component { PageBatteryGuardManualRelease {} }
        }
        MbItemValue {
            description: "Batterie-Einträge"
            item { bind: statusPath + "/BatteryCount" }
        }
        MbItemValue {
            description: "Überwachte Batterien"
            item { bind: statusPath + "/MonitoredCount" }
        }
        MbItemValue {
            description: "SOC-Abweichung (PP)"
            item { bind: statusPath + "/SocDifference"; decimals: 1 }
        }
        MbItemValue {
            description: "Gesamt-SOC (ESS)"
            item { bind: "com.victronenergy.system/Dc/Battery/Soc"; unit: "%"; decimals: 1 }
        }
        MbItemValue {
            description: "ESS Mindest-SOC"
            item { bind: "com.victronenergy.settings/Settings/CGwacs/BatteryLife/MinimumSocLimit"; unit: "%"; decimals: 0 }
        }
        MbItemValue {
            description: "ESS Wechselrichterlimit"
            item {
                value: !limit.valid ? undefined : (limit.value < 0 ? "Unbegrenzt" : limit.text)
            }
        }
        MbSubMenu {
            description: "Batterien"
            subpage: Component { PageBatteryGuardDevices {} }
        }
        MbSubMenu {
            description: "Schutzeinstellungen"
            subpage: Component { PageBatteryGuardProtection {} }
        }
        MbSubMenu {
            description: "VRM-Status / Meldungen"
            subpage: Component { PageBatteryGuardVrm {} }
        }
        MbSubMenu {
            description: "Ereignisprotokoll"
            item: VBusItem { bind: statusPath + "/EventLogState" }
            subpage: Component { PageBatteryGuardLogs { logKind: "Events" } }
        }
        MbSubMenu {
            description: "Technische Logs"
            item: VBusItem { bind: statusPath + "/TechnicalLogState" }
            subpage: Component { PageBatteryGuardLogs { logKind: "TechnicalLogs" } }
        }
        MbItemValue {
            description: "Log-Zeitzone"
            item { bind: statusPath + "/TimeZone" }
        }
        MbItemValue {
            description: "BatteryGuard-Version"
            item { bind: statusPath + "/Version" }
        }
        MbItemText { text: "ESS-Zusatzschutz nur bei vorhandenem Netz." }
    }
}
