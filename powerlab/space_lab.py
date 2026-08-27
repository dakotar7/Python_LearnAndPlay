"""A colorful interactive gravity and particle sandbox."""

from __future__ import annotations

from dataclasses import dataclass, field
import math
import random

from PySide6.QtCore import QPointF, QRectF, Qt, QTimer, Signal
from PySide6.QtGui import QColor, QLinearGradient, QMouseEvent, QPainter, QPen, QRadialGradient
from PySide6.QtWidgets import (
    QComboBox, QFrame, QHBoxLayout, QLabel, QPushButton, QSlider, QVBoxLayout, QWidget,
)


@dataclass
class Body:
    x: float
    y: float
    vx: float
    vy: float
    mass: float
    radius: float
    color: QColor
    kind: str = "planet"
    trail: list[tuple[float, float]] = field(default_factory=list)


@dataclass
class Spark:
    x: float
    y: float
    vx: float
    vy: float
    life: float
    hue: int


class SpaceCanvas(QWidget):
    stats_changed = Signal(str)

    def __init__(self) -> None:
        super().__init__()
        self.setMinimumSize(680, 520)
        self.setMouseTracking(True)
        self.gravity = 1.0
        self.rainbow = False
        self.bodies: list[Body] = []
        self.sparks: list[Spark] = []
        self.stars = [(random.random(), random.random(), random.choice([1, 1, 1, 2])) for _ in range(190)]
        self.frame = 0
        self.timer = QTimer(self, interval=16)
        self.timer.timeout.connect(self.tick)
        self.timer.start()
        self.drag_start: QPointF | None = None
        self.drag_now: QPointF | None = None
        self.reset_system()

    def reset_system(self) -> None:
        w, h = max(700, self.width()), max(520, self.height())
        cx, cy = w*.5, h*.5
        self.bodies = [Body(cx, cy, 0, 0, 1800, 22, QColor("#ffd463"), "star")]
        for radius, speed, color, size in [(95, 2.9, "#42e8e0", 7), (155, 2.25, "#a96cff", 10),
                                           (225, 1.8, "#ff6577", 8)]:
            self.bodies.append(Body(cx+radius, cy, 0, speed, size*2, size, QColor(color)))
        self.sparks.clear()
        self.update()

    def add_black_hole(self, point: QPointF | None = None) -> None:
        p = point or QPointF(self.width()*.72, self.height()*.35)
        self.bodies.append(Body(p.x(), p.y(), 0, 0, 4000, 17, QColor("#111020"), "blackhole"))

    def supernova(self) -> None:
        center = next((b for b in self.bodies if b.kind == "star"), None)
        x, y = (center.x, center.y) if center else (self.width()/2, self.height()/2)
        for i in range(420):
            angle = random.random() * math.tau
            speed = random.uniform(1.2, 8.5)
            self.sparks.append(Spark(x, y, math.cos(angle)*speed, math.sin(angle)*speed,
                                     random.uniform(.7, 1.8), random.randrange(360)))

    def tick(self) -> None:
        dt = .55
        for i, body in enumerate(self.bodies):
            if body.kind in ("star", "blackhole"):
                continue
            ax = ay = 0.0
            for j, other in enumerate(self.bodies):
                if i == j: continue
                dx, dy = other.x-body.x, other.y-body.y
                d2 = max(80.0, dx*dx+dy*dy)
                d = math.sqrt(d2)
                force = self.gravity * other.mass / d2
                ax += force * dx/d
                ay += force * dy/d
            body.vx += ax*dt
            body.vy += ay*dt
            body.x += body.vx*dt
            body.y += body.vy*dt
            body.trail.append((body.x, body.y))
            if len(body.trail) > 85: body.trail.pop(0)
        for spark in self.sparks:
            spark.x += spark.vx
            spark.y += spark.vy
            spark.vx *= .994; spark.vy *= .994
            spark.life -= .012
        self.sparks = [s for s in self.sparks if s.life > 0]
        self.frame += 1
        if self.frame % 20 == 0:
            self.stats_changed.emit(f"OBJECTS: {len(self.bodies)}   •   ENERGY PARTICLES: {len(self.sparks)}")
        self.update()

    def mousePressEvent(self, event: QMouseEvent) -> None:  # noqa: N802
        if event.button() == Qt.MouseButton.LeftButton:
            self.drag_start = event.position(); self.drag_now = event.position()

    def mouseMoveEvent(self, event: QMouseEvent) -> None:  # noqa: N802
        if self.drag_start: self.drag_now = event.position(); self.update()

    def mouseReleaseEvent(self, event: QMouseEvent) -> None:  # noqa: N802
        if event.button() == Qt.MouseButton.LeftButton and self.drag_start:
            delta = event.position() - self.drag_start
            colors = ["#42e8e0", "#ff6577", "#a96cff", "#62e57c", "#ffad42"]
            self.bodies.append(Body(self.drag_start.x(), self.drag_start.y(), delta.x()*.025,
                                    delta.y()*.025, 16, 7, QColor(random.choice(colors))))
            self.drag_start = self.drag_now = None

    def paintEvent(self, event) -> None:  # noqa: N802
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        bg = QLinearGradient(0, 0, self.width(), self.height())
        bg.setColorAt(0, QColor("#020817")); bg.setColorAt(1, QColor("#140927"))
        painter.fillRect(self.rect(), bg)
        for sx, sy, size in self.stars:
            alpha = 120 + int(90 * math.sin(self.frame*.025 + sx*40))
            painter.setPen(QColor(200, 225, 255, alpha))
            painter.drawPoint(int(sx*self.width()), int(sy*self.height()))
            if size > 1: painter.drawPoint(int(sx*self.width()+1), int(sy*self.height()))

        for body in self.bodies:
            if len(body.trail) > 1:
                for i in range(1, len(body.trail)):
                    c = QColor(body.color); c.setAlpha(int(150*i/len(body.trail)))
                    painter.setPen(QPen(c, 1.5))
                    painter.drawLine(QPointF(*body.trail[i-1]), QPointF(*body.trail[i]))
            center = QPointF(body.x, body.y)
            if body.kind == "star":
                glow = QRadialGradient(center, body.radius*3.2)
                glow.setColorAt(0, QColor(255, 244, 170, 255)); glow.setColorAt(.25, QColor(255, 173, 66, 200));
                glow.setColorAt(1, QColor(255, 80, 20, 0))
                painter.setPen(Qt.PenStyle.NoPen); painter.setBrush(glow)
                painter.drawEllipse(center, body.radius*3.2, body.radius*3.2)
            elif body.kind == "blackhole":
                glow = QRadialGradient(center, body.radius*2.6)
                glow.setColorAt(0, QColor("#020205")); glow.setColorAt(.42, QColor("#050510"))
                glow.setColorAt(.58, QColor("#a96cff")); glow.setColorAt(.74, QColor(66,232,224,100)); glow.setColorAt(1, QColor(0,0,0,0))
                painter.setPen(Qt.PenStyle.NoPen); painter.setBrush(glow)
                painter.drawEllipse(center, body.radius*2.6, body.radius*2.6)
            else:
                glow = QRadialGradient(center-QPointF(body.radius*.3, body.radius*.3), body.radius*1.5)
                glow.setColorAt(0, body.color.lighter(180)); glow.setColorAt(1, body.color.darker(160))
                painter.setPen(QPen(body.color.lighter(), 1)); painter.setBrush(glow)
                painter.drawEllipse(center, body.radius, body.radius)

        for spark in self.sparks:
            color = QColor.fromHsv((spark.hue + self.frame*2) % 360 if self.rainbow else spark.hue, 220, 255)
            color.setAlpha(max(0, min(255, int(spark.life*220))))
            painter.setPen(QPen(color, 2.2))
            painter.drawLine(QPointF(spark.x, spark.y), QPointF(spark.x-spark.vx*2.5, spark.y-spark.vy*2.5))
        if self.drag_start and self.drag_now:
            painter.setPen(QPen(QColor("#42e8e0"), 2, Qt.PenStyle.DashLine))
            painter.drawLine(self.drag_start, self.drag_now)
            painter.drawEllipse(self.drag_start, 7, 7)


