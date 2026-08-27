"""A tiny visual natural-selection simulation."""

from __future__ import annotations

from dataclasses import dataclass
import math
import random

from PySide6.QtCore import QPointF, Qt, QTimer
from PySide6.QtGui import QColor, QPainter, QPen, QRadialGradient
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QPushButton, QSlider, QVBoxLayout, QWidget


@dataclass
class Creature:
    x: float
    y: float
    speed: float
    sense: float
    size: float
    hue: int
    energy: float = 75
    eaten: int = 0


class EvolutionCanvas(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self.setMinimumSize(650, 500)
        self.creatures: list[Creature] = []
        self.food: list[QPointF] = []
        self.food_amount = 36
        self.mutation = .18
        self.generation = 1
        self.timer = QTimer(self, interval=30)
        self.timer.timeout.connect(self.tick)
        self.timer.start()
        self.new_population()

    def new_population(self) -> None:
        w, h = max(650, self.width()), max(500, self.height())
        self.creatures = [Creature(random.uniform(30,w-30), random.uniform(30,h-30),
                                   random.uniform(.8,2.3), random.uniform(55,150),
                                   random.uniform(6,12), random.randrange(360)) for _ in range(24)]
        self.generation = 1
        self.scatter_food()

    def scatter_food(self) -> None:
        w, h = max(650, self.width()), max(500, self.height())
        self.food = [QPointF(random.uniform(18,w-18), random.uniform(18,h-18)) for _ in range(self.food_amount)]
        for c in self.creatures: c.energy = 75; c.eaten = 0
        self.update()

    def tick(self) -> None:
        for c in self.creatures:
            if c.energy <= 0: continue
            target = None; best = c.sense*c.sense
            for f in self.food:
                d2 = (f.x()-c.x)**2 + (f.y()-c.y)**2
                if d2 < best: best, target = d2, f
            if target:
                d = max(1, math.sqrt(best)); dx, dy = (target.x()-c.x)/d, (target.y()-c.y)/d
            else:
                dx, dy = math.cos(c.hue+c.energy), math.sin(c.hue+c.energy)
            c.x = (c.x + dx*c.speed) % max(1,self.width())
            c.y = (c.y + dy*c.speed) % max(1,self.height())
            c.energy -= .018 * c.speed**2 + .004*c.size
            for f in self.food[:]:
                if (f.x()-c.x)**2 + (f.y()-c.y)**2 < (c.size+4)**2:
                    self.food.remove(f); c.energy += 18; c.eaten += 1; break
        self.update()

    def next_generation(self) -> None:
        ranked = sorted(self.creatures, key=lambda c: c.eaten*30+c.energy, reverse=True)
        parents = ranked[:max(4, len(ranked)//3)]
        children = []
        w, h = max(650,self.width()), max(500,self.height())
        for _ in range(24):
            p = random.choice(parents)
            def mutate(value, spread, low, high):
                return max(low, min(high, value + random.gauss(0, spread) if random.random() < self.mutation else value))
            children.append(Creature(random.uniform(30,w-30), random.uniform(30,h-30),
                                     mutate(p.speed,.35,.4,3.8), mutate(p.sense,20,30,220),
                                     mutate(p.size,1.4,4,16), int(mutate(p.hue,25,0,359))))
        self.creatures = children; self.generation += 1; self.scatter_food()

    def paintEvent(self, event) -> None:  # noqa: N802
        painter = QPainter(self); painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.fillRect(self.rect(), QColor("#081c26"))
        painter.setPen(QPen(QColor(40,80,90,90),1))
        for x in range(0,self.width(),40): painter.drawLine(x,0,x,self.height())
        for y in range(0,self.height(),40): painter.drawLine(0,y,self.width(),y)
        for f in self.food:
            glow = QRadialGradient(f, 10); glow.setColorAt(0,QColor("#fff8a6")); glow.setColorAt(1,QColor(98,229,124,0))
            painter.setPen(Qt.PenStyle.NoPen); painter.setBrush(glow); painter.drawEllipse(f,10,10)
        for c in self.creatures:
            color = QColor.fromHsv(c.hue,190,240)
            if c.energy <= 0: color = QColor("#46516b")
            painter.setPen(QPen(color.lighter(150),2)); painter.setBrush(color)
            center=QPointF(c.x,c.y); painter.drawEllipse(center,c.size,c.size*.78)
            painter.setBrush(QColor("white")); painter.setPen(Qt.PenStyle.NoPen)
            painter.drawEllipse(center+QPointF(c.size*.45,-c.size*.18),2.5,2.5)
            if c.eaten:
                painter.setPen(QColor("#eef7ff")); painter.drawText(int(c.x-5),int(c.y-c.size-4),str(c.eaten))


class EvolutionLab(QWidget):
    def __init__(self) -> None:
        super().__init__()
        outer=QVBoxLayout(self); outer.setContentsMargins(22,20,22,20)
        title=QLabel("🧬 Creature Evolution Lab"); title.setObjectName("title"); outer.addWidget(title)
        subtitle=QLabel("Food is limited. Which traits help the creatures survive and become parents?")
        subtitle.setObjectName("subtitle"); outer.addWidget(subtitle)
        body=QHBoxLayout(); self.canvas=EvolutionCanvas(); body.addWidget(self.canvas,5)
        panel=QFrame(objectName="panel"); controls=QVBoxLayout(panel)
        self.generation_label=QLabel("GENERATION 1"); self.generation_label.setStyleSheet("font-size:20px;font-weight:800;color:#ffad42")
        controls.addWidget(self.generation_label)
        controls.addWidget(QLabel("Food in the habitat"))
        food=QSlider(Qt.Orientation.Horizontal); food.setRange(10,70); food.setValue(36)
        food.valueChanged.connect(lambda v:setattr(self.canvas,"food_amount",v)); controls.addWidget(food)
        controls.addWidget(QLabel("Mutation chance"))
        mutation=QSlider(Qt.Orientation.Horizontal); mutation.setRange(0,50); mutation.setValue(18)
        mutation.valueChanged.connect(lambda v:setattr(self.canvas,"mutation",v/100)); controls.addWidget(mutation)
        next_button=QPushButton("⏩ NEXT GENERATION",objectName="primary"); next_button.clicked.connect(self.next_generation)
        controls.addWidget(next_button)
        food_button=QPushButton("SCATTER NEW FOOD"); food_button.clicked.connect(self.canvas.scatter_food); controls.addWidget(food_button)
        reset=QPushButton("START OVER"); reset.clicked.connect(self.reset); controls.addWidget(reset)
        self.stats=QLabel(); self.stats.setWordWrap(True); self.stats.setStyleSheet("color:#b7cee5;background:#071426;padding:12px;border-radius:8px")
        controls.addWidget(self.stats)
        idea=QLabel("THE SCIENCE IDEA\n\nFast creatures find food quickly—but spend more energy. Big eyes mean a larger sensing range. Survivors pass their traits to the next generation, with small random mutations.")
        idea.setWordWrap(True); controls.addWidget(idea); controls.addStretch(); body.addWidget(panel,2); outer.addLayout(body,1)
        self.stat_timer=QTimer(self,interval=500); self.stat_timer.timeout.connect(self.update_stats); self.stat_timer.start(); self.update_stats()

    def update_stats(self) -> None:
        cs=self.canvas.creatures
        if not cs:return
        self.stats.setText(f"AVERAGE TRAITS\nSpeed: {sum(c.speed for c in cs)/len(cs):.1f}\nSensing range: {sum(c.sense for c in cs)/len(cs):.0f}\nFood collected: {sum(c.eaten for c in cs)}")

    def next_generation(self) -> None:
        self.canvas.next_generation(); self.generation_label.setText(f"GENERATION {self.canvas.generation}"); self.update_stats()

    def reset(self) -> None:
        self.canvas.new_population(); self.generation_label.setText("GENERATION 1"); self.update_stats()

    def set_active(self, active: bool) -> None:
        if active: self.canvas.timer.start(); self.stat_timer.start()
        else: self.canvas.timer.stop(); self.stat_timer.stop()
