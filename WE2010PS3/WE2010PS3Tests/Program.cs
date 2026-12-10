using System;
using WE2010PS3Lib;

namespace WE2010PS3Tests
{
    internal class Program
    {
        private static int Main()
        {
            byte[] sample = new byte[PlayerRecord.Size];
            sample[0] = 0x01; sample[1] = 0x02; sample[2] = 0x03; sample[3] = 0x04;
            PlayerRecord player = new PlayerRecord(sample, 0);
            if (player.Id != 0x01020304U) throw new Exception("Fallo: ID big-endian.");
            if (player.GetByte(0) != 1) throw new Exception("Fallo: acceso al byte crudo.");
            byte[] ascii = System.Text.Encoding.ASCII.GetBytes("Test");
            Buffer.BlockCopy(ascii, 0, sample, 50, ascii.Length);
            player = new PlayerRecord(sample, 0);
            if (player.LatinName != "Test") throw new Exception("Fallo: nombre latino.");
            if (Crc32.Compute(System.Text.Encoding.ASCII.GetBytes("123456789")) != 0xCBF43926U)
                throw new Exception("Fallo: CRC32 IEEE.");
            Console.WriteLine("OK: pruebas básicas.");
            return 0;
        }
    }
}