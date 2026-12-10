using System;
using WE2010PS3Lib;

namespace WE2010PS3Tests
{
    internal class Program
    {
        private static int Main()
        {
            TestBigEndianIdAndNames();
            TestCrc32();
            TestTransferKeepsTargetIdentityAndAppearance();
            Console.WriteLine("OK: pruebas básicas.");
            return 0;
        }

        private static void TestBigEndianIdAndNames()
        {
            byte[] sample = new byte[PlayerRecord.Size];
            sample[0] = 0x01; sample[1] = 0x02; sample[2] = 0x03; sample[3] = 0x04;
            byte[] ascii = System.Text.Encoding.ASCII.GetBytes("Test");
            Buffer.BlockCopy(ascii, 0, sample, 50, ascii.Length);
            PlayerRecord player = new PlayerRecord(sample, 0);
            if (player.Id != 0x01020304U) throw new Exception("Fallo: ID big-endian.");
            if (player.GetByte(0) != 1) throw new Exception("Fallo: acceso al byte crudo.");
            if (player.LatinName != "Test") throw new Exception("Fallo: nombre latino.");
        }

        private static void TestCrc32()
        {
            if (Crc32.Compute(System.Text.Encoding.ASCII.GetBytes("123456789")) != 0xCBF43926U)
                throw new Exception("Fallo: CRC32 IEEE.");
        }

        private static void TestTransferKeepsTargetIdentityAndAppearance()
        {
            byte[] target = new byte[PlayerRecord.Size];
            target[0] = 0x00; target[1] = 0x00; target[2] = 0x01; target[3] = 0x23;
            target[163] = 0x86;
            target[164] = 0x4A; target[165] = 0x20;
            PlayerTransferProfile source = new PlayerTransferProfile();
            source.Name = "Imported";
            source.ShirtName = "IMPORT";
            source.SetStatistic(0, 88);
            byte[] result = PlayerTransferMapper.CreateTargetRecord(target, source, new PlayerImportOptions());

            if (result[3] != 0x23 || result[2] != 0x01) throw new Exception("Fallo: el ID destino debe conservarse.");
            if (result[118] != 88) throw new Exception("Fallo: estadística importada.");
            if (result[163] != 0x86 || result[164] != 0x4A || result[165] != 0x20)
                throw new Exception("Fallo: apariencia destino debe conservarse.");
            if (target[118] != 0) throw new Exception("Fallo: el buffer original fue modificado.");
        }
    }
}