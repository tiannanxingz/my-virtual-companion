import json, tempfile
from assemble import ROOT,MOD,generate,Path,POTIONS
def build():
    with tempfile.TemporaryDirectory() as folder:
        out=Path(folder)/MOD
        generate(out)
        entries=[];rules=[]
        for cat,label in [('cards','卡牌'),('relics','遗物'),('potions','药水')]:
            table=json.loads((out/MOD/'localization/zhs'/(cat+'.json')).read_text(encoding='utf8'))
            if cat=='cards':
                rows=[line.split() for f in ['cards','extra'] for line in (ROOT/(f+'.tsv')).read_text(encoding='utf8').splitlines() if line]
            else:rows=[[k.split('.')[0].split('-')[1]] for k in table if k.endswith('.title')]
            for row in rows:
                key='STARLIGHTDRAGON-'+row[0].upper()
                title,desc=table[key+'.title'],table[key+'.description']
                if cat=='cards':
                    _,_,tier,cost,d,b,g,n,h,*_=row
                    rules.append([*map(int,row[3:9]),*(row[9:11] or ['none','none']),int(row[11]) if len(row)>11 else 0])
                    quality=dict(Basic='初始',Common='普通',Uncommon='罕见',Rare='稀有')[tier]
                    upgraded=desc
                    for var,number,inc in [('Damage',d,1 if int(h)>1 else 3),('Block',b,0 if int(d) else 3),('Cards',n,0 if int(d)+int(b) else 1)]:
                        tag='{'+var+':diff()}'
                        desc=desc.replace(tag,number)
                        upgraded=upgraded.replace(tag,str(int(number)+inc))
                    entries.append([label,title,desc,quality,cost,upgraded])
                else:entries.append([label,title,desc])
        html=ROOT/'StarlightGPT.html'
        src=html.read_text(encoding='utf8')
        gear={k:v for k,v,*_ in (r.split() for r in (ROOT/'relics.tsv').read_text(encoding='utf8').splitlines())}
        for field,obj in [('gear',gear),('potions',[[title,b,n] for _,title,_,b,n in POTIONS])]:
            start=src.index('const '+field+'=')
            src=src[:start]+'const '+field+'='+json.dumps(obj,ensure_ascii=False)+src[src.index('\n',start):]
        begin=src.index('const rules=')
        src=src[:begin]+'const rules='+json.dumps(rules)+src[src.index('\n',begin):]
        begin=src.index('const library=');end=src.index('\n',begin)
        html.write_text(src[:begin]+'const library='+json.dumps(entries,ensure_ascii=False)+src[end:],encoding='utf8')
if __name__=='__main__':build()
