"""Smoke tests: the main window must come up in every processing mode.

These catch Qt API breakage (e.g. PyQt5 -> PyQt6 signature changes) in the
startup path, which otherwise only shows up when someone launches the GUI.
"""
import pytest
from qtpy.QtWidgets import QApplication

import addie.main
from addie.main import MainWindow

PROCESSING_MODES = ['idl', 'idl_dev', 'mantid']


@pytest.mark.parametrize('mode', PROCESSING_MODES)
def test_main_window_starts(qtbot, mode):
    """MainWindow can be built, shown and closed without errors."""
    window = MainWindow(processing_mode=mode)
    qtbot.addWidget(window)
    window.show()
    qtbot.waitExposed(window)
    QApplication.processEvents()
    assert window.isVisible()
    window.close()


@pytest.mark.parametrize('mode', PROCESSING_MODES)
def test_main_entry_point(qtbot, monkeypatch, mode):
    """The ``addie`` console script runs up to the event loop."""
    windows = []

    def fake_exec(app):
        windows.extend(w for w in app.topLevelWidgets() if isinstance(w, MainWindow) and w.isVisible())
        return 0

    # don't block in the event loop, and reuse pytest-qt's QApplication
    monkeypatch.setattr(addie.main, 'QApplication', lambda argv: QApplication.instance())
    monkeypatch.setattr(QApplication, 'exec', fake_exec, raising=False)
    monkeypatch.setattr(QApplication, 'exec_', fake_exec, raising=False)

    class Config:
        pass

    config = Config()
    config.mode = mode
    addie.main.main(config)

    assert len(windows) == 1
    for window in windows:
        qtbot.addWidget(window)
        window.close()
