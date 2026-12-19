import QtQuick 2
import com.victron.velib 1.0

MbPage {
    title: "BatteryGuard"
    property string settingsPath: "com.victronenergy.settings/Settings/BatteryGuard"
    property string statusPath: "com.victronenergy.batteryguard"
    property VBusItem online: VBusItem { bind: statusPath + "/Connected" }
    property bool statusAvailable: online.valid && online.value === 1
    property VBusItem activeHold: VBusItem { bind: statusPath + "/GuardActive" }

    model: VisibleItemModel {
        MbItemText {
            show: !statusAvailable
            text: "Kein aktueller Status. Dienst und Log prüfen."
        }

        MbItemValue {
            description: "Status"
            item { bind: statusPath + "/Status" }
        }

        MbSwitch {
            name: "BatteryGuard aktiviert"
            bind: settingsPath + "/Enabled"
            enabled: userHasWriteAccess
        }

        MbSwitch {
            name: "Debug-Modus (Simulation)"
            bind: settingsPath + "/DebugMode"
            enabled: userHasWriteAccess
        }

        MbItemText {
            show: statusAvailable && activeHold.valid && activeHold.value === 1
            text: "Aktive Sperre bleibt bis zur sicheren Wiederfreigabe bestehen."
        }

        MbItemValue {
            description: "Pylontech SOC"
            item {
                bind: statusPath + "/Pylontech/Soc"
                unit: "%"
                decimals: 1
            }
        }

        MbItemValue {
            description: "Daly SOC"
            item {
                bind: statusPath + "/Daly/Soc"
                unit: "%"
                decimals: 1
            }
        }

        MbItemValue {
            description: "SOC-Abweichung (PP)"
            item {
                bind: statusPath + "/SocDifference"
                decimals: 1
            }
        }

        MbItemValue {
            description: "Gesamt-SOC (Aggregator)"
            item {
                bind: "com.victronenergy.battery.aggregator/Soc"
                unit: "%"
                decimals: 1
            }
        }

        MbItemValue {
            description: "ESS Mindest-SOC"
            item {
                bind: "com.victronenergy.settings/Settings/CGwacs/BatteryLife/MinimumSocLimit"
                unit: "%"
                decimals: 0
            }
        }

        MbItemValue {
            description: "ESS Wechselrichterlimit"
            item {
                bind: "com.victronenergy.settings/Settings/CGwacs/MaxDischargePower"
                unit: "W"
                decimals: 0
            }
        }

        MbSubMenu {
            description: "Pylontech-Einstellungen"
            subpage: Component {
                PageBatteryGuardBattery { batteryName: "Pylontech"; otherBatteryName: "Daly" }
            }
        }

        MbSubMenu {
            description: "Daly-Einstellungen"
            subpage: Component {
                PageBatteryGuardBattery { batteryName: "Daly"; otherBatteryName: "Pylontech" }
            }
        }

        MbSubMenu {
            description: "Schutzeinstellungen"
            subpage: Component { PageBatteryGuardProtection {} }
        }

        MbItemValue {
            description: "BatteryGuard-Version"
            item { bind: statusPath + "/Version" }
        }

        MbItemText { text: "ESS-Zusatzschutz nur bei vorhandenem Netz." }
    }
}
