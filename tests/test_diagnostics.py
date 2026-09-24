import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


class DiagnosticsTests(unittest.TestCase):
    def run_probe(self, source, directory):
        env = os.environ.copy()
        env["LOCALAPPDATA"] = str(directory)
        env["QT_QPA_PLATFORM"] = "offscreen"
        env["PYTHON_POWER_LAB_PROGRESS"] = str(directory / "progress.json")
        return subprocess.run([sys.executable, "-c", source], env=env,
                              cwd=Path(__file__).resolve().parents[1],
                              capture_output=True, text=True, timeout=30)

    def test_startup_import_failure_is_logged_before_qt_loads(self):
        with tempfile.TemporaryDirectory() as temp:
            directory = Path(temp)
            result = self.run_probe("""
import sys
class BlockQt:
    def find_spec(self, fullname, path=None, target=None):
        if fullname == 'PySide6':
            raise ImportError('simulated missing Qt dependency')
sys.meta_path.insert(0, BlockQt())
import main
main.main()
""", directory)
            self.assertNotEqual(result.returncode, 0)
            logs = list((directory / "PythonPowerLab" / "logs").glob("*.log"))
            self.assertEqual(len(logs), 1)
            content = logs[0].read_text(encoding="utf-8")
            self.assertIn("Starting Python Power Lab", content)
            self.assertIn("Traceback", content)
            self.assertIn("simulated missing Qt dependency", content)

    def test_qt_and_thread_errors_and_clean_shutdown_are_logged(self):
        with tempfile.TemporaryDirectory() as temp:
            directory = Path(temp)
            result = self.run_probe("""
from powerlab.diagnostics import setup_logging
setup_logging()
import threading
def fail():
    raise RuntimeError('worker probe')
thread = threading.Thread(target=fail)
thread.start()
thread.join()
from PySide6.QtCore import QTimer, qWarning
from PySide6.QtWidgets import QApplication
app = QApplication([])
def finish():
    qWarning('Qt diagnostic probe')
    app.quit()
QTimer.singleShot(100, finish)
# main normally owns QApplication; supply the existing test instance.
import PySide6.QtWidgets
PySide6.QtWidgets.QApplication = lambda argv: app
import main
raise SystemExit(main.main())
""", directory)
            self.assertEqual(result.returncode, 0, result.stderr)
            content = next((directory / "PythonPowerLab" / "logs").glob("*.log")).read_text(encoding="utf-8")
            for expected in ("worker probe", "Qt diagnostic probe", "Main window shown",
                             "Application exited; code=0"):
                self.assertIn(expected, content)

    def test_log_retention_and_idempotent_setup(self):
        with tempfile.TemporaryDirectory() as temp:
            directory = Path(temp)
            logs = directory / "PythonPowerLab" / "logs"
            logs.mkdir(parents=True)
            for index in range(12):
                old = logs / f"powerlab-old-{index}.log"
                old.write_text("old", encoding="utf-8")
                os.utime(old, (100 + index, 100 + index))
            unrelated = logs / "keep.txt"
            unrelated.write_text("keep", encoding="utf-8")
            result = self.run_probe("""
from powerlab.diagnostics import setup_logging
assert setup_logging() == setup_logging()
""", directory)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(len(list(logs.glob("*.log"))), 10)
            self.assertTrue(unrelated.exists())
            self.assertFalse((logs / "powerlab-old-0.log").exists())

    def test_unwritable_primary_location_falls_back(self):
        with tempfile.TemporaryDirectory() as temp:
            directory = Path(temp)
            result = self.run_probe("""
import os
from pathlib import Path
from unittest.mock import patch
from powerlab.diagnostics import setup_logging
base = Path(os.environ['LOCALAPPDATA'])
(base / 'PythonPowerLab').write_text('blocks directory creation')
with patch('tempfile.gettempdir', return_value=str(base / 'fallback')):
    path = setup_logging()
assert path.parent == base / 'fallback' / 'PythonPowerLab' / 'logs'
assert path.exists()
""", directory)
            self.assertEqual(result.returncode, 0, result.stderr)
