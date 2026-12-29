using System.Runtime.CompilerServices;
using MegaCrit.Sts2.Core.Commands;
using MegaCrit.Sts2.Core.Entities.Cards;
using MegaCrit.Sts2.Core.GameActions.Multiplayer;
using MegaCrit.Sts2.Core.Localization.DynamicVars;
using MegaCrit.Sts2.Core.ValueProps;
using StarlightDragon.StarlightDragonCode.Relics;
using StarlightGPT;

namespace StarlightDragon.StarlightDragonCode.Cards;

// Per-combat keys avoid retaining finished runs. Each owner gets separate mastery.
public abstract class DragonMove(int cost, CardRarity rarity, int damage, int guard,
    int gain, int draw, int hits, string condition, string stat, int amount) : StarlightDragonCard(cost,
    damage>0 ? CardType.Attack : CardType.Skill, rarity,
    damage>0 ? TargetType.AnyEnemy : TargetType.Self)
{
    private sealed class Progress
    {
        public readonly Combat Rules = new();
        public int Round = -1;
        public int Plays;
    }
    private static readonly ConditionalWeakTable<object,ConditionalWeakTable<object,Progress>> States = new();
    public override bool GainsBlock => guard>0 || stat=="block";
    protected override IEnumerable<DynamicVar> CanonicalVars
    {
        get
        {
            if(damage>0) yield return new DamageVar(damage,ValueProp.Move);
            if(guard>0) yield return new BlockVar(guard,ValueProp.Move);
            if(draw>0) yield return new CardsVar(draw);
        }
    }
    protected override void OnUpgrade()
    {
        if(damage>0) DynamicVars.Damage.UpgradeValueBy(hits>1?1:3);
        else if(guard>0) DynamicVars.Block.UpgradeValueBy(3);
        else if(draw>0) DynamicVars.Cards.UpgradeValueBy(1);
        
    }
    protected override async Task OnPlay(PlayerChoiceContext context, CardPlay play)
    {
        var battle=CombatState ?? throw new InvalidOperationException("No combat");
        var p=States.GetOrCreateValue(battle).GetValue(Owner,_=>new Progress());
        var rules=p.Rules;
        if(p.Round!=battle.RoundNumber)
        {
            rules.BeginTurn();
            p.Round=battle.RoundNumber;
            p.Plays=0;
        }
        bool Has<T>() => Owner.Relics.Any(r=>r is T);
        var id=GetType().Name;
        bool first=p.Plays++==0;
        bool mastered=rules.Level(id)==3;
        bool entered=Has<Starcore>() && rules.Transform();
        int d=damage>0?(int)DynamicVars.Damage.BaseValue:0;
        int b=guard>0?(int)DynamicVars.Block.BaseValue:0;
        int g=gain, n=draw>0?(int)DynamicVars.Cards.BaseValue:0;
        if(Bonus.Applies(condition,rules,id,first))
        {
            if(stat=="damage") d+=amount;
            if(stat=="block") b+=amount;
            if(stat=="stars") g+=amount;
            if(stat=="draw") n+=amount;
        }
        if(d>0 && first && Has<Fang>()) d+=3;
        if(guard>0 && first && Has<Scale>()) b+=3;
        if(first && Has<Compass>()) g++;
        if(gain>0 && Has<Prism>()) b+=2;
        if(hits>1 && Has<Talon>()) d++;
        if(mastered && Has<Archive>()) b+=3;
        if(mastered && d>0 && Has<Quill>()) d+=4;
        if(rules.Dragon && Has<Mantle>()) b+=2;
        if(rules.Dragon && d>0 && Has<Crown>()) d+=2;
        if(draw>0 && Has<Lens>()) b+=2;
        if(first && Has<Atlas>()) n++;
        var effect=rules.Resolve(id,d,b,g);
        StarCue.Show(rules.Stars,entered,!mastered && rules.Level(id)==3,rules.Dragon);
        for(int pass=0;pass<effect.repeats;pass++)
        {
            if(effect.block>0) await CreatureCmd.GainBlock(Owner.Creature,effect.block,ValueProp.Move,play);
            if(effect.damage>0 && play.Target is { IsDead:false } target)
            {
                await DamageCmd.Attack(effect.damage).FromCard(this).Targeting(target).Execute(context);
                if(hits>1 && !target.IsDead)
                    await DamageCmd.Attack(d).FromCard(this).Targeting(target).WithHitCount(hits-1).Execute(context);
            }
            if(n>0) await CardPileCmd.Draw(context,n,Owner);
        }
    }
}
