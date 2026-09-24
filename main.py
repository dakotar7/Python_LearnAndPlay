"""Launch the Python Power Lab."""

import sys
import logging

from powerlab.diagnostics import setup_logging, qt_message_handler

_PYSIDE_PROTECTED_SLOTS: list[object] = []


def _restore_nuitka_signal_compatibility() -> None:
    """Replace Nuitka's Python 3.13-incompatible callback inspector."""
    from PySide6 import QtCore

    connect_globals = getattr(QtCore.SignalInstance.connect, "__globals__", {})
    disconnect_globals = getattr(QtCore.SignalInstance.disconnect, "__globals__", {})
    original_connect = connect_globals.get("orig_connect")
    original_disconnect = disconnect_globals.get("orig_disconnect")
    if original_connect is None:
        return

    def protect(slot):
        # Nuitka compiled bound methods expose im_func/im_self. Direct access is
        # safe on 3.13; PyObject_HasAttr (used by Nuitka's injected wrapper) is not.
        try:
            method_function = slot.im_func
            method_self = slot.im_self
        except AttributeError:
            return slot
        _PYSIDE_PROTECTED_SLOTS.append(slot)
        name = method_function.__name__
        if not name.startswith("_pyside6_workaround_"):
            name = "_pyside6_workaround_" + name
            method_function.__name__ = name
        try:
            setattr(method_self.__class__, name, method_function)
        except (AttributeError, TypeError):
            pass
        return slot

    def connect(signal, slot, connection_type=None):
        connection_type = connection_type or QtCore.Qt.ConnectionType.AutoConnection
        return original_connect(signal, protect(slot), connection_type)

    def disconnect(signal, slot=None):
        if original_disconnect is None:
            return None
        return original_disconnect(signal, protect(slot))

    QtCore.SignalInstance.connect = connect
    QtCore.SignalInstance.disconnect = disconnect


def main() -> int:
    setup_logging()
    logger = logging.getLogger("powerlab")
    logger.info("Importing Qt and application modules")
    from PySide6 import QtCore, __version__ as pyside_version
    from PySide6.QtWidgets import QApplication
    QtCore.qInstallMessageHandler(qt_message_handler)
    from powerlab.app import PowerLab
    from powerlab.theme import APP_STYLE

    logger.info("Creating QApplication; PySide6=%s; Qt=%s", pyside_version, QtCore.qVersion())
    app = QApplication(sys.argv)
    # Nuitka injects a legacy PySide6 callback-protection wrapper. On Python 3.13
    # that wrapper can raise SystemError while inspecting compiled bound methods.
    # Current PySide6 accepts those callables directly, so compiled builds restore
    # the original method saved by Nuitka. Source runs do not have this attribute.
    _restore_nuitka_signal_compatibility()
    app.setApplicationName("Python Power Lab")
    app.setStyleSheet(APP_STYLE)
    logger.info("Constructing main window")
    window = PowerLab()
    window.show()
    logger.info("Main window shown; entering event loop")
    result = app.exec()
    logger.info("Application exited; code=%s", result)
    return result


if __name__ == "__main__":
    raise SystemExit(main())
