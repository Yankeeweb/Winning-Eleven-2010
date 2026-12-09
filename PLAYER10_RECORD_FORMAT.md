# Formato del registro `.player10` — Winning Eleven 2010 PS3

## Estado

- **Identificado:** `Dummy.player10` es un archivo de exactamente 220 bytes.
- **Identificado:** su disposición inicial coincide con el comienzo del registro de jugador de 220 bytes reconstruido en `BLJM60224EEDIT.BIN`.
- **Confirmado en la base Aoki:** el CSV derivado del BIN conserva los campos de identidad y el bloque binario de jugador usando esos mismos offsets.
- **Pendiente:** demostrar desde el código de importación/exportación de PRO-EVO Editing Studio que el formato `.player10` se copia directamente, byte por byte, desde/hacia el registro del BIN. El tamaño y la estructura son evidencia fuerte, pero no sustituyen esa comprobación del código.

## Evidencia inspeccionada

| Archivo | Dato |
|---|---|
| `Dummy.player10` | 220 bytes; SHA/blob Git: `d88c27887e2e1c8a8df6605d211975fd04503361` |
| `BLJM60224EEDIT.BIN` | 5.632.584 bytes; SHA/blob Git: `60514e384d59b3bbce003cd0fba1cf61e6aaa274` |
| `Players_AOKI.csv` | Incluye offsets, nombres, bytes crudos 118–143 y bloques 144–159 y 160–219. |

El archivo `Dummy.player10` empieza con cuatro bytes de ID nulo y una cadena japonesa en el offset relativo +4. El resto de las regiones de identidad están rellenas con ceros en este registro de prueba. El bloque binario comienza en +112. El archivo mide exactamente lo mismo que un registro del BIN.

El archivo `Readme.txt` del editor declara expresamente que la herramienta importa y exporta datos de jugadores en formato `.player10`, además de CSV. Esto vincula el archivo de prueba con el formato de intercambio de jugadores del editor.

## Disposición de identidad ya establecida

Los offsets son relativos al comienzo del registro de 220 bytes:

| Offset | Tamaño | Campo | Estado |
|---:|---:|---|---|
| +0 | 4 | ID big-endian | Confirmado |
| +4 | 46 | Nombre japonés UTF-8 | Confirmado |
| +50 | 46 | Nombre latino | Confirmado |
| +96 | 16 | Nombre de camiseta | Confirmado en `Players_AOKI.csv` |
| +112 | 108 | Bloque binario restante | Identificado como bloque de datos del jugador; subcampos en reconstrucción |

**Precaución:** el nombre de camiseta ocupa 16 bytes, no 46. No se debe escribir un campo de 46 bytes desde +96 porque se sobrescribirían datos que empiezan en +112.

## Consecuencia para el trabajo de ingeniería inversa

`Dummy.player10` proporciona un segundo artefacto de referencia, independiente del registro extraído del BIN, para estudiar la representación de un jugador. Conviene utilizarlo como plantilla de comparación al validar los offsets de +112 a +219.

No se deduce de este hallazgo ningún checksum ni algoritmo CRC. Tampoco se asigna significado a los bytes de apariencia o estadísticas únicamente por observar sus valores.

## Próxima comprobación pendiente

Inspeccionar las rutinas del editor que leen y escriben archivos `.player10` y confirmar si:
1. cargan exactamente 220 bytes;
2. interpretan el ID y los tres campos de nombre en los offsets indicados;
3. copian o transforman el bloque +112..+219;
4. validan algún encabezado, checksum o dato externo.

Hasta completar esa inspección, la equivalencia entre `.player10` y el registro bruto del BIN queda como **identificada con evidencia estructural fuerte**, no como una equivalencia de serialización demostrada por código.
