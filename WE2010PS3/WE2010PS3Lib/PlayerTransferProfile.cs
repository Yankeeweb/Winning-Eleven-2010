using System;

namespace WE2010PS3Lib
{
    // Modelo neutral: no contiene offsets ni IDs propios de una edición concreta.
    public sealed class PlayerTransferProfile
    {
        public string SourceGame { get; set; }
        public string SourcePlayerId { get; set; }
        public string Name { get; set; }
        public string ShirtName { get; set; }
        public string Nationality { get; set; }
        public string PreferredFoot { get; set; }
        public byte[] Statistics { get; private set; }
        public byte? HeightCm { get; set; }
        public byte? WeightKg { get; set; }

        public PlayerTransferProfile()
        {
            Statistics = new byte[26];
        }

        public byte GetStatistic(int index)
        {
            if (index < 0 || index >= 26) throw new ArgumentOutOfRangeException("index");
            return Statistics[index];
        }

        public void SetStatistic(int index, byte value)
        {
            if (index < 0 || index >= 26) throw new ArgumentOutOfRangeException("index");
            Statistics[index] = value;
        }
    }
}