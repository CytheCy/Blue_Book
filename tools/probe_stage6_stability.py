"""Measure settled process-tree RSS and retired block lifetimes in one editor."""
import gc
import json
from pathlib import Path
import sys
import tempfile
import time
import weakref

import psutil
from PySide6.QtCore import QSettings
from PySide6.QtWidgets import QApplication

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from blue_book.files import LoadedFile
from blue_book.gui.window import MainWindow
from blue_book.settings import Settings
from blue_book_engine import Category
from blue_book_engine.editorial import built_in_profiles


def run(directory):
    app = QApplication([])
    settings = Settings(QSettings(str(directory / 'settings.ini'), QSettings.IniFormat))
    settings.store.setValue('spelling/personal_path', str(directory / 'personal.json'))
    window = MainWindow(settings)
    window.show()
    window.show_statistics()
    service = window.document_analysis
    process = psutil.Process()

    def settle():
        deadline = time.monotonic() + 90
        while time.monotonic() < deadline:
            app.processEvents()
            if (all(not c.active and not c.dirty and not c.timer.isActive()
                    for c in (window.checking, window.checking.grammar))
                    and not service.active and not service.timer.isActive()):
                return
            time.sleep(.005)
        raise TimeoutError('Editor did not settle')

    def rss():
        return round(sum(p.memory_info().rss for p in
                         [process, *process.children(recursive=True)]) / 1024**2, 2)

    samples = []
    profiles = built_in_profiles()
    for cycle in range(12):
        settings.apply_profile(profiles[cycle % len(profiles)])
        settings.store.setValue('rules/style.repetition', True)
        settings.store.setValue('editorial/options', '{"style_observations":true}')
        window.checking.configure()
        text = '\n'.join(f'The lantern at station {cycle}-{i} cast amber light across the empty platform.'
                         for i in range(256))
        old_blocks = [weakref.ref(row[2]) for row in service.session.index.blocks.values()]
        window.editor.load(LoadedFile(text, ()))
        settle()
        assert service.accepted_text == text
        gc.collect()
        assert all(ref() is None for ref in old_blocks), 'Previous block data retained'
        loaded = rss()
        for _ in range(8):
            window.editor.insertPlainText('amber ')
        settle()
        assert service.accepted_text == window.editor.snapshot()
        index = service.session.index
        assert set(index.candidate_cache) == set(index.blocks)
        assert all(set(members) <= index.blocks.keys() for members in index.group_members.values())
        samples.append(dict(cycle=cycle + 1, profile=profiles[cycle % 3].name,
                            retired_blocks=len(old_blocks), loaded_mib=loaded, edited_mib=rss()))

    old_blocks = [weakref.ref(row[2]) for row in index.blocks.values()]
    del index
    settings.set_category(Category.STYLE, False)
    window.checking.configure()
    window.statistics_panel.hide()
    window.editor.load(LoadedFile('Replacement.', ()))
    settle()
    gc.collect()
    assert all(ref() is None for ref in old_blocks)
    assert service.accepted_text is None and not service.session.blocks
    result = dict(qt_platform=app.platformName(), paragraphs=256, edits_per_cycle=8,
                  cycles=samples, retired_on_disable=len(old_blocks), final_tree_mib=rss())
    window.editor.document().setModified(False)
    window.close()
    return result


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as temp:
        print(json.dumps(run(Path(temp)), indent=2))
