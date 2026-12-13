"""Portable declarative preferences. No executable user code or user regex."""
from dataclasses import dataclass, asdict, replace
import json
from pathlib import Path
from uuid import uuid4
from .tokenization import tokens, key

@dataclass(frozen=True)
class CustomRule:
    identifier: str
    phrase: str
    name: str = 'Editorial preference'
    explanation: str = 'This expression conflicts with your editorial preferences.'
    replacement: str | None = None
    case_sensitive: bool = False
    whole_word: bool = True
    inflections: tuple[str, ...] = ()
    narration: bool = True
    dialogue: bool = False
    enabled: bool = True
    severity: str = 'suggestion'
    exceptions: tuple[str, ...] = ()
    group: str = 'Custom vocabulary'
    capitalization: str = 'explicit'
    rule_type: str = 'match'
    max_occurrences: int = 2
    window_size: int = 500
    window_unit: str = 'words'
    inflection_matching: bool = False

    def __post_init__(self):
        if self.rule_type not in ('match','repetition') or self.window_unit not in ('words','sentences'): raise ValueError('Invalid rule type or window unit')
        for name in ('max_occurrences','window_size'):
            if type(getattr(self,name)) is not int or not 1<=getattr(self,name)<=100000: raise ValueError('Invalid '+name)
        if type(self.inflection_matching) is not bool: raise ValueError('Expected boolean inflection_matching')
        if not isinstance(self.identifier,str) or not isinstance(self.phrase,str) or not self.identifier.startswith('custom.') or not self.phrase.strip() or len(self.phrase)>256:
            raise ValueError('Custom ID and a nonempty phrase of at most 256 characters required')
        if self.severity not in ('suggestion','warning','error') or self.capitalization not in ('explicit','match'):
            raise ValueError('Invalid severity or capitalization policy')
        for name in ('case_sensitive','whole_word','narration','dialogue','enabled'):
            if type(getattr(self,name)) is not bool: raise ValueError('Expected boolean '+name)
        for name in ('phrase','name','explanation','group'):
            if not isinstance(getattr(self,name),str): raise ValueError('Expected text '+name)
        for name in ('identifier','phrase','name','explanation','group','replacement'):
            value=getattr(self,name)
            if value is not None and (not isinstance(value,str) or len(value)>8192 or any(0xD800<=ord(c)<=0xDFFF for c in value)): raise ValueError('Invalid or excessively long text '+name)
        if self.replacement is not None and not isinstance(self.replacement,str): raise ValueError('Replacement must be text')
        for name in ('inflections','exceptions'):
            seq=getattr(self,name)
            if not isinstance(seq,(list,tuple)) or len(seq)>10000 or not all(isinstance(x,str) and 0<len(x)<=256 and not any(0xD800<=ord(c)<=0xDFFF for c in x) for x in seq): raise ValueError('Invalid '+name)
            object.__setattr__(self,name,tuple(seq))

    @classmethod
    def create(cls, phrase, **kwargs): return cls('custom.'+uuid4().hex,phrase,**kwargs)

@dataclass(frozen=True)
class ImportPreview:
    new: tuple[CustomRule,...]
    duplicates: tuple[CustomRule,...]
    conflicts: tuple[CustomRule,...]
    invalid: tuple[str,...]


def export_rules(rules):
    return json.dumps({'version':1,'rules':[asdict(r) for r in rules]},ensure_ascii=False,indent=2)+'\n'


def preview_import(data, existing=()):
    if len(data)>4_000_000: raise ValueError('Import exceeds 4 MB')
    from .validation import load_object
    obj=load_object(data)
    if not isinstance(obj,dict) or type(obj.get('version')) is not int or obj['version']!=1 or not isinstance(obj.get('rules'),list): raise ValueError('Expected version 1 rule document')
    if len(obj['rules'])>10000: raise ValueError('At most 10,000 rules')
    known={r.identifier:r for r in existing};phrases={key(r.phrase):r for r in existing}
    new=[];dup=[];conflict=[];invalid=[];incoming_ids=set()
    for i,row in enumerate(obj['rules']):
        try:
            r=CustomRule(**row)
            if r.identifier in incoming_ids:raise ValueError('Duplicate rule identifier '+r.identifier)
            incoming_ids.add(r.identifier)
            old=known.get(r.identifier) or phrases.get(key(r.phrase))
            (dup if old==r else conflict if old else new).append(r)
            known[r.identifier]=r;phrases[key(r.phrase)]=r
        except (TypeError,ValueError,AttributeError) as e: invalid.append(f'Entry {i+1}: {e}')
    return ImportPreview(tuple(new),tuple(dup),tuple(conflict),tuple(invalid))


def merge_rules(existing, preview, policy='skip'):
    if policy not in ('skip','merge','replace'): raise ValueError('Unknown import policy')
    if preview.invalid: raise ValueError('Resolve invalid entries before importing')
    result={r.identifier:r for r in (() if policy=='replace' else existing)}
    phrase_ids={key(r.phrase):r.identifier for r in result.values()}
    for r in (*preview.new,*(preview.conflicts if policy!='skip' else ())):
        phrase=key(r.phrase)
        for identifier in (r.identifier,phrase_ids.get(phrase)):
            old=result.pop(identifier,None)
            if old:phrase_ids.pop(key(old.phrase),None)
        result[r.identifier]=r
        phrase_ids[phrase]=r.identifier
    if policy=='replace':result.update((r.identifier,r) for r in preview.duplicates)
    return tuple(result.values())


