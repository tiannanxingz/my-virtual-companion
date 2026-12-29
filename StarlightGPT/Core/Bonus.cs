using System;
namespace StarlightGPT
{
    public static class Bonus
    {
        public static bool Applies(string condition, Combat state, string id, bool first)
        {
            switch (condition)
            {
                case "none": return false;
                case "first": return first;
                case "later": return !first;
                case "charged": return state.Charged;
                case "rich": return state.Stars>=3;
                case "low": return state.Stars<=1;
                case "learned": return state.Level(id)>0;
                case "mastered": return state.Level(id)>=3;
                case "dragon": return state.Dragon;
                default: throw new ArgumentException(condition);
            }
        }
    }
}
