from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
def load():
    rows=[l.split() for f in ['cards.tsv','extra.tsv'] for l in (ROOT/f).read_text(encoding='utf8').splitlines() if l]
    notes=(ROOT/'Art/shots.txt').read_text(encoding='utf8').splitlines()
    assert len(rows)==len(notes)==85
    result={}
    for row,note in zip(rows,notes):
        name,shot,detail=note.split(' ',2)
        assert name==row[1],name
        zh,en=detail.split('|')
        camera=dict(近景='close face shot',半身='waist up',全身='full body',侧脸='profile portrait',侧身='side view',仰视='low angle',俯视='overhead',背影='rear view',特写='detail close-up')[shot]
        subject='signature detail of the silver dragon heroine' if shot=='特写' else 'one adult dragon heroine, long silver white hair, pale violet eyes, white dragon horns, pointed ears, lilac dragon wings and lavender scaled tail, white violet dress with bow, natural anatomy, focus on face and gesture'
        result[row[0]]=[name,shot,zh,f'{camera}, {en}, {subject}, keep face and focal action centered away from frame edges']
    return result
