using System;
using System.Text;

namespace WE2010PS3Lib
{
    public sealed class PlayerRecord
    {
        public const int Size = 220;
        private readonly byte[] data;
        public uint Id { get; private set; }
        public string JapaneseName { get; private set; }
        public string LatinName { get; private set; }
        public string ShirtName { get; private set; }
        public byte[] RawData { get { return (byte[])data.Clone(); } }

        public PlayerRecord(byte[] source, int offset)
        {
            if (source == null) throw new ArgumentNullException("source");
            if (offset < 0 || offset > source.Length - Size) throw new ArgumentOutOfRangeException("offset");
            data = new byte[Size];
            Buffer.BlockCopy(source, offset, data, 0, Size);
            Id = ReadUInt32BE(data, 0);
            JapaneseName = DecodeFixed(data, 4, 46, Encoding.UTF8);
            LatinName = DecodeFixed(data, 50, 46, Encoding.UTF8);
            ShirtName = DecodeFixed(data, 96, 16, Encoding.UTF8);
        }

        private static string DecodeFixed(byte[] b, int offset, int count, Encoding enc)
        {
            int length = 0;
            while (length < count && b[offset + length] != 0) length++;
            return enc.GetString(b, offset, length).TrimEnd();
        }

        internal static uint ReadUInt32BE(byte[] b, int o)
        {
            return ((uint)b[o] << 24) | ((uint)b[o + 1] << 16) | ((uint)b[o + 2] << 8) | b[o + 3];
        }

        public byte GetByte(int relativeOffset)
        {
            if (relativeOffset < 0 || relativeOffset >= Size) throw new ArgumentOutOfRangeException("relativeOffset");
            return data[relativeOffset];
        }
    }
}