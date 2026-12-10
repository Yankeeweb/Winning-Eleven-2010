# Base de jugadores Aoki — Winning Eleven 2010 PS3

Esta base sustituye como referencia de investigación a la antigua tabla de IDs de jugadores. La fuente autoritativa es el archivo Aoki `BLJM60224EEDIT.BIN`, no el antiguo `IDPlayers.ini`.

## Archivos generados

- [Players_AOKI.csv](Players_AOKI.csv): base maestra con una fila por registro Aoki.
- [IDPlayers_AOKI.ini](IDPlayers_AOKI.ini): tabla compatible con el formato `[ID] / ID=NAME`, generada desde los IDs y nombres latinos del BIN Aoki.
- [BLJM60224EEDIT.BIN](BLJM60224EEDIT.BIN): archivo binario de origen.

## Validación

- BIN Aoki: 5.632.584 bytes.
- SHA-1 del blob GitHub: `60514e384d59b3bbce003cd0fba1cf61e6aaa274`.
- Inicio de la tabla: `0xFC` (252).
- Tamaño del registro: 220 bytes (`0xDC`).
- Registros procesados: 6.678.
- IDs únicos en la tabla: 6.678.
- Primeros registros: 72 ABE; 80 SATO; 135 NAKAZAWA.
- Comparación con el antiguo `IDPlayers.ini`: 5.709 IDs coinciden; 969 IDs Aoki no estaban en esa tabla antigua; 212 IDs compartidos tienen un nombre diferente.

## Columnas importantes del CSV

- `player_id`: ID Aoki, big-endian, bytes 0–3.
- `name_japanese`: nombre japonés en +4, hasta 46 bytes.
- `name_latin`: nombre latino del BIN en +50, hasta 46 bytes.
- `shirt_name`: nombre de camiseta en +96, hasta 16 bytes.
- `attribute_byte_118_raw` a `attribute_byte_143_raw`: bytes originales de atributos. Se conservan como valores crudos; no se reinterpretan máscaras.
- Campos de apariencia: offsets 160–213, conservados con los tamaños/bytes indicados en los encabezados.
- `player_data_112_219_hex`: bloque hexadecimal íntegro de los bytes 112–219 para facilitar el análisis de estadísticas, apariencia y campos aún no identificados.
- `old_IDPlayers_ini_name`: dato comparativo del INI antiguo; no se utiliza para generar el ID ni el nombre Aoki.

## Precauciones

Los campos de HairSlot, FaceSlot, Face Hair y Appearance Flags todavía requieren validación interna. El CSV conserva sus bytes para no perder información, pero no inventa interpretaciones. Los valores de atributos también se mantienen crudos donde existen máscaras o subcampos pendientes de separar.

El antiguo `IDPlayers.ini` no fue sobrescrito. Para análisis de la versión Aoki, usar `IDPlayers_AOKI.ini` y `Players_AOKI.csv`.

## Auditoría de integridad de IDPlayers_AOKI.ini — 2026-12-10

Se volvió a generar conceptualmente la tabla desde su fuente correcta y se comparó, entrada por entrada, contra `Players_AOKI.csv`. La validación del archivo ya versionado `IDPlayers_AOKI.ini` dio:

- Registros del CSV: **6.678**.
- Entradas del INI, sin contar `[ID]`: **6.678**.
- Correspondencias exactas `player_id=name_latin`: **6.678/6.678**.
- IDs faltantes: **0**.
- Entradas sobrantes: **0**.
- IDs duplicados: **0**.
- Primera entrada: `72=ABE`.
- Última entrada: `105893=NOIMEIT`.
- Orden: coincide con el orden de los registros del BIN/CSV; IDs crecientes.

**Conclusión operativa:** `IDPlayers_AOKI.ini` es la tabla de IDs válida para Aoki y sustituye a `IDPlayers.ini` en cualquier tarea referida a esta base. Se conserva `IDPlayers.ini` sin sobrescribirlo para no destruir la referencia histórica de la otra versión. No se debe consultar como fuente de nombres Aoki ni mezclar sus entradas con la tabla Aoki.

La comparación histórica con `IDPlayers.ini` es solo informativa y no participa en la generación ni validación de `IDPlayers_AOKI.ini`.
