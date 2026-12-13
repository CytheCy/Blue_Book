"""Generate separate original synthetic holdout once; refuse to overwrite a frozen set.
Annotations are agent-authored/template-checked, NOT independently human reviewed.
No engine or development-test imports. Grammar correctness is specified by the
sentence templates and error mutations; not inferred from checker output.
"""
import hashlib,json
from pathlib import Path
p=Path('tests/corpus/grammar-holdout-v1.json')
if p.exists(): raise SystemExit('Frozen corpus exists; create a new version instead.')
rows=[]
def add(text,expected=(),mode='narration',tense='present',classification='definite',kind='synthetic'):
 rows.append(dict(id=f'g{len(rows)+1:04}',text=text,expected=['grammar.'+x for x in expected],mode=mode,tense=tense,classification=classification,kind=kind))
# Correct independently specified prose, over 10,000 words. These are sentence
# variations, not 600 independent grammatical constructions or natural manuscripts.
names=['Mara','Orin','Tessa','Vey','Liora','Neris','Daro','Elin','Soren','Ilya']
places=['beneath the ruined arch','beside the copper gate','inside the silent tower','near the abandoned bridge','beyond the old orchard','under the wooden stairs']
for name in names:
 for place in places:
  for j,(verb,tail) in enumerate([
   ('waits','while the last light fades and the distant bells begin to ring'),
   ('waited','while the last light faded and the distant bells began to ring'),
   ('stands','remembering the words a friend had spoken before the long journey began'),
   ('stood','remembering the words a friend had spoken before the long journey began'),
   ('listens','as the wind carries a familiar voice across the empty courtyard at dusk'),
   ('listened','as the wind carried a familiar voice across the empty courtyard at dusk'),
   ('remains','because the message from yesterday still matters to everyone in the village'),
   ('remained','because the message from yesterday still mattered to everyone in the village'),
   ('pauses','before taking another step toward the room where the lantern is still burning'),
   ('paused','before taking another step toward the room where the lantern was still burning')]):
   text=f'{name} {verb} {place}, {tail}.'
   mode='dialogue' if j in (4,5) else 'narration'
   add('“'+text+'”' if mode=='dialogue' else text,mode=mode,tense='past' if j%2 else 'present')
# Distinct error templates with held-out objects/adverbials.
errors=[
('agreement','The lanterns is burning beside the wall.'),
('agreement','The box of keys are waiting on the shelf.'),
('existential','There was four sailors outside the cabin.'),
('participle','He has took the last lantern.'),
('participle','We had ate before the signal arrived.'),
('modal_base','The guard must walks along the wall.'),
('do_base','They did saw the signal.'),
('progressive','She was move toward the window.'),
('subject_case','Them and Orin enter the cabin.'),
('object_case','The guard walks with he.'),
('reflexive','She prepares himself for the crossing.'),
('who_subject','Whom opens the window?'),
('comparison','The lantern is more brighter than the lamp.'), # deliberate unsupported error retained
('article','He carries a umbrella beside the gate.'),
('demonstrative','Those robot is waiting outside.'),
('could_have','He could of written the message.'),
('should_have','They should of taken the keys.'),
('would_have','We would of seen the signal.'),
('their','There coming to the orchard.'),
('your','Your carrying a lantern.'),
('then_than','The lamp is smaller then the other one.'),
('to_too','The key is to small to turn.'),
('reflexive_case','Please send the box to myself.'),
('fused','The engine stops he enters.'),
]
for n in range(16):
 for key,text in errors:
  # Prefix a grammatical sentence for variation without changing the error.
  add(f'{names[n%10]} waited {places[n%6]}. '+text,[key],tense='past' if n%2 else 'present')
optional=[('parallel','She likes singing, dancing, and to read.'),('double_negative',"We don't have no keys."),('redundant_at','Where are they at?'),('whom_formal','For who should we wait?'),('fragment','Although the lantern burns.')]
for n in range(10):
 for key,text in optional: add(text,[key],classification='optional')
# Difficult correct and missed examples are retained, never filtered by predictions.
challenge=[
 ('They are ready for the crossing.',()),('Jill prepares themselves for the journey.',()),
 ('The family are waiting outside.',()),('If he were here, we could leave.',()),
 ('A terrible mistake.',()),('Nothing but darkness.',()),('She feels bad about it.',()),
 ('The zhalmorks is quiet.',()),('Give it to whoever asks first.',()),
 ('Their coming to the orchard was a surprise.',()),('Your holding a lantern is helpful.',()),
 ('He opens the door and remembers what she said yesterday.',()),
 ('The machines that carry the containers is broken.',('agreement',)),
 ('Each of the guards are ready.',('agreement',)),
 ('The rain begins she runs inside.',('fused',)),
 ('He has went and she has saw the message.',('participle','participle')),
 ('She could of went outside.',('could_have','participle')),
 ('The robots is cold and the lanterns is broken.',('agreement','agreement')),
 ('“Him and me ain’t going nowhere,” she said.',()),
 ('“Your carrying a lantern,” she said.',('your',)),
]
for n in range(5):
 for text,expected in challenge: add(text,expected,mode='dialogue' if text.startswith('“') else 'narration',kind='challenge')
corpus=dict(version=1,methodology='Original agent-authored synthetic templates and explicit error mutations; programmatically assembled and template-checked. No independent human review. Strong template correlation; not a general real-world accuracy estimate.',cases=rows)
p.write_text(json.dumps(corpus,indent=2)+'\n')
Path(str(p)+'.sha256').write_text(hashlib.sha256(p.read_bytes()).hexdigest()+'\n')
print(len(rows),'cases;',sum(len(r['text'].split()) for r in rows if not r['expected']),'correct words')
