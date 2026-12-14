"""Regenerate the sprite sheets with python3 bake.py (requires PyQt6)."""
from functools import lru_cache
from pathlib import Path

from PyQt6.QtCore import QCoreApplication, QObject, QRect, pyqtSlot
from PyQt6.QtGui import QColor, QImage, QPainter
from PyQt6.QtQml import QJSEngine

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / 'assets'


@lru_cache(maxsize=None)
def color(value):
    result = QColor(value)
    if not result.isValid():
        raise ValueError(value)
    return result


class Sheet(QObject):
    """Expose only the integer canvas drawing operations the sprites need."""
    def __init__(self, width, height, columns, rows):
        super().__init__()
        self.w, self.h = width, height
        self.image = QImage(width*columns, height*rows, QImage.Format.Format_ARGB32_Premultiplied)
        self.image.fill(0)
        self.painter = QPainter(self.image)
        self.js = QJSEngine()
        self.js.globalObject().setProperty('canvas', self.js.newQObject(self))
        self.run("""
            var ctx = {
                fillStyle: '#000000', globalAlpha: 1, stack: [],
                save() {
                    this.stack.push([this.fillStyle, this.globalAlpha]);
                    canvas.push();
                },
                restore() {
                    const last = this.stack.pop();
                    this.fillStyle = last[0];
                    this.globalAlpha = last[1];
                    canvas.pop();
                },
                translate(x,y) { canvas.offset(x,y); },
                fillRect(x,y,w,h) { canvas.rect(x,y,w,h,this.fillStyle,this.globalAlpha); }
            };
        """)

    @pyqtSlot()
    def push(self):
        self.painter.save()

    @pyqtSlot()
    def pop(self):
        self.painter.restore()

    @pyqtSlot(int, int)
    def offset(self, x, y):
        self.painter.translate(x, y)

    @pyqtSlot(int, int, int, int, str, float)
    def rect(self, x, y, w, h, value, alpha):
        self.painter.setOpacity(alpha)
        self.painter.fillRect(x, y, w, h, color(value))

    def run(self, script):
        result = self.js.evaluate(script)
        if result.isError():
            raise RuntimeError(result.toString() + '\n' + result.property('stack').toString())

    def frame(self, column, row, x, y, script):
        p = self.painter
        p.save()
        p.translate(column*self.w, row*self.h)
        p.setClipRect(QRect(0, 0, self.w, self.h))
        p.translate(-x, -y)
        self.run(script)
        p.restore()

    def save(self, name):
        self.painter.end()
        path = ASSETS / (name + '.png')
        if not self.image.save(str(path)):
            raise OSError(path)
        print(path)


def bake():
    ASSETS.mkdir(exist_ok=True)
    train = Sheet(173, 39, 16, 13)
    train.run((ROOT / 'train.js').read_text())
    for load in range(13):
        for i in range(16):
            # 6 px driving wheel radius at 48 px/s.
            train.frame(i, load, 0, 0, f'drawTrain(ctx,172,39,2*Math.PI*6*{i}/16/48,{load}/12,1)')
    train.save('train')

    # Side panels are 8-second loops sampled at 8 fps. The gold ship visits
    # on bonus trips and shares the ordinary port's timing.
    for name, x, renderer in [('mine', 0, 'drawMine(ctx,t)'),
                              ('port', 400, 'drawPort(ctx,t)'),
                              ('port-gold', 400, 'drawPort(ctx,t,true)')]:
        scene = Sheet(240, 160, 1, 64)
        source = ROOT / (name.split('-')[0] + '.js')
        scene.run(source.read_text())
        scene.run('function render(t) { ' + renderer + ' }')
        for i in range(64):
            scene.frame(0, i, x, 62, f'render({i}/8)')
        scene.save(name)


if __name__ == '__main__':
    app = QCoreApplication([])
    bake()
