"""Frozen Stage 6 pattern holdouts; annotations are agent-authored, not human reviewed."""
import hashlib,json,sys
from pathlib import Path
from collections import Counter
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from blue_book_engine import CheckConfig,Category
from blue_book_engine.fiction import FictionAnalyzer
from blue_book_engine.catalog import FICTION_RULES
from blue_book_engine.editorial import CustomRule

ROOT=Path('tests/corpus')
def create():
 groups={k:[] for k in ('dialogue','style','custom','correct')}
 def row(group,text,expected,mode='narration',rule=None):
  groups[group].append(dict(text=text,expected=expected,mode=mode,rule=rule))
 for name in ('Mara','Oren','Tavi','Ren','Niko','Lena','Sera','Ivo'):
  for pronoun,verb in [('he','muttered'),('she','whispered'),('they','answered')]:
   row('dialogue',f'“The lantern has gone out.” {pronoun} {verb}.',['dialogue.tag_punctuation'],'dialogue')
   row('dialogue',f'“Which path?” {pronoun.title()} {verb}.',['dialogue.tag_capitalization'],'dialogue')
   row('dialogue',f'“Wait,” {pronoun} reached for the latch.',['dialogue.beat_punctuation'],'dialogue')
   row('dialogue',f'“Which path?” {pronoun} turned toward {name}.',['dialogue.beat_capitalization'],'dialogue')
   row('dialogue',f'“Which path?” {name} {verb}.',[],'dialogue')
   row('dialogue',f'“I was hoping—” {pronoun} {verb}.',[],'dialogue')
  for phrase,rule in [('perhaps','weasel'),('really','filler'),('begins to','weak'),('end result','redundancy')]:
   row('style',f'{name} considers the {phrase} uncertain route across the valley.',['style.'+rule],rule='style.'+rule)
  row('style',f'{name} arrived just before dusk.',[],rule='style.filler')
  row('style',f'{name} had had a difficult journey.',[],rule='style.duplicate')
  row('style',f'{name} carries the the lantern.',['style.duplicate'],rule='style.duplicate')
  row('custom',f'The woman meets {name} near the quay.',['custom.holdout.woman'])
  row('custom',f'{name} considers the womanly statue.',[])
 # Original correlated fiction templates. Kept explicitly separate from realistic human-reviewed prose.
 present='Mara waits beside the narrow bridge. The river carries branches toward the sea. Behind her, Oren checks the straps on his pack. “We can cross at dawn,” he says. She studies the water without answering. A bell sounds from the village. Neither traveler moves until its final note fades. Beyond the bank, a lantern swings between the trees. Someone has found the old path. Mara lifts her pack and follows the light. Oren stays close behind. The bridge bends beneath their weight, but the ropes hold.'
 past='Tavi waited beside the ruined gate. Rain drifted through the broken arch. Ren held a lantern beneath his coat. “There is another entrance,” he whispered. Tavi shook her head. The map had shown only this passage, and the walls rose into darkness on both sides. From the courtyard came the sound of running water. She set her hand against the cold stone. A narrow crack opened beneath her fingers. Ren raised the lantern. Together they stepped through the wall and entered a garden where no rain fell.'
 for i in range(240):row('correct',(present if i%2==0 else past).replace('bridge',('bridge','crossing','walkway')[i%3]),[],'mixed')
 for group,rows in groups.items():
  p=ROOT/f'fiction-{group}-holdout-v1.json'
  if p.exists():raise SystemExit('Refusing to overwrite a frozen corpus')
  p.write_text(json.dumps(dict(version=1,methodology='Original agent-authored synthetic templates and explicit mutations; no independent human review; strong template correlation. Correct-fiction records repeat two passage structures. Not real-world editorial accuracy.',cases=rows),ensure_ascii=False,indent=2)+'\n')
  Path(str(p)+'.sha256').write_text(hashlib.sha256(p.read_bytes()).hexdigest()+'\n')

def evaluate():
 result={};a=FictionAnalyzer()
 for group in ('dialogue','style','custom','correct'):
  p=ROOT/f'fiction-{group}-holdout-v1.json';digest=hashlib.sha256(p.read_bytes()).hexdigest()
  assert digest==Path(str(p)+'.sha256').read_text().strip()
  corpus=json.loads(p.read_text());records=[]
  for row in corpus['cases']:
   overrides={r.identifier:(r.identifier==row['rule'] if row['rule'] else r.enabled) for r in FICTION_RULES}
   cfg=CheckConfig(frozenset({Category.STYLE}) if group in ('custom','style') else frozenset({Category.DIALOGUE}),overrides,custom_rules=(CustomRule('custom.holdout.woman','woman',replacement='Fem'),) if group=='custom' else (),style_observations=True)
   fs=a.check(row['text'],cfg,completed=True)
   records.append(dict(**row,predicted=[f.rule_id for f in fs]))
  def metrics(rows,rule=None):
   tp=fp=fn=words=0
   for r in rows:
    expected=Counter(x for x in r['expected'] if rule is None or x==rule);predicted=Counter(x for x in r['predicted'] if rule is None or x==rule)
    tp+=sum((expected&predicted).values());fp+=sum((predicted-expected).values());fn+=sum((expected-predicted).values());words+=len(r['text'].split())
   return dict(samples=len(rows),words=words,tp=tp,fp=fp,fn=fn,precision=tp/(tp+fp) if tp+fp else None,recall=tp/(tp+fn) if tp+fn else None,fp_per_1000_words=1000*fp/words if words else None)
  ids=sorted({x for r in records for x in r['expected']+r['predicted']})
  result[group]=dict(sha256=digest,methodology=corpus['methodology'],metrics=metrics(records),by_rule={rid:metrics(records,rid) for rid in ids},by_region={m:metrics([r for r in records if r['mode']==m]) for m in {r['mode'] for r in records}},contextual_appropriateness='Not independently evaluated',revision_meaning_preservation='Not independently evaluated',records=records)
 Path('artifacts/fiction-evaluation-v1.json').write_text(json.dumps(result,indent=2)+'\n')
 print(json.dumps({k:v['metrics'] for k,v in result.items()},indent=2))
if __name__=='__main__':
 if '--create' in sys.argv:create()
 evaluate()
