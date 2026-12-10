# Formato del registro `.player10` — Winning Eleven 2010 PS3

## Estado

- **Identificado:** `Dummy.player10` es un archivo de exactamente 220 bytes.
- **Identificado:** su disposición inicial coincide con el comienzo del registro de jugador de 220 bytes reconstruido en `BLJM60224EEDIT.BIN`.
- **Confirmado en la base Aoki:** el CSV derivado del BIN conserva los campos de identidad y el bloque binario de jugador usando esos mismos offsets.
- **Identificado en el ejecutable:** PRO-EVO Editing Studio 2010 contiene recursos/acciones de interfaz separados para importar y exportar archivos `.player10`.
- **Confirmado en el código de exportación:** se copian exactamente 220 bytes desde `Players_Data` a un archivo `.player10`.
- **Confirmado en el código de importación:** se copian 216 bytes desde el offset 4 del archivo al offset `4 + 220 * índice` del registro destino; los cuatro bytes del ID del destino se conservan.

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

La inspección de los handlers de importación/exportación del ejecutable confirmó la serialización práctica:

- Exportación: crea un arreglo de 220 bytes y copia 220 bytes desde `Players_Data`, en el desplazamiento `220 * índice`. Después escribe ese arreglo como archivo.
- Importación: lee el archivo y copia 216 bytes desde el offset 4 hacia `Players_Data`, en el desplazamiento `4 + 220 * índice`.

Por tanto, la exportación incluye el ID, pero la importación ignora los primeros cuatro bytes del archivo y conserva el ID del jugador de destino. El resto del registro, desde +4 hasta +219, sí se reemplaza.

La copia de importación requiere que el archivo tenga al menos 220 bytes. No se ha confirmado una comprobación previa de tamaño exacto ni el tratamiento de bytes adicionales.

No se deduce de estos hallazgos ningún checksum ni algoritmo CRC. Tampoco se asigna significado a los bytes de apariencia o estadísticas únicamente por observar sus valores.

## Comprobaciones que siguen pendientes

1. Confirmar si el importador valida previamente la longitud del archivo o deja que `Buffer.BlockCopy` produzca el error.
2. Comprobar cómo el handler determina el índice del jugador de destino en cada modo de importación.
3. Validar las transformaciones de getters/setters de la DLL contra una fuente de estadísticas conocida de la misma edición PS3.
4. Determinar si existe checksum en el BIN de PS3; no se ha identificado ninguno en esta auditoría.

La equivalencia del archivo exportado con el registro de 220 bytes está **confirmada por el código de exportación**. La importación tiene la excepción documentada de conservar el ID del registro de destino.


## Auditorías ampliadas del bloque +112..+219

La reconstrucción detallada de subcampos de Player10 está separada por tema para distinguir los offsets identificados de los que siguen siendo opacos:

- [Atributos secundarios, posiciones y habilidades](PLAYER10_SECONDARY_ATTRIBUTES_SKILLS_AUDIT.md)
- [Distribución empírica de los 6.678 registros Aoki](PLAYER10_AOKI_SECONDARY_FIELDS_DISTRIBUTION.md)
- [Apariencia, accesorios y equipamiento](PLAYER10_APPEARANCE_ACCESSORIES_AUDIT.md)
- [Modos de apariencia y FaceMode](PLAYER10_APPEARANCE_MODE_AUDIT.md)
- [Bytes opacos](PLAYER10_UNMAPPED_BYTES_AUDIT.md)
- [Consistencia de getters/setters](PLAYER10_GETTER_SETTER_CONSISTENCY_AUDIT.md)

El mapa de 220 bytes permanece como estructura base; las interpretaciones de campos se deben consultar en estas auditorías especializadas y no extrapolar a bytes todavía desconocidos.
