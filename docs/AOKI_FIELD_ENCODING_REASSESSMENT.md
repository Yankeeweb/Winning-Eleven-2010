# Revisión crítica de codificación Aoki PS3 ↔ Player10 PC

**Fecha:** 2026-12-13  
**Rama:** `fix/option-file-id-mapping`  
**Tipo:** auditoría estática y revisión cruzada de documentación/código; no se modifican BIN ni se habilitan escrituras.

> Este documento corrige las hipótesis preliminares de `AOKI_FIELD_ENCODING_AUDIT.md`. Cuando haya contradicción, esta revisión y los documentos canónicos citados tienen prioridad.

## 1. Resultado ejecutivo

| Campo | Evidencia confirmada | Estado PS3 ↔ PC |
|---|---|---|
| Edad +218 | DLL PC: getter = byte + 15; 6.743 bytes Aoki son múltiplos de 8; `raw >> 3` da 16–44. | Hipótesis fuerte, no validada en juego ni con par diferencial. |
| Altura +160 | DLL PC: raw ≤57 → raw+148; raw >57 → raw+84. Mapper C# conserva la rama del registro destino. | La hipótesis Aoki `>>2` se retira. |
| Peso +161 | DLL PC: raw ≤127 → raw; raw >127 → raw−128. El bit alto también representa Untucked_shirt. | La hipótesis Aoki `>>1` se retira. |
| Estadísticas +118..143 | DLL PC: raw >99 se interpreta como raw−128; getters de roles/habilidades usan ese umbral. Mapper conserva la marca. | No hay base para aplicar `>>1` a los bytes Aoki. |
| Nacionalidad +216..217 | DLL lee UInt16 y procesa subcampos/flags. | Endianess y equivalencia PS3↔PC pendientes. |

## 2. Edad: mantener como hipótesis fuerte

El getter de la DLL PC devuelve `playerData[218] + 15`; el setter almacena `edad - 15`.

En los 6.743 registros del CSV Aoki, todos los valores de +218 son divisibles por 8. El candidato `(raw >> 3) + 15` produce edades de 16 a 44. Ejemplos ya observados: Messi (ID 7511), raw 56 → 22; Abe (ID 72), raw 104 → 28. Sin desplazar, el getter PC devuelve 71 y 119, coincidentes con los valores de las excepciones registradas en el control NUDAge.

Esto explica de forma plausible el error del editor y hace de edad el candidato prioritario. Pero el patrón estadístico no demuestra por sí solo la codificación del motor PS3. La ruta OF entrega los 220 bytes directamente a Player10.playerData, sin normalización previa observada; por eso el editor sí recibe el valor crudo. Mantener +218 intacto en el puente hasta conseguir un par diferencial del mismo jugador o una prueba controlada en juego.

## 3. Altura: retirar `>>2`

El getter PC tiene dos ramas: raw ≤57 devuelve raw+148; raw >57 devuelve raw+84. El mapper experimental de la rama `dev/we2010ps3` usa esas ramas para codificar la altura y conserva la rama que ya tiene el registro destino; rechaza valores que crucen el umbral 57.

La distribución Aoki (6.630/6.743 valores divisibles por cuatro) y el rango plausible obtenido al desplazar dos bits no prueban una codificación PS3. La hipótesis `raw >> 2` queda retirada. La regla del getter y del mapper describe el modelo de la DLL/prototipo; aún requiere validación dentro del juego PS3.

## 4. Peso: retirar `>>1`

El getter PC devuelve raw si raw ≤127 y raw−128 si raw >127. El byte +161 también es consultado por la propiedad Untucked_shirt, que utiliza el bit alto. El mapper C# conserva ese bit al escribir el peso para no destruir el estado de la camiseta.

Que 6.371/6.743 valores Aoki sean pares no demuestra escala doble; 372 son impares y, sobre todo, el bit alto tiene un uso funcional en el modelo PC. La hipótesis `raw >> 1` queda retirada. Hace falta un par diferencial que cambie solo el peso y permita separar el flag.

## 5. Estadísticas: retirar `>>1` global

Los 26 getters de +118..+143 aplican raw−128 cuando raw>99. Los getters de roles/posiciones y habilidades consultan el mismo umbral para derivar marcas. El mapper C# recibe valores neutrales 0–99, conserva si el byte destino previo era >99 y escribe el valor más 128 cuando la marca estaba activa.

