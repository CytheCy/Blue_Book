"""Small I/O jobs; no continuous or live-checking workers in Stage 1."""
from PySide6.QtCore import QObject, QRunnable, Signal, Slot


class JobSignals(QObject):
    done = Signal(object, object)


class FileJob(QRunnable):
    def __init__(self, function, *args):
        super().__init__()
        self.signals = JobSignals()
        self.function, self.args = function, args

    @Slot()
    def run(self):
        try:
            result = self.function(*self.args)
        except Exception as error:
            self.signals.done.emit(None, error)
        else:
            self.signals.done.emit(result, None)
