// Um desenho de tinta de uma cor só.
import QtQuick
import QtQuick.Shapes

Shape {
    id: mancha
    property alias desenho: svg.path
    property alias cor: tinta.fillColor
    property alias contorno: tinta.strokeColor
    property alias grossura: tinta.strokeWidth
    preferredRendererType: Shape.CurveRenderer
    ShapePath {
        id: tinta
        strokeWidth: -1
        strokeColor: "transparent"
        fillRule: ShapePath.WindingFill
        joinStyle: ShapePath.RoundJoin
        PathSvg { id: svg }
    }
}
