import QtQuick

Window {
    property bool leftSide: true
    property bool reserve: false
    property int stripWidth: 160
    minimumWidth: stripWidth === 64 ? 64 : 120
    maximumWidth: stripWidth === 64 ? 64 : 180
    minimumHeight: 400
    width: stripWidth
    color: leftSide ? "#141827" : "#382126"
}
