# Estado de integración de DATA.BIN con PRO EVO Editing Studio 2010

Fecha de revisión: 2026-12-13

## Objetivo

Determinar cómo abrir y editar el bloque Player10 de un DATA.BIN PS3 usando PRO EVO Editing Studio 2010, sin tratar el archivo completo como una tabla plana ni modificar las regiones que no pertenecen a los jugadores.

## Resultado ejecutivo

**La integración directa con la interfaz original todavía no está implementada.** La investigación permite definir el adaptador binario y descartar dos errores de enfoque, pero no demuestra aún que el método interno `Read_data_players_DB` sea una entrada reutilizable para cargar DATA.BIN.

## Hechos verificados

### 1. Estructura de DATA.BIN

En `DATA_166Duplicado.BIN` y `BLJM60224EEDIT.BIN`:

- Cabecera: 252 bytes (`0xFC`).
- Tabla Player10: comienza en `0xFC`.
- Tamaño de registro: 220 bytes (`0xDC`).
- Cantidad física: 6.743 registros.
- La tabla termina en `0x16A3C0`, donde comienza el registro terminador con ID cero.
- Los bloques posteriores no son registros Player10 y deben conservarse.
- Los dos archivos tienen 5.632.584 bytes; los registros Player10 completos son idénticos, pero existen diferencias fuera de la tabla.

Fuente principal: `BIN_VARIANT_COMPARISON_AOKI_DATA.md`.

### 2. El conteo no debe ser una constante

El conteo histórico 6.678 describe un CSV/tramo anterior, no el final de la tabla física completa de DATA_166Duplicado. El archivo contiene 65 registros adicionales válidos.

La implementación Python `editbin.py` ya recorre registros de 220 bytes desde `0xFC` y se detiene ante ID cero, validando IDs crecientes y campos de texto. Por tanto, esa lógica es una referencia más adecuada que fijar 6.678 o inferir el número de jugadores a partir del tamaño total del archivo.

Fuente: `editbin.py`, `Conciliacion_6678_vs_6743.md` y `BIN_VARIANT_COMPARISON_AOKI_DATA.md`.

### 3. Qué hace hoy el lector C# del proyecto WE2010PS3

En `dev/we2010ps3`, `EditBin.ReadPlayers(int count)`:

- empieza en `0xFC`;
- copia registros de 220 bytes;
- exige que el llamador indique el conteo;
- clona los bytes de origen;
- no escribe el archivo.

La CLI actual solo implementa `inspect`. El mapeador trabaja con un registro en memoria y no conecta el BIN con la interfaz original.

Fuente: `WE2010PS3/WE2010PS3Lib/EditBin.cs`, `Program.cs` y `WE2010PS3/README.md` en `dev/we2010ps3`.

### 4. Qué sabemos del ejecutable original

El ejecutable versionado es `PRO EVO Editing Studio 2010.exe` (SHA-1 de blob documentado: `0c641b1dedd64f0c7d29fbc8199c9a2b748b2ba5`).

La auditoría IL existente demuestra que:

- `Read_data_players_OF` copia registros de 220 bytes desde su argumento `arg.2` a arreglos individuales y asigna esos arreglos directamente a `Player10.playerData`.
- En la ruta examinada no se observa byte-swap antes de esa asignación.
- `Save_Players_OF` y `Save_Players_04` copian registros de 220 bytes, procesan propiedades y los copian de vuelta al buffer.
- El flujo de importación/exportación `.player10` conserva el ID destino y reemplaza los bytes +4..+219 al importar un jugador individual.

La auditoría incluye `Read_data_players_DB` en la lista de métodos examinados, pero **no contiene su cuerpo IL ni documenta su caller, argumentos, origen de datos o relación con el selector de bases**. No se puede concluir todavía que sea un cargador de DATA.BIN ni que acepte directamente el formato PS3.

Fuentes: `PLAYER10_EDITOR_RAW_RECORD_FLOW_AUDIT.md` y `PLAYER10_RECORD_FORMAT.md`.

## Decisión técnica

No pasar el DATA.BIN completo directamente a `Read_data_players_OF`: el archivo empieza con una cabecera y contiene regiones posteriores que no son Player10. Primero se necesita un adaptador que:

