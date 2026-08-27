"""Expanded level-based robot programming game."""

from __future__ import annotations

from PySide6.QtCore import QPointF, QRectF, Qt, QTimer
from PySide6.QtGui import QColor, QPainter, QPen, QPolygonF
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QPlainTextEdit, QPushButton, QSpinBox, QVBoxLayout, QWidget

from powerlab.lesson_ui import LessonPicker, MissionBrief
from powerlab.robot_engine import LEVELS, RobotEngine, expand_step, required_technique


class RobotBoard(QWidget):
    def __init__(self,engine:RobotEngine)->None:
        super().__init__();self.engine=engine;self.message="Build a program, then press RUN!";self.setMinimumSize(500,400)

    def paintEvent(self,event)->None:  # noqa: N802
        p=QPainter(self);p.setRenderHint(QPainter.RenderHint.Antialiasing);p.fillRect(self.rect(),QColor("#071426"));level=self.engine.level;cols,rows=level.size
        cell=min((self.width()-35)/cols,(self.height()-65)/rows);ox=(self.width()-cols*cell)/2;oy=12
        for y in range(rows):
            for x in range(cols):
                rect=QRectF(ox+x*cell+2,oy+y*cell+2,cell-4,cell-4);wall=(x,y) in level.walls
                p.setPen(QPen(QColor("#294968"),1));p.setBrush(QColor("#46516b" if wall else ("#17314f" if (x+y)%2 else "#122a45")));p.drawRoundedRect(rect,6,6)
                if wall:p.setPen(QPen(QColor("#74819e"),2));p.drawLine(rect.topLeft()+QPointF(7,7),rect.bottomRight()-QPointF(7,7))
        gx,gy=level.goal;center=QPointF(ox+(gx+.5)*cell,oy+(gy+.5)*cell)
        if not self.engine.collected:
            r=cell*.25;p.setPen(QPen(QColor("white"),2));p.setBrush(QColor("#42e8e0"));p.drawPolygon(QPolygonF([center+QPointF(0,-r),center+QPointF(r*.7,0),center+QPointF(0,r),center+QPointF(-r*.7,0)]))
        rc=QPointF(ox+(self.engine.x+.5)*cell,oy+(self.engine.y+.5)*cell);p.setPen(QPen(QColor("white"),3));p.setBrush(QColor("#a96cff"));p.drawRoundedRect(QRectF(rc.x()-cell*.28,rc.y()-cell*.24,cell*.56,cell*.48),9,9)
        p.setBrush(QColor("#42e8e0"));p.drawEllipse(rc+QPointF(-cell*.1,-cell*.04),3.5,3.5);p.drawEllipse(rc+QPointF(cell*.1,-cell*.04),3.5,3.5)
        vectors={0:(.34,0),1:(0,.34),2:(-.34,0),3:(0,-.34)};dx,dy=vectors[self.engine.direction];p.setPen(QPen(QColor("#ffad42"),5));p.drawLine(rc,rc+QPointF(dx*cell,dy*cell))
        p.setPen(QColor("#eef7ff"));p.drawText(QRectF(0,self.height()-47,self.width(),40),Qt.AlignmentFlag.AlignCenter,self.message)


