# Ruta DB de PRO EVO Editing Studio 2010 — hallazgos de IL

Objetivo: saber cómo abre, lee y guarda la base de datos el editor original, para decidir cómo insertar un adaptador de `DATA.BIN` de PS3.
Sugerencia: fusionar esta sección en `DATA_BIN_PROEVO_INTEGRATION_STATUS.md` en lugar de crear un documento nuevo.

## Archivos inspeccionados
- `PRO EVO Editing Studio 2010.exe` (16.679.424 B), SHA-256 `eddbf61637cfff852cad1f737d54afc138f3c5b3d395b3e88fc2ed53f5db53ef`; es el mismo archivo en el ZIP del editor y en la rama `dev/we2010ps3`.
- Del repo (rama `dev/we2010ps3`): `extract_editor_db_route.py`, `clr.py`, `il.py`, `EDIT_BIN_FORMAT.md`, `PLAYER10_*`, y los BIN `PES2010_EDIT.bin` (PC), `BLJM60176EEDIT.BIN` (PS3, 6.678 jugadores) y `DATA_166Duplicado.BIN`.
- Informe generado: `PRO_EVO_DB_ROUTE_IL.txt` (19 métodos). Herramienta propia: `tools/dump_il_dncil.py` (Python puro, `pip install dnfile dncil`), que resuelve los nombres de métodos mejor que `il.py`.
- `extract_editor_db_route.py` del repo **sí funciona**: lo ejecuté sin interfaz gráfica sobre este ejecutable y enumeró 17.247 métodos, seleccionó 242 y dio 4 errores de decodificación, todos en métodos ajenos a la ruta DB (`set_ToolStripButtonSongs`, `set_CheckBox_All_Hiden`, `EcranAbout::.ctor`, `ZlibEditor::.ctor`). Limitación: algunas referencias a métodos externos salen con nombres corruptos (por ejemplo `ref:ApplyResources`, `tok0a000219`).

Alcance: solo lectura estática de IL. No se ejecutó el editor ni se probó nada en el juego.

## Confirmado (leído en el IL del ejecutable)
1. **El editor no abre un archivo de base de datos.** `Editeur::OpenSelectAllToolStripMenuItem_Click` muestra un selector de carpeta («Select the root folder of PES 2010»), comprueba `\pes2010.exe` y arma las rutas `\img\dt03.img`, `dt04.img`, `dt05_f.img`, `dt06.img`, `dt07.img`, `dt0c.img`. Después llama en orden a `Read_dt03/04/05f/06/07/0c`, `Lire_Nb_Players_DB`, `Read_data_players_DB`, `Lire_Rosters_Numbers_DB`, `Lire_Teamname_DB`, `Lire_Kits_DB`, entre otros.
2. **Contenedor `.img`** (`Read_dt04`): `u32` en `+4` = número de subarchivos; tabla desde `+8`, 8 bytes por entrada (dos `u32`: el primero se usa como posición, el segundo como longitud leída). Cada subarchivo se lee y se pasa por `Zlib::DeCompress`.
3. **`Read_data_players_DB`** trabaja sobre el buffer descomprimido `Un04_dt04_Unz`:
   - `u32` en `+0` = cantidad de bloques; por bloque, `u32` en `8+12·i` (posición) y `u32` en `12+12·i` (tamaño).
   - Bloque 0: `Offset_DB_04_Players` ← posición; `Players_Data = new byte[tamaño]`; `BlockCopy` desde `Un04`. Bloque 1: `Rosters_Numbers_Data`.
   - Luego corta `Players_Data` en registros de **220 bytes** (`ldc.i4 220`, `BlockCopy`), uno por jugador, asigna cada uno a `Player10.playerData` y vuelca unas 170 propiedades de `Player10` a un `DataRow` de la tabla `table`, enlazada a `DataGridView10`.
