# Importación de jugadores entre generaciones

## Objetivo

Permitir traer futbolistas desde Winning Eleven / PES anteriores a WE2010 PS3 sin copiar registros binarios entre juegos incompatibles.

## Evidencia ya presente en el repositorio

- `PES2008Lib.dll` y `PES2008Lib.xml`.
- `PES2009Lib.dll` y `PES2009.dat`.
- `IDPlayers_08.ini` y `IDPlayers_09.ini`.
- `BLJM60176EEDIT.BIN` y `BLJM60224EEDIT.BIN` para las variantes PS3 de destino investigadas.
- Las estructuras de contenedor de WE 2008 y WE 2009 no deben asumirse iguales. En las auditorías previas se observó que WE 2008 usa familias IMG con nombres distintos a WE 2009; en WE 2009 el mapa de recursos identifica `cv02.img` como contenedor con datos de jugadores, formaciones y nombres. Eso localiza recursos, pero no demuestra por sí solo el layout interno.

## Arquitectura

1. **Lector de origen**: entiende un juego/plataforma concretos y produce `PlayerTransferProfile`.
2. **Modelo neutral**: nombre, camiseta, 26 estadísticas, datos físicos opcionales, nacionalidad y metadatos de procedencia.
3. **Mapeador de destino**: convierte el perfil neutral a campos PS3 WE2010 ya identificados.
4. **Validador**: comprueba rangos, campos que exceden el tamaño y campos no traducibles.

Cada edición necesita su propio adaptador. No existe todavía un lector binario validado para los datos internos de jugadores de WE 2008/2009 PS3 ni para todos los formatos PS2.

## Primera capacidad implementada

`PlayerTransferMapper` puede aplicar un perfil neutral sobre un registro destino existente de 220 bytes:

- Nombre latino: offset +50, 46 bytes UTF-8 (codificación pendiente de validar en todos los casos).
- Nombre de camiseta: offset +96, 16 bytes.
- 26 estadísticas: offsets +118 a +143.
- ID de destino: se conserva.
- Apariencia y campos desconocidos: se conservan.
- Altura/peso: opcionales y desactivados por defecto.
- Nacionalidad/apariencia: bloqueadas hasta disponer de tablas de equivalencia probadas.

## Diferencias que no se deben ignorar

- Los IDs de jugador no son universales entre ediciones. `IDPlayers_08.ini` y `IDPlayers_09.ini` son índices/nombres de cada base, no un mapeo global garantizado.
- Una misma persona puede aparecer con ID distinto, desaparecer o ser reemplazada por un jugador ficticio.
- Las escalas de atributos deben compararse antes de copiar valores directamente. El mapeador actual conserva valores 0–255; la normalización de escalas queda a cargo del adaptador de cada origen.
- HairSlot, FaceSlot, boots, callnames y flags de apariencia no se copian. Sus índices dependen de la base de recursos y de la edición.
- Las bases PS2 y PS3 no se mezclan sin evidencia de equivalencia.

## Siguiente trabajo

1. Inspeccionar los tipos y miembros de `PES2008Lib.dll` y `PES2009Lib.dll` relacionados con jugadores.
2. Recuperar estructura y escalas de las clases Player de cada biblioteca.
3. Contrastar los accesores con los datos/índices `IDPlayers_08.ini` y `IDPlayers_09.ini`.
4. Implementar adaptadores por versión y plataforma, empezando por el formato cuyo lector pueda verificarse con una muestra.
5. Crear pruebas con jugadores compartidos entre ediciones y comparar nombres, atributos, edad, altura, peso y pie.
6. Añadir conversión de apariencia solo cuando exista una tabla de recursos origen→destino.

## Estado

- Modelo neutral: implementado.
- Mapeo neutral → registro PS3: implementado parcialmente.
- Adaptador WE/PES 2008: pendiente de reconstrucción.
- Adaptador WE/PES 2009: pendiente de reconstrucción.
- Adaptadores PS2: pendiente de identificar sus formatos y plataforma de cada muestra.
- Importación de apariencia: bloqueada intencionalmente.
