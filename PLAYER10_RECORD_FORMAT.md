# Formato del registro `.player10` — Winning Eleven 2010 PS3

## Estado

- **Identificado:** `Dummy.player10` es un archivo de exactamente 220 bytes.
- **Identificado:** su disposición inicial coincide con el comienzo del registro de jugador de 220 bytes reconstruido en `BLJM60224EEDIT.BIN`.
- **Confirmado en la base Aoki:** el CSV derivado del BIN conserva los campos de identidad y el bloque binario de jugador usando esos mismos offsets.
- **Identificado en el ejecutable:** PRO-EVO Editing Studio 2010 contiene recursos/acciones de interfaz separados para importar y exportar archivos `.player10`.
- **Pendiente:** demostrar desde el código de importación/exportación que el formato se copia directamente, byte por byte, desde/hacia el registro del BIN.

## Evidencia inspeccionada

| Archivo | Dato |
|---|---|
| `Dummy.player10` | 220 bytes; SHA/blob Git: `d88c27887e2e1c8a8df6605d211975fd04503361` |
| `BLJM60224EEDIT.BIN` | 5.632.584 bytes; SHA/blob Git: `60514e384d59b3bbce003cd0fba1cf61e6aaa274` |
| `Players_AOKI.csv` | Incluye offsets, nombres, bytes crudos 118–143 y bloques 144–159 y 160–219. |
| `PRO EVO Editing Studio 2010.exe` | 16.679.424 bytes; SHA/blob Git: `0c641b1dedd64f0c7d29fbc8199c9a2b748b2ba5` |
| `Readme.txt` | Declara importación/exportación de datos de jugadores `.player10`. |

### Evidencia de `Dummy.player10`

El archivo empieza con cuatro bytes de ID nulo y una cadena japonesa en el offset relativo +4. Las regiones de identidad posteriores están rellenadas con ceros en este registro de prueba. El bloque binario comienza en +112. El archivo mide exactamente lo mismo que un registro del BIN.

### Evidencia del ejecutable

La extracción de cadenas ASCII del ejecutable encontró estos recursos de interfaz:

- `Export Current List Players as ".player10" files`
- `Export Player as ".player10" file`
- `Import Player from .player10 file`

También aparecen nombres de tipo/miembro asociados al modelo de jugador, entre ellos:

- `PES2010Lib.Player10`
- `PlayerByte`
- `PlayerName1`, `PlayerName2`, `ShirtName`
- `CallName`, `ActiveCallname`, `Spacing`, `StrongerFoot`
- `Nationality`, `Age`, `Height`, `Weight`, `Injury`
- `GrowthType`, `Reputation`, `Attack`, `Defence`

Esto confirma que el programa contiene operaciones específicas de importación/exportación y un modelo de jugador con esos miembros. La extracción de cadenas **no revela por sí sola el cuerpo de los métodos ni demuestra qué offsets lee cada propiedad**.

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

## Consecuencia para la ingeniería inversa

`Dummy.player10` proporciona un segundo artefacto de referencia, independiente del registro extraído del BIN. El ejecutable confirma que ese formato participa en flujos de importación y exportación del editor. Ambos hallazgos permiten enfocar la siguiente etapa en las rutinas concretas de lectura/escritura.

No se deduce de estos hallazgos ningún checksum ni algoritmo CRC. Tampoco se asigna significado a los bytes de apariencia o estadísticas únicamente por observar sus valores.

## Próxima comprobación pendiente

Inspeccionar las rutinas del editor que leen y escriben archivos `.player10` y confirmar si:
1. cargan exactamente 220 bytes;
2. interpretan el ID y los tres campos de nombre en los offsets indicados;
3. copian o transforman el bloque +112..+219;
4. validan algún encabezado, checksum o dato externo.

Hasta completar esa inspección, la equivalencia entre `.player10` y el registro bruto del BIN queda como **identificada con evidencia estructural fuerte**, no como una equivalencia de serialización demostrada por código.
