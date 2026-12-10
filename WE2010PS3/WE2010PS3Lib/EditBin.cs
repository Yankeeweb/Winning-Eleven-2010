using System;
using System.Collections.Generic;
using System.IO;

namespace WE2010PS3Lib
{
    public sealed class EditBin
    {
        public const int HeaderSize = 252;
        public const int PlayerRecordSize = 220;
        private readonly byte[] bytes;
        public uint StoredSize { get; private set; }
        public uint StoredCrc32 { get; private set; }
        public long FileLength { get { return bytes.Length; } }

        public EditBin(string path) : this(File.ReadAllBytes(path)) { }
        public EditBin(byte[] source)
        {
            if (source == null) throw new ArgumentNullException("source");
            if (source.Length < HeaderSize) throw new InvalidDataException("Archivo menor que la cabecera EDIT.BIN de 252 bytes.");
            bytes = (byte[])source.Clone();
            StoredSize = PlayerRecord.ReadUInt32BE(bytes, 4);
            StoredCrc32 = PlayerRecord.ReadUInt32BE(bytes, 8);
        }

        public bool HasValidStoredSize { get { return StoredSize == (uint)(FileLength - 32); } }

        public uint CalculateCrc32()
        {
            byte[] copy = (byte[])bytes.Clone();
            copy[8] = copy[9] = copy[10] = copy[11] = 0;
            return Crc32.Compute(copy);
        }

        public bool HasValidCrc32 { get { return CalculateCrc32() == StoredCrc32; } }

        // El conteo se exige explícitamente: existen bloques finales/variantes que impiden inferirlo sin perfil.
        public IList<PlayerRecord> ReadPlayers(int count)
        {
            if (count < 0) throw new ArgumentOutOfRangeException("count");
            long required = HeaderSize + (long)count * PlayerRecordSize;
            if (required > bytes.Length) throw new InvalidDataException("El conteo solicitado excede el tamaño del archivo.");
            List<PlayerRecord> result = new List<PlayerRecord>();
            int offset = HeaderSize;
            for (int i = 0; i < count; i++, offset += PlayerRecordSize)
                result.Add(new PlayerRecord(bytes, offset));
            return result.AsReadOnly();
        }
    }
}