using System;
using System.Collections.Generic;
namespace StarlightGPT
{
    public enum Card { Claw, Wing, Stargaze, Breath }
    public sealed class Combat
    {
        private readonly Dictionary<string,int> mastery = new Dictionary<string,int>();
        private static readonly int[] Base = {6,5,3,9};
        private bool? lastAttack;
        public int Stars {get; private set;} = 2;
        public bool Dragon {get; private set;}
        public bool Charged {get; private set;}
        public void BeginTurn() { lastAttack=null; Dragon=Charged=false; }
        public bool Transform()
        {
            if (Dragon || Stars<4) return false;
            Stars-=4;
            Dragon=true;
            return true;
        }
        public int Level(string id) => mastery.TryGetValue(id,out var n) ? n : 0;
        public int Preview(Card card) => Base[(int)card]+2*Level(card.ToString());

        // Call once per played card. Multi-hit attacks receive one learning bonus.
        public (int damage,int block,int repeats) Resolve(string id,int damage,int block,int gain)
        {
            if (string.IsNullOrWhiteSpace(id)||damage<0||block<0||gain<0)
                throw new ArgumentException("Invalid card");
            bool attack=damage>0;
            if (!Charged && lastAttack.HasValue && lastAttack.Value!=attack)
            {
                Stars++;
                Charged=true;
            }
            lastAttack=attack;
            int repeats=Dragon?2:1;
            Stars+=gain*repeats;
            int level=Level(id);
            mastery[id]=Math.Min(3,level+1);
            if (attack) damage+=2*level;
            else if (block>0) block+=2*level;
            return (damage,block,repeats);
        }
        public (int damage,int block,int repeats) Resolve(Card card)
        {
            int n=Base[(int)card];
            bool attack=card==Card.Claw || card==Card.Breath;
            return Resolve(card.ToString(),attack?n:0,attack?0:n,card==Card.Stargaze?1:0);
        }
    }
}