4. **La cantidad de jugadores no sale del bloque de jugadores.** `Lire_Nb_Players_DB` la obtiene de `Numbers_Players_10DB.get_Max` (a partir de `Un06`, otro archivo) y la guarda en `NB_Players_Max`, junto con `Offset_Players_Fakes` y `Offset_Players_Extended`.
5. **Guardado:** `SaveToolStripMenuItem1_Click` llama a `Save_Rosters_Numbers_DB`, `Save_Players_04`, `Save_Teamname_11`, `Save_kits_13`, `Save_Formations_10`, `Save_Stadiums_DB`, `Save_Boots_DB` y `Save_Balls_DB`. `Save_Players_04` lee la tabla `table`, llama a los `set_*` de `Player10`, copia `Players_Data` sobre `Un04` en `Offset_DB_04_Players`, aplica `Zlib::Compress` y **escribe en `dt04.img` ya existente** (FileStream en lectura/escritura), sin crear copia.
6. **Ruta Option File:** `ChargerOF1` exige que el archivo tenga exactamente **5.260.168 bytes** («[PC] PES2010_EDIT.bin»). `Read_data_players_OF` y `LireDataPlayer` usan el mismo `Player10` de 220 bytes.
7. No existe un método llamado `Save_Players_DB`. Los de guardado presentes son `Save_Players_04`, `Save_Players_OF`, `Save_Players_1`, `Save_Players_2` y `Save_Players_6`; los tres últimos vuelcan los controles del formulario a la tabla.

## Confirmado, ruta Option File (File → Open)
8. `OpenFile` pide `PES2010_EDIT.bin` y `ChargerOF1` exige exactamente 5.260.168 bytes. `Read_data_players_OF` usa constantes fijas: jugadores en `416` (0x1A0), `Players_Data` de 1.795.200 bytes (= 8.160 registros de 220), y bloque de números de plantel en 1.795.616 (52.644 bytes).
9. Guardado (`SaveToolStripMenuItem_Click` y `SaveAsToolStripMenuItem_Click`): llaman a `Save_Rosters_Numbers_OF`, `Save_Players_OF`, `Save_Teamname_OF`, `Save_kits_OF`, `Save_Formations_OF`, `Save_Stadiums_OF` y `Save_Leagues_OF`; escriben todo el buffer `src` con `WriteAllBytes` y llaman a `make_crc`. `Save_Players_OF` copia los registros a `src` en 416 sin recomprimir.
10. `make_crc` calcula el CRC32 sobre el archivo **desde el byte 384**, con los bytes 8–11 de esa porción puestos a cero.

## Confirmado por comparación de archivos del repo (ejecutado, no solo leído)
11. `PES2010_EDIT.bin` (PC) = **prefijo de 384 bytes + un cuerpo de 5.259.784 bytes**, igual de largo que `BLJM60176EEDIT.BIN` (PS3). Ambos cuerpos empiezan con `01 00 0f 01`, guardan `longitud − 32` en `+4` y un CRC32 con los bytes 8–11 a cero; la comprobación dio coincidencia exacta en los dos (PC en little-endian, PS3 en big-endian).
12. La tabla de jugadores empieza en el mismo punto del cuerpo: en PC el ID 41 está en el byte 636 del archivo (252 del cuerpo = 0xFC) y en PS3 en 0xFC; PC tiene además un registro 0 vacío antes. Los 6.678 IDs de la variante Aoki existen también en el archivo de PC.
13. En el jugador 72, 79 de 220 bytes difieren entre PC y PS3: el ID (orden de bytes) y valores de estadísticas, apariencia y otros; los nombres son idénticos. Los valores pueden ser distintos por ser bases distintas, así que esta comparación no prueba por sí sola qué campos cambian de codificación.

