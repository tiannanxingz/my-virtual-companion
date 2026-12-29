"""Offline checks after installation of the pinned template."""
import json, subprocess, tempfile
from pathlib import Path
from assemble import ROOT,MOD,generate

def check():
    subprocess.run(['dotnet','run','--project',str(ROOT/'Checks')],check=True)
    with tempfile.TemporaryDirectory() as directory:
        out=Path(directory)/MOD
        generate(out)
        data=out/MOD
        src=out/(MOD+'Code')
        hero=(src/'Character'/(MOD+'.cs')).read_text(encoding='utf8')
        assert hero.count('ModelDb.Card<')==10 and 'StrikeIronclad' not in hero
        for kind,count in [('Cards',85),('Relics',12),('Potions',3)]:
            names=[line.split()[3].split('(')[0] for line in (src/kind/'Catalog.cs').read_text(encoding='utf8').splitlines() if line.startswith('public sealed class')]
            assert len(set(names))==len(names)==count
            tables=[json.loads((data/'localization'/lang/(kind.lower()+'.json')).read_text(encoding='utf8')) for lang in ('eng','zhs')]
            assert tables[0].keys()==tables[1].keys()
            for name in names:
                for table in tables:
                    for suffix in ('.title','.description'):
                        assert table['STARLIGHTDRAGON-'+name.upper()+suffix]
                for folder in {'Cards':['card_portraits','card_portraits/big'],'Relics':['relics','relics/big'],'Potions':['potions','potions/outline']}[kind]:
                    assert (data/'images'/folder/(name.lower()+'.png')).is_file()
        print('Catalog, starter deck, localization and placeholder paths OK')
if __name__=='__main__':check()
