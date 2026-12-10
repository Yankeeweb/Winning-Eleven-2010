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
            TestEditBinHeaderAndPlayerRead();
            TestTransferKeepsTargetIdentityAndAppearance();
            TestTransferDefaultsAreConservative();
            TestTransferPreservesPackedFields();
            TestTransferRejectsInvalidStatistics();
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

        private static void TestEditBinHeaderAndPlayerRead()
        {
            byte[] file = new byte[EditBin.HeaderSize + PlayerRecord.Size];
            uint storedSize = (uint)(file.Length - 32);
            WriteUInt32BE(file, 4, storedSize);
            WriteUInt32BE(file, 8, 0);
            WriteUInt32BE(file, 8, Crc32.Compute(file));
            EditBin bin = new EditBin(file);
            if (!bin.HasValidStoredSize) throw new Exception("Fallo: tamaño de cabecera.");
            if (!bin.HasValidCrc32) throw new Exception("Fallo: CRC de cabecera.");
            if (bin.ReadPlayers(1).Count != 1) throw new Exception("Fallo: lectura de registro.");
            if (bin.ReadPlayers(0).Count != 0) throw new Exception("Fallo: lectura de cero registros.");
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
            PlayerImportOptions basicOptions = new PlayerImportOptions();
            basicOptions.ImportStatistics = true;
            byte[] result = PlayerTransferMapper.CreateTargetRecord(target, source, basicOptions);

            if (result[3] != 0x23 || result[2] != 0x01) throw new Exception("Fallo: el ID destino debe conservarse.");
            if (result[118] != 88) throw new Exception("Fallo: estadística importada.");
            if (result[163] != 0x86 || result[164] != 0x4A || result[165] != 0x20)
                throw new Exception("Fallo: apariencia destino debe conservarse.");
            if (target[118] != 0) throw new Exception("Fallo: el buffer original fue modificado.");
        }

        private static void TestTransferDefaultsAreConservative()
        {
            byte[] target = new byte[PlayerRecord.Size];
            target[118] = 77;
            target[160] = 12;
            target[161] = 70;

            PlayerTransferProfile source = new PlayerTransferProfile();
            source.SetStatistic(0, 88);
            source.HeightCm = 180;
            source.WeightKg = 80;

            byte[] result = PlayerTransferMapper.CreateTargetRecord(target, source, new PlayerImportOptions());
            if (result[118] != 77 || result[160] != 12 || result[161] != 70)
                throw new Exception("Fallo: estadísticas y datos físicos deben quedar desactivados por defecto.");
        }

        private static void TestTransferPreservesPackedFields()
        {
            byte[] target = new byte[PlayerRecord.Size];
            target[118] = 0x80 + 55; // Marca >99 de posición/habilidad asociada.
            target[160] = 12;        // Altura decodificada = 160.
            target[161] = 0x80 + 70; // Peso 70 + Untucked_shirt activado.

            PlayerTransferProfile source = new PlayerTransferProfile();
            source.SetStatistic(0, 72);
            source.HeightCm = 170;
            source.WeightKg = 75;

            PlayerImportOptions options = new PlayerImportOptions();
            options.ImportName = false;
            options.ImportShirtName = false;
            options.ImportStatistics = true;
            options.ImportPhysicalData = true;

            byte[] result = PlayerTransferMapper.CreateTargetRecord(target, source, options);
            if (result[118] != 0x80 + 72) throw new Exception("Fallo: no se preservó el marcador de habilidad.");
            if (result[160] != 22) throw new Exception("Fallo: codificación de altura (rama baja).");
            if (result[161] != 0x80 + 75) throw new Exception("Fallo: no se preservó Untucked_shirt.");
            if (target[118] != 0x80 + 55 || target[160] != 12 || target[161] != 0x80 + 70)
                throw new Exception("Fallo: el registro original fue modificado.");

            target[160] = 80; // Rama alta: getter devuelve raw + 84.
            result = PlayerTransferMapper.CreateTargetRecord(target, source, options);
            if (result[160] != 86) throw new Exception("Fallo: codificación de altura (rama alta).");
        }

        private static void TestTransferRejectsInvalidStatistics()
        {
            byte[] target = new byte[PlayerRecord.Size];
            PlayerTransferProfile source = new PlayerTransferProfile();
            source.SetStatistic(0, 100);
            PlayerImportOptions options = new PlayerImportOptions();
            options.ImportStatistics = true;
            try
            {
                PlayerTransferMapper.CreateTargetRecord(target, source, options);
                throw new Exception("Fallo: debía rechazar estadística fuera de rango.");
            }
            catch (ArgumentOutOfRangeException) { }
        }

        private static void WriteUInt32BE(byte[] data, int offset, uint value)
        {
            data[offset] = (byte)(value >> 24);
            data[offset + 1] = (byte)(value >> 16);
            data[offset + 2] = (byte)(value >> 8);
            data[offset + 3] = (byte)value;
        }
    }
}