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
var c = new Combat();
c.Resolve("Beacon",0,0,2);
Check(c.Transform(),"non-starter charge");
Check(c.Resolve("Glide",5,3,0)==(5,3,2),"hybrid");
Check(c.Resolve("Glide",5,3,0)==(7,3,2),"bonus once per play");
Check(c.Resolve("Insight",0,0,0)==(0,0,2),"pure draw");
for(int i=0;i<1000;i++){
    c.BeginTurn();
    c.Resolve("Dust",4,0,1);
    var stars=c.Stars;
    c.Resolve("Study",0,4,0);
    c.Resolve("Dust",4,0,1);
    Check(c.Stars==stars+2 && c.Level("Dust")<=3,"charge cap");
}
Console.WriteLine("Expanded rules OK");
var test = new Combat();
Check(Bonus.Applies("first",test,"A",true),"first");
Check(Bonus.Applies("later",test,"A",false),"later");
test.Resolve("A",1,0,2);
Check(Bonus.Applies("rich",test,"A",false) && Bonus.Applies("learned",test,"A",false),"rich");
test.Transform();
Check(Bonus.Applies("low",test,"A",false) && Bonus.Applies("dragon",test,"A",false),"dragon");
test.Resolve("B",0,1,0);
Check(Bonus.Applies("charged",test,"A",false),"charged");
test.Resolve("A",1,0,0);
test.Resolve("A",1,0,0);
Check(Bonus.Applies("mastered",test,"A",false),"mastered");
Console.WriteLine("All conditions passed");
var saved = System.Text.Json.JsonSerializer.Serialize(test.Capture());
var resumed = Combat.Restore(System.Text.Json.JsonSerializer.Deserialize<Combat.Snapshot>(saved)!);
Check(resumed.Level("A")==3 && resumed.Dragon && resumed.Charged,"round trip");
Check(test.Resolve("B",0,3,1)==resumed.Resolve("B",0,3,1) && test.Stars==resumed.Stars,"resume");
var bad=resumed.Capture();
bad.Levels["A"]=999;
try { Combat.Restore(bad); throw new Exception("accepted invalid levels"); }
catch(ArgumentException) {}
Check(resumed.Level("A")==3,"snapshot isolation");
Console.WriteLine("Snapshot checks passed");