def read_mappings(text):
    result={}
    for i,line in enumerate(text.lstrip('\ufeff').splitlines(),1):
        if not line.strip() or line.lstrip().startswith('#'): continue
        parts=line.split('|')
        if len(parts)!=2 or not all(p.strip() for p in parts): raise ValueError(f'Invalid mapping on line {i}')
        a,b=(p.strip() for p in parts)
        if a in result and result[a]!=b: raise ValueError(f'Conflicting mapping on line {i}')
        result[a]=b
    return result


def write_mappings(mapping):
    if any('|' in a+b or '\n' in a+b for a,b in mapping.items()): raise ValueError('Mapping contains a delimiter')
    return ''.join(a+'|'+b+'\n' for a,b in mapping.items())


def vocabulary(rules):
    return frozenset(key(t.text) for r in rules if r.enabled and r.replacement for t in tokens(r.replacement))


class CustomMatcher:
    """One Unicode literal automaton for words, phrases and substrings.

    Work is proportional to normalized input plus emitted candidates. Whole-word
    boundaries come from the shared tokenizer, including apostrophes and hyphens.
    """
    def __init__(self,rules):
        from .matching import LiteralIndex
        self.literal_index=LiteralIndex((phrase,(r,phrase)) for r in rules if r.enabled and r.rule_type=='match' for phrase in (r.phrase,*r.inflections))

    def matches(self,text):
        ts=tuple(tokens(text));starts={t.start for t in ts};ends={t.end for t in ts};seen=set()
        for (r,phrase),a,b in self.literal_index.matches(text):
            if r.whole_word and (a not in starts or b not in ends):continue
            actual=text[a:b]
            if r.case_sensitive and actual.replace('’',"'")!=phrase.replace('’',"'"):continue
            if key(actual)!=key(phrase) or (r.identifier,a,b) in seen:continue
            if any(key(e) in key(text[max(0,a-60):b+60]) for e in r.exceptions):continue
            seen.add((r.identifier,a,b));yield r,a,b

@dataclass(frozen=True)
class EditorialProfile:
    name: str
    rules: dict
    options: dict
    custom_rules: tuple[CustomRule,...] = ()
    built_in: bool = False

    def config(self):
        from . import CheckConfig
        return CheckConfig(rule_overrides=self.rules,custom_rules=self.custom_rules,**self.options)

    def duplicate(self,name): return replace(self,name=name,built_in=False,rules=dict(self.rules),options=dict(self.options))

    def dumps(self):
        return json.dumps({'version':1,'name':self.name,'rules':self.rules,'options':self.options,'custom_rules':json.loads(export_rules(self.custom_rules))['rules']},ensure_ascii=False,indent=2)

    @classmethod
    def loads(cls,text):
        from .validation import load_object
        obj=load_object(text)
        if type(obj.get('version')) is not int or obj['version']!=1 or not isinstance(obj.get('name'),str): raise ValueError('Invalid profile')
        p=preview_import(json.dumps({'version':1,'rules':obj.get('custom_rules',[])}))
        if p.invalid or p.conflicts: raise ValueError('Invalid profile rules')
        if not obj['name'].strip() or len(obj['name'])>256 or any(0xD800<=ord(c)<=0xDFFF for c in obj['name']):raise ValueError('Invalid profile name')
        if not isinstance(obj.get('rules'),dict) or not isinstance(obj.get('options'),dict):raise ValueError('Profile rules and options must be objects')
        profile=cls(obj['name'],obj['rules'],obj['options'],p.new)
        profile.config() # Validate option names before saving.
        return profile


def built_in_profiles():
    general=EditorialProfile('General Fiction',{}, {'dialogue_policy':'conservative'},built_in=True)
    strict=EditorialProfile('Strict Copy Editing',{'style.duplicate':True,'style.redundancy':True}, {'style_suggestions':True},built_in=True)
    author=EditorialProfile('Custom Author Profile',{**{f'style.{k}':True for k in ('filter','weasel','filler','passive','fragment','tense')},**{f'dialogue.{k}':True for k in ('tags_after','tags_interrupt','repeated_tags','beats_before')}},{'narration_tense':'present','style_suggestions':True,'style_observations':True},(CustomRule('custom.author.woman','woman','Preferred vocabulary','Custom Author Profile — Preferred Vocabulary','Fem'),),True)
    return general,strict,author

class DocumentSettings:
    """One opt-in application-local store keyed by resolved manuscript path; no sidecars."""
    def __init__(self,path): self.path=Path(path)
    def _read(self):
        from .validation import load_object
        self.error=None
        try:return load_object(self.path.read_text()) if self.path.exists() else {}
        except (ValueError,OSError) as e:self.error=str(e);return {}
    def get(self,manuscript): return self._read().get(str(Path(manuscript).resolve()),{})
    def set(self,manuscript,options):
        from . import CheckConfig
        CheckConfig(**options)
        obj=self._read()
        if self.error:raise ValueError('Original settings retained: '+self.error)
        obj[str(Path(manuscript).resolve())]=options
        self.path.parent.mkdir(parents=True,exist_ok=True)
        temp=self.path.with_suffix('.tmp');temp.write_text(json.dumps(obj,ensure_ascii=False,indent=2));temp.replace(self.path)
