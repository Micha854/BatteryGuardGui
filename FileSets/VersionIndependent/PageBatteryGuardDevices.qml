import QtQuick 2
import com.victron.velib 1.0

MbPage {
    id: root
    title: "Batterien"
    model: VeQItemSortTableModel {
        filterFlags: VeQItemSortTableModel.FilterOffline
        dynamicSortFilter: true
        model: VeQItemTableModel {
            uids: ["dbus/com.victronenergy.batteryguard/Batteries"]
            flags: VeQItemTableModel.AddChildren |
                   VeQItemTableModel.AddNonLeaves |
                   VeQItemTableModel.DontAddItem
        }
    }

    delegate: MbSubMenu {
        id: entry
        property string deviceKey: String(model.uid).split("/").pop()
        property VBusItem batteryName: VBusItem { bind: [model.uid, "/Name"] }
        property VBusItem eligible: VBusItem { bind: [model.uid, "/Eligible"] }
        property VBusItem enrolled: VBusItem { bind: [model.uid, "/Enabled"] }
        property VBusItem virtualDevice: VBusItem { bind: [model.uid, "/Virtual"] }
        property VBusItem authorized: VBusItem { bind: [model.uid, "/Authorized"] }
        property VBusItem connectionState: VBusItem { bind: [model.uid, "/State"] }
        description: batteryName.text + (eligible.value === 1 ?
                     (enrolled.value === 1 ? " (aktiv)" :
                      (virtualDevice.value === 1 && authorized.value !== 1 ? " (gesperrt)" : " (aus)")) : " (unklar)")
        item: VBusItem { bind: [model.uid, "/Soc"]; unit: "%"; decimals: 1 }
        subpage: Component {
            PageBatteryGuardBattery { deviceKey: entry.deviceKey }
        }
    }
}
