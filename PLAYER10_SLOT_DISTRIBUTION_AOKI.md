# Distribución de HairSlot y FaceSlot en Players_AOKI.csv

## Alcance y método

Análisis estadístico de los 6.678 registros de `Players_AOKI.csv`, derivado de `BLJM60224EEDIT.BIN`. No se modificaron el CSV ni el BIN.

Se interpretaron los dos bytes de cada slot como una palabra big-endian para el análisis del BIN PS3:

- HairSlot: offsets relativos `+164..+165`.
- FaceSlot: offsets relativos `+166..+167`.
- Índice principal candidato: `slot >> 5`.
- Cinco bits inferiores: `slot & 0x1F`.

Esta interpretación se usa porque el índice principal correlaciona con las entradas de `Faces.txt`. No debe confundirse con el comportamiento little-endian que aparece en algunos accesores de la DLL PC: esa diferencia de representación sigue siendo una precaución importante.

## 1. FaceSlot: índice principal

Resultados para 6.678 jugadores:

| Métrica | Resultado |
|---|---:|
| Índice principal 1 | 5.676 registros |
| Índices principales distintos de 1 | 1.002 registros |
| Índices distintos utilizados | 1.003 |
| Rango de índices utilizados | 1–1.483 |
| Entradas en `Faces.txt` | 1.500 |
| Huecos dentro del rango 1–1.483 | 480 |

Cada uno de los 1.002 registros con índice distinto de 1 utiliza un índice único: no se encontraron índices no-1 repetidos entre esos registros.

La correlación observada con `Faces.txt` es **1-based**: el valor `slot >> 5` coincide directamente con el número de línea del archivo contado desde 1. No se debe sumar ni restar 1. Ejemplos:

| Jugador | FaceSlot crudo | Índice (`>> 5`) | Entrada de `Faces.txt` |
|---|---:|---:|---|
| ABE | `4A20` | 593 | ABE (línea 593) |
| SATO | `4D60` | 619 | Sato (línea 619) |
| NAKAZAWA | `4CA0` | 613 | NAKAZAWA (línea 613) |
| NAKAMURA | `4C40` | 610 | NAKAMURA (línea 610) |

**Corrección de la versión anterior:** la afirmación de indexación desde cero era incorrecta. La comprobación directa de `Faces.txt` confirma que `slot >> 5 = 593` apunta a la línea 593 (`ABE`), no a la línea 594 (`Alex Santos`).

**Límite:** la coincidencia de índice no demuestra que el modelo visible del jugador sea la persona escrita en esa línea. Solo demuestra la correspondencia numérica con la tabla de nombres.

## 2. FaceSlot: distribución de los cinco bits inferiores

| Valor `slot & 0x1F` | Índice principal 1 | Otros índices |
|---:|---:|---:|
| 0 | 2.217 | 781 |
| 1 | 397 | 26 |
| 2 | 388 | 15 |
| 3 | 476 | 20 |
| 4 | 241 | 34 |
| 5 | 44 | 1 |
| 6 | 17 | 3 |
| 7 | 11 | 1 |
| 25 | 52 | 4 |
| 26 | 30 | 6 |
| 27 | 131 | 21 |
| 28 | 159 | 21 |
| 29 | 484 | 27 |
| 30 | 640 | 33 |
| 31 | 389 | 9 |

Los cinco bits inferiores tienen distribuciones distintas según el índice principal. No se ha demostrado que representen color, textura, geometría o un estado de enlace.

## 3. HairSlot: índice principal

| Métrica | Resultado |
|---|---:|
| Índice principal 1 | 467 registros |
| Otros índices principales | 6.211 registros |
| Índices distintos utilizados | 1.093 |
| Rango de índices utilizados | 1–1.483 |

Distribución de los cinco bits inferiores:

| Valor `slot & 0x1F` | Índice principal 1 | Otros índices |
|---:|---:|---:|
| 0 | 425 | 1.794 |
| 1 | 8 | 712 |
| 2 | 2 | 410 |
| 3 | 4 | 459 |
| 4 | 2 | 116 |
| 5 | 3 | 30 |
| 6 | 0 | 10 |
| 7 | 0 | 6 |
| 25 | 0 | 55 |
| 26 | 0 | 72 |
| 27 | 1 | 288 |
| 28 | 1 | 256 |
| 29 | 5 | 625 |
| 30 | 7 | 876 |
| 31 | 9 | 502 |

No se asigna a HairSlot la tabla `Faces.txt`: esa correlación fue comprobada para FaceSlot, no para pelo.

## 4. Relación entre ambos slots

| Comparación | Registros |
|---|---:|
| Mismo índice principal (`slot >> 5`) | 1.469 |
| Slot completo idéntico | 1.124 |
| Mismos cinco bits inferiores | 2.030 |

La igualdad de slots no es universal. No conviene copiar HairSlot sobre FaceSlot o viceversa como regla general.

## 5. Precauciones para un editor

