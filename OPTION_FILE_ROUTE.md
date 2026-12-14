# Ruta Option File: abrir jugadores de PS3 en PRO EVO Editing Studio 2010

## Objetivo

Comprobar si el editor original puede leer los jugadores de un `EDIT.BIN` de PS3 mediante su ruta **File > Open** (Option File de PC), sin modificar el ejecutable. Esta etapa es **solo lectura**: no se escribe ningún BIN de PS3 y no se habilita la edición de nombres, estadísticas, apariencia ni nacionalidad.

## Archivos inspeccionados

| Archivo | Tamaño | SHA-256 |
|---|---|---|
| `PRO EVO Editing Studio 2010.exe` | 16.679.424 | `eddbf61637cfff852cad1f737d54afc138f3c5b3d395b3e88fc2ed53f5db53ef` |
| `PES2010_EDIT.bin` (PC, plantilla) | 5.260.168 | `a472ccbfce175438f1203bec97676dc3c570a8fc5d902c404a70a6ceb2a8b9b7` |
| `BLJM60176EEDIT.BIN` (PS3) | 5.259.784 | `61fbc489bedffc195db5b765b7458d7d08338782badd0ff9b4f0ab210edc2c7a` |
| `BLJM60224EEDIT.BIN` (PS3, Aoki) | 5.632.584 | solo longitud y tabla de IDs leídas |
| `PES2010Lib.dll` | 112.128 | `f87a9bef63f470482c6dfba2e7fb077cab261b5c312fead8e04f476be7a8c9b9` |
| `Players_AOKI.csv`, `IDPlayers.ini` | — | usados como referencia de IDs |

Los hashes de los originales se comprobaron antes y después de cada ejecución: no cambiaron.

## Corrección de identificación de ediciones

El repositorio ya indicaba que la edición **Aoki Samurai no Chousen es `BLJM60224`** (`PLAYER10_APPEARANCE_MODE_AUDIT.md`, `AOKI_PLAYERS_DATABASE.md`). Se comprobó con los datos:

| Archivo | Registros hasta ID 0 | IDs presentes en `IDPlayers.ini` (6.838) | IDs presentes en `Players_AOKI.csv` (6.678) |
|---|---|---|---|
| `BLJM60176EEDIT.BIN` | 6.678 | **6.678 de 6.678** | 5.709 |
| `BLJM60224EEDIT.BIN` | 6.743 | 5.709 | 6.678 (son los 6.678 primeros, en el mismo orden) |

Por tanto `BLJM60176` es la edición base y **no** la Aoki. Que ambas tengan 6.678 jugadores en el sentido de «tabla principal» es una coincidencia numérica: los conjuntos de IDs son distintos. `Players_AOKI.csv` procede de `BLJM60224`. Los registros 6.679 a 6.743 de `BLJM60224` (65 más, con IDs como 106138, 106271) no están en el CSV; su naturaleza no se ha investigado.

## Evidencia: cómo lee y guarda el editor un Option File (IL del ejecutable)

Clasificación: **Confirmado** (leído en IL; ver `research/editor_route/PRO_EVO_DB_ROUTE_IL.txt`).

- `OpenFile` pide `PES2010_EDIT.bin`; `ChargerOF1` exige exactamente **5.260.168 bytes**.
- `Read_data_players_OF`: tabla de jugadores en el byte **416** del archivo, `Players_Data` de 1.795.200 bytes (8.160 registros de 220), bloque de números de plantel en 1.795.616 (52.644 bytes).
- `SaveToolStripMenuItem_Click` y `SaveAsToolStripMenuItem_Click` escriben todo el buffer con `WriteAllBytes` y llaman a `make_crc`.
- `make_crc`: CRC32 **desde el byte 384**, con los bytes 8 a 11 de esa porción a cero, guardado en little-endian en el byte 392.

## Hallazgos de formato (ejecutados sobre los archivos del repo)

Clasificación: **Confirmado** salvo indicación.