1. valide tamaño y CRC de cabecera;
2. recorra la tabla desde `0xFC` hasta el terminador ID cero;
3. valide cantidad, IDs y límites de cada registro;
4. exponga un buffer contiguo con solo los registros Player10 para el editor;
5. mantenga una copia íntegra del DATA.BIN original;
6. al guardar, reemplace únicamente los registros modificados en sus offsets originales;
7. conserve todos los bloques ajenos a Player10;
8. recalcule CRC32 y valide longitud, terminador y diferencias permitidas;
9. escriba siempre a un archivo nuevo.

No deben usarse los setters HairSlot/FaceSlot de la DLL de PC para escribir índices físicos PS3 hasta resolver la discrepancia de codificación ya documentada. Los bytes desconocidos deben conservarse.

## Próxima inspección necesaria antes de conectar la interfaz

La tarea pendiente no es volver a analizar los registros, sino recuperar el cuerpo IL completo de:

- `Read_data_players_DB`;
- el método que lo llama;
- el handler del selector de bases/archivos;
- el camino inverso de guardado para esa misma base.

Hay que responder con evidencia concreta:

- ¿Qué archivo abre realmente la opción DB?
- ¿Qué cabecera/offset espera?
- ¿Qué buffer entrega a `Read_data_players_DB`?
- ¿El método recibe registros de 220 bytes, un bloque con cabecera o una estructura intermedia?
- ¿Qué método guarda y qué regiones escribe?
- ¿Puede añadirse un perfil DATA.BIN sin alterar los perfiles existentes?

Hasta responder eso, no se debe modificar el ejecutable original ni afirmar que el selector DB ya soporta DATA.BIN.

## Estado por componente

| Componente | Estado |
|---|---|
| Identificación de la tabla Player10 en DATA.BIN | Confirmada |
| Terminador dinámico por ID cero | Confirmado en la lógica Python y en la muestra |
| Preservación de regiones ajenas a Player10 en el adaptador C# | Pendiente |
| Lectura C# con conteo dinámico | Pendiente |
| Escritura segura del DATA.BIN desde C# | Pendiente |
| Cuerpo IL completo de Read_data_players_DB y caller | Pendiente |
| Reutilización del selector DB del editor original | No demostrada |
| Integración en la grilla de PRO EVO Editing Studio | Pendiente |
| Validación dentro de PS3 | Pendiente |

## Regla anti-repetición

No reabrir la reconstrucción de offsets/220 bytes, el conteo de 6.743 ni la comparación de variantes salvo que aparezca un BIN con hash nuevo o una contradicción reproducible. La siguiente sesión debe comenzar por el IL del método DB y su caller, no por volver a inspeccionar los registros.


## Actualización: herramienta para recuperar el IL pendiente

La rama `dev/we2010ps3` contiene los módulos auxiliares `clr.py` y `il.py`, además del volcado `Player10_il.txt`. Este último corresponde a la clase `PES2010Lib.Player10`; **no contiene el cuerpo de los métodos de la clase `PROEVOEditeur2010.Editeur`** que necesitamos para reconstruir el selector DB.

Se añadió un extractor de solo lectura para obtener esa información directamente del ejecutable original:

- [extract_editor_db_route.py](https://github.com/Yankeeweb/Winning-Eleven-2010/blob/dev/we2010ps3/extract_editor_db_route.py)
- [Instrucciones y alcance](https://github.com/Yankeeweb/Winning-Eleven-2010/blob/dev/we2010ps3/WE2010PS3/docs/EDITOR_DB_ROUTE_IL_EXTRACTION.md)

El script selecciona el EXE local y genera un TXT con los cuerpos IL de `Read_data_players_DB`, `ChargerOF2`, `LireDataPlayer`, las rutas de lectura/guardado conocidas y los métodos que los invocan. No modifica el EXE ni los BIN.

**Estado real:** el extractor ya está versionado; el informe IL del ejecutable todavía no se ha generado en este entorno porque el EXE no está disponible como archivo local ejecutable para esta sesión. Por lo tanto, el comportamiento de `Read_data_players_DB` sigue sin demostrarse. El próximo insumo necesario es `PRO_EVO_DB_ROUTE_IL.txt` generado con el ejecutable cuyo blob SHA es `0c641b1dedd64f0c7d29fbc8199c9a2b748b2ba5`.

La herramienta usa el decodificador IL ligero existente. Los opcodes no reconocidos y los callers indirectos deben revisarse manualmente; no se considera una decompilación completa.
