import pytest
from PySide6.QtCore import QSettings
from blue_book.settings import Settings
from blue_book.gui.window import MainWindow


@pytest.fixture
def window(qtbot, tmp_path):
    settings = Settings(QSettings(str(tmp_path / "settings.ini"), QSettings.Format.IniFormat))
    settings.store.setValue("spelling/personal_path", str(tmp_path / "personal.json"))
    widget = MainWindow(settings)
    qtbot.addWidget(widget, before_close_func=lambda w: w.editor.document().setModified(False))
    widget.show()
    yield widget
    widget.editor.document().setModified(False)
