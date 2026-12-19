"""Optional research-only audit. Record destinations and headings, never page bodies."""
from blue_book_engine.catalog import METADATA
from html import unescape
from pathlib import Path
import json,subprocess,re,time
data={}
for url in sorted({r['source_url'] for r in METADATA.values() if r.get('source_url') and 'grammarbook.com/' in r['source_url']}):
    p=subprocess.run(['curl','--connect-timeout','6','-m','15','-Ls','-w','\n%{http_code} %{url_effective}',url],capture_output=True)
    body,_,status=p.stdout.decode(errors='replace').rpartition('\n')
    titles=re.findall(r'<(?:title|h1)\b[^>]*>(.*?)</(?:title|h1)>',body,re.S|re.I)
    data[url]=dict(status=status,heading=[unescape(re.sub('<.*?>','',s)).strip()[:150] for s in titles][:2])
    time.sleep(.3)
Path(__file__).with_name('links.json').write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
