# Winning Eleven 2010 PS3 — auditoría de equipos y planteles

## Archivo analizado

- Archivo: `DATA_166Duplicado(1).BIN`
- Tamaño: 5.632.584 bytes
- SHA-1: `0d5965efd4d6387e3d2dee6ecb09f7f9b5d212db`
- Modo: solo lectura; no se modificó el BIN.

## 1. Catálogo de equipos: registros de 1.896 bytes

Se verificó una secuencia de registros de equipo con separación exacta de **1.896 bytes (`0x768`)**.

- Primer nombre de equipo usado como ancla: `AUSTRIA`, offset `0x1F9AC2`.
- El nombre principal está seguido por campos de nombres localizados en intervalos de 70 bytes.
- El ID real del equipo se almacena como entero big-endian de 16 bits en los dos bytes inmediatamente anteriores al nombre principal.
- Se localizaron 46 equipos de `Fakes.ini` y, para cada uno, el nombre del registro coincide con el ID de `IDTeams.ini`.

Ejemplos:

| Equipo | ID de IDTeams.ini | Offset del nombre |
|---|---:|---:|
| AUSTRIA | 21 | `0x1F9AC2` |
| BOSNIA AND HERZEGOVINA | 1170 | `0x1FA992` |
| MONTENEGRO | 1551 | `0x201142` |
| SERBIA | 1550 | `0x2053EA` |
| SLOVAKIA | 20 | `0x205B52` |

Los nombres localizados observados para Austria aparecen en `+0`, `+70`, `+140`, `+210`, `+280`, `+350`, `+420` y otros offsets posteriores. No se asignan nombres de idioma a todos los campos sin validación adicional.

## 2. Plantillas: registros de 164 bytes

Se identificó una segunda estructura, independiente del catálogo de equipos, con registros alineados cada **164 bytes (`0xA4`)**.

Para las 41 selecciones nacionales y equipos clásicos examinados, el layout observado alrededor del ID es:

| Posición relativa al ID | Tamaño | Contenido observado |
|---:|---:|---|
| `-40 .. -33` | 8 | Ceros |
| `-32 .. -10` | 23 | Un byte por cada entrada de jugador; valores compatibles con números de camiseta, interpretación todavía candidata |
| `-9` | 1 | `FF` |
| `-8 .. -1` | 8 | `FF` |
| `+0 .. +1` | 2 | ID de equipo, big-endian |
| `+2 .. +3` | 2 | `00 00` |
| `+4 .. +95` | 92 | 23 IDs de jugador, cada uno de 4 bytes big-endian |
| `+96 .. +123` | 28 | Ceros |

El bloque completo ocupa 164 bytes si se cuenta desde los 40 bytes anteriores al ID hasta los 124 bytes posteriores al ID. Las 5 plantillas `MASTERLEAGUE HIDE` conservan el intervalo de 164 bytes y los 23 IDs, pero el prefijo de 40 bytes tiene una variante distinta; no se fuerza sobre ellas el layout estándar.

## 3. Validación de los 46 planteles de Fakes.ini

- 46 equipos identificados.
- 23 IDs de jugador por equipo.
- **1.058 posiciones** extraídas.
- **1.058/1.058 IDs** enlazados con un registro válido de la tabla de jugadores que comienza en `0xFC`, con registros de 220 bytes.
- El ID de equipo del bloque de plantilla coincide con el ID real localizado en el registro de catálogo de 1.896 bytes y con `IDTeams.ini`.

Esto establece el enlace estructural:

`Fakes.ini (equipo) → IDTeams.ini (ID real) → catálogo de 1.896 B → plantilla de 164 B → ID de jugador → registro de jugador de 220 B`.

El número entre corchetes de cada sección de `Fakes.ini` no se toma automáticamente como ID real de `IDTeams.ini`; la unión se hizo por nombre de equipo y se validó contra el ID binario.

## 4. Ambigüedades resueltas por pertenencia al plantel

