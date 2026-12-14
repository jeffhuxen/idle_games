import QtQuick
import org.kde.layershell as Shell

Window {
    required property bool mine
    property bool overlay: false
    property int span: 180
    width: span
    color: "#101929"
    flags: Qt.FramelessWindowHint | Qt.WindowDoesNotAcceptFocus | Qt.Tool
    Shell.Window.scope: "deeprock-industries"
    Shell.Window.anchors: Shell.Window.AnchorTop | Shell.Window.AnchorBottom |
                          (mine ? Shell.Window.AnchorLeft : Shell.Window.AnchorRight)
    Shell.Window.keyboardInteractivity: Shell.Window.KeyboardInteractivityNone
    Shell.Window.layer: Shell.Window.LayerTop
    Shell.Window.activateOnShow: false
    Shell.Window.wantsToBeOnActiveScreen: false
    Shell.Window.exclusionZone: overlay ? 0 : span
}
