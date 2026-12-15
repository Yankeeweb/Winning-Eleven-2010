# Registro de investigación Player10 — 2026-12-10

Este archivo registra los avances incorporados durante la sesión para que la investigación pueda continuar desde el último estado verificado.

## 2026-12-10 — ampliación del mapa binario y auditoría de la DLL

### Documentos nuevos

- [Atributos secundarios, posiciones y habilidades (offsets 116–159)](PLAYER10_SECONDARY_ATTRIBUTES_SKILLS_AUDIT.md).
- [Apariencia, accesorios y equipamiento (offsets 161–213)](PLAYER10_APPEARANCE_ACCESSORIES_AUDIT.md).
- [Distribución empírica de atributos secundarios y apariencia en Aoki](PLAYER10_AOKI_SECONDARY_FIELDS_DISTRIBUTION.md).
- [Bytes opacos y offsets sin propiedad identificada](PLAYER10_UNMAPPED_BYTES_AUDIT.md).
- [Consistencia entre getters y setters](PLAYER10_GETTER_SETTER_CONSISTENCY_AUDIT.md).

### Campos identificados en IL

- Offset 116: StrongerFoot, PenaltyKickStyle y FreeKickStyle; FavouredSide combina los bytes 116 y 145.
- Offset 117: Registered, DribblingStyle y DropKickStyle.
- Offsets 118–143: 26 estadísticas y getters booleanos de rol/habilidad que consultan los mismos bytes con el umbral raw > 99.
- Offsets 144–145: Injury, WeakFootFreq, ConditionFitness, WeakFootAcc y FavouredSide.
- Offset 146: ocho componentes booleanos.
- Offsets 147–148: GoalCelebration1/2, S21 y LongThrow.
- Offset 149: Reputation, FlipFlap y Cruyff_Turn.
- Offsets 150–157: GrowthType, CR7 y otras habilidades/grupos P/C.
- Offset 161: Weight y Untucked_shirt comparten byte.
- Offset 172: Undershorts y UniformSleeves comparten byte.
- Offsets 168–200: banderas de guantes, muñequeras y pulseras, con colores en bytes separados.
- Offsets 201 y 212: SkinTexture y SkinColor como índices 1–8.
- Offsets 204–205: Boot es un selector compuesto aún no completamente descifrado.

### Validación empírica de los 6.678 registros Aoki

- Se midieron frecuencias de los campos 144–159, 161, 163, 168–201 y 212–213.
- Offsets 158–159: cero en los 6.678 registros, sin demostrar que sean reservados en otras variantes.
- Offset 162: 82 valores distintos.
- Offsets 202–203 y 206–211: distribuciones no uniformes; semántica pendiente.
- Offset 214: no uniforme; offset 215 mantiene su lógica ActivationDefault.
- Offset 219: cero en los 6.678 registros.
- Se identificaron 13 registros con byte 148 en 72–127, rango peligroso para `set_LongThrow(false)`.

### Errores y asimetrías de la DLL detectados

1. **SkinColor:** `get_SkinColor` lee byte 212, pero `set_SkinColor` escribe byte 208. No usar ese setter como referencia de escritura.
2. **CR7:** el getter usa raw/64 > 0; el setter resta 64 al desactivar. En 1.188 registros con byte 151 >=128, una resta no basta para que el getter devuelva false.
3. **FlipFlap:** misma asimetría de umbral y resta de 64. En 830 registros con byte 149 >=128, una resta no basta para desactivarlo.
4. **LongThrow:** 13 registros tienen byte 148 en 72–127; el setter resta 128 y puede producir underflow.
5. **C01_Att:** getter agregado sobre los componentes 4, 2 y 1; setter modifica solo el componente 4.

### Corrección de HasLinkedHair

Se revisó el método IL completo hasta el retorno final `ldloc.2; ret`. El local de fallback está inicializado a cero; no devuelve byte 215 como booleano.

Recuento final en Aoki:
- true: 4
- false explícito: 1.316
- false por fallback: 5.358
- false total: 6.674

Los informes que llegaron a indicar 4.026 true quedaron corregidos y esa interpretación se descarta.

### Corrección de set_FaceMode

Se corrigieron las condiciones documentadas:
- Special solo transforma cuando F=true; +80 si H=true y +16 si H=false.
- Scan usa +32 cuando F=true y H=false; en las demás combinaciones usa +96.

### Auditoría getter/setter

Se revisaron 155 pares homónimos. Las diferencias iniciales FavouredSide, FaceMode y Boot corresponden a propiedades compuestas que usan varios bytes. SkinColor 212 → 208 es la única discrepancia simple detectada. Los 19 pares que no resolvía la heurística automática se inspeccionaron manualmente y no revelaron otro desajuste simple.

## Próximo punto de continuación

1. Comparar los bytes opacos y los casos especiales en las otras variantes EDIT del repositorio.
2. Investigar la intención del setter SkinColor y el byte 208.
3. Completar la tabla semántica de Boot 204–205.
4. Validar las reglas de getters/setters contra el ejecutable/editor y, cuando sea posible, con pruebas visuales en el juego.
5. Después construir un decodificador de solo lectura para los registros, sin modificar los BIN originales.

**Regla permanente:** mantener separados los datos observados en BIN/CSV, el comportamiento de la DLL, las inferencias y las validaciones en juego. No promover una hipótesis a confirmación sin evidencia.

## 2026-12-10 — Reconstrucción del selector Boot

Se recuperaron los cuerpos completos de `get_Boot` y `set_Boot` en Player10 IL y se procesó la columna `boot_204_205_hex` de los 6.678 registros Aoki.

Hallazgos:
- El selector válido se reconstruye como 5 bits (0–31), distribuidos entre los bits 5–7 de byte 204 y los bits 0–1 de byte 205.
- El setter conserva `byte204 % 32` y el nibble alto de byte 205; normaliza el nibble bajo al grupo 0–3.
- Se validó por simulación el round-trip de los 32 valores en los 6.678 registros: 213.696/213.696 sin discrepancias.
- El getter usa una constante 769 para el grupo 3; ningún registro Aoki presenta el residuo 31 que podría activar el acarreo adicional.
- 565 registros tienen nibble bajo 4–15 y el getter no los decodifica como valores de selector normales. No se debe alterar ese estado al editar otros campos.

