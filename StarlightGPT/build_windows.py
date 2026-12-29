"""Build into a fresh staging folder; never install to Steam."""
from assemble import ROOT,package
from prepare import locate
from verify import check
import shutil,subprocess,sys
from pathlib import Path

def main():
    game=locate(None)
    if not game:
        game=Path(input('Steam game directory: ').strip().strip('"'))
    if not next(game.glob('data_*/sts2.dll'),None):sys.exit('sts2.dll missing')
    if not shutil.which('dotnet'):sys.exit('Install .NET SDK 9 first')
    if (ROOT/'StarlightDragon-mod.zip').exists():sys.exit('Move the previous StarlightDragon-mod.zip first')
    godot=Path(input('MegaDot / Godot 4.5.1 mono executable: ').strip().strip('"'))
    if not godot.is_file():sys.exit('Invalid executable')
    listing=subprocess.check_output(['dotnet','new','list'],text=True)
    if 'alchyrsts2charmod' not in listing:
        subprocess.run(['dotnet','new','install','Alchyr.Sts2.Templates@2.5.4'],check=True)
    check()
    package(game.resolve(),godot.resolve())
    print('Built StarlightDragon-mod.zip')
if __name__=='__main__':main()
