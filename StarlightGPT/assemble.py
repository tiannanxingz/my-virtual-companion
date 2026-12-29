"""Render editable game sources into a clean, pinned BaseLib character template."""
import json, shutil, subprocess, sys, zipfile
from pathlib import Path
from prepare import locate
ROOT=Path(__file__).resolve().parent
MOD='StarlightDragon'
POTIONS=[('Mist','月雾','Common',12,0),('Dawn','破晓','Uncommon',6,2),('Well','星泉','Rare',12,3)]
def save(p,obj):
    p.parent.mkdir(exist_ok=True,parents=True)
    p.write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding='utf8')

def render(out):
    src=out/(MOD+'Code')
    data=out/MOD
    hero=src/'Character'/(MOD+'.cs')
    original=hero.read_text(encoding='utf-8-sig')
    if 'StrikeIronclad' not in original: raise ValueError('Expected a fresh template')
    loc={lang:{k:{} for k in ('cards','characters','relics','potions')} for lang in ('eng','zhs')}
    ids=set()
    def add(table,name,zh,en,desc,english):
        key='STARLIGHTDRAGON-'+name.upper()
        if key in ids: raise ValueError(key)
        ids.add(key)
        for lang,title,text in [('eng',en,english),('zhs',zh,desc)]:
            d=loc[lang][table]
            d[key+'.title']=title
            d[key+'.description']=text
            if table=='relics':d[key+'.flavor']=title
    def rows(name):
        return [line.split() for line in (ROOT/(name+'.tsv')).read_text(encoding='utf8').splitlines() if line.strip()]
    def icon(folder,base,name):
        r=data/'images'/folder
        shutil.copyfile(r/(base+'.png'),r/(name.lower()+'.png'))
    def code(folder,body):
        (src/folder/'Catalog.cs').write_text('using MegaCrit.Sts2.Core.Entities.'+folder+';\nnamespace StarlightDragon.StarlightDragonCode.'+folder+';\n'+'\n'.join(body),encoding='utf8')
    cards=[]
    conditions={'first':'本回合首张龙牌','later':'本回合已打过龙牌','charged':'本回合已触发攻防切换','rich':'龙化扣费后仍有至少3星辉','low':'当前至多1星辉','learned':'本战已用过此牌','mastered':'本战此前已用过此牌3次','dragon':'龙化中'}
    en_conditions=['first dragon card this turn','after another dragon card this turn','already switched this turn','3+ stars after transformation check','0-1 stars','played before','played at least 3 times','in dragon form']
    for name,zh,tier,*nums in rows('cards')+rows('extra'):
        cond,stat,num=nums[6:] or ['none','none','0']
        nums=nums[:6]
        cost,d,b,s,n,h=map(int,nums)
        assert min(cost,d,b,s,n)>=0 and h>=1 and (d or b or n)
        cards.append(f'public sealed class {name}() : DragonMove({cost},CardRarity.{tier},{d},{b},{s},{n},{h},"{cond}","{stat}",{num}) {{}}')
        cn=[];en=[]
        if d:
            cn.append('造成{Damage:diff()}伤害'+(f'，共{h}次' if h>1 else ''))
            en.append('Deal {Damage:diff()} damage'+(f' {h} times' if h>1 else ''))
        if b:
            cn.append('获得{Block:diff()}格挡');en.append('Gain {Block:diff()} Block')
        if s:
            cn.append(f'获得{s}星辉');en.append(f'Gain {s} stars')
        if n:
            cn.append('抽{Cards:diff()}张牌');en.append('Draw {Cards:diff()}')
        if cond!='none':
            label={'damage':'每击伤害','block':'格挡','stars':'星辉','draw':'抽牌'}[stat]
            assert stat!='damage' or d>0
            cn.append(conditions[cond]+'：'+label+'+'+num)
            en.append(dict(zip(conditions,en_conditions))[cond]+': +'+num+' '+stat)
        if d or b:
            cn.append('本战同名牌每用一次'+('首击' if d else '格挡')+'+2，最多+6')
            en.append(('First hit' if d else 'Block')+' gains 2 per prior use this combat (max +6)')
        add('cards',name,zh,name,'。'.join(cn)+'。','. '.join(en)+'.')
        for f in ('card_portraits','card_portraits/big'):icon(f,'card',name)
    code('Cards',cards)
    relics=[]
    for name,zh,tier,cn,en in rows('relics'):
        relics.append(f'public sealed class {name} : StarlightDragonRelic {{ public override RelicRarity Rarity => RelicRarity.{tier}; }}')
        add('relics',name,zh,name,cn,en.replace('_',' '))
        for f in ('relics','relics/big'):icon(f,'relic',name)
        icon('relics','relic_outline',name+'_outline')
    code('Relics',relics)
    potions=[]
    for name,zh,tier,b,n in POTIONS:
        potions.append(f'public sealed class {name}() : Draught(PotionRarity.{tier},{b},{n}) {{}}')
        add('potions',name,zh,name,f'目标获得{b}格挡。'+(f'抽{n}张牌。' if n else ''),f'Gain {b} Block.'+(f' Draw {n}.' if n else ''))
        for f in ('potions','potions/outline'):icon(f,'potion',name)
    code('Potions',potions)
    for lang,t,desc in [('eng','GPT, Starlight Dragon','Learn with every play. Alternate attacks and skills to wake the dragon.'),('zhs','星辉之龙 · GPT','从每一次出牌中学习。交替攻击与防守，唤醒龙翼。')]:
        for suffix in ('title','titleObject','titlePossessive','titleLower','description','unlockText'):
            loc[lang]['characters']['STARLIGHTDRAGON-STARLIGHT_DRAGON.'+suffix]=desc if suffix=='description' else t
        for table,entries in loc[lang].items():save(data/'localization'/lang/(table+'.json'),entries)
    deck=['Claw']*4+['Wing']*4+['Stargaze','Breath']
    begin=original.index('ModelDb.Card<')
    end=original.index('];',begin)
    body=',\n        '.join('ModelDb.Card<global::StarlightDragon.StarlightDragonCode.Cards.'+name+'>()' for name in deck)
    original=original[:begin]+body+'\n    '+original[end:]
    hero.write_text(original.replace('BurningBlood','global::StarlightDragon.StarlightDragonCode.Relics.Starcore').replace('=> 70;', '=> 72;').replace('ffffff','cdbaff'),encoding='utf8')
    for path in [*sorted((ROOT/'Core').glob('*.cs')),*sorted((ROOT/'Adapter').glob('*.cs'))]:shutil.copy(path,src/path.name)
    for key in ('form','learn'):
        clip=ROOT/'Voice'/(key+'.wav')
        if clip.is_file():
            (data/'voice').mkdir(exist_ok=True)
            shutil.copyfile(clip,data/'voice'/clip.name)
    manifest=out/(MOD+'.json')
    m=json.loads(manifest.read_text(encoding='utf-8-sig'))
    m.update(name='星辉之龙 · GPT',version='v0.4.0',description='Starlight Dragon | 学习、星辉与龙化')
    m['dependencies'][0]['min_version']='3.4.10'
    save(manifest,m)
    proj=out/(MOD+'.csproj')
    proj.write_text(proj.read_text(encoding='utf-8-sig').replace('Alchyr.Sts2.BaseLib" Version="*"','Alchyr.Sts2.BaseLib" Version="3.4.10"'),encoding='utf8')
    print('Generated:',len(cards),'cards',len(relics),'relics',len(potions),'potions')