Informe: [PLAYER10_BOOT_SELECTOR_RECONSTRUCTION.md](PLAYER10_BOOT_SELECTOR_RECONSTRUCTION.md).

## Próximo punto de continuación actualizado

1. Resolver la discrepancia SkinColor 212 → 208 y determinar si el byte 208 es un error del setter de la DLL o una particularidad de la aplicación.
2. Investigar los bytes opacos 158–159, 162, 202–203, 206–211, 214 y 219 con nuevas variantes de jugador o recursos correlacionables.
3. Identificar la tabla/recursos que asignan significado visual a los valores Boot 0–31.
4. Continuar la reconstrucción de apariencia Face/Hair/Face Hair y sus flags, separando equivalencias confirmadas de coincidencias estadísticas.
5. Preparar un decodificador de solo lectura una vez que el mapa de offsets esté suficientemente estable.

La comparación Aoki vs DATA no sirve para ampliar la semántica de Player10 porque sus 6.678 registros son idénticos; se necesita otra variante genuinamente distinta o una fuente independiente.

## 2026-12-10 — Revisión de WE2010PS3 y cruce Boots.ini

Se revisó la rama separada `dev/we2010ps3`, que contiene una primera biblioteca C# para lectura EDIT.BIN, registros de 220 bytes y un mapper experimental entre versiones.

Se detectaron y corrigieron en esa rama tres riesgos del mapper:
- Copiar estadísticas directamente podía borrar el marcador raw >99 de rol/habilidad en offsets 118–143. Ahora se conserva la marca y se limita el perfil neutral a 0–99.
- La altura en offset 160 usa dos ramas de codificación según raw <=57 o raw >57. Ahora se codifica según la rama del registro destino y se rechaza el cruce de umbral.
- El peso en offset 161 comparte el bit alto con `Untucked_shirt`. Ahora se conserva ese bit al cambiar Weight.

También se agregó validación del campo de tamaño de cabecera (archivo - 32), se ampliaron las pruebas sintéticas y se corrigió el README que anunciaba exportación CSV no implementada.

Informe: [WE2010PS3_CODE_REVIEW.md](WE2010PS3_CODE_REVIEW.md).

Además, `Boots.ini` contiene 25 etiquetas no vacías mientras el selector reconstruido admite 32 valores. Se documentó el orden como tabla candidata, no como equivalencia confirmada: [PLAYER10_BOOT_LABELS_CROSSCHECK.md](PLAYER10_BOOT_LABELS_CROSSCHECK.md).

**Limitación:** las pruebas C# no se pudieron ejecutar en el entorno de revisión porque no había compilador .NET disponible. La rama sigue sin escritura de EDIT.BIN y sin adaptadores de origen WE/PES 2008/2009.

## 2026-12-10 — Catálogo de API PES2008Lib

Se inspeccionó `PES2008Lib.xml` (511.781 bytes). El XML contiene 1.531 miembros documentados; 268 pertenecen al espacio `PESLib.Player.`, incluyendo 179 propiedades.

Se identificaron las familias BasicSettings, Position, Physique, Appearance, SpecialAbilities, Abilities, Motion, Accessories y PlayerName. La API cubre 26 estadísticas, 23 habilidades especiales, datos físicos, rasgos faciales, barba, botas, muñequeras y estilos de movimiento.

Advertencias:
- El XML documenta la API, no offsets ni fórmulas de serialización.
- `GrowthType` aparece documentado como propiedad defectuosa que siempre devuelve -1.
- FaceSlot, HairSlot, Boot, nacionalidad y roles no deben copiarse por ID entre ediciones sin equivalencias.
- El siguiente paso de mayor valor es inspeccionar los cuerpos IL de `PESLib.Player.Main.GetValue/SetValue` y los accesores de las clases de jugador.

Informe: [PES2008_PLAYER_API_CATALOG.md](PES2008_PLAYER_API_CATALOG.md).

## 2026-12-10 — Auditoría del traductor DATA BIN

Se revisó el script `tools/traducir_DATA_BIN.py` y el workflow `build-data-bin.yml`.

La primera versión copiaba los nombres latinos a los campos japoneses pero no recalculaba el CRC32 de cabecera. Se corrigió el script para validar tamaño y CRC de origen, restringir los cambios a los campos de nombre, recalcular el CRC32 IEEE y verificar la salida antes de escribir un archivo nuevo.

El script actualizado está en `main` y en `data-bin-traducido-20261209`. El commit actual de la rama de traducción es `da2d08ab8e24e0ad9c5d1e5b9c4bcfaaeb02f5e1`.

El workflow tuvo tres ejecuciones previas; la última fue exitosa en el commit `1f41033...`, anterior a la corrección CRC. Su artefacto no debe usarse como BIN final. Todavía no hay ejecución Actions para la versión corregida.

Informe: [DATA_BIN_TRANSLATOR_REVIEW.md](DATA_BIN_TRANSLATOR_REVIEW.md).

### Verificación CI del traductor DATA BIN corregido

