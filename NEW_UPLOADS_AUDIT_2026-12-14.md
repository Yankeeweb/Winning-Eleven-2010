# Auditoría de archivos nuevos de GitHub — 2026-12-14

Alcance: revisión de los commits de subida `bfeed700ef59068b98c3221082429b40a9025c17` y `e5205084cf65494e16b167936db0d4c95eadcd4a`, además de contraste con la rama `fix/option-file-id-mapping` y el prototipo `dev/we2010ps3`.

Modo: solo lectura. No se modificaron scripts, BIN, ZIP ni archivos del juego. Este documento es el único archivo nuevo de esta auditoría.

## 1. Archivos incorporados

### Commit `bfeed700`
- `DB_ROUTE_HALLAZGOS.md`
- `PRO_EVO_DB_ROUTE_IL.txt`
- `aoki_pc_bridge.py`

### Commit `e5205084`
- `OPTION_FILE_ROUTE.md`
- `temp_PES2010_EDIT.bin`
- `we2010ps3_dev_update.zip`

También se revisó el estado del prototipo C# en `dev/we2010ps3`. El ZIP y el BIN subidos son artefactos binarios: esta pasada no los descomprimió ni validó su contenido interno; las afirmaciones sobre ellos se limitan a lo que describen los documentos.

## 2. Hallazgos importantes de la ruta DB del editor

La evidencia IL de `PRO_EVO_DB_ROUTE_IL.txt`, resumida en `DB_ROUTE_HALLAZGOS.md`, describe dos rutas diferentes:

- **Option File:** abre un único `PES2010_EDIT.bin` y exige exactamente 5.260.168 bytes.
- **Base de datos instalada:** pide la carpeta raíz de PES 2010, comprueba `pes2010.exe` y carga varios archivos `img\\dt0x.img`. La ruta de jugadores pasa por `Read_dt04`, descompresión y `Read_data_players_DB`.

La ruta DB no recibe un `DATA.BIN` suelto. `Read_data_players_DB` extrae un bloque de jugadores de 220 bytes por registro desde el contenedor ya descomprimido. El número de jugadores procede de otra estructura (`Un06` / `Numbers_Players_10DB`), no del propio bloque de jugadores.

**Riesgo de guardado:** `Save_Players_04` vuelve a comprimir y escribe sobre el `dt04.img` existente mediante lectura/escritura. La evidencia disponible no muestra un guardado transaccional ni una copia automática. Por tanto, no se debe probar el guardado de esta ruta sobre una instalación real; primero habría que implementar una salida nueva y preservar el contenedor original.

## 3. Contradicción de tamaño que debe corregirse en la documentación

`OPTION_FILE_ROUTE.md` identifica correctamente:
- `BLJM60176EEDIT.BIN`: 5.259.784 bytes; con prefijo PC de 384 bytes alcanza 5.260.168.
- `BLJM60224EEDIT.BIN` (Aoki): 5.632.584 bytes y 6.743 registros; no cabe en la longitud fija del Option File si se concatena completo con ese prefijo.

Sin embargo, `DB_ROUTE_HALLAZGOS.md` dice que `DATA_166Duplicado.BIN` no cabe, pero que «la variante Aoki sí cuadra exactamente (384 + 5.259.784)». Esa frase contradice las longitudes que el mismo informe y `OPTION_FILE_ROUTE.md` atribuyen a Aoki. La longitud 5.259.784 corresponde a `BLJM60176`, no a `BLJM60224`. Debe corregirse antes de reutilizar esa conclusión.

## 4. Divergencia crítica entre `main` y `fix/option-file-id-mapping`

Los dos archivos llamados `aoki_pc_bridge.py` no son equivalentes.

### Versión de `main`
Blob: `7f85f4e5d9a8ce0e60e364bf39ba95f0e1eb08d4`.

- Exige que `len(PS3) + 384 == 5.260.168`; por tanto solo admite un BIN de 5.259.784 bytes.
- Empareja jugadores por **posición** y exige que el ID de la ranura PC coincida con el ID PS3 de esa misma posición.
- No puede procesar `BLJM60224EEDIT.BIN` Aoki de 5.632.584 bytes / 6.743 registros.
- El nombre «Aoki» del archivo/docstring es engañoso para esta implementación: el ejemplo de uso utiliza `BLJM60176EEDIT.BIN`.

### Versión de `fix/option-file-id-mapping`
Blob: `23e3e1a8ddaac802e9a3dcaea273536de32ecba8`.

