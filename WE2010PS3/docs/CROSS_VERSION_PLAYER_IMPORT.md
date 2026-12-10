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

## Capacidad implementada en memoria

`PlayerTransferMapper` aplica un perfil neutral sobre un registro destino existente de 220 bytes y devuelve un arreglo nuevo:

- Nombre latino: offset +50, 46 bytes UTF-8.
- Nombre de camiseta: offset +96, 16 bytes.
- 26 estadísticas: offsets +118 a +143.
- ID de destino: se conserva.
- Apariencia y campos desconocidos: se conservan.
- Altura/peso: opcionales y desactivados por defecto.
- Nacionalidad/apariencia: bloqueadas hasta disponer de tablas de equivalencia probadas.

La implementación no escribe un EDIT.BIN y todavía no existe un lector de origen que alimente automáticamente el perfil.

## Codificación de destino que debe respetar el mapper

La inspección de los getters/setters de `PES2010Lib.Player10` muestra que varios campos no son bytes planos:

### Estadísticas (118–143)

El getter devuelve el byte crudo si es <=99 y resta 128 si es >99. El mismo byte también alimenta un getter booleano de rol/habilidad que evalúa raw >99. El setter usa el estado previo del byte para conservar esa marca y escribe el nuevo valor más 128 cuando la marca estaba activa.

El mapper actualizado (con importación de estadísticas desactivada por defecto):
- Solo procesa estadísticas cuando `ImportStatistics = true`.
- Acepta estadísticas neutrales de 0 a 99.
- Conserva la marca preexistente del registro destino (raw >99).
- Escribe valor o valor+128 según el estado previo.
- Rechaza valores >99 en lugar de generar bytes que puedan decodificarse como estadísticas negativas o ambiguas.

Esto replica la regla observada del setter de PC; la equivalencia semántica con el motor PS3 todavía requiere validación en juego.

### Altura (160)

El getter usa dos ramas:
- raw <=57: altura = raw + 148.
- raw >57: altura = raw + 84.

El mapper conserva la rama de codificación que ya tiene el registro destino y rechaza un valor si el byte resultante cruzaría el umbral 57. La fórmula proviene del IL de la DLL; todavía falta validar rangos prácticos con registros editados y observación en juego.

### Peso y camiseta por dentro/fuera (161)

El getter de Weight devuelve raw si raw <=127 y raw-128 si raw >127. El mismo bit alto controla `Untucked_shirt`. El mapper:
- Acepta peso de 0 a 127.
- Conserva el bit alto existente al escribir el peso.
- Evita destruir el flag `Untucked_shirt` mediante una asignación directa.

## Diferencias que no se deben ignorar

- Los IDs de jugador no son universales entre ediciones. `IDPlayers_08.ini` y `IDPlayers_09.ini` son índices/nombres de cada base, no un mapeo global garantizado.
- Una misma persona puede aparecer con ID distinto, desaparecer o ser reemplazada por un jugador ficticio.
- Las escalas de atributos deben compararse antes de copiar valores. El mapper recibe valores neutrales 0–99 y los codifica para el estado actual del registro destino; cada adaptador de origen debe normalizar su escala.
- HairSlot, FaceSlot, boots, callnames y flags de apariencia no se copian. Sus índices dependen de la base de recursos y de la edición.
- Las bases PS2 y PS3 no se mezclan sin evidencia de equivalencia.

## Pruebas añadidas

Las pruebas sintéticas cubren:
- ID big-endian y nombre latino.
- CRC32 IEEE conocido.
- Tamaño de cabecera y lectura de un registro.
- Conservación de ID, apariencia y buffer original.
- Preservación de la marca de rol/habilidad en estadísticas.
- Codificación de Height en ambas ramas.
- Preservación de `Untucked_shirt` al cambiar Weight.
- Rechazo de estadísticas neutrales fuera de 0–99.

Los datos físicos y las estadísticas están desactivados por defecto en las opciones. Esto evita que un perfil nuevo, todavía vacío, sobrescriba accidentalmente valores del destino. La importación de cada bloque requiere opt-in explícito.

No se ha ejecutado todavía un compilador C#/.NET en el entorno de esta revisión; las pruebas están añadidas al proyecto pero no se declaran como ejecutadas.

## Siguiente trabajo

1. Inspeccionar los tipos y miembros de `PES2008Lib.dll` y `PES2009Lib.dll` relacionados con jugadores.
2. Recuperar estructura y escalas de las clases Player de cada biblioteca.
3. Contrastar los accesores con los datos/índices `IDPlayers_08.ini` y `IDPlayers_09.ini`.
4. Implementar adaptadores por versión y plataforma, empezando por el formato cuyo lector pueda verificarse con una muestra.
5. Crear pruebas con jugadores compartidos entre ediciones y comparar nombres, atributos, edad, altura, peso y pie.
6. Añadir conversión de apariencia solo cuando exista una tabla de recursos origen→destino.

## Estado

- Modelo neutral: implementado.
- Mapeo neutral → registro PS3: prototipo en memoria, con codificación parcial de campos compuestos.
- Adaptador WE/PES 2008: pendiente de reconstrucción.
- Adaptador WE/PES 2009: pendiente de reconstrucción.
- Adaptadores PS2: pendiente de identificar sus formatos y plataforma de cada muestra.
- Importación de apariencia: bloqueada intencionalmente.
- Escritura de EDIT.BIN: no implementada.