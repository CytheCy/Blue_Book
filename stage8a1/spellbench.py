"""Generate once, then evaluate immutable rows. Use PYTHONPATH for engine selection."""
from pathlib import Path
from blue_book_engine.dictionary import Hunspell
from blue_book_engine.spelling import SpellingAnalyzer
import json, random, statistics, sys, time
root=Path(__file__).parent
path=root/'spelling.jsonl'
def build():
    rng=random.Random(813)
    rows={}
    def add(kind,bad,good,personal=()):
        if bad!=good or kind in ('valid','context'):
            rows.setdefault(bad,[kind,bad,good,personal])
    for kind,pairs in {
        'transposition':'teh:the recieve:receive becuase:because thier:their freind:friend wierd:weird acheive:achieve',
        'vowels':'seperate:separate definately:definitely buisness:business priviledge:privilege beleive:believe calender:calendar independant:independent',
        'double':'accomodate:accommodate embarassed:embarrassed tommorow:tomorrow sucess:success untill:until dissapear:disappear begining:beginning',
        'missing':'goverment:government enviroment:environment intresting:interesting libary:library',
        'phonetic':'refridgerator:refrigerator nite:night enuf:enough shure:sure laff:laugh fisics:physics ruff:rough wuz:was',
        'spacing':'alot:a_lot inthe:in_the thankyou:thank_you ofcourse:of_course eachother:each_other aswell:as_well',
        'contraction':"dont:don't wouldnt:wouldn't didnt:didn't isnt:isn't hasnt:hasn't couldnt:couldn't arent:aren't",
        'apostrophe':"do’nt:don’t ca'nt:can't would'nt:wouldn't hav'nt:haven't",
        'possessive':"chiild's:child's captin’s:captain’s engien's:engine's horsse’s:horse’s",
        'capitalization':'monday:Monday america:America london:London english:English friday:Friday',
        'proper':'Engalnd:England Calfornia:California Frnace:France Japaen:Japan',
        'hyphen':'well-konwn:well-known self-awrae:self-aware ice-codl:ice-cold high-spped:high-speed',
        'fiction':'Cerm:Crem Nursrey:Nursery Fab-al:Fab-all Hmues:Humes Fretal:Fertal'
    }.items():
        for pair in pairs.split():
            bad,good=pair.replace('_',' ').split(':')
            add(kind,bad,good,['Crem','Nursery','Colony','Fab-all','Humes','Fertal'] if kind=='fiction' else [])
    keyboard='qwertyuiop asdfghjkl zxcvbnm'
    for word in """adventure hallway shelves calendar apology mountain keyboard lantern messenger whisper harvest water frozen broken message corridor monitor engineer orbit garden quietly market carriage afternoon children lightning detective building universe empty moment narrow doctor mirror flower sunshine summer captain picture sleeping station pocket shadow boundary violin reading science passenger workshop opening surprise morning island library ordinary kitchen careful present daughter visible yellow example village tomorrow underneath signal planet second across kitchen sudden silver staircase century window bridge""" .split():
        i=rng.randrange(1,len(word)-1)
        c=word[i]
        pos=keyboard.index(c)
        for kind,s in [('adjacent',keyboard[pos+1] if pos+1<len(keyboard) and keyboard[pos+1]!=' ' else keyboard[pos-1]),('missing',''),('repeat',c*2),('extra',rng.choice('aeiourst')+c),('transposition',word[i+1]+c)]:
            add(kind,word[:i]+s+word[i+1+(kind=='transposition'):],word)
    for w in "spacecraft iron radio cupboard android reactor cloud mother ship's Thursday windows morning can't twenty-one engines".split(): add('valid',w,w)
    for w in 'their then weather here past'.split(): add('context',w,w)
    data=list(rows.values())
    rng.shuffle(data)
    with path.open('x') as f:
        for i,r in enumerate(data):print(json.dumps(['test' if i%3==0 else 'dev',*r],ensure_ascii=False),file=f)
if __name__=='__main__':
    if sys.argv[1]=='build':build();sys.exit()
    d=Hunspell()
    a=SpellingAnalyzer(d)
    for split in sys.argv[2:]:
        data=[]
        for part,k,w,g,p in map(json.loads,path.open()):
            if part!=split:continue
            start=time.perf_counter_ns()
            fs=a.check(w,personal={x.casefold():x for x in p})
            elapsed=(time.perf_counter_ns()-start)/1e6
            choices=fs[0].suggestions if fs else ()
            rank=choices.index(g)+1 if g in choices else 0
            data.append(dict(kind=k,input=w,expected=g,rank=rank,flag=bool(fs),choices=choices,ms=elapsed))
        def stats(rows):
            ranks=[r['rank'] for r in rows]
            return dict(n=len(rows),top=[sum(0<x<=i for x in ranks) for i in (1,3,5)],mrr=statistics.mean(1/x if x else 0 for x in ranks),missing=ranks.count(0),flags=sum(r['flag'] for r in rows),median_ms=statistics.median(r['ms'] for r in rows),p95_ms=sorted(r['ms'] for r in rows)[int(.95*len(rows))])
        groups={k:stats([r for r in data if r['kind']==k]) for k in sorted(set(r['kind'] for r in data))}
        groups['errors']=stats([r for r in data if r['kind'] not in ('valid','context')])
        print(split,groups['errors'])
        (root/f'{sys.argv[1]}-{split}.json').write_text(json.dumps([groups,data],indent=1,ensure_ascii=False))
    d.close()