- Recorre los registros PS3 hasta el terminador ID cero y permite que el BIN PS3 sea mayor que el Option File final.
- Correlaciona por **ID**, no por posición.
- Busca IDs ya existentes en la plantilla, utiliza ranuras vacías y luego ranuras de jugadores PC ajenos al conjunto PS3.
- Es la implementación coherente con la conversión anterior de 6.743 jugadores a un archivo PC de 5.260.168 bytes.

**Conclusión operativa:** no copiar ni ejecutar la versión de `main` como reemplazo de la versión de `fix/option-file-id-mapping` para Aoki. La diferencia no es cosmética: la primera rechaza el tamaño Aoki y usa otra estrategia de asignación.

## 5. Campo CallName (+112): conversión aún no justificada

Ambas versiones de `aoki_pc_bridge.py` incluyen `112` en `SWAP16`, por lo que invierten los dos bytes de CallName al construir el registro para PC.

Pero la auditoría de campos de Player10 mantiene CallName (+112) como no resuelto/no convertido por falta de evidencia suficiente. Aunque el exportador no devuelve ese campo a PS3, el byte-swap sí afecta lo que el editor muestra. Se debe tratar como hipótesis y no como conversión confirmada hasta una comparación controlada o evidencia directa del formato PS3.

Los campos que el puente devuelve de forma explícita siguen siendo nombres (+4..+111) y HairSlot/FaceSlot (+164..+167). Estadísticas, altura, peso, edad y nacionalidad no deben editarse.

## 6. Ruta Option File: límites de la prueba

`OPTION_FILE_ROUTE.md` documenta el análisis de tamaño, offsets, CRC y una prueba de DLL sobre 6.678 registros de `BLJM60176`. El documento deja correctamente como pendiente abrir el archivo temporal en el editor real.

La ruta de Option File es útil como entorno de inspección, pero no equivale a una integración completa:
- el editor exige longitud fija;
- el archivo temporal conserva las tablas de equipos, formaciones y demás datos de la plantilla PC;
- los campos PS3 no decodificados pueden mostrarse con valores incorrectos;
- guardar desde el editor puede modificar el Option File completo, no solo los jugadores.

La prueba de 6.743 registros Aoki que se ejecutó anteriormente corresponde a la versión por ID de `fix/option-file-id-mapping`, no a la versión secuencial que ahora aparece en `main`.

## 7. Estado del prototipo C# `dev/we2010ps3`

Revisión de `EditBin.cs`, `PlayerRecord.cs`, `PlayerTransferMapper.cs`, pruebas y README:

- `EditBin` reconoce cabecera de 252 bytes y registros de 220 bytes; expone validaciones de tamaño y CRC.
- `ReadPlayers(int count)` exige un conteo externo. No descubre el terminador ID cero, no valida IDs crecientes y no verifica automáticamente tamaño/CRC antes de devolver registros.
- `PlayerRecord` extrae ID big-endian y los tres campos de nombre. Es una lectura conservadora.
- El prototipo no implementa escritura de `EDIT.BIN`, preservación/reemplazo de regiones ni conexión con la interfaz del editor.
- Las pruebas C# son sintéticas; el README declara que no hubo compilación ni prueba con un `EDIT.BIN` real en esa rama.

**Precaución con el mapeador:** `PlayerTransferMapper` permite activar importación de estadísticas y datos físicos. Sus fórmulas proceden de los setters/getters PC de `Player10`, pero las codificaciones PS3 de estadísticas, altura y peso no están confirmadas. Las opciones están desactivadas por defecto, lo cual es correcto; no deben activarse para editar PS3 hasta validarlas con pares controlados de la misma edición.

## 8. Conclusión y próximos pasos

1. Mantener `fix/option-file-id-mapping` como referencia de la conversión Aoki por ID; no sustituirla por la versión de `main`.
2. Corregir en `DB_ROUTE_HALLAZGOS.md` la frase que atribuye 5.259.784 bytes a Aoki.
3. Aclarar que CallName (+112) se byte-swapea solo como experimento visual, no como campo confirmado.
4. Mantener la ruta DB en solo lectura hasta tener un adaptador que escriba a un archivo nuevo y preserve `dt04.img`.
5. Completar el lector C# con conteo dinámico/validación antes de conectar cualquier UI.
6. Descomprimir y revisar `we2010ps3_dev_update.zip` y validar `temp_PES2010_EDIT.bin` por separado antes de considerarlos artefactos probados.

No se cambió ningún código, BIN, ZIP ni archivo del juego durante esta auditoría.
