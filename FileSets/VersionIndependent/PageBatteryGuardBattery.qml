import QtQuick 2
import com.victron.velib 1.0

MbPage {
    property string batteryName: ""
    property string otherBatteryName: ""
    property string settingsPath: "com.victronenergy.settings/Settings/BatteryGuard/"
    property string batteryPath: settingsPath + batteryName
    property string statusPath: "com.victronenergy.batteryguard/" + batteryName
    property VBusItem minSoc: VBusItem { bind: batteryPath + "/MinSoc" }
    property VBusItem resumeSoc: VBusItem { bind: batteryPath + "/ResumeSoc" }
    property VBusItem ownEnabled: VBusItem { bind: batteryPath + "/Enabled" }
    property VBusItem otherEnabled: VBusItem { bind: settingsPath + otherBatteryName + "/Enabled" }
    title: batteryName + " – BatteryGuard"

    model: VisibleItemModel {
        MbSwitch {
            name: "Batterie überwachen"
            bind: batteryPath + "/Enabled"
            // Do not allow turning off the last selected battery from this UI.
            enabled: userHasWriteAccess && ownEnabled.valid && otherEnabled.valid &&
                     (ownEnabled.value === 0 || otherEnabled.value === 1)
        }

        MbItemValue {
            description: "Aktueller SOC"
            item { bind: statusPath + "/Soc"; decimals: 1; unit: "%" }
        }

        MbSpinBox {
            description: "Mindest-SOC (Schutzgrenze)"
            enabled: userHasWriteAccess && resumeSoc.valid
            item {
                bind: batteryPath + "/MinSoc"
                decimals: 0
                unit: "%"
                min: 0
                max: resumeSoc.valid ? Math.min(95, Math.max(0, Number(resumeSoc.value) - 1)) : 95
                step: 1
            }
        }

        MbSpinBox {
            description: "Wiederfreigabe-SOC"
            enabled: userHasWriteAccess && minSoc.valid
            item {
                bind: batteryPath + "/ResumeSoc"
                decimals: 0
                unit: "%"
                min: minSoc.valid ? Math.max(1, Number(minSoc.value) + 1) : 1
                max: 100
                step: 1
            }
        }

        MbItemText { text: "Wiederfreigabe-SOC muss höher als Mindest-SOC sein." }
    }
}