1. Leer los dos bytes crudos y conservarlos antes de cualquier interpretación.
2. Para reproducir la correlación PS3 observada, leer el valor como big-endian.
3. No asumir que el orden little-endian usado por un accesor de la DLL PC es directamente aplicable al BIN PS3.
4. No modificar los cinco bits inferiores sin conocer su significado.
5. No inferir el aspecto visual solo por el nombre de `Faces.txt`.
6. Validar los cambios en el juego o mediante una herramienta que renderice el modelo antes de declarar descifrado el campo.

## 6. Estado

- Conteos de HairSlot y FaceSlot: **medidos sobre los 6.678 registros**.
- Correlación `FaceSlot >> 5` con `Faces.txt`: **confirmada como correspondencia de índice**.
- Unicidad de los 1.002 índices FaceSlot no-1: **confirmada en esta base**.
- Significado de los cinco bits inferiores: **pendiente**.
- Correlación de HairSlot con una tabla de nombres de pelo: **no investigada/pendiente**.
- Interpretación visual de los slots: **pendiente de validación en el juego**.

## Fuentes

- `Players_AOKI.csv`
- `Faces.txt`
- `PLAYER10_FACEMODE_RECONSTRUCTION.md`
- `PLAYER10_RECORD_FORMAT.md`


## 7. Actualización: distribución sobre los 6.743 registros físicos

Los resultados originales de las secciones anteriores se calcularon sobre las 6.678 filas del CSV. La comparación directa de los dos BIN confirmó 6.743 registros físicos de 220 bytes, por lo que el CSV omitía los últimos 65. La distribución completa queda así:

| Métrica | FaceSlot | HairSlot |
|---|---:|---:|
| Índice principal 1 | 5.741 | 467 |
| Índices principales distintos de 1 | 1.002 | 6.276 |
| Índices distintos usados | 1.003 | 1.094 |
| Rango de índices | 1–1.483 | 1–1.483 |

Relación entre slots sobre los 6.743 registros:

| Comparación | Registros |
|---|---:|
| Mismo índice principal (`>> 5`) | 1.469 |
| Slot completo idéntico | 1.124 |
| Mismos cinco bits inferiores | 2.036 |

Distribución total de `slot & 0x1F`:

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

Los 65 registros adicionales tienen todos `FaceSlot >> 5 = 1`; sus cinco bits inferiores se conservan en el CSV suplementario. La interpretación visual de esos códigos sigue pendiente.

Ver [PLAYER10_AOKI_6743_BIN_COMPARISON.md](PLAYER10_AOKI_6743_BIN_COMPARISON.md) para los límites exactos de tabla, comparación binaria y lista de registros adicionales.


## 8. Nueva observación: los cinco bits inferiores forman un rango compatible con entero signed de 5 bits

Al revisar los 6.743 registros físicos, aparece una regularidad adicional:

- Los únicos valores observados en `slot & 0x1F` son **0–7 y 25–31**.
- No aparece ningún valor entre 8 y 24.
- Si se interpreta el campo como entero signed de 5 bits, usando `v >= 16 ? v - 32 : v`, los valores se convierten exactamente en el rango **−7 a +7**.

Ejemplos de esa conversión:

| Cinco bits | Decimal sin signo | Candidato signed |
|---|---:|---:|
| `00000` | 0 | 0 |
| `00111` | 7 | +7 |
| `11001` | 25 | −7 |
| `11111` | 31 | −1 |

Distribución transformada sobre los 6.743 registros:

| Valor signed | FaceSlot | HairSlot |
|---:|---:|---:|
| −7 | 56 | 55 |
| −6 | 36 | 72 |
| −5 | 152 | 289 |
| −4 | 180 | 257 |
| −3 | 523 | 643 |
| −2 | 683 | 892 |
| −1 | 406 | 521 |
| 0 | 3.006 | 2.230 |
| +1 | 436 | 725 |
| +2 | 409 | 421 |
| +3 | 504 | 471 |
| +4 | 275 | 118 |
| +5 | 45 | 33 |
| +6 | 20 | 10 |
| +7 | 12 | 6 |

**Hipótesis estructural, no semántica:** los cinco bits inferiores podrían ser un pequeño desplazamiento firmado o un código de variación acotado, independiente del índice principal `slot >> 5`. No hay evidencia suficiente para llamarlo desplazamiento geométrico, color, barba, bigote ni tipo de modelo.

Comprobaciones que limitan la interpretación:

- Los valores aparecen en varios `FaceMode`; no hay correspondencia uno-a-uno entre el subcampo y Default/Build/Scan/Special.
- `HasLinkedFace` true aparece en 22 registros y `HasLinkedHair` true en 4; sus valores inferiores no forman un único código común.
- Los 65 registros adicionales tienen `FaceSlot >> 5 = 1`, pero presentan varios valores inferiores distintos. Por tanto, el subcampo no es simplemente otro nombre del índice principal.

Para un editor, la regla segura sigue siendo conservar los dos bytes crudos. Esta lectura signed es una vía de investigación para pruebas controladas, no una transformación que deba aplicarse al guardar.