def generate(out):
    if out.exists(): raise FileExistsError(out)
    subprocess.run(['dotnet','new','alchyrsts2charmod','-n',MOD,'-o',str(out),'--ModAuthor','TianNanXing','--no-update-check'],check=True)
    render(out)

def package(game,godot):
    import tempfile
    dll=next(game.glob('data_*/sts2.dll'))
    with tempfile.TemporaryDirectory() as folder:
        work=Path(folder)
        generate(work/MOD)
        stage=work/'stage'
        subprocess.run(['dotnet','publish',MOD+'.csproj','-c','Release',f'-p:Sts2Path={game}',f'-p:Sts2DataDir={dll.parent}',f'-p:GodotPath={godot}',f'-p:ModsPath={stage.as_posix()}/'],cwd=work/MOD,check=True)
        files=[stage/MOD/(MOD+ext) for ext in ('.dll','.json','.pck')]
        for f in files:
            if not f.is_file() or not f.stat().st_size:raise RuntimeError('Missing output: '+str(f))
        with zipfile.ZipFile(ROOT/'StarlightDragon-mod.zip','x',compression=zipfile.ZIP_DEFLATED) as z:
            for f in files:z.write(f,MOD+'/'+f.name)
if __name__=='__main__':
    if len(sys.argv)==1:generate(ROOT/'LocalCharacter')
    else:package(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve())
