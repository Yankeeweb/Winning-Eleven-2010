# Comparación binaria: BLJM60224EEDIT.BIN vs DATA_166Duplicado.BIN

## Estado

**Comparación byte a byte completada en modo de solo lectura.** Se descargaron los dos archivos desde el repositorio, se decodificaron sus contenidos Base64 en memoria y se compararon los 5.632.584 bytes de cada uno. No se modificó ningún BIN.

## 1. Archivos comparados

| Archivo | Tamaño | Git blob SHA |
|---|---:|---|
| `BLJM60224EEDIT.BIN` | 5.632.584 | `60514e384d59b3bbce003cd0fba1cf61e6aaa274` |
| `DATA_166Duplicado.BIN` | 5.632.584 | `97113252a4d00b43ab5a2141ea9f9441a74a02cd` |

Ambos archivos conservan el mismo valor de tamaño declarado en cabecera: `0x0055F228` (5.632.552 = tamaño real menos 32).

Los CRC32 de cabecera son distintos, como corresponde a los cambios binarios:
- Aoki: `C4566C52`.
- DATA: `7E0FE777`.

La auditoría de CRC existente documenta el algoritmo y su validación.

## 2. Tabla principal Player10: identidad binaria total

La tabla física comienza en `0xFC`, contiene **6.743 registros** de 220 bytes y termina en el offset exclusivo `0x16A3C0`. El ID cero aparece inmediatamente después, en ese mismo offset.

| Propiedad | Resultado |
|---|---:|
| Inicio | `0x0000FC` |
| Tamaño de registro | 220 bytes (`0xDC`) |
| Cantidad física | **6.743** |
| Tamaño total | 1.483.460 bytes |
| Final exclusivo | `0x16A3C0` |
| IDs iguales entre archivos | 6.743/6.743 |
| Registros idénticos byte a byte | 6.743/6.743 |
| Diferencias dentro de Player10 | **0** |

Se compararon los 220 bytes de cada registro, no solamente los IDs o los nombres. Los 6.743 registros de jugador son idénticos entre ambas versiones.

**Corrección del recuento anterior:** el CSV histórico `Players_AOKI.csv` contiene 6.678 filas y termina en el índice 6.677. No representa el final físico de la tabla. Los 65 registros siguientes, índices 6.678–6.742, también existen en ambos BIN y son idénticos entre sí. Se exportaron en `Players_AOKI_EXTRA_65.csv`.

**Conclusión:** las diferencias entre estos dos archivos no proceden de ninguno de los 6.743 registros Player10 de la tabla principal. La base Aoki y la base DATA comparten íntegramente la tabla física completa.

## 3. Diferencias fuera de Player10

La comparación global encontró exactamente **742 bytes diferentes**:

| Región / patrón | Bytes distintos |
|---|---:|
| CRC32 de cabecera, `0x08–0x0B` | 4 |
| Referencias de jugadores en planteles | 166 |
| Campo de 2 bytes en registros del catálogo de equipos | 572 |
| **Total** | **742** |

No se detectaron diferencias en el bloque final de 4.200 bytes (`0x55E1E0–0x55F247`). Tampoco se detectaron otras diferencias fuera de los tres grupos de la tabla.

## 4. Planteles: 166 referencias con prefijo distinto

Se contrastaron los 1.058 offsets de `WE2010_rosters_con_numero.csv` con los dos BIN.

Resultados:
- 1.058/1.058 referencias del archivo DATA coinciden con el `player_id` de la fila CSV.
- 892 referencias son idénticas en ambos BIN.
- 166 referencias difieren.
- Las 166 diferencias están en el segundo byte de un ID big-endian de 4 bytes.
- En todos esos casos, Aoki contiene `00 01 xx xx` y DATA contiene `00 00 xx xx`.
- No hay discrepancias entre los 1.058 IDs de DATA y los IDs exportados en el CSV.

Ejemplos:

| Equipo | Slot | Offset del ID | Aoki | DATA / CSV |
|---|---:|---:|---:|---:|
| Bosnia and Herzegovina | 2 | `0x1B65F0` | `0x00019ABA` | `0x00009ABA` (39610) |
| Bosnia and Herzegovina | 4 | `0x1B65F8` | `0x0001825E` | `0x0000825E` (33374) |
| Montenegro | 2 | `0x1B6EE8` | `0x00017EC7` | `0x00007EC7` (32455) |
| Serbia | 1 | `0x1B74A8` | `0x00018683` | `0x00008683` (34435) |