## Identificado, sin validar
- Cuál de los subarchivos de `dt04.img` termina en `Un04_dt04_Unz` (hay un `switch` de 23 casos en `Read_dt04` que no se descifró).
- Que `Save_Players_04` no valida si el bloque recomprimido cabe en el hueco original (no se vio una comprobación; no se analizó a fondo).
- No se vieron llamadas a CRC dentro de `Save_Players_04`; existe `checksum.dll` en la carpeta del editor y no se revisó.
- El archivo PS3 usa `+4` = tamaño y `+8` = CRC, donde el buffer `Un04` tiene la tabla de bloques; por lo tanto **los diseños no coinciden** y no se puede pasar `DATA.BIN` tal cual al lector DB.
- `BLJM60224EEDIT.BIN` (Aoki) y `DATA_166Duplicado.BIN` miden 5.632.584 B; con el prefijo de 384 bytes exceden el tamaño fijo de Option File. La frase histórica que afirmaba que Aoki sí cuadraba (384 + 5.259.784) era incorrecta: ese tamaño corresponde a `BLJM60176EEDIT.BIN` (vanilla). La tabla de jugadores Aoki, sin embargo, comienza en el mismo offset `0xFC` y sus 6.743 registros caben numéricamente en la capacidad de 8.159 ranuras de jugadores del Option File. La nueva ruta experimental extrae esa tabla y la vuelca en un Option File PC de tamaño fijo. La primera prueba real detectó 969 IDs Aoki ausentes de la plantilla PC y cero ranuras vacías; para alojarlos, la herramienta reutiliza ranuras de jugadores exclusivos de PC. Esto solo prepara una base temporal de edición: no reconstruye las referencias de plantel del Option File PC y no demuestra que la interfaz gráfica gestione esas referencias sin problemas.
- No encontré `DATA_BIN_PROEVO_INTEGRATION_STATUS.md` en la rama `dev/we2010ps3`; puede estar solo en otra rama.

## Hipótesis
- **Ruta más viable:** generar un «Option File» de PC temporal = prefijo de 384 bytes + cuerpo PS3 con los campos multibyte pasados a little-endian, abrirlo con File → Open y, al guardar, devolver solo los registros de jugador editados al BIN de PS3 (big-endian, CRC32 recalculado, archivo nuevo). Evita modificar el ejecutable. Pendiente: saber qué campos de los 220 bytes cambian de orden, qué hacen las otras tablas (equipos, formaciones) al leerlas con la codificación equivocada, y cómo tratar la variante de 6.743 jugadores, que no pasa la comprobación de tamaño.
- `Player10` solo necesita recibir 220 bytes por registro, así que bastaría con sustituir la mitad inicial de `Read_data_players_DB` (origen de `Players_Data` y `NB_Players_Max`) y la final de `Save_Players_04` (destino). Pendiente de demostrar.
- Los getters de `Player10` asumen **little-endian** de PC; en PS3 los campos de 16 bits son big-endian (HairSlot/FaceSlot ya lo confirman). Un adaptador de bytes por campo, o un parche de `Player10`, podría ser necesario.

## Descartado
- Que el editor acepte un `DATA.BIN` suelto desde el diálogo de apertura de DB: la ruta DB pide una carpeta con `img\dt0x.img` y varios archivos a la vez.

## Limitaciones
- IL decodificado con `dncil`; la lista de tipos se contrastó con `monodis`, que falla al desensamblar el ejecutable completo.
- Las propiedades de `Player10` y sus máscaras (bytes 163/215) siguen en `PES2010Lib.dll`, que no se analizó en esta pasada.

## Próximo paso
1. Construir una herramienta de solo lectura que, a partir de `BLJM60176EEDIT.BIN`, arme el archivo PC temporal y compruebe que pasa `ChargerOF1` (longitud) y que `make_crc` coincide con su CRC.
2. Con la DLL del repo (`PES2010Lib.dll`) y `mono`, leer los getters de `Player10` sobre registros convertidos y contrastarlos con `Players_AOKI.csv` para decidir qué campos hay que convertir.
3. Solo después, diseñar la exportación inversa hacia PS3.