Por ejemplo, ABE tiene +118=126 y +119=145. La DLL PC interpretaría esos bytes como −2 y 17 en los getters principales, pero el valor >99 también es una marca de rol/habilidad. La hipótesis de que el byte completo sea una estadística duplicada por dos es solo una lectura de la distribución y no está demostrada. No aplicar `>>1` en bloque ni borrar las marcas.

## 6. Nacionalidad: corregir el supuesto byte-swap

El getter de nacionalidad usa BitConverter.ToUInt16 desde +216 y aplica reglas condicionales a la palabra. Sin embargo, el puente Python actual declara `SWAP16 = (112, 164, 166)`: no intercambia +216..217. La ruta de lectura OF también asigna directamente el registro crudo a Player10.playerData.

Por lo tanto, no es correcto afirmar que el puente ya convierte la nacionalidad ni que el endianess PS3↔PC de ese campo está confirmado. Conservar ambos bytes y no reinterpretar códigos hasta correlacionar varios jugadores de países conocidos o conseguir un par diferencial.

## 7. Corrección sobre la existencia del proyecto C#

La revisión comparativa confirma que sí existe un prototipo C# en `dev/we2010ps3`, distinto del puente Python de esta rama:

- `WE2010PS3/WE2010PS3.sln`.
- `WE2010PS3/WE2010PS3Lib/WE2010PS3Lib.csproj`.
- `PlayerRecord.cs`, `PlayerTransferProfile.cs` y `PlayerTransferMapper.cs`.
- `WE2010PS3Tests` y `docs/CROSS_VERSION_PLAYER_IMPORT.md`.

El proyecto declara .NET Framework 3.5. La propia documentación indica que no se ha compilado ni probado con un EDIT.BIN real en esa rama y que el mapper solo devuelve un registro nuevo en memoria: no escribe EDIT.BIN. Esta revisión corrige la afirmación previa de que no se había encontrado un proyecto C#.

## 8. Qué está demostrado y qué no

**Demostrado por código/IL:** offsets de getters; fórmulas de Height, Weight y Age en la DLL PC; uso del bit alto de Weight por Untucked_shirt; marca raw>99 en estadísticas/roles; asignación directa del registro de 220 bytes a Player10.playerData en la ruta OF; lista real de offsets intercambiados por el puente Python.

**No demostrado:** que todas las fórmulas de la DLL sean idénticas a la codificación nativa del motor PS3; que edad use exactamente `raw >> 3`; que altura use `raw >> 2`; que peso use `raw >> 1`; que los 26 bytes de estadísticas sean valores ×2; endianess y tabla de nacionalidad.

## 9. Próximas pruebas útiles

1. Edad: comparar dos registros de la misma edición y mismo ID con solo edad modificada; observar +218.
2. Altura: conseguir un par diferencial y comprobar ambas ramas alrededor del umbral 57.
3. Peso: comparar un cambio exclusivo de peso y otro exclusivo de Untucked_shirt para separar los bits.
4. Estadísticas: comparar cambios de una estadística y de una posición/rol por separado; registrar el byte antes/después.
5. Nacionalidad: contrastar varios jugadores conocidos y una edición de referencia.
6. Mantener el puente Python en modo conservador: no transformar ni exportar estos campos hasta cerrar cada prueba.

## Fuentes canónicas revisadas

- `PLAYER10_INVESTIGATION_INDEX.md` (jerarquía de evidencia y estado consolidado).
- `PLAYER10_ACCESSORS_AUDIT.md` (offsets y comportamiento de Player10).
- `PLAYER10_EDITOR_RAW_RECORD_FLOW_AUDIT.md` (asignación directa de los 220 bytes).
- `OPTION_FILE_BRIDGE_STATUS.md` (alcance y límites del puente Python).
- Rama `dev/we2010ps3`: `PlayerTransferMapper.cs`, `PlayerTransferProfile.cs`, `PlayerRecord.cs`, `CROSS_VERSION_PLAYER_IMPORT.md`, `WE2010PS3/README.md` y pruebas C#.
- `Players_AOKI_FULL_6743.csv` (6.743 registros; blob SHA `e5505e415389dfae452ce25601f19293fb81e6b9`).

**Política:** documentación y análisis solamente. No se modificaron BIN, DLL, EXE ni CSV originales; no se fusionaron ramas.