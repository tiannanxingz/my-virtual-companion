using System;
using StarlightGPT;

static void Check(bool ok,string rule)
{
    if (!ok) throw new Exception(rule);
}

var a = new Combat();
var b = new Combat();
a.BeginTurn();
Check(!a.Transform(), "insufficient stars");
Check(a.Resolve(Card.Stargaze) == (0,3,1), "stargaze");
Check(a.Resolve(Card.Claw) == (6,0,1) && a.Stars == 4, "charge");
Check(a.Transform() && !a.Transform(), "one transformation");
Check(a.Resolve(Card.Wing) == (0,5,2) && a.Stars == 0, "no double charge");
Check(a.Preview(Card.Wing) == 7, "repeat grants mastery once");
a.BeginTurn();
Check(!a.Dragon && !a.Charged, "turn reset");
for (int i=0; i<4; i++) a.Resolve(Card.Claw);
Check(a.Preview(Card.Claw)==12, "mastery cap");
Check(b.Preview(Card.Claw)==6 && b.Stars==2, "separate players");
Console.WriteLine("Combat checks passed");
