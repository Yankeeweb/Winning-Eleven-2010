using System;
using System.Text;

namespace WE2010PS3Lib
{
    public sealed class PlayerImportOptions
    {
        // Por defecto solo se trasladan nombre, camiseta y estadísticas.
        public bool ImportName { get; set; }
        public bool ImportShirtName { get; set; }
        public bool ImportStatistics { get; set; }
        public bool ImportPhysicalData { get; set; }
        public bool ImportNationality { get; set; }
        public bool ImportAppearance { get; set; }

        public PlayerImportOptions()
        {
            ImportName = true;
            ImportShirtName = true;
            ImportStatistics = true;
            ImportPhysicalData = false;
            ImportNationality = false;
            ImportAppearance = false;
        }
    }

    public static class PlayerTransferMapper
    {
        public const int TargetRecordSize = 220;
        private static readonly int[] StatisticOffsets = BuildStatisticOffsets();

        private static int[] BuildStatisticOffsets()
        {
            int[] offsets = new int[26];
            for (int i = 0; i < offsets.Length; i++) offsets[i] = 118 + i;
            return offsets;
        }

        // Devuelve un registro NUEVO. Nunca modifica el buffer de entrada.
        // El ID del destino y los campos no mapeados se conservan.
        public static byte[] CreateTargetRecord(byte[] targetRecord, PlayerTransferProfile source, PlayerImportOptions options)
        {
            if (targetRecord == null) throw new ArgumentNullException("targetRecord");
            if (source == null) throw new ArgumentNullException("source");
            if (options == null) options = new PlayerImportOptions();
            if (targetRecord.Length != TargetRecordSize)
                throw new ArgumentException("El registro de destino debe medir exactamente 220 bytes.", "targetRecord");

            byte[] result = (byte[])targetRecord.Clone();

            if (options.ImportName) WriteUtf8Fixed(result, 50, 46, source.Name);
            if (options.ImportShirtName) WriteUtf8Fixed(result, 96, 16, source.ShirtName);

            if (options.ImportStatistics)
            {
                for (int i = 0; i < 26; i++) result[StatisticOffsets[i]] = source.GetStatistic(i);
            }

            if (options.ImportPhysicalData)
            {
                if (source.HeightCm.HasValue) result[160] = source.HeightCm.Value;
                if (source.WeightKg.HasValue) result[161] = source.WeightKg.Value;
            }

            // Nacionalidad, pie preferido y apariencia requieren tablas/codificaciones
            // específicas de WE2010 PS3. No se escriben hasta resolverlas.
            if (options.ImportNationality || options.ImportAppearance)
                throw new NotSupportedException("La conversión de nacionalidad/apariencia todavía requiere tablas de equivalencia PS3 verificadas.");

            return result;
        }

        private static void WriteUtf8Fixed(byte[] target, int offset, int length, string value)
        {
            if (value == null) return;
            byte[] encoded = Encoding.UTF8.GetBytes(value);
            if (encoded.Length > length)
                throw new ArgumentException("El texto excede el campo de destino (" + length + " bytes).");
            for (int i = 0; i < length; i++) target[offset + i] = 0;
            Buffer.BlockCopy(encoded, 0, target, offset, encoded.Length);
        }
    }
}