# Player10: discrepancia de endianess entre los slots PS3 y los accesores de PES2010Lib

## Objetivo

Contrastar dos evidencias que usan el mismo bloque de bytes 164–167, pero producen valores distintos: la resolución de recursos PS3 mediante `Faces.txt`/AFS y los getters/setters de `PES2010Lib.Player10`.

## 1. Evidencia del registro PS3 y los recursos

El CSV conserva los bytes del BIN en el orden físico del archivo. Para ABE:

- `hair_slot_164_165_hex = 4a20`
- `face_slot_166_167_hex = 4a20`

Interpretando esos dos bytes como palabra big-endian:

`0x4A20 >> 5 = 593`

La línea 593 de `Faces.txt` es ABE. Además, en `Map_AFS_PES2010.txt`:

- recurso facial 851: `851 - 258 = 593`
- recurso de cabello 4425: `4425 - 3832 = 593`

La auditoría previa obtuvo 961/961 coincidencias normalizadas entre los pares de recursos de `Map_AFS_PES2010.txt` y `Faces.txt`. Por tanto, el cálculo big-endian sobre los bytes físicos del BIN está respaldado por una correlación independiente de recursos.

## 2. Lo que hace realmente Player10 IL

Los cuerpos de `get_HairSlot` y `get_FaceSlot` llaman a `BitConverter.ToUInt16(playerData, offset)`. Después calculan el residuo módulo 2048 y devuelven ese residuo:

- HairSlot: offset 164, retorno `ToUInt16(...) % 2048`.
- FaceSlot: offset 166, retorno `ToUInt16(...) % 2048`.

Los setters hacen lo siguiente:

1. Leen la palabra con `BitConverter.ToUInt16`.
2. Calculan `valor % 2048`.
3. Restan ese residuo al valor original.
4. Suman el nuevo valor recibido.
5. Escriben los dos bytes con `BitConverter.GetBytes`.

En Windows/x86, `BitConverter.ToUInt16` y `BitConverter.GetBytes` usan little-endian. Si se pasa directamente el par físico `4A 20` del registro ABE:

- palabra little-endian: `0x204A`
- residuo módulo 2048: `74`
- el índice 74 de `Faces.txt` es Rivaldo, no ABE.

Así, el getter de la DLL aplicado directamente a los bytes físicos no devuelve el índice 593 que resuelve el recurso PS3. No se debe confundir el valor de la propiedad de la DLL con el código big-endian del recurso del BIN.

## 3. Interpretaciones posibles — todavía no resueltas

La evidencia permite afirmar la discrepancia, pero no elegir todavía su causa:

1. El ejecutable podría transformar/intercambiar los bytes antes de asignar el arreglo a `Player10.PlayerByte`.
2. La propiedad de la DLL podría representar un selector interno de 11 bits distinto del código de recurso guardado en el BIN PS3.
3. La biblioteca podría contener una incompatibilidad o un defecto de endianess para esta variante de archivo.

No se ha inspeccionado todavía el flujo completo que construye `Player10.PlayerByte` desde el EDIT.BIN y por eso ninguna de estas explicaciones se eleva a confirmación.

## 4. Consecuencias prácticas

- Para el análisis de los bytes físicos del BIN PS3, mantener la interpretación big-endian ya correlacionada con `Faces.txt` y los IDs AFS.
- No utilizar directamente el valor devuelto por `get_HairSlot`/ `get_FaceSlot` como índice de `Faces.txt`.
- No usar `set_HairSlot`/ `set_FaceSlot` para escribir el BIN PS3 hasta reconstruir el preprocesamiento del arreglo y confirmar la endianess de ida y vuelta.
- Mantener los bytes originales 164–167 y los valores crudos en el CSV; no normalizar ni reordenar los datos existentes.

## 5. Próxima comprobación necesaria

Inspeccionar en el ejecutable editor los métodos que leen los registros del EDIT.BIN y asignan `PlayerByte`:

1. localizar dónde se crea el objeto `PES2010Lib.Player10`;
2. seguir el arreglo de 220 bytes desde la lectura del BIN hasta la asignación de `PlayerByte`;
3. comprobar si hay intercambio de bytes en 164–167 (y en otros campos de 16 bits);
4. seguir el camino inverso del guardado y verificar si restaura el orden físico original.

La prueba debe incluir HairSlot y FaceSlot, pero también un campo de 16 bits conocido, como el ID de cuatro bytes o Nationality 216–217, para evitar una conclusión basada en un solo par.

## Estado

- Código big-endian de recursos PS3 `slot >> 5`: respaldado por Faces.txt y por 961 filas del mapa AFS.
- Getter de la DLL: confirmado por IL como `BitConverter.ToUInt16 % 2048`.
- Setter de la DLL: confirmado por IL como sustitución del componente de 11 bits y escritura con `BitConverter.GetBytes`.
- Transformación entre BIN PS3 y `PlayerByte`: pendiente.
- Causa de la discrepancia: desconocida.

## Fuentes

- `Players_AOKI_FULL_6743.csv` — bytes físicos de los slots.
- `Faces.txt` — índice de nombres.
- `Map_AFS_PES2010.txt` — IDs de recursos faciales y de cabello.
- `Player10_il.txt` — getters/setters HairSlot y FaceSlot.
- `PLAYER10_ACCESSORS_AUDIT.md` — identificación de BitConverter y offsets.
- `PLAYER10_HAIRSLOT_FACES_INDEX_AUDIT.md` — correlación de 6.743 registros y 961 pares AFS.