La versión con validación de CRC se ejecutó en GitHub Actions:
- Commit de rama: `da2d08ab8e24e0ad9c5d1e5b9c4bcfaaeb02f5e1`.
- Run: [48627902010](https://github.com/Yankeeweb/Winning-Eleven-2010/actions/runs/48627902010).
- Pasos de traducción y subida: **success**.
- Artefacto: `DATA-TRADUCIDO`, ID `16444819691`, ZIP SHA-256 `f28f87414a0549eb1b3ef23e91d2475ace0fadb1d547c650d42bdc95baef797a`, expira 2027-01-09.

El artefacto anterior del run `48424329558` corresponde a la versión sin recálculo CRC y no debe usarse. La salida actual pasó las validaciones programadas del script; sigue pendiente probarla en el juego PS3.


## 2026-12-10 — Corrección documental: índice FaceSlot y Faces.txt

Se reabrieron los archivos actuales de la rama `main` y se contrastó el texto completo de `Faces.txt` con los valores crudos de FaceSlot. La versión anterior de `PLAYER10_SLOT_DISTRIBUTION_AOKI.md` describía erróneamente la correlación como índice de lista 0-based y asignaba los nombres de la línea siguiente.

La convención comprobada para FaceSlot es **1-based**: `slot >> 5` coincide directamente con el número de línea contado desde 1. Casos contrastados:
- ABE: `0x4A20 >> 5 = 593`; línea 593 = ABE (línea 594 = Alex Santos).
- NAKAMURA: `0x4C40 >> 5 = 610`; línea 610 = NAKAMURA.
- NAKAZAWA: `0x4CA0 >> 5 = 613`; línea 613 = NAKAZAWA.
- SATO: `0x4D60 >> 5 = 619`; línea 619 = Sato.

Se corrigieron `PLAYER10_SLOT_DISTRIBUTION_AOKI.md` y `PLAYER10_APPEARANCE_MODE_AUDIT.md` para fijar la convención y evitar extenderla indebidamente a HairSlot. No se modificaron BIN, CSV ni `Faces.txt`.

Fuentes: `Faces.txt`, `PLAYER10_SLOT_DISTRIBUTION_AOKI.md`, `PLAYER10_APPEARANCE_MODE_AUDIT.md`.


## 2026-12-10 — validación integral de IDPlayers_AOKI.ini

Se verificó el archivo existente `IDPlayers_AOKI.ini` contra las 6.678 filas de `Players_AOKI.csv`, comparando cada par `player_id=name_latin` en el orden de los registros.

Resultado: **6.678/6.678 coincidencias exactas**, cero IDs faltantes, cero entradas sobrantes y cero IDs duplicados. Primer par: `72=ABE`. Último par: `105893=NOIMEIT`.

La tabla Aoki ya está construida desde el BIN Aoki; no necesita derivarse de la tabla antigua. Desde esta fecha, para toda operación de WE2010/Aoki se debe utilizar exclusivamente `IDPlayers_AOKI.ini` (o el CSV maestro `Players_AOKI.csv` para consultas con más campos). `IDPlayers.ini` queda preservado como referencia histórica de otra versión y no debe utilizarse para resolver nombres Aoki.

No se modificaron BIN, CSV ni registros del juego. Esta actualización solo documenta la verificación de la tabla de nombres.


## 2026-12-11 — Comparación cruzada de bytes opacos entre EDITs

Se compararon en memoria `BLJM60176EEDIT.BIN` (tabla desde `0x2B4`, 6.676 registros) y `BLJM60224EEDIT.BIN` (tabla desde `0xFC`, 6.678 registros). Ambas tablas terminan en `0x166BE4`. Los IDs son únicos en cada tabla y hay **5.708 IDs compartidos**, usados como clave de emparejamiento.

Resultados relevantes:
- Offsets 158, 159 y 219 permanecen en cero en los 5.708 pares. Esto amplía la observación a dos variantes, pero no demuestra que sean reservados.
- Bytes 206–211 y slots 164–167 presentan cambios en decenas de jugadores; no se deben copiar entre ediciones sin equivalencias.
- El byte 208 cambia en 48 pares y el byte 212 en 15.
- En 38 pares cambia 208 mientras 212 permanece igual; en cinco ocurre lo contrario; diez cambian ambos.
- Esto confirma que 208 y 212 no son copias directas. Refuerza la precaución sobre `set_SkinColor` (getter lee 212, setter escribe 208), pero no identifica el significado de 208 ni prueba si el setter es un bug o una particularidad del editor.

Auditoría completa y ejemplos por ID: [PLAYER10_CROSS_VERSION_OPAQUE_BYTES_AUDIT.md](research/players/PLAYER10_CROSS_VERSION_OPAQUE_BYTES_AUDIT.md).

No se modificaron BIN ni datos de jugadores. Próxima prioridad: conseguir una tercera fuente independiente o una prueba controlada para resolver bytes 208 y 206–211, y continuar la investigación de recursos Face/Hair/Face Hair.


### Comparación de API facial PES2008/PES2010

Se encontró que `PES2008Lib.xml` documenta `AppearanceClass.BeardClass` con `BeardType`, `RGB` y `NumericRGB`. En cambio, el volcado de 315 métodos de `PES2010Lib.Player10` y la tabla de cadenas de `PES2010Lib.dll` no contienen nombres Beard/Mustache/Moustache/FacialHair.

Esto solo confirma que Player10 de PES2010 no expone una propiedad facial equivalente con esos nombres; no demuestra que el juego PS3 carezca de barba/bigote ni identifica offsets. El XML de PES2008 tampoco proporciona offsets transferibles.

La comparación quedó añadida a [PLAYER10_CROSS_VERSION_OPAQUE_BYTES_AUDIT.md](research/players/PLAYER10_CROSS_VERSION_OPAQUE_BYTES_AUDIT.md). Próximo paso: localizar recursos de rostro/barba específicos de WE2010 PS3 o una tercera fuente que permita aislar esos datos.


## 2026-12-11 — Simulación del impacto de set_SkinColor sobre byte 208

Se volvió a inspeccionar el cuerpo IL completo de `get_SkinColor` y `set_SkinColor` en `Player10_il.txt`, y se simuló el setter sobre los 6.678 registros de `Players_AOKI.csv`, sin modificar archivos.

Resultado algebraico: si se llama a `set_SkinColor(get_SkinColor())`, el setter calcula el valor original de byte 212 y lo escribe en byte 208. Byte 212 permanece intacto. Por tanto, volver a guardar el mismo SkinColor puede sobrescribir información opaca de byte 208.

Simulación sobre Aoki:
- 4.105/6.678 registros cambiarían byte 208.
- 2.573/6.678 ya tienen byte 208 igual a byte 212.
- Ningún registro cambia byte 212 en esta operación simulada.

Esto eleva el riesgo de `set_SkinColor` de una asimetría abstracta a una consecuencia reproducible sobre los datos: una llamada con el mismo valor leído puede alterar 4.105 registros. No demuestra que el ejecutable llame al setter durante el guardado ni identifica el significado de byte 208.

Informe: [PLAYER10_SKINCOLOR_SETTER_IMPACT_AUDIT.md](PLAYER10_SKINCOLOR_SETTER_IMPACT_AUDIT.md).

Política: mantener byte 208 y byte 212 en solo lectura; no usar el setter de la DLL ni corregirlo a offset 212 sin prueba controlada. Próximo paso: inspeccionar el flujo de guardado del ejecutable para establecer si invoca `set_SkinColor`.


## 2026-12-11 — DATA_MessiCondition.BIN: variante de un solo jugador

Se localizó y comparó `DATA_MessiCondition.BIN`, que no se había usado en la auditoría cruzada anterior. Se recuperaron ambos BIN en base64 y se compararon en memoria por ID big-endian.

La historia de Git confirma que el commit que añadió `DATA_MessiCondition.BIN` tiene como padre una revisión que ya contenía `DATA_166Duplicado.BIN` con el mismo blob SHA; por tanto, esta es una variante derivada de esa base.

Resultados:
- Ambos archivos: 5.632.584 bytes, 6.743 registros de 220 bytes, tabla desde 0xFC.
- Los 6.743 IDs coinciden.
- Solo hay 16 bytes distintos en el archivo completo: cuatro bytes de CRC y doce bytes dentro del registro de Messi (ID 7511, índice 1.286, inicio 0x45224).
- En el registro de Messi cambian el nombre japonés (+4..+12), byte 115 (0→1), byte 145 (118/0x76→150/0x96) y byte 157 (0→16/0x10).
- Los CRC32 IEEE de ambos archivos son válidos: base 7E0FE777; variante 4C1123D5.

Decodificación IL del byte 145:
- ConditionFitness: 7→7 (sin cambio).
- WeakFootAcc: 7→3.
- FavouredSide: Left→Both (byte 116 permanece 128, StrongerFoot Right).

El byte 115 pasa de 0 a 1, pero el getter ActiveCallname solo devuelve -1 para el valor 8; ambos valores producen 0. El byte 157 pasa de 0 a 16; los getters P20/P21 conocidos permanecen false y el componente 16 no tiene semántica identificada.

**Conclusión:** pese al nombre del archivo, la comparación no demuestra un cambio de ConditionFitness. Según la DLL, el byte 145 cambia WeakFootAcc y FavouredSide; byte 157 sigue parcialmente opaco. La acción exacta que generó la variante no está documentada y debe confirmarse antes de atribuir causalidad.

Informe: [DATA_MESSI_CONDITION_VARIANT_AUDIT.md](research/players/DATA_MESSI_CONDITION_VARIANT_AUDIT.md).

Próximo paso: confirmar con el usuario qué operación se realizó para generar esta variante. Si fue una edición de condición, la discrepancia entre la intención y los getters puede revelar un mapeo incorrecto del editor o una diferencia entre la interpretación de la DLL y el juego PS3.


Frecuencias de control en los 6.743 registros:
- Byte 115 era 0 en todos los registros base; en la variante aparece 1 únicamente en Messi.
- Byte 157 en la base: 0 (6.698), 64 (24), 128 (21); la variante introduce 16 como valor único en Messi.
- Byte 145: el conteo de 118 baja de 173 a 172 y el de 150 sube de 148 a 149.

La variante queda clasificada como **comparación aislada de un registro, acción de origen no identificada**. Ver sección 8 del informe vinculado.


## 2026-12-13 — Cruce de HairSlot con Faces.txt y Map_AFS_PES2010

Se comprobó el índice principal de HairSlot sobre los 6.743 registros físicos de `Players_AOKI_FULL_6743.csv`, interpretando los dos bytes como big-endian y calculando `slot >> 5`.

Resultados:
- Los 6.743 índices HairSlot están dentro de las 1.500 líneas de `Faces.txt`; rango observado 1–1.483.
- Se observaron 1.094 índices HairSlot distintos; 6.276 registros tienen índice mayor que 1.
- 904 registros tienen una etiqueta de `Faces.txt` que coincide, normalizada, con el nombre latino del jugador. Las mismas 904 filas coinciden también mediante FaceSlot.
- Hay 5.274 registros donde los índices principales de HairSlot y FaceSlot son distintos.
- Ejemplos con reutilización de otra entrada: BARMBY (ID 814), HairSlot `0C00` → índice 96 → Ribeiro; DELAP (ID 737), `0BBD` → índice 93 → ANDERSON; PHILLIPS (ID 828), `013E` → índice 9 → GONZALO.

Se cruzaron además las 961 entradas de la sección FACE / HAIR - PLAYER de `Map_AFS_PES2010.txt`:
- `face_resource_id - 258` y `hair_resource_id - 3832` producen el mismo índice.
- La diferencia entre ambos IDs es 3574 en los 961 casos.
- Los 961 nombres coinciden con la línea correspondiente de `Faces.txt`; cero discrepancias.

Conclusión: el índice principal de HairSlot puede resolverse mediante la misma lista 1-based de `Faces.txt` que se usa para FaceSlot. Los ejemplos muestran reutilización de entradas de cabello distintas de la identidad del jugador. La relación con IDs físicos de AFS está validada para las 961 entradas presentes en el mapa, no para todas las 1.500 líneas.

No se asignó significado a los cinco bits inferiores ni se afirmó una equivalencia visual sin prueba en juego. Se conservarán los dos bytes crudos de cada slot.

Informe: [PLAYER10_HAIRSLOT_FACES_INDEX_AUDIT.md](PLAYER10_HAIRSLOT_FACES_INDEX_AUDIT.md).


## 2026-12-13 — auditoría de barba y bigote

Se contrastaron el mapa de recursos AFS, la clase Player10 de PES2010 y la documentación comparativa de PES2008.

Hallazgos:
- En el bloque `dt06.img` de `Map_AFS_PES2010.txt`, el ID 39 está descrito literalmente como `Edit menu-Facial hair previews`; los IDs 36–38 son previsualizaciones de cabello y el ID 96 es una guía facial.
- La descripción identifica un recurso de previsualización del menú Edit, no una tabla de barba por jugador ni un modelo facial de partido.
- La revisión de 315 métodos de `PES2010Lib.Player10` no encontró getters/setters Beard, Mustache, Moustache o FacialHair.
- `PES2008Lib.xml` documenta `BeardClass` con `BeardType`, `RGB` y `NumericRGB`; esto sirve como referencia conceptual de otra edición, no como mapa de offsets transferible.
- Los bytes 206–211 continúan sin semántica identificada. Su variación estadística y entre EDITs los hace candidatos para una prueba diferencial, pero no permite llamarlos campos de barba.

Informe: [PLAYER10_FACIAL_HAIR_AUDIT.md](PLAYER10_FACIAL_HAIR_AUDIT.md).

Próximo paso decisivo: obtener dos EDIT.BIN de la misma edición generados al cambiar exclusivamente el tipo de vello facial de un jugador (y, si existe, otro par cambiando solo su color). Comparar el registro completo de 220 bytes por ID. Hasta entonces, mantener 206–211 opacos y no añadir campos Beard al decodificador PS3.


## 2026-12-13 — discrepancia entre slots PS3 y accesores de la DLL

Al continuar la auditoría de apariencia se inspeccionaron directamente los cuerpos IL de `get_HairSlot`, `set_HairSlot`, `get_FaceSlot` y `set_FaceSlot`.

Hallazgo nuevo:
- Los getters no devuelven la palabra completa: llaman a `BitConverter.ToUInt16` y retornan el residuo módulo 2048.
- Los setters reemplazan ese componente de 11 bits, conservan el residuo superior y escriben mediante `BitConverter.GetBytes`.
- En Windows/x86, BitConverter opera little-endian. Aplicado directamente a los bytes físicos `4A 20` de ABE, produce 0x204A y getter 74; sin embargo, la correlación del BIN físico en big-endian produce índice 593, que coincide con ABE en Faces.txt y con los recursos AFS 851/4425.

Esto no invalida la correlación de los bytes físicos del BIN con Faces.txt/AFS. Sí demuestra que no se puede usar el resultado de los getters de la DLL como índice de Faces.txt sin conocer antes cómo el ejecutable prepara `PlayerByte`.

Informe: [PLAYER10_SLOT_ACCESSOR_ENDIAN_REVIEW.md](PLAYER10_SLOT_ACCESSOR_ENDIAN_REVIEW.md).

Próximo paso prioritario: seguir el flujo del ejecutable que carga los 220 bytes del EDIT.BIN y asigna `PlayerByte`, y el camino inverso de guardado. Determinar si existe intercambio de bytes o si la DLL expone un selector interno diferente. Hasta resolverlo, no utilizar los setters HairSlot/FaceSlot para escribir registros PS3.


## 2026-12-13 — PlayerByte directo y distribución de los bits de slots

Se amplió la revisión de endianess con el método `set_PlayerByte` y un análisis de los 6.743 registros del CSV.

Hallazgos:
- `set_PlayerByte` únicamente asigna el arreglo recibido a `playerData`; no hace byte-swap ni normalización interna.
- HairSlot/FaceSlot leen una palabra con `BitConverter.ToUInt16`, devuelven módulo 2048 y sus setters conservan el componente superior de cinco bits de la palabra little-endian.
- Para ABE (`4A20`), el índice de recurso físico `raw >> 5` es 593 (ABE), mientras que el getter aplicado directamente al par físico devuelve 74 (Rivaldo). La diferencia no se explica con un simple cambio de endianess.
- En los 6.743 registros, los cinco bits inferiores físicos toman 15 valores: 0–7 y 25–31. HairSlot y FaceSlot coinciden en esos cinco bits en 2.036 registros (30,2%); coinciden en el índice `raw >> 5` en 1.469 (21,8%); las palabras completas son iguales en 1.124 (16,7%). No se atribuye significado a esos bits.

Informe: [PLAYER10_SLOT_RAW_VS_ACCESSOR_AUDIT.md](PLAYER10_SLOT_RAW_VS_ACCESSOR_AUDIT.md).

Conclusión: Player10 no transforma PlayerByte por sí solo. La transformación, si existe, debe estar en el código llamador del editor. El siguiente análisis debe localizar el origen del arreglo que se entrega a `set_PlayerByte` y su camino inverso de guardado.


## 2026-12-13 — flujo IL del editor: asignación directa de registros de 220 bytes

Se abrió y analizó el IL del ejecutable `PRO EVO Editing Studio 2010.exe` (SHA `0c641b1dedd64f0c7d29fbc8199c9a2b748b2ba5`), en lugar de limitarse a las cadenas y al IL de la DLL.

Hallazgo:
- En `Read_data_players_OF`, el ejecutable crea arreglos de 220 bytes, copia cada registro desde `arg.2` usando desplazamiento `220 * índice` y ejecuta `stfld playerData` para asignar el arreglo directamente al objeto Player10.
- En esa ruta no aparece un byte-swap antes de la asignación ni una llamada a `set_PlayerByte`.
- `Save_Players_OF` y `Save_Players_04` también comienzan copiando el registro de 220 bytes y asignándolo directamente a `playerData`; luego procesan los setters y copian el resultado de vuelta.
- La secuencia de setters de apariencia en guardado incluye HairSlot, FaceSlot, HasLinkedFace, HasLinkedHair y FaceMode.

Esto confirma que, al menos en la ruta de lectura OF inspeccionada, Player10 recibe los bytes del registro sin normalización previa observable. La diferencia entre el getter little-endian módulo 2048 y la interpretación física big-endian `raw >> 5` respaldada por Faces.txt/AFS es real en esa ruta. No debe explicarse ya como un byte-swap automático dentro de Player10.

Informe: [PLAYER10_EDITOR_RAW_RECORD_FLOW_AUDIT.md](PLAYER10_EDITOR_RAW_RECORD_FLOW_AUDIT.md).

Riesgo: para ABE, pasar el índice 593 al setter sobre el valor little-endian `0x204A` produciría `0x2251` y bytes `51 22`, que no conservan el índice físico 593. No usar los setters de la DLL para escribir índices Faces.txt en el BIN PS3 hasta reconstruir el contrato del campo.


## 2026-12-13 — consolidación de continuidad y corrección de conteos heredados

Se verificó el archivo PES2010Lib.dll adjuntado en la conversación. Tamaño: 112.128 bytes. El Git blob SHA-1 calculado localmente es 20384736312a64e2c88cfdc4bd614d754549c48f, idéntico al blob de PES2010Lib.dll ya versionado. Por tanto, el adjunto no aporta una versión nueva de la biblioteca.

Se revisaron el IL versionado (Player10_il.txt), PLAYER10_FACEMODE_RECONSTRUCTION.md, PLAYER10_APPEARANCE_MODE_AUDIT.md, PLAYER10_GETTER_SETTER_CONSISTENCY_AUDIT.md, PLAYER10_EDITOR_RAW_RECORD_FLOW_AUDIT.md, PLAYER10_SLOT_RAW_VS_ACCESSOR_AUDIT.md y PLAYER10_SKINCOLOR_SETTER_IMPACT_AUDIT.md.

### Resultado de la consolidación

- La reconstrucción IL de FaceMode, HasLinkedFace, HasLinkedHair, Tape y set_FaceMode ya estaba documentada; no es un hallazgo nuevo de esta sesión.
- El setter set_FaceMode ya fue contrastado contra un emulador del IL para 1.048.576 combinaciones con cero discrepancias.
- Los flags privados HasLinkedFace2/HasLinkedHair2 comienzan en false en el constructor y solo se actualizan por sus setters. Las rutas de guardado OF auditadas sincronizan Face, Hair y luego FaceMode.
- La codificación física de HairSlot/FaceSlot y los accesores little-endian de la DLL siguen siendo incompatibles para escritura directa; preservar las palabras crudas.
- set_SkinColor sigue siendo inseguro: lee byte 212 y escribe byte 208.
- El total canónico de la tabla física Aoki es 6.743 registros; 6.678 corresponde únicamente al CSV histórico.

### Corrección de una contradicción documental

PLAYER10_APPEARANCE_MODE_AUDIT.md conservaba un conteo antiguo de HasLinkedHair (4.026 true) en las secciones 11.2 y 12. Ese conteo había sido invalidado por la revisión IL del fallback, pero seguía visible en la tabla histórica. Se corrigió el texto para marcar explícitamente el dato obsoleto y evitar su reutilización. El resultado válido es 4 true / 6.674 false en Players_AOKI.csv (6.678 filas), y 4 true en la tabla física completa de 6.743 registros.

No se recalculó el desglose HasLinkedHair por FaceMode en esta consolidación; queda marcado como pendiente de recálculo reproducible si ese desglose llega a ser necesario. No inventar ni reconstruirlo a partir de las tablas históricas invalidadas.

### Archivos actualizados

- research/players/PLAYER10_INVESTIGATION_INDEX.md — nuevo índice maestro, jerarquía de evidencia, pendientes y protocolo anti-repetición.
- PLAYER10_APPEARANCE_MODE_AUDIT.md — corrección explícita del conteo heredado inválido.

### Próximo trabajo no redundante

Priorizar evidencia que no está en el repositorio:
1. Prueba controlada dentro del juego PS3 para distinguir el efecto visual de las codificaciones de FaceMode y slots.
2. Pares de EDIT.BIN de la misma edición con un solo cambio de apariencia para resolver low5 y/o bytes 206–211.
3. Inspección de rutas alternativas del editor solo si una ruta concreta no está cubierta por el IL ya auditado.

No se modificaron DLL, ejecutable, BIN, CSV ni datos originales del juego. Esta entrada consolida documentación y corrige una contradicción; no afirma haber realizado una nueva prueba de ejecución del juego.


## 2026-12-13 — revisión crítica de hipótesis Aoki PS3 ↔ Player10 PC

Se contrastó la auditoría preliminar de campos con el índice maestro, la auditoría canónica de accesores, el flujo raw del editor y el prototipo C# de la rama `dev/we2010ps3`.

Correcciones:
- **Edad +218:** se mantiene `raw >> 3` como hipótesis fuerte porque los 6.743 valores son múltiplos de 8 y los resultados son plausibles; no se confirma sin par diferencial o prueba en juego.
- **Altura +160:** se retira la hipótesis `>>2`. La DLL PC tiene ramas raw ≤57 → raw+148 y raw >57 → raw+84; el mapper C# conserva la rama destino y rechaza cruces del umbral.
- **Peso +161:** se retira la hipótesis `>>1`. El bit alto también se usa para `Untucked_shirt`; el mapper C# lo preserva.
- **Estadísticas +118..143:** se retira la hipótesis de escala ×2. El umbral raw>99 también marca roles/habilidades en el modelo Player10; el mapper conserva ese estado.
- **Nacionalidad +216..217:** no está demostrado el endianess PS3↔PC. El puente Python actual solo intercambia 112, 164 y 166; no intercambia 216.
- **Proyecto C#:** se confirma que existe `WE2010PS3/WE2010PS3Lib.csproj` y el prototipo C# bajo `dev/we2010ps3`. Es distinto del puente Python y no se declara compilado ni probado con un EDIT.BIN real.

Fuentes revisadas:
- `PLAYER10_INVESTIGATION_INDEX.md`
- `PLAYER10_ACCESSORS_AUDIT.md`
- `PLAYER10_EDITOR_RAW_RECORD_FLOW_AUDIT.md`
- `OPTION_FILE_BRIDGE_STATUS.md`
- `WE2010PS3/WE2010PS3Lib/PlayerTransferMapper.cs`
- `WE2010PS3/docs/CROSS_VERSION_PLAYER_IMPORT.md`
- `Players_AOKI_FULL_6743.csv` (6.743 registros)

Documentación:
- Se creó `docs/AOKI_FIELD_ENCODING_REASSESSMENT.md` con los hallazgos, las correcciones y las pruebas pendientes.
- Se añadió un aviso de prioridad al inicio de `docs/AOKI_FIELD_ENCODING_AUDIT.md`.
- Se enlazó la revisión crítica desde `README.md`.

No se modificó el puente Python, el prototipo C#, BIN, DLL, EXE ni CSV. No se fusionaron ramas. No se ejecutó compilación ni prueba en juego.

Próximo trabajo no redundante: diseñar pares diferenciales de registros de la misma edición para edad, altura, peso, estadísticas y nacionalidad; mantener los campos no validados en solo lectura.


## 2026-12-13 — auditoría comparativa del puente Python y el mapper C#

Se revisaron estáticamente `aoki_pc_bridge.py` en `fix/option-file-id-mapping` y `PlayerTransferMapper.cs`, `PlayerTransferProfile.cs`, `PlayerRecord.cs`, `Program.cs`, los proyectos .NET y `CROSS_VERSION_PLAYER_IMPORT.md` en `dev/we2010ps3`.

Conclusiones:
- No son dos versiones de la misma herramienta. Python convierte archivos completos Option File PC ↔ EDIT.BIN PS3; C# aplica un perfil neutral a un registro PS3 de 220 bytes en memoria.
- Python convierte CallName +112 hacia el formato PC, pero no lo incluye en `EXPORTABLE`; cambios en ese campo se descartan al exportar.
- C# `ImportName` escribe el nombre latino +50..+95, no el japonés +4..+49. La camiseta va en +96..+111.
- C# estadísticas, altura y peso aplican reglas observadas en Player10 de PC. No está demostrada su equivalencia con la codificación que consume el motor PS3; mantener esas opciones desactivadas hasta validación diferencial o in-game.
- C# nacionalidad/apariencia no están implementadas; las opciones activas lanzan `NotSupportedException`.
- No hay lectores/adaptadores WE/PES 2008/2009; `PlayerTransferProfile` es un modelo neutral, no una cadena de importación terminada.
- Las pruebas C# cubren casos sintéticos de campos y preservación, pero no un EDIT.BIN real, una fuente WE/PES anterior ni una prueba en PS3. La documentación no declara compilación/ejecución confirmada.

Informe: `docs/PYTHON_CSHARP_BRIDGE_COMPARATIVE_AUDIT.md`.

Decisión: mantener las ramas separadas y sus responsabilidades distintas. Python sigue como puente de contenedores; C# queda como prototipo de transferencia. No se modificó código, no se fusionaron ramas y no se tocaron BIN/DLL/EXE/CSV.

Siguiente paso de mayor valor: probar en el editor una copia Aoki generada por Python y verificar guardado/exportación. Para C#, comenzar por nombre latino y camiseta con un registro real, dejando estadísticas y datos físicos apagados.


## 2026-12-13 — revalidación del workflow del puente tras documentación

Se consultó el estado de GitHub Actions para el commit `39f99c5bb45a54a6d330da7941d3c481b6582cea` en `fix/option-file-id-mapping`.

- Workflow `Option File bridge tests`, run `49195343422`, run number 36.
- Estado `completed`, conclusión `success`.
- Completaron correctamente: tests sintéticos, CLI `--help`, BIN vanilla, Aoki `BLJM60224EEDIT.BIN` y Aoki `DATA_166Duplicado.BIN`.

Esta es una revalidación CI del puente en el commit actual de documentación, no una nueva validación gráfica ni in-game. La prueba pendiente requiere abrir una copia Aoki en PRO EVO Editing Studio 2010 en Windows, guardar con otro nombre, exportar a un BIN nuevo y revisar el diff antes de cualquier prueba en PS3.


## 2026-12-13 — registro de incidencia GUI al seleccionar jugadores Aoki

Se incorpora al plan de validación manual el error previamente observado en PRO EVO Editing Studio 2010 al trabajar con `aoki_para_editor.bin`:

- Selección de Messi: `.NET ArgumentOutOfRangeException`, valor 71.
- Selección de Abe (アベ), ID 72: misma excepción, valor 119.
- Ubicación: `PROEVOEditeur2010.Editeur.Afficher_Player(Int32 SI)`, línea 6351.
- El IL de `Afficher_Player` vincula `NUDAge` a `Age`; el getter de Player10 PC devuelve byte +218 +15.

Se mantiene como hipótesis fuerte, no confirmada, que Aoki almacena edad en los bits superiores y que `(raw >> 3) + 15` sería una interpretación plausible. No se autoriza transformar +218 sin una pareja diferencial o prueba in-game. La siguiente prueba debe separar: apertura del archivo, visualización de la lista y selección individual; no guardar ni modificar edad mientras la codificación siga sin confirmar.


## 2026-12-14 — excepción NumericUpDown confirmada al seleccionar jugador Aoki

El usuario compartió el cuadro completo de excepción de PRO EVO Editing Studio 2010 al seleccionar un jugador del archivo temporal Aoki:

- `System.ArgumentOutOfRangeException`: el valor `119` no es válido para `Value`; debe estar entre `Minimum` y `Maximum`.
- El setter que falla es `System.Windows.Forms.NumericUpDown.set_Value(Decimal value)`.
- La llamada procede de `PROEVOEditeur2010.Editeur.Afficher_Player(Int32 SI)`, línea 6351, desde `listPlayer_SelectedIndexChanged`, línea 5772.
- El cuadro identifica PRO EVO Editing Studio 2010 2.0.0.0, PES2010Lib 1.0.0.0, PES2009Lib 1.5.0.0 y PES2008Lib 2.0.0.6; runtime CLR 2.0.50727.

La evidencia confirma el tipo de fallo de interfaz: el editor intenta asignar 119 a un NumericUpDown cuyo intervalo no lo admite. El cuadro no informa los valores concretos de Minimum/Maximum. Como este reporte no identifica al jugador seleccionado, no se adjudica el valor a un ID determinado.

No demuestra que el registro de 220 bytes esté corrupto ni confirma la codificación de edad PS3. La hipótesis `(raw >> 3) + 15` para +218 permanece pendiente. No se modificó código ni BIN y no se recomendó habilitar JIT.

Siguiente paso estático: localizar en el IL/diseñador la inicialización de `NUDAge` y recuperar Minimum/Maximum, además de seguir la asignación de `Player10.Age` hasta `NumericUpDown.Value`.


## 2026-12-14 — auditoría de inicialización de NUDAge y corrección del límite supuesto

Se revisaron los métodos pertinentes de `WE2010_NUDAGE_IL.txt`, los accesores de `Player10_il.txt`, el puente Python y sus pruebas. Informe: [Auditoría de inicialización de NUDAge y campo Age](docs/PLAYER10_NUDAGE_INITIALIZATION_AUDIT.md).

Resultados:
- `Player10.get_Age` lee byte +218 y suma 15; `set_Age` resta 15 y escribe el byte.
- `Editeur.Afficher_Player` carga la columna `Age` del DataTable en `NUDAge`; `Save_Players_1` toma el valor del control para la columna `Age`.
- El `InitializeComponent` del formulario principal crea y asigna `NUDAge`, pero no contiene setters explícitos identificados para `Minimum` o `Maximum`. Hay aplicación de recursos al control, y los recursos embebidos no fueron inspeccionados.
- **Corrección de atribución:** el literal 99 analizado anteriormente corresponde al `InitializeComponent` de `BAL_Editor`, no al formulario principal `Editeur`. Se retira como evidencia del máximo de NUDAge en el formulario que presenta la excepción.
- El máximo y mínimo efectivos siguen sin conocerse; no se sustituyen por los valores predeterminados de WinForms ni por el 99.
- La fórmula Aoki candidata `(raw >> 3) + 15` sigue siendo hipótesis: Messi ID 7511 raw 56 → 22 y Abe ID 72 raw 104 → 28; la distribución de 6.743 registros es plausible, pero falta par diferencial o prueba en juego.

Se confirmó que el puente de la rama mantiene +218 sin transformar y descarta su exportación. No se modificó `aoki_pc_bridge.py`, `test_aoki_pc_bridge.py`, DLL, EXE, BIN ni CSV. Tampoco se ejecutaron pruebas nuevas del puente en esta sesión.

Siguiente paso no redundante: recuperar los recursos .NET del EXE y resolver `NUDAge.Minimum/Maximum`; después validar la codificación de +218 mediante datos diferenciales o prueba controlada en PS3. Mantener el campo intacto hasta entonces.


## 2026-12-14 — recurso Editeur localizado dentro del EXE

Se recuperó el ejecutable original por GitHub en Base64 (16.679.424 bytes; blob SHA `0c641b1dedd64f0c7d29fbc8199c9a2b748b2ba5`) y se inspeccionó su estructura PE/CLR sin ejecutarlo. La tabla de recursos administrados contiene 31 entradas y una de ellas es `PROEVOEditeur2010.Editeur.resources`. El contenedor usa `System.Resources.ResourceReader` de .NET Framework 2.0, formato .resources versión 2, y declara 31.253 entradas y 20 tipos.

Este hallazgo permite continuar directamente sobre el recurso del formulario principal, pero aún no identifica las claves `NUDAge.Minimum/Maximum` ni sus valores. Se agregó `tools/Inspect-DotNetResources.ps1` para enumerar las claves y recuperar bytes/tipos sin deserializar los objetos. El script está publicado, revisado estáticamente y pendiente de ejecución en Windows. No se cambió el EXE, el puente ni los BIN.

Informe: `docs/PLAYER10_NUDAGE_INITIALIZATION_AUDIT.md`.


## 2026-12-14 — intervalo NUDAge 0–100 y explicación de la excepción de Abe

La lectura directa de `PROEVOEditeur2010.Editeur.resources` encontró ocho claves de `NUDAge` y ninguna propiedad `Minimum` o `Maximum`. La extracción IL completa no contiene llamadas `set_Minimum` ni `set_Maximum`. El control conserva, por tanto, los valores predeterminados documentados de Windows Forms: `Minimum=0`, `Maximum=100`.

Esto explica la excepción reproducida con Abe ID 72: byte +218 = 104; el getter PC suma 15 y entrega 119, que supera el máximo 100. Messi ID 7511 produce 71, dentro del intervalo; ese valor no causa esta excepción de rango. El 99 queda descartado como límite.

La hipótesis PS3 `(raw >> 3) + 15` sigue pendiente de validación independiente; resolver el intervalo del control no demuestra la codificación del juego. No se modificó el puente ni los datos originales. Informe: `docs/PLAYER10_NUDAGE_INITIALIZATION_AUDIT.md`.


## 2026-12-14 — cruce de +218 con BLJM60176EEDIT.BIN

El segundo BIN PS3 contiene 6.678 registros y conserva los mismos bytes +218 para los jugadores de control: Abe ID 72 = 104 y Messi ID 7511 = 56. Coinciden con los valores del BIN Aoki (cuyo bloque de jugadores es idéntico entre BLJM60224 y DATA_166Duplicado). Este cruce confirma que no son anomalías de una única exportación, pero no aporta un cambio diferencial de edad ni valida `raw >> 3`. Mantener el campo sin transformar. Detalles: `docs/PLAYER10_NUDAGE_INITIALIZATION_AUDIT.md`.


## 2026-12-14 — patrón +218 replicado en 6.678 registros de otro BIN

El byte +218 es múltiplo de 8 en los 6.678 registros de `BLJM60176EEDIT.BIN`. Raw 8–232; la fórmula candidata `(raw >> 3) + 15` da 16–44, con moda 23 (852 jugadores). Coincide con la distribución de los 6.743 Aoki: 13.421 registros combinados apoyan el patrón, pero no demuestran la codificación. Falta cambiar solo la edad y comparar el byte. No se modifica el puente. Informe: `docs/PLAYER10_NUDAGE_INITIALIZATION_AUDIT.md`.

## 2026-12-15 — vista de edad y nacionalidad integrada en el puente (solo lectura)

Se añadió `ps3_to_pc_editor_record()`, el subcomando `diagnose` y la opción `--no-view-conversion`. La edad se entrega al editor como `raw >> 3` y la nacionalidad como `u16 >> 3` en little-endian, únicamente en el Option File temporal; la exportación sigue partiendo del registro PS3 original y no escribe esos campos.

Resultado verificado con la base maestra (6.743 registros) y con `PES2010Lib.dll` bajo Mono: `Age` 16–44 y 0 jugadores fuera de 0..100 (sin la vista: 23–247 y 3.353 fuera); Abe 28 y JAPAN; Messi 22 y ARGENTINA. 50 jugadores con nacionalidad 1040 o 1141 sin nombre en `nationality.ini` se conservan y se marcan. 26 pruebas correctas; `from-pc` sin ediciones reproduce el BIN byte a byte.

Sigue pendiente la prueba manual en el editor de Windows. Ver `OPTION_FILE_BRIDGE_STATUS.md`, sección 9.

