import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from Art.briefs import load
src=Path('../StarlightGPT.html').read_text()
def get(name):return json.loads(src.split('const '+name+'=')[1].splitlines()[0])
cards=[r[1:]+[bool(rule[1])] for r,rule in zip(get('library'),get('rules'))]
assert len(cards)==85
notes=list(load().values())
assert all(c[0]==n[0] for c,n in zip(cards,notes))
Path('StarFrames.html').write_text(Path('layout.html').read_text().replace('const notes=NOTES','const notes='+json.dumps(notes,ensure_ascii=False)).replace('const data=DATA','const data='+json.dumps(cards,ensure_ascii=False)))
