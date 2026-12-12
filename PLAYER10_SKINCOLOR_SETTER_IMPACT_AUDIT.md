# Impacto de set_SkinColor sobre el byte opaco 208

## Objetivo

Determinar qué ocurre realmente cuando se ejecuta el setter `PES2010Lib.Player10.set_SkinColor`, especialmente si se le pasa el mismo valor que devuelve `get_SkinColor`. La auditoría es estática y de solo lectura: se simuló la operación sobre los valores crudos de los 6.678 registros Aoki exportados a CSV. No se modificó ningún BIN.

## 1. Cuerpo IL confirmado

El getter ejecuta:

```text
ldarg.0
ldfld field:playerData
ldc.i4 212
ldelem.u1
ldc.i4.s 32
div
stloc.0
ldloc.0
ldc.i4.1
add.ovf
ret
```

Por tanto:

`SkinColor = floor(byte[212] / 32) + 1`

El setter ejecuta:

```text
IL_0000: playerData[212] / 32 -> local0
IL_0010: playerData[208] = ...
IL_001C: playerData[212]
IL_0027: local0 * 32
IL_002B: playerData[212] - (local0 * 32)
IL_002C: argumento - 1
IL_0031: (argumento - 1) * 32
IL_0032: suma
IL_0033: conv.ovf.u1
IL_0034: stelem.i1
```

El destino de la escritura es inequívocamente `playerData[208]`; el getter lee `playerData[212]`.

## 2. Consecuencia algebraica: volver a escribir el mismo valor

Sea `x = byte[212]` y `q = floor(x / 32)`. El getter devuelve `q + 1`.

Si el setter recibe exactamente ese valor:

`(x - 32q) + ((q + 1) - 1) * 32 = x`

Por tanto, el setter escribe **el valor original de byte 212 dentro de byte 208**. No cambia byte 212.

Esto significa que incluso una operación aparentemente inocua —leer SkinColor y volver a guardar el mismo SkinColor— puede sobrescribir el byte opaco 208.

## 3. Simulación sobre Players_AOKI.csv

Fuente: `Players_AOKI.csv`, 6.678 registros, blob SHA `fe468987326d971eb4ca185fd08135aaa3a6d4df`.

Para cada registro se extrajeron:
- byte 208: tercer byte de `bytes_206_211_hex` (offset relativo 208);
- byte 212: columna `skin_color_212_raw`.

Se simuló la llamada `set_SkinColor(get_SkinColor())`, usando exactamente la fórmula del IL.

| Resultado | Registros |
|---|---:|
| Byte 208 cambiaría | **4.105** |
| Byte 208 ya coincide con byte 212 | 2.573 |
| Total examinado | **6.678** |

La simulación no altera byte 212 en ningún caso. Los 4.105 cambios son exclusivamente escrituras hipotéticas sobre el offset 208.

### Ejemplos de registros afectados

| ID | Nombre | Byte 208 original | Byte 212 | Byte 208 tras la llamada simulada |
|---:|---|---:|---:|---:|
| 72 | ABE | CF | F1 | F1 |
| 80 | SATO | 13 | 01 | 01 |
| 135 | NAKAZAWA | B0 | F1 | F1 |
| 162 | ISHIKAWA | BF | 01 | 01 |
| 163 | NAKAMURA | BE | 01 | 01 |
| 220 | MAEDA | DE | 01 | 01 |
| 221 | NARAZAKI | CF | 01 | 01 |
| 243 | TSUZUKI | C1 | 01 | 01 |
| 245 | YAMAGUCHI | C3 | 01 | 01 |
| 248 | INAMOTO | F1 | E9 | E9 |

Los valores se muestran en hexadecimal. Los ejemplos son los primeros registros afectados encontrados al recorrer el CSV en su orden original.

## 4. Qué demuestra y qué no demuestra

### Confirmado por IL

1. `get_SkinColor` lee byte 212.
2. `set_SkinColor` también lee byte 212 para conservar el componente inferior.
3. `set_SkinColor` escribe en byte 208.
4. La llamada con el mismo valor leído escribe byte 212 en byte 208 y deja byte 212 intacto.

### Confirmado por simulación sobre la muestra

1. En 4.105 de 6.678 registros, esa llamada cambiaría el byte 208.
2. En los otros 2.573, los bytes 208 y 212 ya coinciden.
3. La simulación no necesita modificar ni generar un BIN; opera sobre las columnas crudas del CSV.

### Todavía no demostrado

1. No se ha probado que el editor invoque `set_SkinColor` al guardar cada jugador.
2. No se conoce la función semántica de byte 208.
3. No se sabe si el destino 208 es un error de la DLL, una incompatibilidad de versión o una decisión intencional del editor.
4. No se ha observado el resultado de esta llamada en el editor original ni en el juego PS3.

## 5. Política de seguridad para el proyecto

- No usar `set_SkinColor` de esta DLL para escribir registros PS3.
- No corregir el destino a 212 sin evidencia adicional.
- Conservar byte 208 y byte 212 exactamente como están al modificar cualquier otro campo.
- Mantener SkinColor en modo solo lectura en el editor PS3 hasta resolver el destino correcto.
- Una prueba futura deberá hacerse sobre una copia de un registro, comparando los 220 bytes antes/después, y nunca sobre el BIN original.

## 6. Próximo paso de investigación

La pregunta pendiente ya no es si el setter escribe en 208: eso está demostrado. El siguiente paso es averiguar si la aplicación original usa ese setter y qué campo de interfaz lo activa.

Para resolverlo se necesita inspeccionar el flujo de guardado del ejecutable PRO-EVO Editing Studio 2010 o una prueba controlada en una copia de un archivo de jugador exportado como `.player10`. El repositorio actual contiene el ejecutable y el IL de Player10, pero no un volcado IL del flujo de guardado del formulario que permita afirmar que el setter se invoca.

## Fuentes

- `Player10_il.txt`: cuerpos completos de `get_SkinColor` y `set_SkinColor` (blob SHA documentado en `PLAYER10_UNMAPPED_BYTES_AUDIT.md`: `3dedcce6a5aafaef186c8f4ba959974445c8158d`).
- `Players_AOKI.csv`: 6.678 registros y bytes crudos 206–211 / 212 (blob SHA `fe468987326d971eb4ca185fd08135aaa3a6d4df`).
- `PLAYER10_APPEARANCE_ACCESSORIES_AUDIT.md`.
- `PLAYER10_UNMAPPED_BYTES_AUDIT.md`.
- `PLAYER10_GETTER_SETTER_CONSISTENCY_AUDIT.md`.
- `research/players/PLAYER10_CROSS_VERSION_OPAQUE_BYTES_AUDIT.md`.

**Modo de trabajo:** análisis estático y simulación en memoria. No se modificaron BIN, CSV ni datos del juego.
