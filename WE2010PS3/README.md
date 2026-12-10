# WE2010PS3

Herramientas de investigación y edición conservadora para archivos EDIT.BIN de Winning Eleven 2010 / PES 2010 en PS3.

## Estado

Primera base de desarrollo: lector binario de solo lectura, modelo de registro de jugador de 220 bytes y CLI para inspección/exportación CSV.

- Objetivo: .NET Framework 3.5 SP1 / C# compatible con compiladores antiguos.
- Endianness del formato PS3: big-endian para los campos numéricos identificados.
- No se escriben archivos EDIT.BIN en esta etapa.
- Los campos desconocidos se conservan como bytes y no se interpretan.

## Estructura

- `WE2010PS3Lib`: biblioteca de lectura.
- `WE2010PS3Editor`: herramienta de línea de comandos.
- `WE2010PS3Tests`: pruebas autocontenidas sin dependencias externas.
- `docs`: especificación y límites conocidos.

Abrir `WE2010PS3.sln` con Visual Studio compatible con .NET Framework 3.5.