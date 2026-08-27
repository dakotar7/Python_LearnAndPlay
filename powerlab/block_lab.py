"""Level-based block builder and free sandbox."""

from __future__ import annotations

from PySide6.QtCore import QPointF, QRectF, Qt, Signal
from PySide6.QtGui import QColor, QMouseEvent, QPainter, QPen
from PySide6.QtWidgets import (
    QButtonGroup, QFrame, QGridLayout, QHBoxLayout, QLabel, QPlainTextEdit,
    QPushButton, QSpinBox, QVBoxLayout, QWidget,
)

from powerlab.block_engine import BlockEngine, level_target
from powerlab.lesson_ui import LessonPicker, MissionBrief

BLOCKS = {
    "air": ("Eraser", "#071426"), "grass": ("Grass", "#62b64f"),
    "dirt": ("Dirt", "#8a5535"), "stone": ("Stone", "#7b8793"),
    "water": ("Water", "#258ad6"), "lava": ("Lava", "#ff672f"),
    "wood": ("Wood", "#a66b3c"), "leaves": ("Leaves", "#3c9b52"),
    "diamond": ("Diamond", "#42e8e0"),
}


class BlockCanvas(QWidget):
    cell_clicked = Signal(int, int)

    def __init__(self, engine: BlockEngine) -> None:
        super().__init__(); self.engine = engine; self.setMinimumSize(520, 400); self.setMouseTracking(True)
        self.hover: tuple[int, int] | None = None

    def geometry_for_grid(self) -> tuple[float, float, float]:
        cell = min((self.width()-30)/self.engine.cols, (self.height()-30)/self.engine.rows)
        return cell, (self.width()-self.engine.cols*cell)/2, (self.height()-self.engine.rows*cell)/2

    def cell_at(self, position: QPointF) -> tuple[int, int] | None:
        cell, ox, oy = self.geometry_for_grid()
        x, y = int((position.x()-ox)/cell), int((position.y()-oy)/cell)
        return (x, y) if 0 <= x < self.engine.cols and 0 <= y < self.engine.rows else None

    def mouseMoveEvent(self, event: QMouseEvent) -> None:  # noqa: N802
        self.hover = self.cell_at(event.position()); self.update()

    def leaveEvent(self, event) -> None:  # noqa: N802
        self.hover = None; self.update()

    def mousePressEvent(self, event: QMouseEvent) -> None:  # noqa: N802
        cell = self.cell_at(event.position())
        if cell: self.cell_clicked.emit(*cell)

    def paintEvent(self, event) -> None:  # noqa: N802
        p = QPainter(self); p.setRenderHint(QPainter.RenderHint.Antialiasing); p.fillRect(self.rect(), QColor("#091b31"))
        cell, ox, oy = self.geometry_for_grid(); target = level_target(self.engine.level) if self.engine.level else {}
        for y, row in enumerate(self.engine.grid):
            for x, block in enumerate(row):
                rect = QRectF(ox+x*cell, oy+y*cell, cell, cell)
                wanted = target.get((x, y))
                if wanted and block != wanted:
                    p.setPen(QPen(QColor("#ffad42"), 2, Qt.PenStyle.DashLine)); ghost = QColor(BLOCKS[wanted][1]); ghost.setAlpha(55); p.setBrush(ghost)
                else:
                    p.setPen(QPen(QColor("#1d3b58"), 1)); p.setBrush(QColor(BLOCKS[block][1]))
                p.drawRect(rect.adjusted(1,1,-1,-1))
                if block == "diamond":
                    p.setPen(QPen(QColor("white"),1)); p.drawLine(rect.topLeft()+QPointF(4,4),rect.bottomRight()-QPointF(4,4))
        if self.hover:
            x,y=self.hover; rect=QRectF(ox+x*cell,oy+y*cell,cell,cell)
            p.setPen(QPen(QColor("#eef7ff"),3));p.setBrush(Qt.BrushStyle.NoBrush);p.drawRect(rect.adjusted(1,1,-1,-1))
            p.setPen(QColor("#eef7ff")); p.fillRect(QRectF(rect.x(),rect.y()-22,62,20),QColor("#071426"));p.drawText(int(rect.x()+4),int(rect.y()-7),f"({x}, {y})")


