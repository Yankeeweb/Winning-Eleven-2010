# WE2010PS3

Herramientas de investigación y edición conservadora para archivos EDIT.BIN de Winning Eleven 2010 / PES 2010 en PS3.

## Estado

Primera base de desarrollo: lector binario de solo lectura, modelo de registro de jugador de 220 bytes, CLI de inspección y mapeador experimental de registros en memoria.

- Objetivo: .NET Framework 3.5 SP1 / C# compatible con compiladores antiguos.
- Endianness del formato PS3: big-endian para los campos numéricos identificados.
- La CLI solo inspecciona; no exporta CSV ni escribe archivos EDIT.BIN.
- El mapeador devuelve un nuevo registro en memoria; no escribe el BIN ni integra todavía un lector de origen WE/PES 2008/2009.
- Los campos desconocidos se conservan como bytes y no se interpretan.

## Estructura

- `WE2010PS3Lib`: biblioteca de lectura y mapeo experimental.
- `WE2010PS3Editor`: herramienta de línea de comandos.
- `WE2010PS3Tests`: pruebas autocontenidas sin dependencias externas.
- `docs`: especificación, revisión y límites conocidos.

Abrir `WE2010PS3.sln` con Visual Studio compatible con .NET Framework 3.5.

## Estado de validación

Las reglas de CRC, offsets y transformaciones de campos proceden de auditorías estáticas y pruebas sintéticas. No se ha ejecutado todavía una compilación ni una prueba con un EDIT.BIN real en esta rama. No habilitar escritura de archivos de juego.