"""Windows developer setup. Never writes into Steam."""
import argparse, os, pathlib, re, shutil, subprocess
P = pathlib.Path
PACKAGE = 'Alchyr.Sts2.Templates'
VERSION = '2.5.4'

def libraries(steam):
    yield steam
    file = steam/'steamapps/libraryfolders.vdf'
    if file.is_file():
        for path in re.findall(r'"path"\s+"([^"]+)"', file.read_text(encoding='utf-8-sig')):
            yield P(path.replace(chr(92)*2, chr(92)))

def locate(manual):
    if manual:
        return manual
    root = P(os.getenv('ProgramFiles(x86)', 'C:/Program Files (x86)'))/'Steam'
    if os.name == 'nt':
        import winreg
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r'Software\Valve\Steam') as key:
                root = P(winreg.QueryValueEx(key,'SteamPath')[0])
        except OSError:
            pass
    for library in libraries(root):
        game = library/'steamapps/common/Slay the Spire 2'
        if game.is_dir():
            return game

def character_id(rows):
    for row in rows.splitlines():
        fields = re.split(r'\s{2,}',row.strip())
        if len(fields)>1 and fields[0].lower()=='slay the spire 2 character':
            if re.fullmatch(r'[\w.-]+',fields[1]):
                return fields[1]
    raise SystemExit('Character template unavailable. Check dotnet new list.')

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--game',type=P)
    parser.add_argument('--create',action='store_true')
    args=parser.parse_args()
    game=locate(args.game)
    dll=next(game.glob('data_*/sts2.dll'),None) if game else None
    print('Game assembly:',dll or 'missing')
    print('Godot:',shutil.which('godot') or 'not on PATH')
    print('BaseLib in mods:',bool(game and list((game/'mods').rglob('BaseLib.dll'))))
    if not shutil.which('dotnet'):
        raise SystemExit('Missing dotnet SDK')
    def dotnet(*args):
        return subprocess.check_output(['dotnet',*args],text=True,env=dict(os.environ,DOTNET_CLI_UI_LANGUAGE='en-US'))
    sdks=dotnet('--list-sdks')
    print(sdks)
    if not dll or not re.search(r'^(?:9|[1-9]\d+)\.',sdks,re.M):
        raise SystemExit('Check game directory and SDK 9+')
    if not args.create:
        return
    out=P(__file__).resolve().parent/'LocalCharacter'
    if out.exists():
        raise SystemExit('LocalCharacter already exists. No overwrite.')
    print(dotnet('new','install',PACKAGE+'@'+VERSION))
    template=character_id(dotnet('new','list'))
    print(dotnet('new',template,'-n','StarlightDragon','-o',str(out),'--no-update-check'))
    print('Generated template only. Combat integration pending.')
if __name__=='__main__':
    main()
