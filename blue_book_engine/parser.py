"""Replaceable, lazy CPU parser. No Qt or model imports until first parse."""
from dataclasses import dataclass
from collections import OrderedDict
from typing import Protocol
import time

@dataclass(frozen=True)
class ParsedToken:
    text: str
    start: int
    end: int
    pos: str
    dep: str
    head: int
    tag: str
    lemma: str

@dataclass(frozen=True)
class ParsedParagraph:
    tokens: tuple[ParsedToken, ...]
    sentences: tuple[tuple[int, int], ...]

class SentenceParser(Protocol):
    def parse(self, text: str) -> ParsedParagraph: ...

class ParserUnavailable(RuntimeError): pass

class SpacyParser:
    def __init__(self, model="en_core_web_sm"):
        self.model = model
        self.nlp = None
        self.cache = OrderedDict()
        self.hits = self.misses = 0
        self.initialization_ms = None

    def parse(self, text):
        if text in self.cache:
            self.hits += 1
            self.cache.move_to_end(text)
            return self.cache[text]
        if len(text) > 24000:
            return ParsedParagraph((), ())
        if self.nlp is None:
            start = time.perf_counter()
            try:
                import spacy
                spacy.require_cpu()
                self.nlp = spacy.load(self.model, exclude=["ner", "lemmatizer"])
            except Exception as error:
                raise ParserUnavailable(
                    "Comma parser unavailable. Install spaCy and en_core_web_sm in the project virtual environment: "
                    + str(error)) from error
            self.initialization_ms = (time.perf_counter()-start)*1000
        # Oversized paragraphs are deliberately skipped; bounded work and vocabulary.
        if len(text) > 24000:
            return ParsedParagraph((), ())
        with self.nlp.memory_zone():
            doc = self.nlp(text)
            result = ParsedParagraph(tuple(ParsedToken(t.text, t.idx, t.idx+len(t.text),
                t.pos_, t.dep_, t.head.i, t.tag_, t.lemma_) for t in doc),
                tuple((s.start, s.end) for s in doc.sents))
        self.misses += 1
        if len(text) <= 8192:
            self.cache[text] = result
            while len(self.cache) > 256:
                self.cache.popitem(last=False)
        return result

# The desktop uses process isolation so model imports/inference cannot hold Qt's GIL.
_process_parser = None

def _parse_in_process(text, model):
    global _process_parser
    if _process_parser is None:
        _process_parser = SpacyParser(model)
    result = _process_parser.parse(text)
    return result, _process_parser.initialization_ms, _process_parser.hits, _process_parser.misses

class ProcessParser:
    """Lazy spawn process, accessed only by one caller-owned worker."""
    def __init__(self, model="en_core_web_sm"):
        self.model = model
        self.executor = None
        self.cache = OrderedDict()
        self.nlp = None
        self.initialization_ms = None
        self.hits = self.misses = 0

    def parse(self, text):
        if text in self.cache:
            self.hits += 1
            self.cache.move_to_end(text)
            return self.cache[text]
        if len(text)>24000:
            return ParsedParagraph((),())
        if self.executor is None:
            from concurrent.futures import ProcessPoolExecutor
            from multiprocessing import get_context
            self.executor = ProcessPoolExecutor(max_workers=1,mp_context=get_context("spawn"))
        result,self.initialization_ms,self.hits,self.misses = self.executor.submit(
            _parse_in_process,text,self.model).result()
        if len(text) <= 8192:
            self.cache[text] = result
            while len(self.cache) > 256:
                self.cache.popitem(last=False)
        self.nlp = True  # Loaded remotely; never expose a spaCy object to the adapter.
        return result

    def close(self):
        if self.executor:
            self.executor.shutdown(wait=True,cancel_futures=True)
            self.executor = None