1. `PES2010_EDIT.bin` = **prefijo de 384 bytes + cuerpo de 5.259.784 bytes**, la misma longitud que `BLJM60176EEDIT.BIN`.
2. Ambos cuerpos empiezan por `01 00 0f 01`, guardan `longitud − 32` en `+4` y un CRC32 IEEE (bytes 8 a 11 a cero) en `+8`: little-endian en PC y big-endian en PS3. La coincidencia con el CRC almacenado se comprobó en los dos.
3. La tabla de jugadores empieza en el byte `0xFC` del cuerpo en ambos. PC tiene además un registro 0 (ID 0) en el byte 32 del cuerpo.
4. Los 6.678 jugadores de `BLJM60176` ocupan las ranuras 1 a 6.678 de PC con **los mismos IDs, en el mismo orden**. PC tiene 8.159 jugadores (ranuras 1 a 8.159).
5. Los bytes `+4` a `+111` (nombres japonés, latino y de camiseta) son idénticos en ambos formatos: 6.678 de 6.678.
6. Al comparar los mismos jugadores, estadísticas, altura, peso, edad, nacionalidad y otros campos **no coinciden** entre PC y PS3 y las diferencias no son solo de orden de bytes: se ven factores 2, 4 y 8 (por ejemplo, altura PS3 = 4 × valor de PC en los pares más frecuentes). Esto es compatible con empaquetado de bits distinto, pero es **Hipótesis**.

## Adaptador de solo lectura

`WE2010PS3/tools/ps3_option_file_bridge.py` (Python 3, sin dependencias).

```
python ps3_option_file_bridge.py build  --ps3 BLJM60176EEDIT.BIN --template PES2010_EDIT.bin --out temp_PES2010_EDIT.bin
python ps3_option_file_bridge.py verify --ps3 BLJM60176EEDIT.BIN --template PES2010_EDIT.bin --pc temp_PES2010_EDIT.bin --ini IDPlayers.ini
```

Qué hace: copia la plantilla de PC (prefijo de 384 bytes y todas las tablas que no son de jugadores), sustituye las ranuras 1 a N por los registros de PS3 convertidos y recalcula el CRC32 little-endian. No hay camino de vuelta hacia PS3. Se niega a sobrescribir archivos y comprueba los SHA-256 de las entradas antes y después.

### Conversiones de orden de bytes aplicadas

Solo se invierten los campos confirmados como big-endian en PS3. Todo lo demás se copia sin tocar.

| Offset del registro | Tamaño | Campo | Estado de la evidencia |
|---|---|---|---|
| +0 | 4 | ID | Confirmado (6.678 de 6.678 coinciden con el archivo de PC; `PlayedID`, `FirstID` y `FakeID` de la DLL son correctos solo tras convertir) |
| +164 | 2 | HairSlot | Confirmado: tras convertir, el getter de la DLL devuelve `u16 & 0x7FF` en 6.678 de 6.678 registros |
| +166 | 2 | FaceSlot | Confirmado, igual que el anterior |

Campos de 16 bits de `Player10` **no convertidos** por falta de evidencia: `CallName` (+112) y `Nationality` (+216). La conversión es biyectiva y se verifica: en los 6.678 registros la inversa reproduce el original byte a byte, y los únicos bytes que cambian son 0 a 3 y 164 a 167.

### Verificaciones ejecutadas (`verify`, BLJM60176)

- BIN válido: cabecera, tamaño y CRC32 big-endian; 6.678 jugadores hasta el ID 0.
- Archivo temporal: 5.260.168 bytes, cabecera y CRC32 little-endian válidos (réplica de las comprobaciones de `ChargerOF1` y `make_crc`).
- Prefijo de 384 bytes idéntico a la plantilla; fuera de los 6.678 registros solo cambia el CRC.
- IDs convertidos y bytes de nombres: 6.678 de 6.678.
- Casos negativos: se rechazan un CRC alterado, un ID distinto del de la plantilla, una variante de otro tamaño (`DATA_166Duplicado.BIN` y `BLJM60224`) y una salida existente.
- Pruebas: `WE2010PS3/tools/test_ps3_option_file_bridge.py`, 9 pruebas correctas (8 sintéticas y 1 con archivos reales).

## Contraste con los getters de `PES2010Lib.Player10`

`tools/player10_probe/run_probe.py` carga la DLL real con Mono, asigna cada registro convertido a `playerData` y lee las 158 propiedades. Resumen completo: `research/editor_route/player10_probe_summary.csv`.

