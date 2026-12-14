import QtQuick
import org.kde.layershell as Layer

Window {
    property bool leftSide: true
    property bool reserve: true
    property int stripWidth: 160
    width: stripWidth
    color: leftSide ? "#141827" : "#382126"
    flags: Qt.FramelessWindowHint | Qt.WindowDoesNotAcceptFocus | Qt.Tool
    Layer.Window.scope: "dungeon-and-tavern"
    Layer.Window.anchors: Layer.Window.AnchorTop | Layer.Window.AnchorBottom |
                          (leftSide ? Layer.Window.AnchorLeft : Layer.Window.AnchorRight)
    Layer.Window.keyboardInteractivity: Layer.Window.KeyboardInteractivityNone
    Layer.Window.activateOnShow: false
    Layer.Window.wantsToBeOnActiveScreen: false
    Layer.Window.layer: Layer.Window.LayerTop
    Layer.Window.exclusionZone: reserve ? stripWidth : 0
}