La lista de IDs del equipo permite elegir entre candidatos que antes solo coincidían por nombre:

| Equipo / nombre | Candidatos anteriores | ID presente en la plantilla | Posición en el bloque |
|---|---|---:|---:|
| Serbia — Lazovic | 5617 / 40204 | 5617 | 23 |
| Nigeria — Uche | 8374 / 9277 | 9277 | 20 |
| Canadá — Hutchinson | 33962 / 37077 | 33962 | 6 |
| Venezuela — Acosta | 37315 / 38115 / 50172 | Ninguno | Pendiente |

La pertenencia al plantel resuelve los tres primeros casos sin elegir por similitud textual. Venezuela queda pendiente porque ninguno de los tres IDs candidatos aparece entre los 23 IDs de ese bloque.

## 5. Campo de 23 bytes anterior al ID

En las 41 selecciones nacionales y equipos clásicos aparece un campo de 23 bytes, alineado por posición con los 23 IDs que siguen al ID del equipo. En Serbia, por ejemplo, los valores comienzan:

`01 05 04 02 03 0F 06 07 0A 0D 09 0C ...`

Algunos valores coinciden con números de camiseta conocidos y otros equipos contienen valores mayores que 23. Por eso se exportan como `number_byte_candidate`, sin afirmar todavía que el significado esté demostrado para todos los equipos. El CSV conserva el byte original para cada posición.

## 6. Archivos de extracción

- `WE2010_rosters_reconstruidos.csv`: 1.058 posiciones con equipo, IDs y nombres latinos.
- `WE2010_rosters_con_numero.csv`: agrega el byte de número candidato asociado a cada posición.
- `WE2010_team_catalog_1896B.csv`: mapea los equipos al catálogo de 1.896 bytes y al bloque de plantilla de 164 bytes.
- `WE2010_team_blocks_164B.csv`: conserva los bytes crudos de los bloques de 164 bytes.

## 7. Pendiente

1. Confirmar semánticamente el campo de 23 bytes (número de camiseta, orden u otro dato de jugador).
2. Reconstruir la estructura de los cinco bloques `MASTERLEAGUE HIDE` por separado.
3. Identificar los campos restantes del registro de equipo de 1.896 bytes (logos, colores, estadio, cantos y otros), contrastándolos con `Team10`/`TeamByte` de `PES2010Lib.dll`.
4. Resolver Venezuela/Acosta y comprobar si `Fakes.ini` refleja la misma versión de plantilla que este BIN editado.


## 8. Comparación de una segunda variante del catálogo

En la comparación independiente entre `BLJM60224EEDIT.BIN` y el archivo actual `DATA_166Duplicado.BIN` del repositorio se detectaron 286 ocurrencias de un campo de dos bytes dentro de registros espaciados cada 1.896 bytes (`0x768`).

Tomando el nombre de Austria en `0x1F9AC2` como ancla, el campo está en `+0x764` respecto de cada posición de registro examinada. Los valores comparados son:

- Aoki: `F5 80`.
- DATA: `FE 00`.

Las ocurrencias están en los índices 0–282 y 315–317. El campo está localizado estructuralmente, pero **su significado todavía no está identificado**. No se lo debe etiquetar como logo, color, estadio o propiedad específica hasta extraer y contrastar los accesores correspondientes de `Team10`/`TeamByte`.

**Alcance de esta comparación:** corresponde a `DATA_166Duplicado.BIN` con Git blob SHA `97113252a4d00b43ab5a2141ea9f9441a74a02cd`. No se debe mezclar automáticamente con el archivo histórico `DATA_166Duplicado(1).BIN` citado al comienzo de esta auditoría, cuyo Git blob SHA es diferente.

Detalle y distribución de todas las diferencias: [BIN_VARIANT_COMPARISON_AOKI_DATA.md](BIN_VARIANT_COMPARISON_AOKI_DATA.md).