class BlockLab(QWidget):
    def __init__(self, progress_store) -> None:
        super().__init__(); self.store=progress_store; self.engine=BlockEngine(); self.current_level: int|None=None; self.selected="grass"
        outer=QHBoxLayout(self); outer.setContentsMargins(16,16,16,16)
        self.picker=LessonPicker("blocks",progress_store); self.picker.setFixedWidth(235)
        self.picker.lesson_selected.connect(self.load_level); self.picker.sandbox_selected.connect(self.load_sandbox); outer.addWidget(self.picker)
        center=QVBoxLayout(); title=QLabel("⛏ Block Builder Academy",objectName="title");center.addWidget(title)
        self.brief=MissionBrief();center.addWidget(self.brief)
        self.canvas=BlockCanvas(self.engine);self.canvas.cell_clicked.connect(self.place_clicked);center.addWidget(self.canvas,1)
        self.feedback=QLabel("Choose Lesson 1 or open the sandbox.");self.feedback.setStyleSheet("font-weight:700;color:#ffad42");center.addWidget(self.feedback)
        outer.addLayout(center,1)
        tools=QFrame(objectName="panel");tools.setFixedWidth(290);side=QVBoxLayout(tools)
        self.selected_label=QLabel();self.selected_label.setStyleSheet("font-size:17px;font-weight:800;padding:8px;border:2px solid #42e8e0;border-radius:8px")
        side.addWidget(self.selected_label);palette=QGridLayout();self.palette_group=QButtonGroup(self);self.palette_group.setExclusive(True);self.palette_buttons={}
        for i,(key,(name,color)) in enumerate(BLOCKS.items()):
            b=QPushButton(f"■ {name}");b.setCheckable(True);b.clicked.connect(lambda checked=False,k=key:self.select_block(k));self.palette_group.addButton(b);self.palette_buttons[key]=b;palette.addWidget(b,i//2,i%2)
        side.addLayout(palette);self.palette_buttons["grass"].setChecked(True);self.select_block("grass")
        side.addWidget(QLabel("PLACE ONE BLOCK WITH PYTHON"));coords=QHBoxLayout();self.x=QSpinBox();self.y=QSpinBox();self.x.setRange(0,15);self.y.setRange(0,11)
        coords.addWidget(QLabel("x:"));coords.addWidget(self.x);coords.addWidget(QLabel("y:"));coords.addWidget(self.y);side.addLayout(coords)
        place=QPushButton("RUN place_block(…)");place.clicked.connect(self.place_from_controls);side.addWidget(place)
        self.pattern=QPushButton("RUN LESSON CODE",objectName="primary");self.pattern.clicked.connect(self.run_pattern);side.addWidget(self.pattern)
        self.code=QPlainTextEdit("# Your Python instructions appear here");self.code.setReadOnly(True);side.addWidget(self.code,1)
        clear=QPushButton("CLEAR WORLD");clear.clicked.connect(self.clear);side.addWidget(clear);outer.addWidget(tools)
        self.load_level(1)

    def select_block(self, key: str) -> None:
        self.selected=key;name,color=BLOCKS[key];self.selected_label.setText(f"SELECTED:  ■ {name}");self.selected_label.setStyleSheet(f"font-size:17px;font-weight:800;padding:8px;border:3px solid {color};border-radius:8px;color:{color if key!='air' else '#eef7ff'}")
        for k,b in self.palette_buttons.items(): b.setStyleSheet(f"border:3px solid {BLOCKS[k][1]};background:#254866" if k==key else "")

    def load_level(self, level: int) -> None:
        self.current_level=level;self.engine.set_level(level);self.picker.select(level);self.brief.show_lesson("blocks",level)
        self.feedback.setText("Glowing squares show the goal. Hover to see coordinates.");self.pattern.setVisible(level>=7)
        unit=(level-1)//3
        self.pattern.setText(("RUN VARIABLES","RUN FOR LOOP","RUN range()","RUN NESTED LOOPS","RUN IF / ELSE","CALL BUILDER FUNCTION")[unit-2] if unit>=2 else "RUN LESSON CODE")
        self.code.setPlainText("# Build your program one instruction at a time...");self.canvas.update()

    def load_sandbox(self) -> None:
        self.current_level=None;self.engine.set_level(None);self.picker.select(None);self.brief.show_sandbox("Place blocks by clicking, or choose coordinates and run place_block().")
        self.pattern.hide();self.feedback.setText("Sandbox: there is no wrong answer.");self.code.setPlainText("# Free-build program");self.canvas.update()

    def place_clicked(self,x:int,y:int)->None:
        self.x.setValue(x);self.y.setValue(y);self.place(self.selected,x,y)

    def place_from_controls(self)->None:self.place(self.selected,self.x.value(),self.y.value())

    def place(self,block:str,x:int,y:int)->None:
        self.engine.place(block,x,y);line=f'place_block("{block}", x={x}, y={y})';current=self.code.toPlainText()
        self.code.setPlainText((current+"\n"+line).strip());self.canvas.update();self.check_goal()

    def run_pattern(self)->None:
        self.code.setPlainText(self.engine.run_lesson_pattern());self.canvas.update();self.check_goal()

    def check_goal(self)->None:
        if self.engine.goal_complete():
            new=self.store.complete("blocks",self.current_level);self.feedback.setText("★ MISSION COMPLETE! " + ("A new lesson is unlocked." if new else "Try it another way!"));self.picker.refresh()
        elif self.current_level and self.current_level>=7 and all(self.engine.grid[y][x]==b for (x,y),b in level_target(self.current_level).items()):
            self.feedback.setText("The shape is right! Now use the highlighted Python technique to earn the star.")

    def clear(self)->None:self.engine.clear();self.code.setPlainText("# World cleared");self.canvas.update();self.feedback.setText("Ready for a new program.")
