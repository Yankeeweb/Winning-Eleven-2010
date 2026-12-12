# Auditoría comparativa: tabla física de jugadores Aoki y DATA_166Duplicado

## Resultado principal

La tabla física de jugadores de **ambos BIN** contiene **6.743 registros de 220 bytes**, no 6.678. El CSV histórico `Players_AOKI.csv` contiene solamente los primeros 6.678; omite los últimos 65 registros, que ya están presentes en los dos BIN originales.

La comparación binaria directa demuestra que los **6.743 registros completos son idénticos byte por byte** entre `BLJM60224EEDIT.BIN` y `DATA_166Duplicado.BIN`. Por tanto, la diferencia de 65 no es una diferencia entre las dos versiones: es una omisión del CSV derivado.

## 1. Archivos y huellas

| Archivo | Tamaño | SHA/blob Git |
|---|---:|---|
| `BLJM60224EEDIT.BIN` | 5.632.584 bytes | `60514e384d59b3bbce003cd0fba1cf61e6aaa274` |
| `DATA_166Duplicado.BIN` | 5.632.584 bytes | `97113252a4d00b43ab5a2141ea9f9441a74a02cd` |
| `Players_AOKI.csv` | 3.871.928 bytes | `fe468987326d971eb4ca185fd08135aaa3a6d4df` |
| `IDPlayers.ini` | 108.071 bytes | `5e12f1cae1afce075b9f5d2816cf0c4becb8c641` |
| `Faces.txt` | — | `0656abcb4080a7094f737bcb346f6286c2cf8593` |

## 2. Límites exactos de la tabla

- Inicio: `0xFC` (252 decimal).
- Stride: `0xDC` = 220 bytes.
- Registros con ID distinto de cero: **6.743**.
- Primer registro: índice 0, ID 72, offset `0xFC` (ABE).
- Último registro: índice 6.742, ID 106567, offset `0x16A2E4` (BREVEL).
- Terminador: ID cero en `0x16A3C0`.
- Fin de los registros: `0x16A3C0` (exclusivo).

Cálculo:

`0xFC + 6.743 × 220 = 0x16A3C0`

Los IDs son estrictamente crecientes en los 6.743 registros. El terminador está inmediatamente después del último.

## 3. Comparación byte por byte entre los dos BIN

La región completa de jugadores `[0xFC, 0x16A3C0)` tiene **cero bytes diferentes** entre ambos archivos. Esto incluye identidad, nombres, camiseta, estadísticas, slots, apariencia y todos los bytes opacos.

También son idénticas estas regiones ya delimitadas:

| Región | Intervalo | Diferencias |
|---|---|---:|
| Tabla completa de jugadores | `0xFC–0x16A3BF` | **0** |
| Referencias de jugadores en planteles | 166 bytes modificados | 166 |
| Campo de 2 bytes en catálogo de equipos | 286 pares modificados | 572 |
| Bloque final 30 × 140 bytes | `0x55E1E0–0x55F247` | **0** |

Los archivos difieren en la cabecera y en dos estructuras ya delimitadas dentro del área intermedia:

- `0x08–0x0B`: CRC32 distinto.
- **166 bytes** en referencias de jugadores de las plantillas: en cada caso cambia el segundo byte de un ID big-endian, de `01` en Aoki a `00` en DATA.
- **572 bytes** en el catálogo de equipos: 286 ocurrencias de un campo de dos bytes, de `F5 80` en Aoki a `FE 00` en DATA.
- El resto de los bytes comparados fuera de esas estructuras es idéntico.

Distribución de las 738 diferencias intermedias:

| Cambio DATA → BLJM | Cantidad |
|---|---:|
| `00 → 01` (referencias de plantel) | 166 |
| `FE → F5` (byte 1 del campo de catálogo) | 286 |
| `00 → 80` (byte 2 del campo de catálogo) | 286 |
| **Total** | **738** |

Las 286 ocurrencias del catálogo están alineadas con un stride de `0x768` (1.896 bytes), en el offset relativo `+0x764` tomando como ancla el nombre de Austria en `0x1F9AC2`. La primera ocurrencia es `0x1FA226`, la última `0x28CDEE`; aparecen en los índices 0–282 y 315–317. Su significado semántico sigue sin identificar.

Las 166 diferencias de plantel están en el segundo byte de IDs big-endian de cuatro bytes. Por ejemplo, Bosnia and Herzegovina, slot 2: Aoki `00 01 9A BA`, DATA `00 00 9A BA`.

No se asigna significado a los cambios más allá de lo demostrado por su ubicación y patrón. Mantener intactos estos campos hasta completar la auditoría específica de equipos.

## 4. Corrección del recuento histórico del CSV

