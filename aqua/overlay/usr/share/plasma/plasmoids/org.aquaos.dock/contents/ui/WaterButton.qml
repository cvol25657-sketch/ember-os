import QtQuick
import org.kde.kirigami as Kirigami

// A glass orb with a real 2D wave simulation inside: clicking drops a pebble in it.
Item {
    id: btn
    property string iconName
    property string tint: "40,170,240"
    signal clicked()
    readonly property int n: 56
    property var cur: null
    property var prev: null
    property int life: 0
    property real bob: 0
    implicitWidth: 86; implicitHeight: 86
    scale: mouse.pressed ? 0.93 : (mouse.containsMouse ? 1.08 : 1)
    Behavior on scale { NumberAnimation { duration: 180; easing.type: Easing.OutBack } }

    function drop(x, y, force) {
        const cx = Math.round(x * n / width), cy = Math.round(y * n / height);
        for (let j = -3; j <= 3; j++)
            for (let i = -3; i <= 3; i++) {
                const px = cx + i, py = cy + j, d = Math.sqrt(i * i + j * j);
                if (d <= 3 && px > 0 && py > 0 && px < n - 1 && py < n - 1) cur[py * n + px] += force * (1 - d / 4);
            }
        life = 90;
    }
    function step() {
        for (let y = 1; y < n - 1; y++)
            for (let x = 1; x < n - 1; x++) {
                const i = y * n + x;
                prev[i] = ((cur[i - 1] + cur[i + 1] + cur[i - n] + cur[i + n]) / 2 - prev[i]) * 0.965;
            }
        const t = cur; cur = prev; prev = t;
        bob = cur[(n >> 1) * n + (n >> 1)];
    }
    Component.onCompleted: { cur = new Array(n * n).fill(0); prev = new Array(n * n).fill(0); water.requestPaint(); }

    Canvas {
        id: water
        width: btn.n; height: btn.n
        transformOrigin: Item.TopLeft
        scale: btn.width / btn.n
        smooth: true
        onPaint: {
            if (!btn.cur) return;
            const ctx = getContext("2d"), n = btn.n, img = ctx.createImageData(n, n), d = img.data;
            const c = btn.tint.split(",").map(Number), r = n / 2 - 1;
            for (let y = 0; y < n; y++)
                for (let x = 0; x < n; x++) {
                    const i = y * n + x, o = i * 4, dx = x - n / 2 + .5, dy = y - n / 2 + .5, dist = Math.sqrt(dx * dx + dy * dy);
                    if (dist > r + 1) { d[o + 3] = 0; continue; }
                    let gx = 0, gy = 0;
                    if (x > 0 && y > 0 && x < n - 1 && y < n - 1) { gx = btn.cur[i + 1] - btn.cur[i - 1]; gy = btn.cur[i + n] - btn.cur[i - n]; }
                    const v = Math.max(0, Math.min(1, (y + gy * 9) / n)), edge = Math.pow(dist / r, 4);
                    let shade = 1.28 - v * .75 - edge * .38;
                    const caustic = Math.max(0, (v - .55)) * 1.6 * Math.max(0, 1 - Math.abs(dx + gx * 6) / r);
                    const light = -(gx + gy) * 48;
                    for (let k = 0; k < 3; k++) d[o + k] = Math.max(0, Math.min(255, c[k] * shade + caustic * 150 + light));
                    d[o + 3] = Math.max(0, Math.min(1, r + 1 - dist)) * (195 + 55 * edge);
                }
            ctx.clearRect(0, 0, n, n);
            ctx.drawImage(img, 0, 0);
        }
    }
    Kirigami.Icon {
        anchors.centerIn: parent
        anchors.verticalCenterOffset: btn.bob * 7
        width: parent.width * 0.52; height: width
        source: btn.iconName
    }
    Rectangle { // gloss
        x: parent.width * 0.16; y: parent.height * 0.05
        width: parent.width * 0.68; height: parent.height * 0.40; radius: height / 2
        gradient: Gradient {
            GradientStop { position: 0; color: "#e6ffffff" }
            GradientStop { position: 1; color: "#10ffffff" }
        }
    }
    Rectangle { anchors.fill: parent; radius: width / 2; color: "transparent"; border.color: "#90ffffff"; border.width: 1.5 }
    Timer { interval: 33; repeat: true; running: btn.life > 0; onTriggered: { btn.step(); btn.life--; water.requestPaint(); } }
    MouseArea {
        id: mouse
        anchors.fill: parent; hoverEnabled: true
        onEntered: btn.drop(mouseX, mouseY, 0.5)
        onPressed: (e) => btn.drop(e.x, e.y, 2.4)
        onClicked: btn.clicked()
    }
}
