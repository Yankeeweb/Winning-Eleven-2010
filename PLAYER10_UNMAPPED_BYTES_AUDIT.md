# Player10: bytes sin propiedad identificada y regiones opacas

## Alcance

Revisión de los bytes del registro de 220 bytes que todavía no tienen una propiedad nombrada fiable en la clase `PES2010Lib.Player10`. Se combinaron:

- Búsqueda de accesos directos a `playerData` en `Player10_il.txt` (315 métodos; SHA `3dedcce6a5aafaef186c8f4ba959974445c8158d`).
- Frecuencias de bytes en los 6.678 registros de `Players_AOKI.csv` (SHA `fe468987326d971eb4ca185fd08135aaa3a6d4df`).

Los recuentos son descriptivos. No se asigna una función a un byte únicamente por su distribución.

## 1. Resultado de la búsqueda en Player10 IL

| Offset del registro | Acceso directo encontrado | Estado |
|---:|---|---|
| 158 | No | Sin propiedad nombrada |
| 159 | No | Sin propiedad nombrada |
| 162 | No | Sin propiedad nombrada |
| 202 | No | Sin propiedad nombrada |
| 203 | No | Sin propiedad nombrada |
| 206 | No | Sin propiedad nombrada |
| 207 | No | Sin propiedad nombrada |
| 208 | Sí: escritura desde `set_SkinColor`; no hay getter que lo lea como SkinColor | Desajuste confirmado |
| 209 | No como índice; aparece como constante de comparación en FaceMode | No es un offset demostrado |
| 210 | No | Sin propiedad nombrada |
| 211 | No | Sin propiedad nombrada |
| 214 | No | Sin propiedad nombrada |
| 219 | No | Sin propiedad nombrada |

El offset 208 requiere atención especial: `get_SkinColor` lee el offset 212, pero `set_SkinColor` escribe el resultado en 208. La constante 209 que aparece en las rutinas FaceMode se usa para comparar rangos de valores de los bytes 163/215; no demuestra un acceso a `playerData[209]`.

## 2. Distribución empírica de bytes opacos

Cada celda indica `valor: cantidad` para los valores más frecuentes. La columna `distintos` indica cuántos valores de byte aparecen en los 6.678 registros.

| Offset | Valores distintos | Cero | Valores más frecuentes |
|---:|---:|---:|---|
| 162 | 82 | 1.876 | 0: 1.876; 16: 577; 15: 573; 96: 560; 1: 309; 80: 283; 31: 241; 14: 224; 111: 213; 48: 196 |
| 202 | 125 | 574 | 0: 574; 80: 189; 48: 163; 81: 159; 112: 144; 84: 133; 96: 125; 16: 123; 129: 101; 144: 95 |
| 203 | 50 | 1.249 | 0: 1.249; 40: 952; 32: 804; 8: 533; 24: 524; 56: 415; 48: 415; 16: 320; 42: 320; 41: 148 |
| 206 | 120 | 5.320 | 0: 5.320; 2: 324; 14: 143; 15: 66; 48: 46; 13: 35; 32: 32; 64: 28; 62: 24; 45: 23 |
| 207 | 60 | 5.337 | 0: 5.337; 16: 330; 33: 127; 255: 84; 222: 64; 238: 50; 239: 50; 240: 42; 254: 40; 15: 38 |
| 208 | 77 | 5.458 | 0: 5.458; 1: 193; 15: 184; 224: 78; 223: 59; 208: 45; 239: 44; 240: 37; 207: 36; 3: 35 |
| 209 | 111 | 5.146 | 0: 5.146; 228: 328; 226: 198; 15: 140; 14: 70; 242: 36; 240: 32; 2: 32; 224: 30; 227: 30 |
| 210 | 136 | 5.147 | 0: 5.147; 17: 627; 238: 60; 49: 32; 224: 30; 1: 26; 239: 25; 14: 23; 16: 23; 2: 23 |
| 211 | 130 | 2.010 | 0: 2.010; 255: 421; 14: 416; 240: 412; 15: 326; 254: 292; 239: 254; 238: 240; 224: 230; 13: 213 |
| 214 | 44 | 4.158 | 0: 4.158; 7: 641; 240: 365; 232: 261; 248: 238; 16: 233; 8: 168; 224: 140; 24: 88; 216: 71 |
| 219 | 1 | 6.678 | 0: 6.678 |

Additional observations:

- Offsets 202–203 are both nonuniform; neither behaves like a constant padding field in the Aoki sample.
- The six-byte region 206–211 is nonuniform in every byte. It should be preserved as opaque data until its purpose is identified.
- Offset 214 is nonuniform and must not be merged conceptually with offset 215, whose ActivationDefault behavior is already documented.
- Offset 162 contains 82 distinct values; it is not a zero-filled reserved byte in this sample.
- Offset 219 is zero in all 6.678 Aoki records. This alone does not prove it is reserved.
- Offsets 158–159 are also zero in all 6.678 Aoki records, as recorded in the secondary-fields distribution report.

## 3. SkinColor setter mismatch and byte 208

The IL sequence in `set_SkinColor` is:

1. Read `playerData[212]`.
2. Calculate the replacement component using the requested SkinColor.
3. Store the result in `playerData[208]`.

The getter `get_SkinColor` reads `playerData[212]`. Therefore, the setter and getter do not target the same byte.

This makes byte 208 a special risk: it is not a named getter field, but one setter writes to it. The current Aoki distribution has 5.458 zeros at offset 208, and the setter could overwrite that opaque data when invoked.

**Do not use `set_SkinColor` from this DLL as a model for a PS3 writer.** Preserve both offsets 208 and 212 until a controlled test establishes the intended destination.

## 4. Safe handling policy

1. Preserve offsets 158–159, 162, 202–203, 206–211, 214 and 219 byte-for-byte.
2. Preserve offset 208 in particular; do not invoke the mismatched `set_SkinColor`.
3. Do not infer that an offset is unused by the PS3 game merely because Player10 exposes no named getter.
4. Do not infer reserved/padding status solely because all Aoki records contain zero.
5. Compare the same offsets across the other EDIT/DATA variants before assigning a function.
6. When a future test modifies one of these bytes, compare the complete 220-byte record before/after and verify the CRC of the complete file.

## Estado

- Byte distributions: **measured on 6,678 Aoki records**.
- Absence of named Player10 accessors for the listed offsets: **verified by inspection of the 315-method IL dump**.
- Semantic meaning of the opaque bytes: **unknown**.
- Offset 208 write from `set_SkinColor`: **confirmed IL behavior; likely setter/getter mismatch**.
- PS3 engine interpretation: **not yet validated**.

## Fuentes

- `Player10_il.txt` — IL dump of Player10.
- `Players_AOKI.csv` — 6,678 raw player records.
- `PLAYER10_APPEARANCE_ACCESSORIES_AUDIT.md` — accessory and skin getters.
- `PLAYER10_AOKI_SECONDARY_FIELDS_DISTRIBUTION.md` — empirical field distributions.