`Players_AOKI.csv` termina en el índice 6.677, ID 105893 (`NOIMEIT`). Sin embargo, el BIN continúa con 65 registros válidos adicionales:

- Primer omitido: índice 6.678, ID 106138 (`KHAMLENKO`), offset `0x166BE4`.
- Último omitido: índice 6.742, ID 106567 (`BREVEL`), offset `0x16A2E4`.
- El registro siguiente, en `0x16A3C0`, tiene ID cero.

Los 65 registros omitidos están exportados con el mismo esquema de columnas que el CSV original en:

- [Players_AOKI_EXTRA_65.csv](Players_AOKI_EXTRA_65.csv)
- [Players_AOKI_FULL_6743.csv](Players_AOKI_FULL_6743.csv)
- [Players_AOKI_EXTRA_65_ROSTER_MAP.csv](Players_AOKI_EXTRA_65_ROSTER_MAP.csv)

El campo `old_IDPlayers_ini_name` queda vacío en esas filas porque ninguno de estos 65 IDs aparece en `IDPlayers.ini`. Esto no explica por sí solo por qué faltaban en el CSV histórico: el INI tampoco contiene todos los IDs de la tabla.

**Importante:** los conteos históricos de 6.678 en los informes de apariencia y slots describen correctamente el CSV disponible en ese momento, pero no la tabla física completa. Deben utilizarse los recuentos actualizados de esta auditoría para el BIN entero.

## 5. Apariencia de los 65 registros adicionales

Se aplicaron las reglas IL ya reconstruidas para `FaceMode`, `HasLinkedFace` y `HasLinkedHair` a los bytes 163 y 215 de los 65 registros adicionales. Estos conteos describen la salida de los getters de `PES2010Lib.dll` al recibir esos bytes; no demuestran que el motor PS3 use las mismas reglas.

| FaceMode | Registros adicionales |
|---|---:|
| Default | 58 |
| Build | 7 |
| Special | 0 |
| Scan | 0 |
| **Total** | **65** |

- `HasLinkedFace = true`: 0.
- `HasLinkedHair = true`: 0.
- Los 65 tienen `FaceSlot >> 5 = 1`.
- Los 65 tienen un índice principal de HairSlot distinto de cero; los valores se conservan individualmente en el CSV suplementario.

Que el índice principal de FaceSlot sea 1 no demuestra por sí solo qué aspecto visual produce el modelo. Tampoco se interpreta el índice de HairSlot mediante `Faces.txt`.

## 6. Recuento actualizado de FaceMode según la DLL de PC (sin validar en el motor PS3)

| FaceMode | CSV histórico (6.678) | 65 omitidos | BIN completo (6.743) |
|---|---:|---:|---:|
| Default | 6.335 | 58 | **6.393** |
| Special | 22 | 0 | **22** |
| Build | 149 | 7 | **156** |
| Scan | 172 | 0 | **172** |
| **Total** | **6.678** | **65** | **6.743** |

Los resultados de los getters de enlace en el BIN completo siguen siendo:

| Getter | True |
|---|---:|
| `HasLinkedFace` | 22 |
| `HasLinkedHair` | 4 |

Los 65 registros nuevos no cambian los conteos de vinculación.

## 7. Recuento actualizado de HairSlot y FaceSlot

La interpretación empírica sigue siendo big-endian para el BIN PS3:

- HairSlot: `+164..+165`.
- FaceSlot: `+166..+167`.
- Índice principal candidato: `slot >> 5`.
- Cinco bits inferiores: `slot & 0x1F`.

| Métrica | FaceSlot | HairSlot |
|---|---:|---:|
| Índice principal 1 | 5.741 | 467 |
| Índices principales distintos de 1 | 1.002 | 6.276 |
| Índices distintos usados | 1.003 | 1.094 |
| Rango | 1–1.483 | 1–1.483 |

Relación entre ambos slots:

| Comparación | Registros |
|---|---:|
| Mismo índice principal | 1.469 |
| Slot completo idéntico | 1.124 |
| Mismos cinco bits inferiores | 2.036 |

Distribución total de los cinco bits inferiores en los 6.743 registros:

| Valor | FaceSlot | HairSlot |
|---:|---:|---:|
| 0 | 3.006 | 2.230 |
| 1 | 436 | 725 |
| 2 | 409 | 421 |
| 3 | 504 | 471 |
| 4 | 275 | 118 |
| 5 | 45 | 33 |
| 6 | 20 | 10 |
| 7 | 12 | 6 |
| 25 | 56 | 55 |
| 26 | 36 | 72 |
| 27 | 152 | 289 |
| 28 | 180 | 257 |
| 29 | 523 | 643 |
| 30 | 683 | 892 |
| 31 | 406 | 521 |