class SpaceLab(QWidget):
    def __init__(self) -> None:
        super().__init__()
        outer = QVBoxLayout(self)
        outer.setContentsMargins(20, 18, 20, 18)
        header = QHBoxLayout()
        title = QLabel("🌌 Galactic Particle Laboratory")
        title.setObjectName("title")
        header.addWidget(title)
        header.addStretch()
        self.stats = QLabel("SIMULATION ONLINE")
        self.stats.setStyleSheet("color:#42e8e0; font-family:Consolas")
        header.addWidget(self.stats)
        outer.addLayout(header)
        subtitle = QLabel("Drag anywhere to launch a planet. Experiment with gravity, black holes, and stellar explosions!")
        subtitle.setObjectName("subtitle")
        outer.addWidget(subtitle)
        body = QHBoxLayout()
        self.canvas = SpaceCanvas()
        self.canvas.stats_changed.connect(self.stats.setText)
        body.addWidget(self.canvas, 5)
        panel = QFrame(objectName="panel")
        controls = QVBoxLayout(panel)
        controls.addWidget(QLabel("EXPERIMENT CONTROLS"))
        controls.addWidget(QLabel("Gravity strength"))
        gravity = QSlider(Qt.Orientation.Horizontal)
        gravity.setRange(0, 250); gravity.setValue(100)
        gravity.valueChanged.connect(lambda v: setattr(self.canvas, "gravity", v/100))
        controls.addWidget(gravity)
        hole = QPushButton("⚫ CREATE BLACK HOLE")
        hole.clicked.connect(self.canvas.add_black_hole)
        controls.addWidget(hole)
        nova = QPushButton("💥 SUPERNOVA!", objectName="danger")
        nova.setStyleSheet("font-size:18px; padding:14px; border-color:#ffad42")
        nova.clicked.connect(self.canvas.supernova)
        controls.addWidget(nova)
        rainbow = QPushButton("🌈 RAINBOW HYPERSPACE")
        rainbow.setCheckable(True)
        rainbow.toggled.connect(lambda v: setattr(self.canvas, "rainbow", v))
        controls.addWidget(rainbow)
        reset = QPushButton("RESET SOLAR SYSTEM")
        reset.clicked.connect(self.canvas.reset_system)
        controls.addWidget(reset)
        controls.addSpacing(15)
        explanation = QLabel("THE PYTHON IDEA\n\nEvery frame, Python updates each planet:\n\nplanet.x += planet.speed_x\nplanet.y += planet.speed_y\n\nGravity changes its speed and curves the path into an orbit.")
        explanation.setWordWrap(True)
        explanation.setStyleSheet("color:#b7cee5; font-family:Consolas; background:#071426; padding:12px; border-radius:8px")
        controls.addWidget(explanation)
        controls.addStretch()
        body.addWidget(panel, 2)
        outer.addLayout(body, 1)

    def set_active(self, active: bool) -> None:
        if active: self.canvas.timer.start()
        else: self.canvas.timer.stop()
