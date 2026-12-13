"""Application-owned UTF-8 JSON dictionary, independent of Qt and Hunspell."""
import json
import os
from pathlib import Path
import tempfile
from .tokenization import key, tokens

class PersonalDictionary:
    def __init__(self, path):
        self.path = Path(path)
        self.words = {}
        self.error = None
        try:
            data = json.loads(self.path.read_text(encoding='utf-8'))
            if not isinstance(data, list) or not all(isinstance(w, str) and self.valid(w) for w in data):
                raise ValueError('Expected a list of single words')
            self.words = {key(w): w for w in data}
        except FileNotFoundError:
            pass
        except (OSError, ValueError, UnicodeError) as error:
            self.error = f'Personal dictionary could not be read: {error}'

    @staticmethod
    def valid(word):
        ts = list(tokens(word))
        return bool(len(word) <= 128 and len(ts) == 1 and ts[0].text == word and any(c.isalpha() for c in word))

    def save(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        # Preserve damaged input before any subsequent successful user edit.
        if self.error and self.path.exists():
            backup = self.path.with_name(self.path.name + '.damaged')
            if backup.exists():
                raise OSError(f'Recover or remove existing backup first: {backup}')
            self.path.rename(backup)
        fd, name = tempfile.mkstemp(dir=self.path.parent, prefix='.dictionary-')
        try:
            with os.fdopen(fd, 'w', encoding='utf-8') as stream:
                json.dump(sorted(self.words.values(), key=key), stream, ensure_ascii=False, indent=2)
                stream.write('\n')
            os.replace(name, self.path)
            self.error = None
        finally:
            if os.path.exists(name):
                os.unlink(name)

    def add(self, word):
        if not self.valid(word):
            raise ValueError('Enter a single word (up to 128 characters).')
        previous = self.words.copy()
        self.words[key(word)] = self.words.get(key(word), word)
        try:
            self.save()
        except Exception:
            self.words = previous
            raise

    def remove(self, word):
        previous = self.words.copy()
        self.words.pop(key(word), None)
        try:
            self.save()
        except Exception:
            self.words = previous
            raise

    def import_words(self, path):
        entries = Path(path).read_text(encoding='utf-8-sig').splitlines()
        entries = [w.strip() for w in entries if w.strip()]
        if any(not self.valid(w) for w in entries):
            raise ValueError('Word list contains invalid entries; nothing imported.')
        previous = self.words.copy()
        for word in entries:
            self.words.setdefault(key(word), word)
        try:
            self.save()
        except Exception:
            self.words = previous
            raise

    def export_words(self, path):
        Path(path).write_text(''.join(w+'\n' for w in sorted(self.words.values(), key=key)), encoding='utf-8')
