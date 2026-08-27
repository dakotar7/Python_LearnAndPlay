"""Reusable four-chapter curriculum controls shared by every lab."""

from PySide6.QtCore import Signal
from PySide6.QtWidgets import QComboBox, QFrame, QLabel, QPushButton, QVBoxLayout

from powerlab.curriculum import LABS, level_unlocked


class LessonPicker(QFrame):
    lesson_selected = Signal(int)
    sandbox_selected = Signal()

    def __init__(self, lab: str, progress_store) -> None:
        super().__init__(objectName="panel")
        self.lab, self.store, self.selected_level = lab, progress_store, None
        layout = QVBoxLayout(self)
        heading = QLabel("ACADEMY MISSIONS")
        heading.setStyleSheet("font-weight:800;color:#42e8e0")
        layout.addWidget(heading)
        self.chapter = QComboBox()
        self.chapter.addItems(("CHAPTER 1 · Foundations", "CHAPTER 2 · Building", "CHAPTER 3 · Reasoning", "CHAPTER 4 · Mastery"))
        self.chapter.currentIndexChanged.connect(self.refresh)
        layout.addWidget(self.chapter)
        self.buttons: list[QPushButton] = []
        for slot in range(6):
            button = QPushButton()
            button.setObjectName("lesson")
            button.clicked.connect(lambda checked=False, s=slot: self.choose_slot(s))
            self.buttons.append(button); layout.addWidget(button)
        layout.addSpacing(8)
        sandbox = QPushButton("🛠  SANDBOX MODE", objectName="primary")
        sandbox.clicked.connect(self.sandbox_selected.emit); layout.addWidget(sandbox); layout.addStretch()
        self.status = QLabel(); self.status.setWordWrap(True); self.status.setStyleSheet("color:#9bb7d4")
        layout.addWidget(self.status); self.store.changed.connect(self.refresh); self.refresh()

    def choose_slot(self, slot: int) -> None:
        self.lesson_selected.emit(self.chapter.currentIndex()*6 + slot + 1)

    def refresh(self, *args) -> None:
        completed = self.store.data["completed"][self.lab]; start = self.chapter.currentIndex()*6
        for slot, button in enumerate(self.buttons):
            level = start + slot + 1; lesson = LABS[self.lab]["lessons"][level-1]; unlocked = level_unlocked(self.store.data,self.lab,level)
            marker = "★" if level in completed else ("▶" if unlocked else "🔒")
            button.setText(f"{marker}  {level}. {lesson.title}"); button.setEnabled(unlocked)
            button.setToolTip(f"{lesson.stage.title()}: {lesson.concept}" if unlocked else "Complete the required missions first.")
            button.setStyleSheet("border-color:#ffad42;background:#473922" if level==self.selected_level else "")
        self.status.setText(f"{len(completed)} / 24 academy stars earned\nEach chapter contains six short missions.")

    def select(self, level: int | None) -> None:
        self.selected_level = level
        if level is not None:
            self.chapter.blockSignals(True); self.chapter.setCurrentIndex((level-1)//6); self.chapter.blockSignals(False)
        self.refresh()


class MissionBrief(QFrame):
    def __init__(self) -> None:
        super().__init__(objectName="panel")
        layout=QVBoxLayout(self); self.kicker,self.title=QLabel("MISSION"),QLabel();self.kicker.setStyleSheet("color:#ffad42;font-weight:800");self.title.setObjectName("section")
        self.description,self.concept,self.hint=QLabel(),QLabel(),QLabel()
        for widget in (self.description,self.concept,self.hint):widget.setWordWrap(True)
        self.concept.setStyleSheet("color:#42e8e0;font-weight:700");self.hint.setStyleSheet("color:#9bb7d4")
        for widget in (self.kicker,self.title,self.description,self.concept,self.hint):layout.addWidget(widget)

    def show_lesson(self,lab:str,level:int)->None:
        lesson=LABS[lab]["lessons"][level-1];chapter=(level-1)//6+1
        self.kicker.setText(f"CHAPTER {chapter} · MISSION {level} OF 24 · {lesson.stage}");self.title.setText(lesson.title);self.description.setText(lesson.mission)
        prefix="NEW PYTHON POWER: " if lesson.stage=="INTRODUCE" else "PRACTICING: "
        self.concept.setText(prefix+lesson.concept);self.hint.setText("Hint: "+lesson.hint)

    def show_sandbox(self,text:str)->None:
        self.kicker.setText("FREE PLAY · NO STAR REQUIRED");self.title.setText("Sandbox Mode");self.description.setText(text)
        self.concept.setText("Experiment freely—mistakes are data!");self.hint.setText("Try something, predict what will happen, then press Run.")
