"""Offline Hunspell C API adapter. Each instance serializes all native calls."""
import ctypes as C
from ctypes.util import find_library
from pathlib import Path
import os
from threading import RLock
from functools import lru_cache

class Hunspell:
    def __init__(self, directory=None):
        directory = Path(directory or os.environ.get('BLUE_BOOK_DICTIONARY_DIR', '/usr/share/hunspell'))
        library = find_library('hunspell-1.7') or find_library('hunspell')
        if not library:
            raise RuntimeError('Install Fedora packages: hunspell hunspell-en-US')
        for suffix in ('aff', 'dic'):
            if not (directory / f'en_US.{suffix}').is_file():
                raise RuntimeError(f'American English dictionary missing in {directory}')
        self.lib = C.CDLL(library)
        self.lock = RLock()
        signatures = {
            'Hunspell_create': ([C.c_char_p, C.c_char_p], C.c_void_p),
            'Hunspell_destroy': ([C.c_void_p], None),
            'Hunspell_get_dic_encoding': ([C.c_void_p], C.c_char_p),
            'Hunspell_spell': ([C.c_void_p, C.c_char_p], C.c_int),
            'Hunspell_suggest': ([C.c_void_p, C.POINTER(C.POINTER(C.c_char_p)), C.c_char_p], C.c_int),
            'Hunspell_free_list': ([C.c_void_p, C.POINTER(C.POINTER(C.c_char_p)), C.c_int], None),
        }
        for name, (args, result) in signatures.items():
            fn = getattr(self.lib, name)
            fn.argtypes, fn.restype = args, result
        self.handle = self.lib.Hunspell_create(os.fsencode(directory/'en_US.aff'), os.fsencode(directory/'en_US.dic'))
        if not self.handle:
            raise RuntimeError('Hunspell could not load en_US')
        self.encoding = self.lib.Hunspell_get_dic_encoding(self.handle).decode('ascii')

    def _encode(self, word):
        return word.encode(self.encoding)

    @lru_cache(maxsize=8192)
    def spell(self, word):
        with self.lock:
            try:
                return bool(self.lib.Hunspell_spell(self.handle, self._encode(word)))
            except UnicodeEncodeError:
                return False

    @lru_cache(maxsize=512)
    def suggest(self, word):
        with self.lock:
            values = C.POINTER(C.c_char_p)()
            try:
                count = self.lib.Hunspell_suggest(self.handle, C.byref(values), self._encode(word))
            except UnicodeEncodeError:
                return ()
            try:
                suggestions = tuple(values[i].decode(self.encoding) for i in range(min(count, 8)))
                if word in ('alot', 'Alot', 'ALOT'):
                    spaced = word[:1] + ' ' + word[1:]
                    return tuple(dict.fromkeys((spaced, *suggestions)))[:8]
                return suggestions
            finally:
                self.lib.Hunspell_free_list(self.handle, C.byref(values), count)

    def close(self):
        with self.lock:
            if self.handle:
                self.lib.Hunspell_destroy(self.handle)
                self.handle = None
        self.spell.cache_clear()
        self.suggest.cache_clear()
