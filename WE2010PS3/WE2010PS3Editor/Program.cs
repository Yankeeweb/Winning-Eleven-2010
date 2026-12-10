using System;
using System.Globalization;
using WE2010PS3Lib;

namespace WE2010PS3Editor
{
    internal class Program
    {
        private static int Main(string[] args)
        {
            if (args.Length < 2 || args[0] != "inspect")
            {
                Console.WriteLine("Uso: WE2010PS3Editor inspect <EDIT.BIN> [cantidad-registros]");
                return 2;
            }
            try
            {
                EditBin bin = new EditBin(args[1]);
                Console.WriteLine("Tamaño: " + bin.FileLength);
                Console.WriteLine("Tamaño cabecera: 0x" + bin.StoredSize.ToString("X8"));
                Console.WriteLine("Tamaño válido (archivo - 32): " + bin.HasValidStoredSize);
                Console.WriteLine("CRC guardado: 0x" + bin.StoredCrc32.ToString("X8"));
                Console.WriteLine("CRC calculado: 0x" + bin.CalculateCrc32().ToString("X8"));
                Console.WriteLine("CRC válido: " + bin.HasValidCrc32);
                if (args.Length >= 3)
                {
                    int count = Int32.Parse(args[2], CultureInfo.InvariantCulture);
                    var players = bin.ReadPlayers(count);
                    Console.WriteLine("Registros leídos: " + players.Count);
                    for (int i = 0; i < players.Count; i++)
                        Console.WriteLine(i.ToString(CultureInfo.InvariantCulture) + "\t" +
                            players[i].Id.ToString(CultureInfo.InvariantCulture) + "\t" +
                            players[i].LatinName + "\t" + players[i].ShirtName);
                }
                return 0;
            }
            catch (Exception ex)
            {
                Console.Error.WriteLine(ex.Message);
                return 1;
            }
        }
    }
}