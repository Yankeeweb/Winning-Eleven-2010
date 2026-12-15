# Winning Eleven 2010 PS3 — Money Editor

Estado: investigación de estructura confirmada sobre cuatro muestras del repositorio. La aceptación de valores máximos por el juego todavía no está probada.

## 1. Campo de dinero

- Archivo analizado: `DATA.BIN` dentro del guardado de Master League.
- Offset: `0x33C714`.
- Tamaño: 4 bytes.
- Tipo: entero sin signo de 32 bits, big-endian.
- CRC32: campo en `0x08–0x0B`, big-endian.
- Cálculo: CRC32 IEEE sobre el archivo completo, poniendo temporalmente los cuatro bytes del CRC en cero.
- Cabecera: en las muestras, el entero big-endian de `0x04–0x07` es el tamaño del archivo menos 32 bytes.

## 2. Escalas monetarias confirmadas

| Moneda | Muestra | Bytes en 0x33C714 | Entero almacenado | Multiplicador | Saldo mostrado |
|---|---|---|---:|---:|---:|
| JPY | `BLJM60224ML01.BIN` | `00 1D 5D A8` | 1.924.520 | ×1.000 | 1.924.520.000 ¥ |
| USD | `BLJM60224ML01_USD.BIN` | `01 6E F7 CC` | 24.049.612 | ×10 | 240.496.120 $ |
| EUR | `BLJM60224ML01_EURO.BIN` | `00 F6 5C B0` | 16.145.584 | ×10 | 161.455.840 € |
| GBP | `BLJM60224ML01_LIBRA.BIN` | `01 28 75 F4` | 19.428.852 | ×10 | 194.288.520 £ |

Las cuatro muestras tienen 6.994.740 bytes. En las cuatro, el CRC32 almacenado coincide con el CRC32 IEEE recalculado con `0x08–0x0B` temporalmente en cero.

## 3. CRC32 de las muestras

| Moneda | CRC32 almacenado y recalculado |
|---|---|
| JPY | `C35B266E` |
| USD | `BC31591C` |
| EUR | `69B4581E` |
| GBP | `23642953` |

## 4. Límites matemáticos

El campo es un entero sin signo de 32 bits, por lo que su máximo matemático es 4.294.967.295 unidades internas.

| Moneda | Máximo matemático mostrado |
|---|---:|
| JPY | 4.294.967.295.000 ¥ |
| USD | 42.949.672.950 $ |
| EUR | 42.949.672.950 € |
| GBP | 42.949.672.950 £ |

**Importante:** estos máximos son límites del tipo de dato, no valores cuya aceptación por Winning Eleven 2010 se haya probado. Conviene empezar con importes moderados y verificar el resultado en la consola.

## 5. Muestras y commits de GitHub

- JPY: SHA de archivo `c18bdaf50731b70edf73f696e47dd8f8a056be7c`; commit `9a47c4bc2b48859e5eacd88460b5ec6502762405`.
- USD: SHA de archivo `d2e4809b406eb53d6f1a9d9d5dde0f141298ed1e`; commit `6830b5cbada8c3f853edc858b3b7cd0733db6e63`.
- EUR: SHA de archivo `3c97d941847ecd9588e103c6728e39f8a92795bf`; commit `a502888256701900d4c2fceabbf4b5e7d199ba05`.
- GBP: SHA de archivo `a758ca7d856d9071fa38b97d42c3f430e1b2fd8d`; commit `acfda2294937d8ede91d14009866becb180138d2`.

## 6. Funcionamiento del editor

El programa `tools/WE2010_PS3_Money_Editor.py`:

1. Abre una copia extraída del archivo de datos del guardado; no modifica el contenedor PS3 completo.
2. Comprueba el tamaño mínimo, el campo de longitud y el CRC32 antes de permitir cambios.
3. Lee y escribe el saldo en `0x33C714`, usando la escala de la moneda seleccionada.
4. Recalcula el CRC32.
5. Guarda con un nombre nuevo, se niega a sobrescribir el original y vuelve a validar el resultado.

Requiere Python 3.8 o superior. Usa únicamente la biblioteca estándar de Python y Tkinter.

## 7. Pendiente de validación en consola

- Probar primero con una copia del guardado.
- Confirmar que el juego carga el archivo modificado y muestra el importe esperado.
- Comprobar si el juego limita el saldo aunque el campo permita matemáticamente valores mayores.
- No se ha demostrado que el editor pueda reconstruir, descifrar, resignar o reempaquetar el guardado PS3 completo. Debe utilizarse sobre el archivo de datos ya extraído y después reintegrarse con el procedimiento habitual de gestión de saves.
