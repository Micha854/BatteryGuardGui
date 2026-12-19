import QtQuick 2
import com.victron.velib 1.0

MbPage {
    title: "Schutzeinstellungen"
    property string settingsPath: "com.victronenergy.settings/Settings/BatteryGuard"

    model: VisibleItemModel {
        MbSwitch {
            name: "Schutz bei Kommunikationsfehler"
            bind: settingsPath + "/ProtectOnCommunicationError"
            enabled: userHasWriteAccess
        }

        MbSpinBox {
            description: "Prüfintervall"
            enabled: userHasWriteAccess
            item {
                bind: settingsPath + "/CheckInterval"
                unit: "s"
                decimals: 0
                min: 2
                max: 60
                step: 1
            }
        }

        MbSpinBox {
            description: "Wiederfreigabeverzögerung"
            enabled: userHasWriteAccess
            item {
                bind: settingsPath + "/ResumeDelay"
                unit: "s"
                decimals: 0
                min: 0
                max: 600
                step: 5
            }
        }

        MbSpinBox {
            description: "SOC-Abweichungswarnung (PP)"
            enabled: userHasWriteAccess
            item {
                bind: settingsPath + "/SocDifferenceWarning"
                decimals: 0
                min: 0
                max: 100
                step: 1
            }
        }

        MbItemText { text: "Warnschwelle erzeugt eine Logmeldung." }
        MbItemText { text: "Bei aktivem Schutz wird das ESS-Limit auf 0 W gesetzt." }
    }
}
