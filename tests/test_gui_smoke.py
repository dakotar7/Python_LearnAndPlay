import os
import tempfile
import unittest
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication

from powerlab.app import PowerLab
from powerlab.theme import APP_STYLE


class GuiSmokeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        os.environ["PYTHON_POWER_LAB_PROGRESS"] = str(Path(cls.temp.name) / "progress.json")
        cls.app = QApplication.instance() or QApplication([])
        cls.app.setStyleSheet(APP_STYLE)

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    def test_all_pages_construct_and_render(self):
        window = PowerLab()
        window.show()
        self.app.processEvents()
        self.assertEqual(window.pages.count(), 6)
        for index in range(6):
            page = window.pages.widget(index)
            self.assertFalse(page.grab().isNull())
        window.close()

    def test_all_96_missions_load_and_render(self):
        window = PowerLab()
        for lab in window.progress.data["completed"]:
            window.progress.data["completed"][lab] = list(range(1, 25))
        window.progress.changed.emit()
        for page_index in range(1, 5):
            page = window.pages.widget(page_index)
            for level in range(1, 25):
                page.load_level(level)
                self.app.processEvents()
                self.assertFalse(page.grab().isNull())
        window.close()


if __name__ == "__main__":
    unittest.main()
