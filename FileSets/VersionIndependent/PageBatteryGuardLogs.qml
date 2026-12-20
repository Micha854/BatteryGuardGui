import QtQuick 2
import com.victron.velib 1.0

MbPage {
    id: root
    property string logKind: "Events"
    title: logKind === "Events" ? "Ereignisprotokoll" : "Technische Logs"
    model: VeQItemSortTableModel {
        filterFlags: VeQItemSortTableModel.FilterOffline
        dynamicSortFilter: true
        model: VeQItemTableModel {
            uids: ["dbus/com.victronenergy.batteryguard/" + root.logKind]
            flags: VeQItemTableModel.AddChildren |
                   VeQItemTableModel.AddNonLeaves |
                   VeQItemTableModel.DontAddItem
        }
    }
    delegate: MbSubMenu {
        id: entry
        property string entryPath: String(model.uid).replace(/^dbus\//, "")
        property VBusItem entryTitle: VBusItem { bind: [model.uid, "/Title"] }
        property VBusItem entryTime: VBusItem { bind: [model.uid, "/Time"] }
        description: entryTitle.text
        item: VBusItem { value: entryTime.valid ? entryTime.text : "" }
        subpage: Component {
            PageBatteryGuardLogEntry { entryPath: entry.entryPath }
        }
    }
}
