"""Early, per-launch diagnostics that do not depend on Qt."""

import faulthandler
import logging
import os
from pathlib import Path
import platform
import sys
import tempfile
import threading
from datetime import datetime

_log_path = None
_fault_stream = None


def setup_logging() -> Path | None:
    """Create a user-writable log before importing the GUI; never block startup."""
    global _log_path, _fault_stream
    if _log_path is not None:
        return _log_path
    base = Path(os.environ.get("LOCALAPPDATA") or Path.home())
    directories = [base / "PythonPowerLab" / "logs",
                   Path(tempfile.gettempdir()) / "PythonPowerLab" / "logs"]
    filename = f"powerlab-{datetime.now():%Y%m%d-%H%M%S-%f}-{os.getpid()}.log"
    for directory in directories:
        try:
            directory.mkdir(parents=True, exist_ok=True)
            path = directory / filename
            handler = logging.FileHandler(path, encoding="utf-8")
        except OSError:
            continue
        _log_path = path
        handler.setFormatter(logging.Formatter(
            "%(asctime)s %(levelname)s [%(threadName)s] %(name)s: %(message)s"))
        root = logging.getLogger()
        root.setLevel(logging.INFO)
        root.addHandler(handler)
        # Only prune this application's old logs. Separate files avoid collisions
        # when two copies of the game are running.
        try:
            old_logs = sorted(directory.glob("powerlab-*.log"),
                              key=lambda item: item.stat().st_mtime, reverse=True)
            for old in old_logs[10:]:
                if old != path:
                    try:
                        old.unlink()
                    except OSError:
                        pass
        except OSError:
            pass
        break
    if _log_path is None:
        return None

    def exception_hook(exc_type, exc_value, traceback):
        logging.getLogger("powerlab").critical(
            "Unhandled exception", exc_info=(exc_type, exc_value, traceback))

    sys.excepthook = exception_hook
    threading.excepthook = lambda args: exception_hook(
        args.exc_type, args.exc_value, args.exc_traceback)

    def unraisable_hook(args):
        logging.getLogger("powerlab").error(
            "Unraisable exception: %s", args.err_msg or "callback/finalizer",
            exc_info=(args.exc_type, args.exc_value, args.exc_traceback))

    sys.unraisablehook = unraisable_hook
    try:
        # Keep this handle open for the whole process, including native crashes.
        _fault_stream = _log_path.open("a", encoding="utf-8")
        faulthandler.enable(file=_fault_stream, all_threads=True)
    except (OSError, RuntimeError):
        logging.getLogger("powerlab").exception("Could not enable native fault tracing")
    logging.getLogger("powerlab").info(
        "Starting Python Power Lab; Python=%s; platform=%s; executable=%s; log=%s",
        sys.version.replace("\n", " "), platform.platform(), sys.executable, _log_path)
    return _log_path


def qt_message_handler(message_type, context, message):
    """Preserve Qt warnings and fatal plugin messages in console-free builds."""
    level = {0: logging.DEBUG, 1: logging.WARNING, 2: logging.ERROR,
             3: logging.CRITICAL, 4: logging.INFO}.get(message_type.value, logging.WARNING)
    logging.getLogger("powerlab.qt").log(level, "%s (%s:%s)",
                                         message, context.file or "Qt", context.line)
