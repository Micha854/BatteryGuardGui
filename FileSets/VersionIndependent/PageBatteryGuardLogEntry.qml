import QtQuick 2
import com.victron.velib 1.0

MbPage {
    property string entryPath
    property bool isStatus: false
    property VBusItem message: VBusItem { bind: entryPath + (isStatus ? "/Detail" : "/Message") }
    property VBusItem reason: VBusItem { bind: entryPath + "/ProtectionReason" }
    property VBusItem entryTitle: VBusItem { bind: entryPath + "/Title" }
    title: isStatus ? "Schutzdetails" : (entryTitle.valid ? entryTitle.text : "Logeintrag")

    model: VisibleItemModel {
        MbItemValue {
            show: !isStatus
            description: "Zeit"
            item { bind: entryPath + "/Time" }
        }
        MbItemValue {
            show: !isStatus
            description: "Stufe"
            item { bind: entryPath + "/Level" }
        }
        MbItemText {
            text: message.valid ? message.text : "Keine Daten verfügbar"
        }
        MbItemText {
            show: isStatus && reason.valid && reason.text !== ""
            text: "Auslöser: " + reason.text
        }
    }
}
