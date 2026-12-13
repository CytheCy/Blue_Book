"""Versioned metadata; reading this module never loads a parser."""
import json
from importlib.resources import files
from .rules import RuleDefinition, Category, Severity

CATALOG = json.loads(files(__package__).joinpath("comma_catalog.json").read_text())
COMMA_METADATA = {r["identifier"]: r for r in CATALOG["rules"]}
COMMA_RULES = tuple(RuleDefinition(r["identifier"], Category.COMMAS, r["name"],
    r["explanation"], r["default_enabled"], Severity(r["default_severity"]),
    r["source_url"], r["group"], tuple(r["conditions"]), tuple(r["exceptions"]))
    for r in CATALOG["rules"] if r["implementation_status"] != "deferred")

PUNCTUATION_CATALOG = json.loads(files(__package__).joinpath("punctuation_catalog.json").read_text())
PUNCTUATION_METADATA = {r['identifier']: r for r in PUNCTUATION_CATALOG['rules']}
PUNCTUATION_RULES = tuple(RuleDefinition(r['identifier'], Category.PUNCTUATION, r['name'],
    r['explanation'], r['default_enabled'], Severity(r['default_severity']),
    r['source_url'], r['group'], tuple(r['conditions']), tuple(r['exceptions']))
    for r in PUNCTUATION_CATALOG['rules'] if r['implementation_status'] != 'deferred')
METADATA = {**COMMA_METADATA, **PUNCTUATION_METADATA}

GRAMMAR_CATALOG = json.loads(files(__package__).joinpath('grammar_catalog.json').read_text())
GRAMMAR_METADATA = {r['identifier']: r for r in GRAMMAR_CATALOG['rules']}
GRAMMAR_RULES = tuple(RuleDefinition(r['identifier'], Category.GRAMMAR, r['name'],
    r['explanation'], r['default_enabled'], Severity(r['default_severity']),
    r['source_url'], r['group'], tuple(r['conditions']), tuple(r['exceptions']))
    for r in GRAMMAR_CATALOG['rules'] if r['implementation_status'] != 'deferred')
METADATA.update(GRAMMAR_METADATA)

FICTION_CATALOG = json.loads(files(__package__).joinpath('fiction_catalog.json').read_text())
FICTION_METADATA = {r['identifier']:r for r in FICTION_CATALOG['rules']}
FICTION_RULES = tuple(RuleDefinition(r['identifier'],Category(r['category']),r['name'],r['explanation'],r['default_enabled'],Severity(r['default_severity']),r['source_url'],r['group'],tuple(r['conditions']),tuple(r['exceptions'])) for r in FICTION_CATALOG['rules'])
DIALOGUE_RULES = tuple(r for r in FICTION_RULES if r.category==Category.DIALOGUE)
STYLE_RULES = tuple(r for r in FICTION_RULES if r.category==Category.STYLE)
METADATA.update(FICTION_METADATA)

# Compatible metadata view: never rewrites saved stable identifiers or source catalogs.
def standardized_metadata():
    result={}
    for rid,row in METADATA.items():
        item=dict(row)
        item.setdefault('category',rid.split('.')[0])
        item.setdefault('subcategory',row.get('group',''))
        item.setdefault('source_type','reference' if row.get('source_url') else 'editorial_preference')
        item.setdefault('classification','restricted_pattern')
        item.setdefault('confidence_requirement','Conservative supported detection patterns only')
        item.setdefault('region_applicability',['narration','dialogue'])
        item.setdefault('known_limitations','Coverage is limited to implemented detection conditions; not a complete grammatical principle.')
        item.setdefault('implementation_status','partial')
        result[rid]=item
    return result
