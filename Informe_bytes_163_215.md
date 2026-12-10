# Bytes 163 y 215 — FaceMode / HasLinkedHair / HasLinkedFace (PES2010Lib.dll, formato PC)

Fuente: IL de `Player10` (get_FaceMode, get_HasLinkedHair, get_HasLinkedFace, set_FaceMode).
Notación: a = byte 163, b = byte 215. Los rangos son los literales del IL; no son máscaras de bits.

## 1. Lectura (getters de la DLL)

Se evalúan en este orden; la primera regla que coincide decide el resultado.
"b<32" significa b en 0..31; "b∈96..127" es el otro rango aceptado.

| Condición sobre (a, b) | FaceMode | HasLinkedHair | HasLinkedFace |
|---|---|---|---|
| a∈1..8 o a∈129..144, con b<32 o b∈96..127 | Default | 0 | 0 |
| a∈17..24 o a∈145..152, con b<32 | Special | 0 | 1 |
| a∈81..88 o a∈209..216, con b<32 | Special | 1 | 1 |
| b = 128 (cualquier a que no cumpla lo anterior) | Build | 0 | 0 |
| a∈33..40 o a∈161..168, con b<32 | Scan | 0 | 0 |
| a∈97..104 o a∈225..232, con b<32 | Scan | 1 | 0 |
| cualquier otro caso | Default | 0 | 0 |

- `Activation` devuelve a como texto y `ActivationDefault` devuelve b como texto. No aplican máscara.
- `set_HasLinkedHair` y `set_HasLinkedFace` solo guardan un booleano en memoria (`HasLinkedHair2`, `HasLinkedFace2`). **No escriben en el archivo.**

## 2. Escritura (set_FaceMode)

- Parte de los valores actuales (a, b), del modo pedido y de los dos booleanos en memoria.
- Solo modifica los bytes si (a, b) está dentro de los rangos de la tabla anterior. Si no, no cambia nada.
- Tabla completa (a = 0..255, b ∈ {0, 128}, 4 modos, 4 combinaciones de enlaces): `FaceMode_set_tabla_DLL.csv`.
- Algunas entradas provocan `OverflowException` en la DLL original (usa `conv.ovf.u1`).
- La DLL **no es consistente consigo misma**: 976 de 1.744 transiciones que modifican bytes dejan un estado que el getter no clasifica como el modo pedido. Por ejemplo, desde Build no se puede volver a Default.
- Ningún set_FaceMode toca otros bytes; en el IL solo se escriben los índices 163 y 215.

## 3. Contraste con el BIN de PS3 (DATA_166Duplicado.BIN, 6.743 jugadores)

| Clasificación por los getters de la DLL | Jugadores |
|---|---|
| Default | 6.393 |
| Scan | 172 |
| Build | 156 |
| Special (solo cara enlazada) | 18 |
| Special (pelo y cara enlazados) | 4 |

- **5.267 jugadores (78 %) tienen un byte 163 fuera de todos los grupos de la DLL.** Los más frecuentes: 128 (4.175), 32 (508), 64 (134), 48 (117), 16 (108).
- Byte 215: valores pares agrupados en cuatro bloques alrededor de 0, 64, 128 y 192 (por ejemplo 0–14, 56–76, 128–140, 188–204). Es una observación, no una máscara demostrada.

## 4. Consecuencias para la implementación PS3

1. Leer a y b y mostrarlos siempre en decimal y hexadecimal.
2. Mostrar FaceMode y los enlaces solo cuando (a, b) cae en un grupo reconocido; en el resto, "pendiente / solo lectura".
3. No escribir 163 ni 215 hasta contrastar la tabla con un EDIT.BIN de PS3 donde se conozca el estado real en el juego.
4. Conservar siempre ambos bytes tal cual al editar cualquier otro campo.
