# Base de jugadores Aoki — Winning Eleven 2010 PS3

Esta base sustituye como referencia de investigación a la antigua tabla de IDs de jugadores. La fuente autoritativa es el archivo Aoki `BLJM60224EEDIT.BIN`, no el antiguo `IDPlayers.ini`.

## Archivos generados

- [Players_AOKI_FULL_6743.csv](Players_AOKI_FULL_6743.csv): base maestra completa, con una fila por cada uno de los 6.743 registros físicos.
- [IDPlayers_AOKI_FULL.ini](IDPlayers_AOKI_FULL.ini): índice completo `[ID] / ID=NAME`, con 6.743 IDs únicos.
- [Players_AOKI.csv](Players_AOKI.csv): exportación histórica parcial de 6.678 filas; no usarla como tabla completa.
- [Players_AOKI_EXTRA_65.csv](Players_AOKI_EXTRA_65.csv): las 65 filas que faltaban en la exportación histórica.
- [Players_AOKI_EXTRA_65_ROSTER_MAP.csv](Players_AOKI_EXTRA_65_ROSTER_MAP.csv): cruce de esas 65 filas con las plantillas auditadas.
- [Players_AOKI_EXTRA_65_FAKESINI_MAP.csv](Players_AOKI_EXTRA_65_FAKESINI_MAP.csv): cruce por equipo y número candidato con Fakes.ini; 61 equivalencias candidatas exactas.
- [BLJM60224EEDIT.BIN](BLJM60224EEDIT.BIN): archivo binario de origen.

## Validación

- BIN Aoki: 5.632.584 bytes.
- SHA-1 del blob GitHub: `60514e384d59b3bbce003cd0fba1cf61e6aaa274`.
- Inicio de la tabla: `0xFC` (252).
- Tamaño del registro: 220 bytes (`0xDC`).
- Registros físicos procesados: **6.743**.
- IDs únicos en la tabla: **6.743**.
- Primeros registros: 72 ABE; 80 SATO; 135 NAKAZAWA.
- Último registro: 106567 BREVEL.
- Comparación con el antiguo `IDPlayers.ini`: 5.709 IDs coinciden; 1.034 IDs físicos Aoki no tienen entrada en esa tabla antigua; 212 IDs compartidos tienen un nombre diferente.
- Terminador físico: ID cero en `0x16A3C0`, después de 6.743 registros.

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

El antiguo `IDPlayers.ini` no fue sobrescrito. Para análisis de la versión Aoki, usar `IDPlayers_AOKI_FULL.ini` y `Players_AOKI_FULL_6743.csv`.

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


## Actualización de integridad: tabla física completa de 6.743 registros

La comparación binaria directa de `BLJM60224EEDIT.BIN` y `DATA_166Duplicado.BIN` demostró que ambos contienen 6.743 registros de 220 bytes idénticos desde `0xFC` hasta `0x16A3BF`. El terminador ID cero está en `0x16A3C0`.

El CSV histórico tenía 6.678 filas y omitía los últimos 65 registros. Se conservaron por separado y se generaron los archivos completos:

- `Players_AOKI_FULL_6743.csv`: 6.743 filas y 61 columnas.
- `IDPlayers_AOKI_FULL.ini`: 6.743 entradas, IDs únicos y orden estrictamente creciente; primera `72=ABE`, última `106567=BREVEL`.
- `Players_AOKI_EXTRA_65_ROSTER_MAP.csv`: 63 de los 65 IDs adicionales aparecen una vez en las 1.058 posiciones de los 46 equipos; dos no aparecen en esos puestos.

La antigua auditoría de integridad de `IDPlayers_AOKI.ini` (6.678 entradas) sigue describiendo ese archivo histórico, pero ya no debe usarse como índice completo. El índice completo es `IDPlayers_AOKI_FULL.ini`.

Ver [PLAYER10_AOKI_6743_BIN_COMPARISON.md](PLAYER10_AOKI_6743_BIN_COMPARISON.md) para offsets, comparación binaria y estadísticas actualizadas.
- [WE2010_FAKESINI_NUMBER_CROSSCHECK.csv](WE2010_FAKESINI_NUMBER_CROSSCHECK.csv): validación de los 1.058 puestos contra las claves de Fakes.ini; conserva como candidato el significado del byte.
