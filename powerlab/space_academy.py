"""Twenty-four evidence-based missions around the galactic simulation."""

import math
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QFrame,QHBoxLayout,QLabel,QPlainTextEdit,QPushButton,QSlider,QVBoxLayout,QWidget
from powerlab.lesson_ui import LessonPicker,MissionBrief
from powerlab.space_lab import SpaceCanvas


def code_for(level:int,gravity:float)->str:
    unit=(level-1)//3
    return (
        f"gravity = {gravity:.2f}\n# A numeric variable stores this value",
        f"gravity = {gravity:.2f}\nreset_same_system()\n# Change only gravity, then compare",
        "planet.x += planet.vx\nplanet.y += planet.vy\n# velocity changes position",
        "planet.vx = drag_x * 0.025\nplanet.vy = drag_y * 0.025\n# (vx, vy) is a vector",
        "for frame in range(200):\n    update_positions()\n    apply_gravity()\n    redraw_space()",
        "distance = sqrt(dx ** 2 + dy ** 2)\nif 60 < distance < 300:\n    orbit_is_safe = True",
        "planet = Body(x, y, vx, vy)\nblack_hole = Body(kind=\"blackhole\")",
        "bodies = [star, planet, black_hole]\nfor body in bodies:\n    body.update()",
    )[unit]


class SpaceAcademy(QWidget):
    def __init__(self,store)->None:
        super().__init__();self.store=store;self.current_level=1;self.start_frame=0;self.gravity_values={1.0};self.reset_count=0
        outer=QHBoxLayout(self);outer.setContentsMargins(16,16,16,16);self.picker=LessonPicker("galaxy",store);self.picker.setFixedWidth(235);outer.addWidget(self.picker)
        self.picker.lesson_selected.connect(self.load_level);self.picker.sandbox_selected.connect(self.load_sandbox)
        center=QVBoxLayout();header=QHBoxLayout();header.addWidget(QLabel("🌌 Galactic Simulation Institute",objectName="title"));header.addStretch();self.stats=QLabel("SIMULATION ONLINE");self.stats.setStyleSheet("color:#42e8e0;font-family:Consolas");header.addWidget(self.stats);center.addLayout(header)
        self.brief=MissionBrief();center.addWidget(self.brief);self.canvas=SpaceCanvas();self.canvas.stats_changed.connect(self.stats.setText);center.addWidget(self.canvas,1);outer.addLayout(center,1)
        panel=QFrame(objectName="panel");panel.setFixedWidth(285);controls=QVBoxLayout(panel);controls.addWidget(QLabel("EXPERIMENT CONTROLS"));self.gravity_label=QLabel();controls.addWidget(self.gravity_label)
        self.gravity=QSlider(Qt.Orientation.Horizontal);self.gravity.setRange(0,250);self.gravity.setValue(100);self.gravity.valueChanged.connect(self.change_gravity);controls.addWidget(self.gravity)
        self.hole=QPushButton("⚫ CREATE BLACK HOLE");self.hole.clicked.connect(self.canvas.add_black_hole);controls.addWidget(self.hole)
        self.nova=QPushButton("💥 SUPERNOVA!",objectName="danger");self.nova.clicked.connect(self.canvas.supernova);controls.addWidget(self.nova)
        self.rainbow=QPushButton("🌈 RAINBOW HYPERSPACE");self.rainbow.setCheckable(True);self.rainbow.toggled.connect(lambda v:setattr(self.canvas,"rainbow",v));controls.addWidget(self.rainbow)
        reset=QPushButton("RESET SAME SYSTEM");reset.clicked.connect(self.reset_run);controls.addWidget(reset);controls.addWidget(QLabel("LIVE PYTHON MODEL"));self.code=QPlainTextEdit();self.code.setReadOnly(True);controls.addWidget(self.code,1)
        check=QPushButton("CHECK MISSION",objectName="primary");check.clicked.connect(self.check_mission);controls.addWidget(check);self.feedback=QLabel();self.feedback.setWordWrap(True);self.feedback.setStyleSheet("color:#ffad42;font-weight:700");controls.addWidget(self.feedback);outer.addWidget(panel);self.load_level(1)

    def load_level(self,level:int)->None:
        self.current_level=level;self.picker.select(level);self.brief.show_lesson("galaxy",level);self.start_mission();self.configure();self.feedback.setText("Perform the experiment, then check the mission.")
    def load_sandbox(self)->None:
        self.current_level=None;self.picker.select(None);self.brief.show_sandbox("Launch planets, tune gravity, add black holes, and create particle systems.");self.start_mission();self.configure();self.feedback.setText("All experiment controls are unlocked.")
    def start_mission(self)->None:
        self.canvas.reset_system();self.gravity.blockSignals(True);self.gravity.setValue(100);self.gravity.blockSignals(False);self.canvas.gravity=1.0;self.gravity_label.setText("gravity = 1.00");self.start_frame=self.canvas.frame;self.gravity_values={1.0};self.reset_count=0;self.refresh_code()
    def reset_run(self)->None:
        self.canvas.reset_system();self.start_frame=self.canvas.frame;self.reset_count+=1;self.feedback.setText("System reset. Change one value for a fair comparison.")
    def configure(self)->None:
        level=self.current_level or 24;free=self.current_level is None;self.hole.setVisible(level>=20 or free);self.nova.setVisible(level>=24 or free);self.rainbow.setVisible(level>=22 or free)
    def change_gravity(self,value:int)->None:
        self.canvas.gravity=value/100;self.gravity_values.add(self.canvas.gravity);self.gravity_label.setText(f"gravity = {self.canvas.gravity:.2f}");self.refresh_code()
    def refresh_code(self)->None:self.code.setPlainText(code_for(self.current_level,self.canvas.gravity) if self.current_level else f"gravity = {self.canvas.gravity:.2f}\nbodies = create_sandbox_system()")

    def check_mission(self)->None:
        if self.current_level is None:self.feedback.setText("Sandbox evidence recorded. Keep experimenting!");return
        level=self.current_level;stage=(level-1)%3;extra=self.canvas.bodies[4:];delta=self.canvas.frame-self.start_frame;speeds=[math.hypot(b.vx,b.vy) for b in extra]
        safe=[b for b in extra if len(b.trail)>=30+stage*20 and 60<math.hypot(b.x-self.canvas.width()/2,b.y-self.canvas.height()/2)<300]
        unit=(level-1)//3
        passed=(
            self.canvas.gravity!=1 and delta>=30+stage*30,
            len(self.gravity_values)>=2+(stage>0) and self.reset_count>=stage and delta>=30,
            len(extra)>=1+stage and bool(speeds) and max(speeds)>.25+stage*.15,
            len(extra)>=1 and any(abs(b.vx)>.2 and abs(b.vy)>.2 for b in extra) and (stage<2 or len(extra)>=2),
            delta>=80+stage*120,
            bool(safe),
            (len(extra)>=1 if stage==0 else any(b.kind=="blackhole" for b in self.canvas.bodies) and len(self.canvas.bodies)>=5+stage),
            (len(self.canvas.bodies)>=6+stage if stage<2 else len(self.canvas.sparks)>=50),
        )[unit]
        if passed:self.store.complete("galaxy",level);self.picker.refresh();self.feedback.setText("★ MISSION COMPLETE! Your evidence earned a star.")
        else:self.feedback.setText("Keep experimenting: follow the mission and hint, allow enough observation time, then check again.")
    def set_active(self,active:bool)->None:
        if active:self.canvas.timer.start()
        else:self.canvas.timer.stop()
