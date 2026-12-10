using System;
using System.Text;

namespace WE2010PS3Lib
{
    public sealed class PlayerImportOptions
    {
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
            ImportStatistics = false;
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
        // Conserva ID, flags empaquetados y campos que no tienen conversión validada.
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
                for (int i = 0; i < 26; i++)
                {
                    int offset = StatisticOffsets[i];
                    byte value = source.GetStatistic(i);
                    if (value > 99)
                        throw new ArgumentOutOfRangeException("source", "Las estadísticas neutrales deben estar entre 0 y 99.");
                    // En Player10, raw > 99 también marca la habilidad/posición asociada.
                    // Reproducimos la regla del setter IL y preservamos ese estado del destino.
                    result[offset] = (byte)(value + (result[offset] > 99 ? 128 : 0));
                }
            }

            if (options.ImportPhysicalData)
            {
                if (source.HeightCm.HasValue)
                    result[160] = EncodeHeight(result[160], source.HeightCm.Value);
                if (source.WeightKg.HasValue)
                    result[161] = EncodeWeight(result[161], source.WeightKg.Value);
            }

            // Nacionalidad, pie preferido y apariencia requieren tablas/codificaciones
            // específicas de WE2010 PS3. No se escriben hasta resolverlas.
            if (options.ImportNationality || options.ImportAppearance)
                throw new NotSupportedException("La conversión de nacionalidad/apariencia todavía requiere tablas de equivalencia PS3 verificadas.");

            return result;
        }

        private static byte EncodeHeight(byte currentRaw, byte height)
        {
            // Fórmulas exactas de get_Height/set_Height observadas en Player10 IL.
            // Se conserva la rama de codificación existente y se rechaza cualquier
            // valor que haga que el byte cruce el umbral de 57 y cambie de rama.
            int encoded = currentRaw > 57 ? height - 84 : height - 148;
            if (encoded < 0 || encoded > 255 || (currentRaw > 57 ? encoded <= 57 : encoded > 57))
                throw new ArgumentOutOfRangeException("height", "La altura no cabe en la representación actual del registro.");
            return (byte)encoded;
        }

        private static byte EncodeWeight(byte currentRaw, byte weight)
        {
            if (weight > 127)
                throw new ArgumentOutOfRangeException("weight", "El peso debe estar entre 0 y 127.");
            // El bit alto de byte 161 es Untucked_shirt. El getter/setter de Weight
            // lo preserva; una asignación directa del peso destruiría ese flag.
            return (byte)(weight + (currentRaw > 127 ? 128 : 0));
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