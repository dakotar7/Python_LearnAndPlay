"""Interactive, age-appropriate introductions to core Python ideas."""

from __future__ import annotations

import random

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QColor, QPainter, QPen
from PySide6.QtWidgets import (
    QComboBox, QFrame, QHBoxLayout, QLabel, QPlainTextEdit, QPushButton, QSlider,
    QVBoxLayout, QWidget,
)

LESSONS = {
    "Variables": ("A variable is a labeled box that remembers something.",
                  'robot_energy = {n}\nprint(robot_energy)', "Store {n} energy points in a box named robot_energy."),
    "Decisions": ("An if statement lets a program choose what to do.",
                  'robot_energy = {n}\n\nif robot_energy >= 5:\n    print("Laser ready!")\nelse:\n    print("Recharge!")', "Python checks whether the energy is at least 5."),
    "Loops": ("A loop repeats an instruction without writing it again and again.",
              'for blast in range({n}):\n    launch_firework()', "One small loop can launch {n} fireworks!"),
    "Functions": ("A function is a new superpower that you name.",
                  'def build_tower(height):\n    for block in range(height):\n        place_block()\n\nbuild_tower({n})', "We teach Python build_tower once, then call it whenever we want."),
    "Randomness": ("Random numbers make games surprising.",
                   'dice_roll = random.randint(1, {n})\nprint(dice_roll)', "Python rolls a digital die with {n} sides."),
}


class IdeaCanvas(QWidget):
    def __init__(self) -> None:
        super().__init__(); self.setMinimumHeight(285)
        self.lesson="Variables"; self.value=6; self.result=6; self.phase=0
        self.timer=QTimer(self,interval=35); self.timer.timeout.connect(self.animate); self.timer.start()

    def run(self, lesson: str, value: int) -> None:
        self.lesson=lesson; self.value=value; self.phase=0
        self.result=random.randint(1,value) if lesson=="Randomness" else value; self.update()

    def animate(self) -> None:
        self.phase+=1; self.update()

    def paintEvent(self,event) -> None:  # noqa: N802
        p=QPainter(self); p.setRenderHint(QPainter.RenderHint.Antialiasing); p.fillRect(self.rect(),QColor("#071426"))
        w,h=self.width(),self.height(); p.setPen(QColor("#eef7ff"))
        if self.lesson=="Variables":
            p.setPen(QPen(QColor("#42e8e0"),4)); p.setBrush(QColor("#17314f")); p.drawRoundedRect(w/2-130,h/2-70,260,140,18,18)
            p.setPen(QColor("#9bb7d4")); p.drawText(int(w/2-115),int(h/2-35),"robot_energy")
            p.setPen(QColor("#ffad42")); font=p.font(); font.setPointSize(36); font.setBold(True); p.setFont(font); p.drawText(self.rect(),Qt.AlignmentFlag.AlignCenter,str(self.result))
        elif self.lesson=="Decisions":
            ready=self.value>=5; color=QColor("#62e57c" if ready else "#ff6577")
            p.setPen(QPen(color,5)); p.setBrush(QColor("#17314f")); p.drawEllipse(w/2-70,h/2-70,140,140)
            p.setPen(color); font=p.font();font.setPointSize(22);font.setBold(True);p.setFont(font)
            p.drawText(self.rect(),Qt.AlignmentFlag.AlignCenter,"LASER READY!" if ready else "RECHARGE!")
        elif self.lesson=="Loops":
            count=min(self.value,max(0,self.phase//4))
            for i in range(count):
                x=(i*83+70)%max(100,w-60)+20; y=50+((i*57)%max(80,h-90)); hue=(i*55+self.phase*3)%360
                p.setPen(QPen(QColor.fromHsv(hue,220,255),3))
                for a in range(0,360,45):
                    import math
                    p.drawLine(x,y,int(x+math.cos(math.radians(a))*18),int(y+math.sin(math.radians(a))*18))
        elif self.lesson=="Functions":
            block=25; count=min(self.value,max(1,self.phase//3)); base=h-25
            for i in range(count):
                p.setPen(QPen(QColor("#d79a57"),2)); p.setBrush(QColor("#8a5535"));
                p.drawRect(int(w/2-block*1.5),int(base-(i+1)*block),block*3,block-2)
            p.setPen(QColor("#42e8e0")); p.drawText(20,30,"build_tower(height)")
        else:
            size=130; p.setPen(QPen(QColor("#a96cff"),5));p.setBrush(QColor("#17314f"));p.drawRoundedRect(w/2-size/2,h/2-size/2,size,size,18,18)
            p.setPen(QColor("#eef7ff"));font=p.font();font.setPointSize(42);font.setBold(True);p.setFont(font);p.drawText(self.rect(),Qt.AlignmentFlag.AlignCenter,str(self.result))


class Playground(QWidget):
    def __init__(self) -> None:
        super().__init__(); outer=QVBoxLayout(self); outer.setContentsMargins(28,22,28,22)
        title=QLabel("{ } Python Playground");title.setObjectName("title");outer.addWidget(title)
        subtitle=QLabel("Choose a coding power, change the number, and press RUN to see what the code means.")
        subtitle.setObjectName("subtitle");outer.addWidget(subtitle)
        body=QHBoxLayout(); panel=QFrame(objectName="panel");left=QVBoxLayout(panel)
        left.addWidget(QLabel("1. CHOOSE A PYTHON POWER"));self.lesson=QComboBox();self.lesson.addItems(LESSONS);self.lesson.currentTextChanged.connect(self.refresh);left.addWidget(self.lesson)
        self.explanation=QLabel();self.explanation.setWordWrap(True);self.explanation.setStyleSheet("font-size:16px;color:#b7cee5;padding:8px");left.addWidget(self.explanation)
        left.addWidget(QLabel("2. CHANGE THIS NUMBER"));self.value_label=QLabel("6");self.value_label.setStyleSheet("font-size:28px;font-weight:800;color:#ffad42")
        left.addWidget(self.value_label);self.slider=QSlider(Qt.Orientation.Horizontal);self.slider.setRange(1,16);self.slider.setValue(6);self.slider.valueChanged.connect(self.value_changed);left.addWidget(self.slider)
        run=QPushButton("▶ RUN MY PYTHON",objectName="primary");run.clicked.connect(self.run);left.addWidget(run)
        self.idea=QLabel();self.idea.setWordWrap(True);self.idea.setStyleSheet("background:#071426;color:#eef7ff;padding:12px;border-radius:8px");left.addWidget(self.idea);left.addStretch();body.addWidget(panel,2)
        right=QVBoxLayout();self.canvas=IdeaCanvas();right.addWidget(self.canvas,2);right.addWidget(QLabel("THE PYTHON CODE"));self.code=QPlainTextEdit();self.code.setReadOnly(True);right.addWidget(self.code,2);body.addLayout(right,3);outer.addLayout(body,1);self.refresh()

    def value_changed(self,value:int)->None:
        self.value_label.setText(str(value));self.refresh()

    def refresh(self,*args)->None:
        lesson=self.lesson.currentText();n=self.slider.value();intro,code,idea=LESSONS[lesson]
        self.explanation.setText(intro);self.code.setPlainText(code.format(n=n));self.idea.setText(idea.format(n=n))

    def run(self)->None:
        self.canvas.run(self.lesson.currentText(),self.slider.value())

    def set_active(self,active:bool)->None:
        if active:self.canvas.timer.start()
        else:self.canvas.timer.stop()