Los valores 8–24 no aparecen en los cinco bits inferiores de ninguno de los dos slots. Su significado sigue pendiente.

## 8. Relación con IDPlayers.ini

`IDPlayers.ini` contiene 6.838 entradas numéricas. De los 6.743 IDs físicos de la tabla, 5.709 tienen una entrada con el mismo ID en el INI; 1.034 no la tienen.

Los 65 registros adicionales están todos fuera de `IDPlayers.ini`. No se debe utilizar el INI como criterio único para contar registros ni para delimitar el final de la tabla.

## 9. Consecuencias para el proyecto

1. El lector binario debe detectar el final por el ID cero, no fijar 6.678 como cantidad.
2. `Players_AOKI.csv` es una exportación parcial de la tabla física. El CSV suplementario completa los 65 registros omitidos sin alterar el original.
3. Las estadísticas de apariencia que antes se calcularon sobre 6.678 registros deben etiquetarse como subconjunto; el recuento actualizado de 6.743 es el válido para el BIN completo.
4. No se deben interpretar los 738 bytes diferentes de la región intermedia hasta identificar su estructura.
5. Los dos BIN son una referencia excelente para comparar cambios: la tabla completa de jugadores y las regiones de equipos/plantillas delimitadas son idénticas.

## Fuentes del repositorio

- [BLJM60224EEDIT.BIN](BLJM60224EEDIT.BIN)
- [DATA_166Duplicado.BIN](DATA_166Duplicado.BIN)
- [Players_AOKI.csv](Players_AOKI.csv)
- [Players_AOKI_EXTRA_65.csv](Players_AOKI_EXTRA_65.csv)
- [IDPlayers.ini](IDPlayers.ini)
- [PLAYER10_FACEMODE_RECONSTRUCTION.md](PLAYER10_FACEMODE_RECONSTRUCTION.md)
- [PLAYER10_SLOT_DISTRIBUTION_AOKI.md](PLAYER10_SLOT_DISTRIBUTION_AOKI.md)

**Método:** lectura binaria y comparación de solo lectura. No se modificaron los BIN originales.


## 10. Cruce de los 65 registros con las plantillas

Se cruzaron los 65 IDs suplementarios con las 1.058 posiciones de `WE2010_rosters_con_numero.csv`, que representa los 46 equipos auditados.

- **63/65** IDs aparecen en una posición de plantilla.
- Las 63 coincidencias corresponden a **63 IDs únicos**; no hay duplicados entre esas coincidencias.
- Están distribuidas en **24 equipos**.
- Dos registros no aparecen en los 1.058 puestos: `KHAMLENKO` (106138) y `RAVSKYI` (106374). Se mantienen sin equipo asignado en el cruce.
- La búsqueda de sus IDs big-endian de cuatro bytes en todo `DATA_166Duplicado.BIN` encontró únicamente el ID propio de cada registro (`0x166BE4` y `0x169524`, respectivamente); no hay otra referencia exacta de esos IDs en el BIN.

Distribución de las 63 coincidencias:

| Equipo | Jugadores |
|---|---:|
| Bosnia and Herzegovina | 2 |
| Montenegro | 1 |
| Slovakia | 2 |
| Wales | 2 |
| Angola | 4 |
| Mali | 3 |
| Nigeria | 1 |
| Togo | 6 |
| Tunisia | 3 |
| Honduras | 2 |
| Mexico | 1 |
| Trinidad and Tobago | 2 |
| United States | 1 |
| Bahrain | 1 |
| China | 3 |
| Iran | 2 |
| Kuwait | 5 |
| Oman | 4 |
| Syria | 4 |
| Thailand | 5 |
| UAE | 1 |
| Uzbekistan | 6 |
| Classic England | 1 |
| Classic Brazil | 1 |
| **Total** | **63** |

Los dos IDs sin referencia en las plantillas extraídas no deben asignarse por similitud de nombre ni por su posición en el archivo.

Los dos archivos nuevos para trabajar con la base completa son:

- [Players_AOKI_FULL_6743.csv](Players_AOKI_FULL_6743.csv): unión de las 6.678 filas originales y las 65 filas suplementarias; **6.743 jugadores**.
- [IDPlayers_AOKI_FULL.ini](IDPlayers_AOKI_FULL.ini): índice completo de 6.743 IDs únicos, ordenados de menor a mayor.
- [Players_AOKI_EXTRA_65_ROSTER_MAP.csv](Players_AOKI_EXTRA_65_ROSTER_MAP.csv): cada registro adicional con su equipo, posición y `number_byte_candidate`, cuando existe coincidencia.

