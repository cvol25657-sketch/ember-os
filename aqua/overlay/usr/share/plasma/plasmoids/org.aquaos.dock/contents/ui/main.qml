import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.plasma.plasma5support as P5

PlasmoidItem {
    id: root
    preferredRepresentation: fullRepresentation
    Plasmoid.backgroundHints: "NoBackground"
    P5.DataSource { id: sh; engine: "executable"; onNewData: (source) => disconnectSource(source) }
    fullRepresentation: RowLayout {
        spacing: 10
        Layout.minimumWidth: implicitWidth
        Repeater {
            model: [
                { icon: "system-file-manager", cmd: "dolphin", tint: "40,170,240" },
                { icon: "firefox-esr", cmd: "firefox-esr", tint: "250,140,40" },
                { icon: "utilities-terminal", cmd: "konsole", tint: "90,110,140" },
                { icon: "preferences-system", cmd: "systemsettings", tint: "130,140,240" },
                { icon: "plasmadiscover", cmd: "plasma-discover", tint: "30,200,170" },
                { icon: "applications-multimedia", cmd: "os-intro", tint: "220,90,200" },
                { icon: "weather-clear-night", cmd: "aqua-theme-toggle", tint: "70,190,90" }
            ]
            delegate: WaterButton {
                required property var modelData
                iconName: modelData.icon; tint: modelData.tint
                onClicked: sh.connectSource(modelData.cmd)
            }
        }
    }
}
