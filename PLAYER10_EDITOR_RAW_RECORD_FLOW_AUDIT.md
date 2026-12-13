# Player10: flujo real de carga/guardado de slots en PRO EVO Editing Studio 2010

## Hallazgo principal

Se inspeccionó el IL del ejecutable `PRO EVO Editing Studio 2010.exe` directamente desde el binario del repositorio (SHA `0c641b1dedd64f0c7d29fbc8199c9a2b748b2ba5`). Esto permite comprobar el flujo de datos que no estaba disponible en `Player10_il.txt`.

En `Read_data_players_OF` se observa esta secuencia:

1. Se crea `Players_Data` con tamaño `0x1B6480`.
2. Se copia desde `src`, offset `0x1A0`, hacia `Players_Data`, longitud `0x1B6480`.
3. Para cada índice, se crea un arreglo de `0xDC` (220) bytes.
4. Se copia desde el argumento de entrada `arg.2`, desplazamiento `220 * índice`, al arreglo individual, offset 0, longitud 220.
5. Se asigna ese arreglo directamente al campo `pl10.playerData` mediante `stfld`.

La secuencia relevante del IL es:

```
ldarg.2
ldc.i4 0xdc
ldloc.0
mul.ovf
ldarg.0
ldfld players
ldloc.0
ldelem.ref
ldc.i4.0
ldc.i4 0xdc
call Buffer.BlockCopy
ldarg.0
ldfld pl10
ldarg.0
ldfld players
ldloc.0
ldelem.ref
stfld playerData
```

No aparece un intercambio de bytes entre la copia del registro y la asignación a `playerData`. Tampoco se llama a `set_PlayerByte`: el campo se asigna directamente.

## Flujo de guardado

En `Save_Players_OF` y `Save_Players_04` se repite el patrón inicial:

- copiar 220 bytes desde el argumento `arg.2` al arreglo `players[index]`;
- asignar ese arreglo directamente a `pl10.playerData`;
- modificar las propiedades del objeto a partir de los valores de la grilla;
- en `Save_Players_OF`, llamar a los setters de slots y después a `set_HasLinkedFace`, `set_HasLinkedHair` y `set_FaceMode`;
- copiar el registro actualizado de vuelta al buffer mediante `Buffer.BlockCopy`.

El orden de los setters de apariencia se confirma en el IL:
1. `set_HairSlot` (en las ramas de selección correspondientes).
2. `set_FaceSlot`.
3. `set_HasLinkedFace`.
4. `set_HasLinkedHair`.
5. `set_FaceMode`.

## Consecuencia para la discrepancia de endianess

La hipótesis anterior de que el propio `Player10` o el flujo normal de carga pudiera intercambiar los bytes antes de los getters pierde sustento para la ruta `Read_data_players_OF`: el registro de 220 bytes se copia y se asigna directamente.

Para ABE, los bytes físicos son `4A 20`:

- La lectura little-endian del getter da `0x204A`; módulo 2048 = 74.
- La lectura big-endian usada para resolver el recurso da `0x4A20`; desplazamiento 5 = 593, que coincide con ABE en `Faces.txt` y con los recursos AFS.

Por tanto, en esta ruta concreta, la DLL recibe los bytes físicos sin normalización previa observable. La discrepancia es real entre:
- el acceso de la DLL, que trata la palabra como little-endian y extrae módulo 2048;
- la codificación del recurso físico PS3, que se correlaciona como big-endian y extrae `>> 5`.

Esto todavía no demuestra si el getter/setter está equivocado para el formato PS3, si el campo tiene dos significados distintos o si hay otra capa no observada en una ruta alternativa. Pero **ya no es correcto explicar la discrepancia suponiendo un byte-swap dentro de Player10 o dentro de `Read_data_players_OF`**.

## Riesgo práctico

Para ABE, si se entrega 593 al setter little-endian sobre la palabra física interpretada como `0x204A`, el setter calcula:

`0x204A - 74 + 593 = 0x2251`

y escribe `51 22`. Interpretado como el código físico big-endian de recurso, eso da `0x5122 >> 5 = 648`, no 593.

Por tanto, **no usar los setters de la DLL para escribir directamente los índices de recurso de `Faces.txt` en el BIN PS3**. El decodificador debe preservar los bytes originales hasta resolver el contrato real de escritura.

## Alcance

Métodos inspeccionados:
- `Read_data_players_OF`
- `LireDataPlayer`
- `ChargerOF2`
- `Read_data_players_DB`
- `Save_Players_OF`
- `Save_Players_04`

En todos los métodos de lectura aparecen llamadas a getters de apariencia; los métodos de guardado llaman a setters de slots/flags. La secuencia de copia/asignación descrita arriba se verificó en el IL de `Read_data_players_OF`, `Save_Players_OF` y `Save_Players_04`. No se extrapola a rutas que no fueron examinadas instrucción por instrucción.

## Fuentes

- `PRO EVO Editing Studio 2010.exe`, SHA `0c641b1dedd64f0c7d29fbc8199c9a2b748b2ba5`.
- `Player10_il.txt`: implementación de getters/setters.
- `PLAYER10_SLOT_ACCESSOR_ENDIAN_REVIEW.md`.
- `PLAYER10_SLOT_RAW_VS_ACCESSOR_AUDIT.md`.
- `Players_AOKI_FULL_6743.csv`, `Faces.txt` y `Map_AFS_PES2010.txt`.

## Estado

- Copia de 220 bytes a arreglo individual: confirmada por IL.
- Asignación directa a `pl10.playerData`: confirmada por IL.
- Byte-swap en esa ruta antes de la asignación: no observado.
- Getter little-endian módulo 2048: confirmado en la DLL.
- Índice de recurso físico `raw >> 5`: respaldado por la correlación Faces.txt/AFS.
- Semántica final del campo y formato seguro de escritura: pendiente.
