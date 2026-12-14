import QtQuick
import org.kde.layershell as Shell

Window {
    required property bool west
    property bool overlay: false
    property int span: 160
    color: "#101929"
    flags: Qt.FramelessWindowHint | Qt.WindowDoesNotAcceptFocus | Qt.Tool
    Shell.Window.scope: "pocket-tank"
    Shell.Window.anchors: Shell.Window.AnchorTop | Shell.Window.AnchorBottom |
                          (west ? Shell.Window.AnchorLeft : Shell.Window.AnchorRight)
    Shell.Window.keyboardInteractivity: Shell.Window.KeyboardInteractivityNone
    Shell.Window.layer: Shell.Window.LayerTop
    Shell.Window.activateOnShow: false
    Shell.Window.wantsToBeOnActiveScreen: false
    Shell.Window.exclusionZone: overlay ? 0 : span
}