| Resultado | Propiedades | Estado |
|---|---|---|
| Correctas tras convertir el orden de bytes | `PlayedID`, `FirstID`, `FakeID` (coinciden con PC); `PlayerName` = nombre latino y `ShirtName` = nombre de camiseta, 6.678 de 6.678 | Confirmado |
| HairSlot y FaceSlot | tras convertir, el getter devuelve el `u16` con la máscara `0x7FF` en 6.678 de 6.678 registros (sin la máscara solo coincidiría en 1.594 y 5.760) | Confirmado |
| Coinciden con PC sin transformar | `FreeKickStyle` (coincidencia 0,90); `ActiveCallname` y `Spacing` son casi constantes | Identificado (la comparación se hace contra otra base de datos) |
| Valores fuera de rango con las reglas de PC | edad 23 a 247; altura 144 a 304; estadísticas −28 a 98; nacionalidad hasta 6.308 | Confirmado: las reglas de la DLL de PC no sirven tal cual en PS3 |
| Rotaciones de bits que mejoran la coincidencia | estadísticas y peso: rotar a la derecha 1 bit (rangos 15 a 99 y 52 a 108); altura: 2 bits (157 a 203); color de piel: 3 bits (1 a 6); reputación: 5 bits (0 a 7) | **Hipótesis**: correlación con la base de PC de 0,4 a 0,5 y rangos plausibles; no probado |
| Sin conclusión | `CallName`, `Nationality`, `Age`, `Boot`, bytes B1xx y las propiedades de posición | Desconocido |
| Fallan en la DLL | `DropKickStyle`, `Activation`, `ActivationDefault`, `Offset115`: `FileNotFoundException` también con registros de PC | Pendiente: la DLL necesita un archivo que no se localizó |

Advertencias: la comparación contra PC usa otra base de datos, de modo que la correlación baja no refuta una transformación. Las rotaciones de la tabla provienen de probar transformaciones de bits sobre todos los bytes +112 a +219 y quedarse con la de mejor correlación; son pistas para el siguiente experimento, no conversiones. `FaceMode` se ejecuta (6.323 `Default`, 174 `Scan`, 162 `Build`, 19 `Special`) pero depende de los bytes 163 y 215, cuya decodificación en PS3 no está resuelta.

## Criterios de la etapa

| Criterio | Estado |
|---|---|
| El archivo temporal pasa las validaciones del editor | **Parcial**: se replicaron la longitud, la cabecera y el CRC que comprueban `ChargerOF1` y `make_crc`. Falta abrirlo en el editor real (Windows). |
| Ubicación y formato de la tabla | Cumplido |
| Los 6.678 jugadores se pueden leer | Cumplido con la DLL (identidad, nombres, apariencia enmascarada); el resto de campos no se interpreta bien |
| IDs coinciden con la base Aoki | **No aplica a `BLJM60176`**: sus IDs coinciden con `IDPlayers.ini` (6.678 de 6.678), no con la base Aoki (5.709) |
| Getters coherentes | Solo los campos de identidad; el resto requiere decodificar el empaquetado de bits |
| Endianness documentada | Cumplido (tabla de arriba) |
| Originales intactos | Cumplido (SHA-256 antes y después) |

## Limitaciones

- No se abrió el editor: no hay Windows en el entorno de análisis. La apertura real es el siguiente paso.
- Solo se probó `BLJM60176EEDIT.BIN`. `DATA_166Duplicado.BIN` y `BLJM60224EEDIT.BIN` (Aoki) miden 5.632.584 bytes y con el prefijo de 384 bytes superan en 372.800 bytes los 5.260.168 que exige `ChargerOF1`.
- Las demás tablas del archivo temporal (equipos, formaciones, números) son las de PC, no las de PS3.

## Próximo paso

1. Abrir `temp_PES2010_EDIT.bin` con el editor en Windows (solo abrir y mirar la lista de jugadores; **no guardar**) y registrar si carga, cuántos jugadores muestra y si falla alguna pestaña.
2. Para la edición Aoki (`BLJM60224`): como el editor solo mira el tamaño total y la tabla de jugadores, se puede construir el mismo archivo temporal con la plantilla de PC y los registros Aoki, sin exigir que los IDs coincidan con las ranuras de la plantilla. Hay que decidir antes qué hacer con los 65 registros posteriores a los 6.678 del CSV.
3. Experimentos controlados (un campo cambiado cada vez) para convertir las hipótesis de rotación de bits en reglas.
