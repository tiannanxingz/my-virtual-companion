using MegaCrit.Sts2.Core.Commands;
using MegaCrit.Sts2.Core.Entities.Cards;
using MegaCrit.Sts2.Core.Entities.Creatures;
using MegaCrit.Sts2.Core.Entities.Potions;
using MegaCrit.Sts2.Core.GameActions.Multiplayer;
using MegaCrit.Sts2.Core.ValueProps;

namespace StarlightDragon.StarlightDragonCode.Potions;

public abstract class Draught(PotionRarity tier,int guard,int cards) : StarlightDragonPotion
{
    public override PotionRarity Rarity => tier;
    public override PotionUsage Usage => PotionUsage.CombatOnly;
    public override TargetType TargetType => TargetType.AnyPlayer;
    protected override async Task OnUse(PlayerChoiceContext context,Creature? target)
    {
        AssertValidForTargetedPotion(target);
        if(target?.Player is not {} player) throw new InvalidOperationException();
        if(guard>0) await CreatureCmd.GainBlock(target,guard,ValueProp.Unpowered,null);
        if(cards>0) await CardPileCmd.Draw(context,cards,player);
    }
}
