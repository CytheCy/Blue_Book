"""Reproducible GUI benchmark. Run from the repository with .venv/bin/python.

Uses isolated settings and generated manuscripts. Results include actual platform
and environment. No application settings or user documents are touched.
"""
import json
import os
from pathlib import Path
import platform
import resource
import statistics
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def child():
    started = time.perf_counter()
    import psutil
    from PySide6.QtCore import QSettings, QTimer, qVersion
    from PySide6.QtTest import QTest
    from PySide6.QtWidgets import QApplication
    from blue_book.gui.window import MainWindow
    from blue_book.settings import Settings

    app = QApplication(["Blue_Book"])
    temp = tempfile.TemporaryDirectory()
    settings = Settings(QSettings(str(Path(temp.name) / "settings.ini"), QSettings.Format.IniFormat))
    settings.store.setValue("spelling/personal_path", str(Path(temp.name) / "personal.json"))
    from blue_book_engine import Category
    settings.set_category(Category.COMMAS, False)
    window = MainWindow(settings)
    window.show()
    app.processEvents()
    print(json.dumps({"ready": True, "inside_startup_ms": (time.perf_counter() - started)*1000}), flush=True)
    process = psutil.Process()
    result = {"platform": platform.platform(), "python": platform.python_version(),
              "qt": qVersion(), "qt_platform": app.platformName(), "session": os.getenv("XDG_SESSION_TYPE"),
              "cpu": subprocess.check_output(["lscpu"], text=True).strip(),
              "ram_gib": psutil.virtual_memory().total / 1024**3}
    def measure_idle():
        result["idle_rss_mib"] = process.memory_info().rss / 1024**2
        result["idle_uss_mib"] = process.memory_full_info().uss / 1024**2
        result["idle_cpu_start"] = sum(process.cpu_times()[:2])
        result["idle_wall_start"] = time.perf_counter()
        QTimer.singleShot(5000, finish_idle)
    def finish_idle():
        elapsed = time.perf_counter() - result.pop("idle_wall_start")
        result["idle_sample_seconds"] = elapsed
        result["idle_cpu_percent_one_core"] = (sum(process.cpu_times()[:2]) - result.pop("idle_cpu_start")) / elapsed * 100
        load()
    def load():
        path = Path(temp.name) / "manuscript.txt"
        path.write_text("The quiet writer watched the rain beside her bedroom window.\n" * 10000, encoding="utf-8")
        result["manuscript_bytes"] = path.stat().st_size
        result["manuscript_words"] = 100000
        result["load_started"] = time.perf_counter()
        window.fileOperationFinished.connect(loaded)
        window.open_path(path)
    def loaded(ok):
        window.fileOperationFinished.disconnect(loaded)
        result["load_ms"] = (time.perf_counter() - result.pop("load_started")) * 1000
        assert ok and window.editor.total_words == 100000
        app.processEvents()
        result["loaded_rss_mib"] = process.memory_info().rss / 1024**2
        timings = []
        editor = window.editor
        for fraction in (0, .5, 1):
            cursor = editor.textCursor()
            cursor.setPosition(int((editor.document().characterCount() - 1) * fraction))
            editor.setTextCursor(cursor)
            app.processEvents()
            for _ in range(30):
                start = time.perf_counter()
                QTest.keyClicks(editor, "x")
                app.processEvents()
                timings.append((time.perf_counter() - start) * 1000)
        result["typing_event_and_repaint_ms"] = summary(timings)
        timings = []
        for _ in range(30):
            start = time.perf_counter()
            editor.undo()
            editor.redo()
            app.processEvents()
            timings.append((time.perf_counter() - start)*1000)
        result["undo_redo_and_repaint_ms"] = summary(timings)
        timings = []
        bar = editor.verticalScrollBar()
        for i in range(60):
            start = time.perf_counter()
            bar.setValue(int(bar.maximum() * i / 59))
            app.processEvents()
            timings.append((time.perf_counter() - start)*1000)
        result["scroll_and_repaint_ms"] = summary(timings)
        # Long-paragraph stress case, beyond a typical manuscript paragraph.
        from blue_book.files import LoadedFile
        editor.load(LoadedFile("word " * 100000, ()))
        timings = []
        for _ in range(10):
            start = time.perf_counter()
            QTest.keyClicks(editor, "x")
            app.processEvents()
            timings.append((time.perf_counter() - start)*1000)
        result["single_paragraph_typing_ms"] = summary(timings)
        result["peak_rss_mib"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024
        print(json.dumps(result), flush=True)
        editor.document().setModified(False)
        window.close()
        app.quit()
    QTimer.singleShot(500, measure_idle)
    app.exec()


def summary(samples):
    ordered = sorted(samples)
    return {"samples": len(samples), "median": statistics.median(samples),
            "p95": ordered[min(len(ordered)-1, int(len(ordered)*.95))], "max": max(samples)}


def main():
    if "--child" in sys.argv:
        child()
        return
    output = ROOT / "artifacts"
    output.mkdir(exist_ok=True)
    measurements = []
    for _ in range(3):
        start = time.perf_counter()
        process = subprocess.Popen([sys.executable, __file__, "--child"], stdout=subprocess.PIPE, text=True, cwd=ROOT)
        ready = json.loads(process.stdout.readline())
        elapsed = (time.perf_counter() - start)*1000
        result = json.loads(process.stdout.readline())
        assert process.wait(timeout=30) == 0
        result["external_startup_ms"] = elapsed
        result.update(ready)
        measurements.append(result)
    target = output / "performance-stage2-comparable.json"
    target.write_text(json.dumps(measurements, indent=2) + "\n")
    print(target)
    print(json.dumps([{k:v for k,v in x.items() if k != "cpu"} for x in measurements], indent=2))


if __name__ == "__main__":
    main()
