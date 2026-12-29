using System;
namespace StarlightGPT
{
    public enum Card { Claw, Wing, Stargaze, Breath }

    // One instance per player per combat. The host handles energy and targeting.
    public sealed class Combat
    {
        private readonly int[] mastery = new int[4];
        private static readonly int[] Base = {6, 5, 3, 9};
        private bool? lastAttack;
        public int Stars { get; private set; } = 2;
        public bool Dragon { get; private set; }
        public bool Charged { get; private set; }

        public void BeginTurn()
        {
            lastAttack = null;
            Dragon = Charged = false;
        }

        public bool Transform()
        {
            if (Dragon || Stars < 4) return false;
            Stars -= 4;
            return Dragon = true;
        }

        public int Preview(Card card) => Base[(int)card] + 2 * mastery[(int)card];

        public (int damage, int block, int repeats) Resolve(Card card)
        {
            int amount = Preview(card);
            bool attack = card == Card.Claw || card == Card.Breath;
            if (!Charged && lastAttack.HasValue && lastAttack.Value != attack)
            {
                Stars++;
                Charged = true;
            }
            lastAttack = attack;
            int repeats = Dragon ? 2 : 1;
            if (card == Card.Stargaze) Stars += repeats;
            mastery[(int)card] = Math.Min(3, mastery[(int)card] + 1);
            return (attack ? amount : 0, attack ? 0 : amount, repeats);
        }
    }
}
