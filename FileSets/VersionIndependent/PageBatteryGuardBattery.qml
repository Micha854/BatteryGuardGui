import QtQuick 2
import com.victron.velib 1.0

MbPage {
    property string deviceKey
    property string statusPath: "com.victronenergy.batteryguard/Batteries/" + deviceKey
    property string batteryPath: "com.victronenergy.settings/Settings/BatteryGuard/Batteries/" + deviceKey
    property VBusItem deviceName: VBusItem { bind: statusPath + "/Name" }
    property VBusItem eligible: VBusItem { bind: statusPath + "/Eligible" }
    property VBusItem online: VBusItem { bind: "com.victronenergy.batteryguard/Connected" }
    property VBusItem monitoredCount: VBusItem { bind: "com.victronenergy.batteryguard/MonitoredCount" }
    property VBusItem minSoc: VBusItem { bind: batteryPath + "/MinSoc" }
    property VBusItem resumeSoc: VBusItem { bind: batteryPath + "/ResumeSoc" }
    property VBusItem ownEnabled: VBusItem { bind: batteryPath + "/Enabled" }
    property bool configAvailable: eligible.valid && eligible.value === 1 && online.valid && online.value === 1
    title: deviceName.valid ? deviceName.text : "Batterie"

    model: VisibleItemModel {
        MbItemValue {
            description: "Status"
            item { bind: statusPath + "/State" }
        }
        MbItemValue {
            description: "Produkt"
            item { bind: statusPath + "/Product" }
        }
        MbItemValue {
            description: "Aktueller SOC"
            item { bind: statusPath + "/Soc"; decimals: 1; unit: "%" }
        }
        MbSwitch {
            name: "Batterie überwachen"
            bind: batteryPath + "/Enabled"
            show: eligible.valid && eligible.value === 1
            enabled: userHasWriteAccess && configAvailable && ownEnabled.valid &&
                     monitoredCount.valid && (ownEnabled.value === 0 || monitoredCount.value > 1)
        }
        MbSpinBox {
            description: "Mindest-SOC (Schutzgrenze)"
            show: eligible.valid && eligible.value === 1
            enabled: userHasWriteAccess && configAvailable && resumeSoc.valid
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
            show: eligible.valid && eligible.value === 1
            enabled: userHasWriteAccess && configAvailable && minSoc.valid
            item {
                bind: batteryPath + "/ResumeSoc"
                decimals: 0
                unit: "%"
                min: minSoc.valid ? Math.max(1, Number(minSoc.value) + 1) : 1
                max: 100
                step: 1
            }
        }
        MbItemText {
            show: eligible.valid && eligible.value === 0
            text: "Virtuelle oder nicht eindeutig identifizierte Batterie. Keine Überwachung."
        }
        MbItemText {
            show: eligible.valid && eligible.value === 1
            text: "Wiederfreigabe-SOC muss höher als Mindest-SOC sein."
        }
    }
}
