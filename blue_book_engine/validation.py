"""Bounded JSON and per-field recovery. Never overwrites the original settings."""
import json
from dataclasses import replace

def load_object(text, *, limit=4_000_000):
    if not isinstance(text,str) or len(text)>limit:raise ValueError('Settings exceed size limit or are not text')
    if any(0xD800<=ord(c)<=0xDFFF for c in text):raise ValueError('Invalid Unicode surrogate in settings')
    try:obj=json.loads(text)
    except (ValueError,RecursionError) as e:raise ValueError('Malformed settings JSON: '+str(e)) from e
    if not isinstance(obj,dict):raise ValueError('Expected a settings object')
    return obj

def recover_options(base,options):
    if not isinstance(options,dict):return base,['Expected a settings object']
    errors=[]
    for name,value in options.items():
        try:base=replace(base,**{name:value})
        except (ValueError,TypeError) as e:errors.append(f'{name}: {e}')
    return base,errors
