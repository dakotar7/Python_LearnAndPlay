"""Twenty-four guided data and scientific-computing missions."""

import math
from PySide6.QtCore import Qt,Signal
from PySide6.QtWidgets import QComboBox,QFrame,QHBoxLayout,QLabel,QPlainTextEdit,QPushButton,QSlider,QVBoxLayout,QWidget
from powerlab.evolution_lab import EvolutionCanvas
from powerlab.lesson_ui import LessonPicker,MissionBrief


class ResearchCanvas(EvolutionCanvas):
    creature_selected=Signal(object)
    def mousePressEvent(self,event)->None:  # noqa: N802
        if not self.creatures:return
        point=event.position();creature=min(self.creatures,key=lambda c:(c.x-point.x())**2+(c.y-point.y())**2)
        if math.hypot(creature.x-point.x(),creature.y-point.y())<35:self.creature_selected.emit(creature)


def code_for(level:int,prediction:str,mutation:float,food:int)->str:
    return(
        "creature = population[index]\nprint(creature.speed)\n# speed is an attribute",
        f'hypothesis = "{prediction}"\nresult = run_generation()\ncompare(hypothesis, result)',
        "population = make_random_population()\n# A new run is different each time",
        f"mutation_chance = {mutation:.2f}\nif random() < mutation_chance:\n    trait += random_change()",
        "speeds = [c.speed for c in population]\naverage = sum(speeds) / len(speeds)",
        "survivors = [c for c in population\n             if c.food_eaten >= 1]",
        f"food_amount = {food}\nmodel = CreatureWorld(food_amount)",
        f"food_amount = {food}\nmutation_chance = {mutation:.2f}\nfor generation in range(3):\n    evidence.append(run_generation())",
    )[(level-1)//3]


class EvolutionAcademy(QWidget):
    def __init__(self,store)->None:
        super().__init__();self.store=store;self.current_level=1
        outer=QHBoxLayout(self);outer.setContentsMargins(16,16,16,16);self.picker=LessonPicker("evolution",store);self.picker.setFixedWidth(235);outer.addWidget(self.picker);self.picker.lesson_selected.connect(self.load_level);self.picker.sandbox_selected.connect(self.load_sandbox)
        center=QVBoxLayout();center.addWidget(QLabel("🧬 Creature Data Research Lab",objectName="title"));self.brief=MissionBrief();center.addWidget(self.brief);self.canvas=ResearchCanvas();self.canvas.creature_selected.connect(self.inspect_creature);center.addWidget(self.canvas,1);outer.addLayout(center,1)
        panel=QFrame(objectName="panel");panel.setFixedWidth(310);controls=QVBoxLayout(panel);controls.addWidget(QLabel("RESEARCH CONTROLS"));controls.addWidget(QLabel("Prediction: which trait will help most?"));self.prediction=QComboBox();self.prediction.addItems(["Choose a hypothesis…","speed","sensing range","small size"]);self.prediction.currentIndexChanged.connect(self.action_changed);controls.addWidget(self.prediction)
        self.food_label=QLabel();controls.addWidget(self.food_label);self.food=QSlider(Qt.Orientation.Horizontal);self.food.setRange(10,70);self.food.setValue(36);self.food.valueChanged.connect(self.change_food);controls.addWidget(self.food)
        self.mutation_label=QLabel();controls.addWidget(self.mutation_label);self.mutation=QSlider(Qt.Orientation.Horizontal);self.mutation.setRange(0,50);self.mutation.setValue(18);self.mutation.valueChanged.connect(self.change_mutation);controls.addWidget(self.mutation)
        next_gen=QPushButton("⏩ RUN NEXT GENERATION",objectName="primary");next_gen.clicked.connect(self.next_generation);controls.addWidget(next_gen)
        random_population=QPushButton("🎲 NEW RANDOM POPULATION");random_population.clicked.connect(self.randomize);controls.addWidget(random_population)
        average=QPushButton("📊 CALCULATE AVERAGES");average.clicked.connect(self.calculate_average);controls.addWidget(average)
        analyze=QPushButton("🔎 FILTER SURVIVORS");analyze.clicked.connect(self.analyze);controls.addWidget(analyze)
        self.observation=QLabel();self.observation.setWordWrap(True);self.observation.setStyleSheet("background:#071426;color:#b7cee5;padding:10px;border-radius:8px");controls.addWidget(self.observation)
        self.code=QPlainTextEdit();self.code.setReadOnly(True);controls.addWidget(self.code,1);self.feedback=QLabel();self.feedback.setWordWrap(True);self.feedback.setStyleSheet("color:#ffad42;font-weight:700");controls.addWidget(self.feedback);outer.addWidget(panel);self.load_level(1)

    def load_level(self,level:int)->None:
        self.current_level=level;self.picker.select(level);self.brief.show_lesson("evolution",level);self.start_mission();self.feedback.setText("Collect the evidence described in the mission.")
    def load_sandbox(self)->None:
        self.current_level=None;self.picker.select(None);self.brief.show_sandbox("Change the environment, inspect individuals, and analyze populations.");self.start_mission();self.feedback.setText("All research tools are available.")
    def start_mission(self)->None:
        self.canvas.new_population();self.generations=0;self.inspected=set();self.fast_found=False;self.randomizations=0;self.average_calculations=0;self.filter_uses=0;self.mutation_values={.18};self.food_values={36}
        self.prediction.blockSignals(True);self.prediction.setCurrentIndex(0);self.prediction.blockSignals(False);self.food.blockSignals(True);self.food.setValue(36);self.food.blockSignals(False);self.mutation.blockSignals(True);self.mutation.setValue(18);self.mutation.blockSignals(False);self.canvas.food_amount=36;self.canvas.mutation=.18;self.food_label.setText("food_amount = 36");self.mutation_label.setText("mutation_chance = 0.18");self.averages=[self.average_traits()];self.show_summary();self.refresh_code()
    def average_traits(self)->tuple[float,float,float]:
        cs=self.canvas.creatures;n=len(cs);return(sum(c.speed for c in cs)/n,sum(c.sense for c in cs)/n,sum(c.size for c in cs)/n)
    def inspect_creature(self,c)->None:
        self.inspected.add(id(c));self.fast_found|=c.speed>=1.8;self.observation.setText(f"CREATURE ATTRIBUTES\nspeed = {c.speed:.2f}\nsensing = {c.sense:.0f}\nsize = {c.size:.1f}\nfood eaten = {c.eaten}");self.check_mission()
    def action_changed(self,*args)->None:self.refresh_code();self.check_mission()
    def change_food(self,value:int)->None:self.canvas.food_amount=value;self.food_values.add(value);self.food_label.setText(f"food_amount = {value}");self.refresh_code();self.check_mission()
    def change_mutation(self,value:int)->None:self.canvas.mutation=value/100;self.mutation_values.add(self.canvas.mutation);self.mutation_label.setText(f"mutation_chance = {value/100:.2f}");self.refresh_code();self.check_mission()
    def randomize(self)->None:self.canvas.new_population();self.randomizations+=1;self.show_summary();self.check_mission()
    def next_generation(self)->None:
        if self.current_level and 4<=self.current_level<=6 and self.prediction.currentIndex()==0:self.feedback.setText("Make your prediction before running the generation.");return
        self.canvas.next_generation();self.generations+=1;self.averages.append(self.average_traits());self.show_summary();self.check_mission()
    def calculate_average(self)->None:self.average_calculations+=1;self.averages.append(self.average_traits());self.show_summary();self.check_mission()
    def analyze(self)->None:
        survivors=[c for c in self.canvas.creatures if c.eaten>=1 or c.energy>70];self.filter_uses+=1;self.observation.setText(f"FILTER RESULT\n{len(survivors)} of {len(self.canvas.creatures)} passed\n\n[c for c in population\n if c.food_eaten >= 1]");self.check_mission()
    def show_summary(self)->None:
        speed,sense,size=self.average_traits();self.observation.setText(f"POPULATION SUMMARY\naverage speed = {speed:.2f}\naverage sensing = {sense:.0f}\naverage size = {size:.1f}\ngenerations run = {self.generations}")
    def refresh_code(self)->None:
        prediction=self.prediction.currentText()if self.prediction.currentIndex()else"?";self.code.setPlainText(code_for(self.current_level,prediction,self.canvas.mutation,self.canvas.food_amount)if self.current_level else"population = simulate_sandbox()")

    def check_mission(self)->None:
        if self.current_level is None:return
        level=self.current_level;stage=(level-1)%3;unit=(level-1)//3
        passed=(
            (len(self.inspected)>=1 if stage==0 else len(self.inspected)>=2 if stage==1 else self.fast_found),
            self.prediction.currentIndex()>0 and self.generations>=stage,
            (self.randomizations>=1 if stage==0 else self.generations>=1 if stage==1 else self.randomizations>=2 and self.generations>=1),
            (len(self.mutation_values)>=2 if stage==0 else len(self.mutation_values)>=3 and self.generations>=1 if stage==1 else self.canvas.mutation>=.30 and self.generations>=2),
            self.average_calculations>=1 and self.generations>=max(0,stage),
            self.filter_uses>=1 and self.generations>=stage,
            len(self.food_values)>=2 and self.generations>=stage,
            len(self.food_values)>=2 and self.mutation_values=={.18} and self.generations>=stage+1,
        )[unit]
        if passed:self.store.complete("evolution",level);self.picker.refresh();self.feedback.setText("★ MISSION COMPLETE! Your research earned a star.")
    def set_active(self,active:bool)->None:
        if active:self.canvas.timer.start()
        else:self.canvas.timer.stop()
