"""Versioned, native QSettings storage; independent stable rule overrides."""
import json
from dataclasses import fields
from PySide6.QtCore import QSettings
from blue_book_engine import Category, CheckConfig


class Settings:
    def __init__(self, store=None):
        self.store = store if store is not None else QSettings("Blue_Book", "Blue_Book")

    def boolean(self, key, default=True):
        value=self.store.value(key,default)
        if isinstance(value,bool):return value
        if type(value) in (int,str):
            normalized=str(value).strip().lower()
            if normalized in ('1','yes','true','on'):return True
            if normalized in ('0','no','false','off'):return False
        return default

    @property
    def font_size(self):
        try:
            return max(8, min(48, int(self.store.value("editor/font_size", 12))))
        except (ValueError, TypeError):
            return 12

    @property
    def debounce_ms(self):
        try:
            return max(50, min(5000, int(self.store.value("spelling/debounce_ms", 300))))
        except (TypeError, ValueError):
            return 300

    def choice(self,key,choices,default):
        value=self.store.value(key,default)
        return value if value in choices else default

    def category_enabled(self, category):
        return self.boolean(f"categories/{category.value}")

    def set_category(self, category, enabled):
        self.store.setValue(f"categories/{category.value}", enabled)

    def engine_config(self):
        self.store.beginGroup("rules")
        overrides={}
        for key in self.store.childKeys():
            value=self.boolean(key,None)
            if value is not None:overrides[key]=value
        self.store.endGroup()
        from blue_book_engine.validation import load_object,recover_options
        self.recovery_errors=[]
        try:editorial=load_object(self.store.value('editorial/options','{}'))
        except ValueError as e:editorial={};self.recovery_errors.append(str(e))
        from blue_book_engine.editorial import preview_import
        try:
            custom=preview_import(self.store.value('editorial/custom','{"version":1,"rules":[]}'))
            self.recovery_errors.extend(custom.invalid)
        except (ValueError,TypeError) as e:
            custom=preview_import('{"version":1,"rules":[]}');self.recovery_errors.append(str(e))
        allowed = {f.name for f in fields(CheckConfig) if f.name.startswith(('style_', 'repetition_'))} | {'dialogue_policy','dialogue_custom_rules','filter_words','weasel_words','filler_words','redundant_phrases','contractions','max_sentence_words','dialogue_max_words','max_subordinate_clauses','max_total_clauses','max_nesting_depth'}
        editorial = {k:v for k,v in editorial.items() if k in allowed}
        if 'repetition_exclude_dialogue' in editorial and 'repetition_dialogue' not in editorial:editorial['repetition_dialogue']=editorial['repetition_exclude_dialogue'] is False
        config = CheckConfig(frozenset(c for c in Category if self.category_enabled(c)), overrides,
            custom_rules=custom.new,
            check_narration=self.boolean("commas/narration"),
            check_dialogue=self.boolean("commas/dialogue"),
            show_optional=self.boolean("commas/optional", False),
            suppress_low_confidence=self.boolean("commas/suppress_low"),
            serial_comma=self.choice("commas/serial",('either','require','omit'),"either"),
            punctuation_narration=self.boolean("punctuation/narration"),
            punctuation_dialogue=self.boolean("punctuation/dialogue"),
            punctuation_optional=self.boolean("punctuation/optional", False),
            em_dash_spacing=self.choice("punctuation/em_dash_spacing",('either','closed','spaced'),"either"),
            grammar_narration=self.boolean("grammar/narration"),
            grammar_dialogue=self.boolean("grammar/dialogue", False),
            grammar_optional=self.boolean("grammar/optional", False),
            grammar_probable=self.boolean("grammar/probable", False),
            grammar_suppress_uncertain=self.boolean("grammar/suppress_uncertain"),
            grammar_dialogue_reviews=self.boolean("grammar/dialogue_reviews", False),
            narration_tense=self.choice("grammar/narration_tense",('present','past','unspecified'),"unspecified"),
            ellipsis_representation=self.choice("punctuation/ellipsis_representation",('either','unicode','dots'),"either"))
        config,errors=recover_options(config,editorial);self.recovery_errors.extend(errors)
        document_path=getattr(self,'document_path',None)
        if document_path:
            from dataclasses import replace
            try:
                options=load_object(self.store.value('documents/'+str(document_path.resolve()),'{}'))
                config,errors=recover_options(config,options);self.recovery_errors.extend(errors)
            except ValueError as e:self.recovery_errors.append(str(e))
        return config

    def save_editorial(self,key,value):
        """Retain the exact damaged value before a user-directed replacement."""
        raw=self.store.value(key)
        if raw is not None:
            from blue_book_engine.editorial import preview_import, EditorialProfile
            from blue_book_engine.validation import load_object,recover_options
            try:
                if key=='editorial/custom':
                    preview=preview_import(raw)
                    if preview.invalid or preview.conflicts:raise ValueError('Damaged rule list')
                elif key=='editorial/options':
                    _,errors=recover_options(CheckConfig(),load_object(raw))
                    if errors:raise ValueError('Damaged options')
                elif key=='editorial/profiles':
                    profiles=json.loads(raw)
                    if not isinstance(profiles,list):raise ValueError('Invalid profiles')
                    for profile in profiles:EditorialProfile.loads(profile)
            except (TypeError,ValueError,RecursionError):
                import hashlib
                suffix=hashlib.sha256(str(raw).encode('utf-8','surrogatepass')).hexdigest()
                self.store.setValue('recovery/'+key+'/'+suffix,raw)
        self.store.setValue(key,value)

    def apply_profile(self, profile):
        profile.config()  # Validate fully before any settings mutation.
        legacy={'check_narration':'commas/narration','check_dialogue':'commas/dialogue','show_optional':'commas/optional','suppress_low_confidence':'commas/suppress_low','serial_comma':'commas/serial','punctuation_narration':'punctuation/narration','punctuation_dialogue':'punctuation/dialogue','punctuation_optional':'punctuation/optional','em_dash_spacing':'punctuation/em_dash_spacing','ellipsis_representation':'punctuation/ellipsis_representation','grammar_narration':'grammar/narration','grammar_dialogue':'grammar/dialogue','grammar_optional':'grammar/optional','grammar_probable':'grammar/probable','grammar_suppress_uncertain':'grammar/suppress_uncertain','grammar_dialogue_reviews':'grammar/dialogue_reviews','narration_tense':'grammar/narration_tense'}
        from dataclasses import fields
        config=profile.config()
        for field in fields(config):
            if field.name in legacy:self.store.setValue(legacy[field.name],getattr(config,field.name))
        for category in Category:self.set_category(category,category in config.enabled_categories)

        from blue_book_engine.editorial import export_rules
        self.store.remove('rules')
        for rid,value in profile.rules.items(): self.store.setValue('rules/'+rid,value)
        self.save_editorial('editorial/options',json.dumps(profile.options))
        self.save_editorial('editorial/custom',export_rules(profile.custom_rules))
        self.store.setValue('editorial/profile',profile.name)
        self.store.setValue('grammar/narration_tense',profile.options.get('narration_tense','unspecified'))
        self.store.sync()