La transformación observada es una diferencia de prefijo/espacio de IDs en las referencias de plantel. **No demuestra que los registros de jugador sean distintos**: de hecho, la tabla Player10 completa es idéntica. Tampoco debe aplicarse una normalización automática a otros archivos sin identificar antes su variante y comprobar los IDs destino.

## 5. Catálogo de equipos: campo de 2 bytes repetido

Se identificaron **286 ocurrencias** de una misma sustitución de dos bytes:

- Aoki: `F5 80`.
- DATA: `FE 00`.

Todas las ocurrencias están alineadas con un paso de `0x768` (1.896 bytes), consistente con el intervalo de registros del catálogo de equipos descrito en `WE2010_EQUIPOS_PLANTELES_AUDIT.md`.

Tomando como ancla el nombre de Austria en `0x1F9AC2`, el campo modificado está en el offset relativo `+0x764) de cada registro:

```
offset = 0x1F9AC2 + (índice × 0x768) + 0x764
```

Distribución de las 286 ocurrencias:
- Índices 0 a 282: 283 registros consecutivos.
- Índices 315, 316 y 317: 3 registros adicionales.
- Índices 283 a 314: no presentan esta sustitución.

Primera ocurrencia: `0x1FA226`.
Última ocurrencia: `0x28CDEE`.

Ejemplo en la primera ocurrencia:

| Archivo | Bytes en `0x1FA226` |
|---|---|
| Aoki | `F5 80` |
| DATA | `FE 00` |

El patrón de offsets y valores está confirmado por comparación binaria. **El significado semántico del campo sigue sin identificar**; no debe etiquetarse como estadio, color, logo u otra propiedad hasta contrastarlo con los accesores de `Team10`/ `TeamByte` de `PES2010Lib.dll`.

## 6. Bloque final y regiones preservadas

- Los últimos 4.200 bytes comienzan en `0x55E1E0`.
- Los dos BIN son idénticos en ese bloque.
- El bloque mantiene los 30 registros de 140 bytes descritos en `RECONSTRUCCIÓN BINARIA.txt`.
- La cabecera solo difiere en el CRC32 `0x08–0x0B`; los otros bytes de cabecera son iguales.

## 7. Interpretación técnica

La comparación separa tres capas:

1. **Player10:** los 6.743 registros físicos son exactamente iguales. El CSV histórico cubría solo 6.678; los 65 omitidos están en `Players_AOKI_EXTRA_65.csv`.
2. **Referencias de plantel:** 166 IDs cambian de `0x0001xxxx` en Aoki a `0x0000xxxx` en DATA; los 1.058 IDs de DATA coinciden con el CSV de planteles.
3. **Catálogo de equipos:** 286 registros presentan una sustitución idéntica de un campo de dos bytes en `+0x764).

Esto sugiere que las dos versiones comparten la base de jugadores, pero no son intercambiables byte por byte en las referencias de plantel y en ese campo del catálogo. La semántica del campo de catálogo y la razón histórica de la diferencia de prefijo de IDs todavía requieren investigación.

## 8. Reproducibilidad y precauciones

La comparación se realizó sobre el contenido binario completo de los dos archivos del repositorio, no sobre sus CSV derivados. Las comprobaciones de planteles se contrastaron además contra las 1.058 filas de `WE2010_rosters_con_numero.csv`.

No:
- se modificó ningún BIN;
- se normalizaron IDs;
- se modificaron nombres o atributos;
- se generó un archivo de salida;
- se realizó ningún commit sobre los BIN originales.

## Fuentes del repositorio

- `BLJM60224EEDIT.BIN`
- `DATA_166Duplicado.BIN`
- `WE2010_rosters_con_numero.csv`
- `WE2010_EQUIPOS_PLANTELES_AUDIT.md`
- `PLAYER10_EDIT_BIN_CRC_AUDIT.md`
- `RECONSTRUCCIÓN BINARIA.txt`



## 9. Corrección posterior: tabla Player10 completa

La comparación directa se amplió al terminador físico de la tabla. El resultado corrige la cantidad de la sección 2: ambos BIN contienen **6.743 registros**, no 6.678. El límite exclusivo es `0x16A3C0`, y allí comienza el ID cero de terminación.

Las 65 filas omitidas del CSV histórico se conservan en [Players_AOKI_EXTRA_65.csv](Players_AOKI_EXTRA_65.csv). La auditoría ampliada, con el recuento completo y las distribuciones de apariencia actualizadas, está en [PLAYER10_AOKI_6743_BIN_COMPARISON.md](PLAYER10_AOKI_6743_BIN_COMPARISON.md).
