"""Main window and navigation."""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFrame, QHBoxLayout, QLabel, QMainWindow, QPushButton, QStackedWidget,
    QVBoxLayout, QWidget,
)

from powerlab.block_lab import BlockLab
from powerlab.evolution_academy import EvolutionAcademy
from powerlab.home import HomePage
from powerlab.playground import Playground
from powerlab.robot_game import RobotGame
from powerlab.space_academy import SpaceAcademy
from powerlab.progress import ProgressStore


class PowerLab(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Python Power Lab")
        self.resize(1280, 820)
        self.setMinimumSize(1000, 680)

        root = QWidget()
        layout = QHBoxLayout(root)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        sidebar = QFrame(objectName="panel")
        sidebar.setFixedWidth(235)
        nav = QVBoxLayout(sidebar)
        nav.setContentsMargins(15, 20, 15, 18)
        logo = QLabel("⚡ PYTHON\nPOWER LAB")
        logo.setObjectName("title")
        logo.setStyleSheet("font-size: 22px")
        nav.addWidget(logo)
        tagline = QLabel("Play • Experiment • Code")
        tagline.setObjectName("subtitle")
        nav.addWidget(tagline)
        nav.addSpacing(20)

        self.progress = ProgressStore()
        self.pages = QStackedWidget()
        page_specs = [
            ("⌂  Mission Control", HomePage(self.progress)),
            ("🤖  Robot Programmer", RobotGame(self.progress)),
            ("⛏  Block Lab", BlockLab(self.progress)),
            ("✦  Galactic Lab", SpaceAcademy(self.progress)),
            ("🧬  Creature Lab", EvolutionAcademy(self.progress)),
            ("{ }  Python Playground", Playground()),
        ]
        self.buttons: list[QPushButton] = []
        for index, (label, page) in enumerate(page_specs):
            button = QPushButton(label, objectName="nav")
            button.clicked.connect(lambda checked=False, i=index: self.open_page(i))
            nav.addWidget(button)
            self.buttons.append(button)
            self.pages.addWidget(page)
            if hasattr(page, "go_home"):
                page.go_home.connect(lambda: self.open_page(0))
        nav.addStretch()
        hint = QLabel("TIP\nChange things, press Run,\nand see what happens!")
        hint.setWordWrap(True)
        hint.setStyleSheet("color: #9bb7d4; padding: 10px")
        nav.addWidget(hint)

        layout.addWidget(sidebar)
        layout.addWidget(self.pages, 1)
        self.setCentralWidget(root)
        page_specs[0][1].open_lab.connect(self.open_page)
        self.progress.changed.connect(page_specs[0][1].refresh)
        self.progress.changed.connect(self.refresh_navigation)
        self.open_page(0)
        self.refresh_navigation()

    def refresh_navigation(self) -> None:
        from powerlab.curriculum import lab_unlocked
        labs = {1: "robot", 2: "blocks", 3: "galaxy", 4: "evolution"}
        for index, lab in labs.items():
            unlocked = lab_unlocked(self.progress.data, lab)
            self.buttons[index].setEnabled(unlocked)
            self.buttons[index].setToolTip("" if unlocked else "Earn the prerequisite academy stars to unlock this lab.")

    def open_page(self, index: int) -> None:
        lab_by_page = {1: "robot", 2: "blocks", 3: "galaxy", 4: "evolution"}
        if index in lab_by_page:
            from powerlab.curriculum import lab_unlocked
            if not lab_unlocked(self.progress.data, lab_by_page[index]):
                index = 0
        current = self.pages.currentWidget()
        if hasattr(current, "set_active"):
            current.set_active(False)
        self.pages.setCurrentIndex(index)
        page = self.pages.currentWidget()
        if hasattr(page, "set_active"):
            page.set_active(True)
        for i, button in enumerate(self.buttons):
            button.setStyleSheet(
                "border-color: #42e8e0; background: #17485d;" if i == index else ""
            )