class RobotGame(QWidget):
    def __init__(self,progress_store)->None:
        super().__init__();self.store=progress_store;self.engine=RobotEngine();self.current_level:int|None=1;self.program:list[tuple[str,int]]=[];self.queue:list[str]=[]
        self.timer=QTimer(self,interval=320);self.timer.timeout.connect(self.run_step)
        outer=QHBoxLayout(self);outer.setContentsMargins(16,16,16,16);self.picker=LessonPicker("robot",progress_store);self.picker.setFixedWidth(235);outer.addWidget(self.picker)
        self.picker.lesson_selected.connect(self.load_level);self.picker.sandbox_selected.connect(self.load_sandbox)
        center=QVBoxLayout();center.addWidget(QLabel("🤖 Robot Algorithm Range",objectName="title"));self.brief=MissionBrief();center.addWidget(self.brief);self.board=RobotBoard(self.engine);center.addWidget(self.board,1);outer.addLayout(center,1)
        panel=QFrame(objectName="panel");panel.setFixedWidth(310);controls=QVBoxLayout(panel);controls.addWidget(QLabel("PROGRAM BLOCKS"))
        for text,kind in [("⬆ move()","move"),("↶ turn_left()","left"),("↷ turn_right()","right"),("💎 collect_crystal()","collect")]:
            b=QPushButton(text);b.clicked.connect(lambda checked=False,k=kind:self.add(k));controls.addWidget(b)
        repeat_row=QHBoxLayout();self.repeat_count=QSpinBox();self.repeat_count.setRange(2,12);self.repeat_count.setValue(3);self.repeat=QPushButton("for: REPEAT MOVE");self.repeat.clicked.connect(lambda:self.add("repeat",self.repeat_count.value()));repeat_row.addWidget(self.repeat);repeat_row.addWidget(self.repeat_count);controls.addLayout(repeat_row)
        self.sensor=QPushButton("if/else: SENSOR STEP");self.sensor.clicked.connect(lambda:self.add("sensor"));controls.addWidget(self.sensor)
        self.conditional=QPushButton("if at_crystal(): COLLECT");self.conditional.clicked.connect(lambda:self.add("conditional"));controls.addWidget(self.conditional)
        self.while_button=QPushButton("while: MOVE UNTIL CRYSTAL");self.while_button.clicked.connect(lambda:self.add("while"));controls.addWidget(self.while_button)
        self.function=QPushButton("call solve_route()");self.function.clicked.connect(lambda:self.add("function"));controls.addWidget(self.function)
        controls.addWidget(QLabel("YOUR PYTHON PROGRAM"));self.code=QPlainTextEdit();self.code.setReadOnly(True);controls.addWidget(self.code,1)
        row=QHBoxLayout();run=QPushButton("▶ RUN",objectName="primary");run.clicked.connect(self.run_program);undo=QPushButton("UNDO");undo.clicked.connect(self.undo);row.addWidget(run);row.addWidget(undo);controls.addLayout(row)
        reset=QPushButton("RESET ROBOT + PROGRAM");reset.clicked.connect(self.reset);controls.addWidget(reset);self.feedback=QLabel();self.feedback.setWordWrap(True);self.feedback.setStyleSheet("color:#ffad42;font-weight:700");controls.addWidget(self.feedback);outer.addWidget(panel);self.load_level(1)

    def load_level(self,level:int)->None:
        self.current_level=level;self.engine.set_level(level);self.program=self.faulty_program(level);self.picker.select(level);self.brief.show_lesson("robot",level);self.configure_buttons();self.show_code();self.board.message="Build the program, then press RUN.";self.feedback.setText("Repair the starter program." if 4<=level<=6 else "Each button adds real-looking Python to the program.");self.board.update()

    def load_sandbox(self)->None:
        self.current_level=None;self.engine.set_level(2);self.program=[];self.picker.select(None);self.brief.show_sandbox("Use simple commands or advanced code blocks to solve the maze any way you like.");self.configure_buttons();self.show_code();self.feedback.setText("All program blocks are unlocked in the sandbox.");self.board.update()

    def configure_buttons(self)->None:
        level=self.current_level or 24;free=self.current_level is None;self.repeat.setVisible(10<=level<=12 or free);self.repeat_count.setVisible(10<=level<=12 or free);self.conditional.setVisible(13<=level<=15 or free);self.sensor.setVisible(16<=level<=18 or free);self.while_button.setVisible(19<=level<=21 or free);self.function.setVisible(level>=22 or free)

    def faulty_program(self,level:int)->list[tuple[str,int]]:
        return {4:[("move",0)]*4+[("collect",0)],5:[("move",0)]*6+[("collect",0)],6:[("move",0)]*7+[("collect",0)]}.get(level,[])

    def add(self,kind:str,arg:int=0)->None:
        if not self.timer.isActive() and len(self.program)<40:self.program.append((kind,arg));self.show_code()

    def show_code(self)->None:
        lines=["# Byte's program"]
        for kind,arg in self.program:
            lines.extend({"move":["move()"],"left":["turn_left()"],"right":["turn_right()"],"collect":["collect_crystal()"],"repeat":[f"for step in range({arg}):","    move()"],"conditional":["if at_crystal():","    collect_crystal()"],"sensor":["if path_clear():","    move()","else:","    turn_left()"],"while":["while not at_crystal():","    move()"],"function":["def solve_route():","    # reusable route algorithm","    follow_shortest_path()","","solve_route()"]}[kind])
        self.code.setPlainText("\n".join(lines))

    def compile_program(self)->list[str]:
        preview=RobotEngine(self.engine.level_number);result=[]
        for kind,arg in self.program:
            actions=expand_step(preview,kind,arg)
            for action in actions:result.append(action);preview.execute(action)
        return result

    def run_program(self)->None:
        if not self.program:self.board.message="Add program blocks first!";self.board.update();return
        self.engine.reset();self.queue=self.compile_program();self.engine.reset();self.board.message="Running your algorithm...";self.timer.start();self.board.update()

    def run_step(self)->None:
        if not self.queue:self.timer.stop();self.finish_run();return
        action=self.queue.pop(0);ok=self.engine.execute(action)
        if not ok:self.timer.stop();self.board.message="BONK—or collect was used in the wrong square. Debug the program!";self.board.update();return
        self.board.update()
        if not self.queue:self.timer.stop();self.finish_run()

    def finish_run(self)->None:
        if self.engine.collected:
            technique=not self.current_level or required_technique(self.current_level,self.program)
            if technique:
                if self.current_level:self.store.complete("robot",self.current_level);self.picker.refresh()
                self.board.message="★ MISSION COMPLETE! Algorithm successful!";self.feedback.setText("Great debugging! The computer followed every instruction.")
            else:self.board.message="Crystal collected! Now solve it using this mission's new Python power."
        else:self.board.message="Program finished. Byte still needs the crystal—debug and try again!"
        self.board.update()

    def undo(self)->None:
        if self.program and not self.timer.isActive():self.program.pop();self.show_code()

    def reset(self)->None:
        self.timer.stop();self.engine.reset();self.program=[];self.show_code();self.board.message="Program cleared.";self.board.update()

    def set_active(self,active:bool)->None:
        if not active:self.timer.stop()