La columna `number_byte_candidate` se conserva como dato candidato; este cruce no demuestra por sí solo que sea el dorsal definitivo.


## 11. Cruce adicional con Fakes.ini: 61 nombres candidatos

Se compararon los 63 jugadores que sí aparecen en las 1.058 posiciones de plantilla con las claves numéricas de cada sección de `Fakes.ini`, usando el equipo y `number_byte_candidate` como clave compuesta.

Resultado:

- **61/63** coincidencias exactas entre equipo + número candidato y una clave de `Fakes.ini`.
- No se repite ninguna combinación equipo/número entre esas 61 coincidencias.
- Para Bahrain se utilizó la sección escrita como `[BARHAIN]` en `Fakes.ini`; el nombre del equipo en el CSV de plantillas es Bahrain.
- Dos casos tienen un número candidato que no existe entre las claves 1–23 de su sección:
  - Thailand — `KAOZHU`, ID 106327, candidato 30.
  - Kuwait — `ALEDOM`, ID 106465, candidato 25.
- Los otros dos registros sin coincidencia en plantillas siguen siendo `KHAMLENKO` (106138) y `RAVSKYI` (106374).

El cruce produce **61 nombres de jugador de Fakes.ini como candidatos de equivalencia** para los alias de esos registros. Es una evidencia fuerte de que `number_byte_candidate` está relacionado con el número/clave de jugador usado por Fakes.ini, pero no se eleva todavía a confirmación universal: los valores 25 y 30 requieren explicación y el campo sigue documentado como candidato.

Archivo de resultados:

- [Players_AOKI_EXTRA_65_FAKESINI_MAP.csv](Players_AOKI_EXTRA_65_FAKESINI_MAP.csv): los 65 registros, su ID y offset, equipo, posición, número candidato y nombre candidato de Fakes.ini cuando existe coincidencia.


## 12. Validación amplia del campo number_byte_candidate

Para no basarnos solo en los 63 registros adicionales, se compararon los **1.058 puestos** de `WE2010_rosters_con_numero.csv` con las claves numéricas de las 46 secciones de equipo de `Fakes.ini`. Se normalizó el nombre Bahrain al nombre de sección `BARHAIN`.

| Resultado | Puestos |
|---|---:|
| Equipo + número candidato coincide con una clave de Fakes.ini | **894** |
| La sección existe, pero el número candidato no es una clave | 164 |
| De esos casos: cinco bloques `MASTER LEAGUE HIDE`, 23 puestos cada uno, con candidato 0 | 115 |
| De esos casos: otras selecciones con candidato 24 o superior, fuera de sus claves | 49 |
| Secciones sin correspondencia tras normalizar nombres | **0** |
| **Total** | **1.058** |

Los cinco bloques `MASTER LEAGUE HIDE 1–5` sí tienen secciones en `Fakes.ini` (escritas como `MASTERLEAGUE HIDE1–5`) y cada sección contiene 32 nombres. Sin embargo, los 23 puestos extraídos de cada bloque tienen `number_byte_candidate = 0`, que no coincide con ninguna clave de jugador. Los otros 49 casos pertenecen a selecciones con una sección válida, pero sus candidatos son mayores que 23 y no aparecen como claves de esa sección. Bahrain se normalizó contra la sección escrita `BARHAIN`.

Entre las 894 coincidencias no se repite ninguna combinación equipo/número. Esto aporta evidencia amplia de que el campo de 23 bytes está relacionado con la clave numérica/número de jugador usado por `Fakes.ini`. Sin embargo, los 164 casos sin coincidencia impiden declarar que sea un número de camiseta universalmente confirmado. Se conserva el nombre `number_byte_candidate`.

Archivo completo de contraste:

- [WE2010_FAKESINI_NUMBER_CROSSCHECK.csv](WE2010_FAKESINI_NUMBER_CROSSCHECK.csv): los 1.058 puestos, clave candidata y nombre de Fakes.ini cuando coincide.


### Advertencia de compatibilidad PS3

El proyecto `we2010ps3` mantiene los bytes 163 y 215 como datos crudos y no los escribe. La documentación actual del módulo advierte que las reglas de la DLL de PC no están validadas como equivalentes al comportamiento del juego PS3. Por tanto:

- Los recuentos de FaceMode/HasLinkedFace/HasLinkedHair de esta auditoría son **clasificaciones según los getters de la DLL de PC**.
- La reconstrucción de IL demuestra qué calcula esa biblioteca, no qué interpreta necesariamente el motor PS3.
- No usar estos resultados para modificar los bytes 163/215 del BIN hasta completar una comparación controlada contra el juego o una fuente PS3 específica.
