"""Mission Control, academy map, and persistent progress overview."""

from PySide6.QtCore import Signal
from PySide6.QtWidgets import QFrame, QGridLayout, QHBoxLayout, QLabel, QMessageBox, QPushButton, QVBoxLayout, QWidget

from powerlab.curriculum import LABS, completed_count, lab_unlocked, next_objective, total_stars


class HomePage(QWidget):
    open_lab = Signal(int)

    def __init__(self, progress_store) -> None:
        super().__init__()
        self.store = progress_store
        layout = QVBoxLayout(self)
        layout.setContentsMargins(32, 25, 32, 25)
        header = QHBoxLayout()
        title = QLabel("Python Power Academy", objectName="title")
        header.addWidget(title); header.addStretch()
        self.star_label = QLabel()
        self.star_label.setStyleSheet("font-size:20px;font-weight:800;color:#ffad42")
        header.addWidget(self.star_label); layout.addLayout(header)
        subtitle = QLabel("Learn one Python power at a time. Earn stars to unlock the next laboratory.", objectName="subtitle")
        layout.addWidget(subtitle)
        self.objective = QLabel()
        self.objective.setStyleSheet("background:#17314f;border:1px solid #42e8e0;border-radius:10px;padding:12px;font-weight:700")
        layout.addWidget(self.objective); layout.addSpacing(8)
        grid = QGridLayout(); grid.setSpacing(14); self.cards = {}
        specs = [
            (2, "blocks", "⛏", "#62e57c", "Coordinates • variables • loops • functions"),
            (1, "robot", "🤖", "#42e8e0", "Sequences • debugging • conditions • algorithms"),
            (3, "galaxy", "🌌", "#a96cff", "Numbers • vectors • state • simulations"),
            (4, "evolution", "🧬", "#ffad42", "Data • probability • statistics • models"),
        ]
        for pos, (page, lab, icon, color, concepts) in enumerate(specs):
            card = QFrame(objectName="panel"); box = QVBoxLayout(card)
            icon_label = QLabel(icon); icon_label.setStyleSheet("font-size:38px;background:transparent")
            name = QLabel(LABS[lab]["title"].upper()); name.setStyleSheet(f"font-size:17px;font-weight:800;color:{color};background:transparent")
            progress = QLabel(); progress.setStyleSheet("font-size:18px;font-weight:700;background:transparent")
            desc = QLabel(concepts); desc.setWordWrap(True); desc.setStyleSheet("color:#b7cee5;background:transparent")
            button = QPushButton(); button.clicked.connect(lambda checked=False, p=page: self.open_lab.emit(p))
            for widget in (icon_label, name, progress, desc): box.addWidget(widget)
            box.addStretch(); box.addWidget(button); grid.addWidget(card, pos//2, pos%2)
            self.cards[lab] = (card, progress, button)
        layout.addLayout(grid, 1)
        bottom = QHBoxLayout()
        playground = QPushButton("{ }  OPEN CONCEPT PLAYGROUND")
        playground.clicked.connect(lambda: self.open_lab.emit(5)); bottom.addWidget(playground); bottom.addStretch()
        reset = QPushButton("Reset academy progress"); reset.clicked.connect(self.confirm_reset); bottom.addWidget(reset)
        layout.addLayout(bottom); self.refresh()

    def refresh(self) -> None:
        self.star_label.setText(f"★ {total_stars(self.store.data)} / 96 ACADEMY STARS")
        self.objective.setText(next_objective(self.store.data))
        for lab, (card, progress, button) in self.cards.items():
            count, unlocked = completed_count(self.store.data, lab), lab_unlocked(self.store.data, lab)
            progress.setText((f"★ {count} / 24 missions") if unlocked else "🔒 LOCKED")
            button.setEnabled(unlocked); button.setText("ENTER LAB →" if unlocked else self.lock_text(lab))
            card.setStyleSheet("" if unlocked else "background:#0b1828;border-color:#273746")

    def lock_text(self, lab: str) -> str:
        parts = [f"{count} {name.title()}" for name, count in LABS[lab]["unlock"].items()
                 if completed_count(self.store.data, name) < count]
        return "NEEDS " + " + ".join(parts)

    def confirm_reset(self) -> None:
        answer = QMessageBox.question(self, "Reset progress?", "Erase all earned academy stars? This cannot be undone.")
        if answer == QMessageBox.StandardButton.Yes: self.store.reset()
