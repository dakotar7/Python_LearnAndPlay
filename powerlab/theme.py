"""Shared colors and styles for the lab."""

BG = "#071426"
PANEL = "#10243d"
PANEL_2 = "#17314f"
TEXT = "#eef7ff"
MUTED = "#9bb7d4"
CYAN = "#42e8e0"
PURPLE = "#a96cff"
ORANGE = "#ffad42"
GREEN = "#62e57c"
RED = "#ff6577"

APP_STYLE = f"""
QWidget {{
    background: {BG}; color: {TEXT};
    font-family: "Segoe UI"; font-size: 14px;
}}
QLabel#title {{ font-size: 30px; font-weight: 800; color: {CYAN}; }}
QLabel#subtitle {{ font-size: 16px; color: {MUTED}; }}
QLabel#section {{ font-size: 22px; font-weight: 700; color: {TEXT}; }}
QFrame#panel {{ background: {PANEL}; border: 1px solid #24486b; border-radius: 14px; }}
QPushButton {{
    background: {PANEL_2}; border: 2px solid #31587c; border-radius: 10px;
    padding: 9px 14px; font-weight: 650;
}}
QPushButton:hover {{ border-color: {CYAN}; background: #204260; }}
QPushButton:pressed {{ background: #0c1d32; }}
QPushButton#primary {{ background: #126b73; border-color: {CYAN}; font-size: 16px; }}
QPushButton#danger {{ background: #683040; border-color: {RED}; }}
QPushButton#nav {{ text-align: left; padding: 12px 16px; font-size: 15px; }}
QPlainTextEdit, QTextEdit {{
    background: #05101e; border: 1px solid #31587c; border-radius: 9px;
    color: #c9f6ff; font-family: Consolas; font-size: 14px; padding: 8px;
}}
QComboBox, QSpinBox, QDoubleSpinBox, QSlider {{ min-height: 28px; }}
QComboBox, QSpinBox, QDoubleSpinBox {{
    background: {PANEL_2}; border: 1px solid #42698c; border-radius: 6px; padding: 3px 8px;
}}
QToolTip {{ background: #203b57; color: white; border: 1px solid {CYAN}; }}
"""
