# Índice maestro de investigación Player10 — WE2010 PS3

**Última consolidación:** 2026-12-14  
**Ámbito:** registros de jugador de 220 bytes, biblioteca PES2010Lib, editor PRO-EVO y datos Aoki de Winning Eleven 2010 PS3.  
**Regla:** este archivo es el punto de entrada obligatorio antes de iniciar una nueva línea de análisis. Los informes especializados conservan el detalle; este índice registra qué está resuelto, qué documento manda y qué no debe repetirse.

## 1. Identidad de la fuente PES2010Lib.dll

El archivo PES2010Lib.dll adjuntado en la conversación mide 112.128 bytes. Su Git blob SHA-1 calculado localmente es:

    20384736312a64e2c88cfdc4bd614d754549c48f

Coincide exactamente con el blob PES2010Lib.dll ya almacenado en este repositorio. Por tanto, el adjunto no es una versión nueva respecto de la DLL documentada. No hace falta volver a inspeccionar la misma DLL como si fuera una fuente independiente.

Fuentes principales:
- [PES2010Lib.dll](../../PES2010Lib.dll)
- [Player10_il.txt](../../Player10_il.txt)
- [PES2010Lib_b64.txt](../../PES2010Lib_b64.txt)
- [Auditoría general de accesores](../../PLAYER10_ACCESSORS_AUDIT.md)

## 2. Fuente de verdad y jerarquía de evidencia

Usar esta jerarquía al redactar conclusiones:

1. **IL de la DLL:** demuestra qué hace la biblioteca de PC, no necesariamente qué hace el motor PS3.
2. **IL del ejecutable editor:** demuestra el flujo del programa editor en las rutas examinadas.
3. **Comparación binaria y CSV de los BIN PS3:** demuestra valores físicos y diferencias entre archivos.
4. **Correlación con Faces.txt y Map_AFS_PES2010:** respalda el mapeo de índices de recursos.
5. **Estadística/distribución:** sirve para formular hipótesis, nunca para asignar por sí sola una semántica.
6. **Prueba dentro del juego PS3:** necesaria para confirmar el efecto visual o funcional final.

No mezclar el comportamiento de la DLL de PC con el formato que consume el motor PS3. Toda afirmación debe indicar a cuál de esas capas corresponde.

## 3. Resultados consolidados

### 3.1 Registro

- Tamaño de registro: **220 bytes**.
- Tabla principal de los BIN Aoki: comienza en 0xFC.
- Los BIN comparados contienen **6.743 registros físicos**.
- Players_AOKI.csv histórico contiene 6.678 filas; omite los últimos 65 registros. Para conteos completos usar Players_AOKI_FULL_6743.csv.

Referencias:
- [Formato del registro](../../PLAYER10_RECORD_FORMAT.md)
- [Comparación de BIN Aoki, 6.743 registros](../../PLAYER10_AOKI_6743_BIN_COMPARISON.md)
- [Base de jugadores Aoki](../../AOKI_PLAYERS_DATABASE.md)


### 3.1.1 Auditoría de HairSlot/FaceSlot en el BIN Aoki

La comprobación directa de los 6.743 registros de `BLJM60224EEDIT.BIN` encontró que todos los índices (`word >> 5`) de HairSlot y FaceSlot están dentro de las 1.500 entradas de `Faces.txt`. Los cinco bits bajos originales solo toman valores 0–7 o 25–31; en esta muestra los bits 4 y 3 siempre coinciden. El significado de esos bits continúa desconocido y se preservan íntegramente. HairSlot y FaceSlot comparten exactamente el mismo valor bajo en 2.036 jugadores (30,19%); no se presupone que sean un flag común.

Informe y fórmulas: [Rotación reversible de HairSlot/FaceSlot](FACE_SLOT_VIEW_ROTATION.md).

### 3.2 Campos de apariencia conocidos

| Offset | Campo / propiedad | Estado |
|---:|---|---|
| 163 (0xA3) | Activation / entrada de FaceMode | Acceso IL confirmado; interpretación de la DLL reconstruida |
| 164–165 (0xA4) | HairSlot | Campo de 16 bits confirmado; codificación física PS3 e interfaz DLL discrepan |
| 166–167 (0xA6) | FaceSlot | Campo de 16 bits confirmado; codificación física PS3 e interfaz DLL discrepan |
| 201 (0xC9) | SkinTexture | Acceso identificado |
| 208 (0xD0) | Byte opaco afectado por set_SkinColor | No editar |
| 212 (0xD4) | SkinColor | Getter lee este byte; setter de DLL escribe en 208 |
| 215 (0xD7) | ActivationDefault / entrada de FaceMode | Acceso IL confirmado; interpretación de la DLL reconstruida |

### 3.3 FaceMode, flags y Tape — DLL de PC

La lógica de get_FaceMode, set_FaceMode, get_HasLinkedFace, get_HasLinkedHair y Tape ya fue reconstruida a nivel de IL. La reconstrucción del setter fue comparada contra un emulador del IL para 1.048.576 combinaciones (cuatro modos, cuatro combinaciones de flags internos y todos los pares posibles de bytes A/B): cero discrepancias.

Conteos sobre la tabla física completa de 6.743 registros, aplicando las reglas de la DLL:
- Default: 6.393
- Special: 22
- Build: 156
- Scan: 172
- HasLinkedFace=true: 22
- HasLinkedHair=true: 4

**Corrección importante:** una versión anterior de PLAYER10_APPEARANCE_MODE_AUDIT.md indicaba 4.026 casos HasLinkedHair=true. Ese conteo queda descartado. El IL completo muestra que el fallback devuelve false; la corrección está documentada en la sección 16 del informe y el resultado final de 6.743 registros en la sección 17. No volver a usar 4.026.

Referencia canónica: [Reconstrucción de FaceMode y flags](../../PLAYER10_FACEMODE_RECONSTRUCTION.md).  
Referencia complementaria y correcciones históricas: [Auditoría de modos de apariencia](../../PLAYER10_APPEARANCE_MODE_AUDIT.md).

### 3.4 Slots de cabello y rostro

- La codificación física PS3 se interpreta empíricamente como palabra big-endian, con índice principal raw >> 5.
- La correlación de HairSlot y FaceSlot con Faces.txt y el mapa AFS respalda el índice principal para los casos comprobados.
- Los cinco bits inferiores observados son 0–7 y 25–31; su significado sigue sin resolverse.
- La DLL de PC usa BitConverter.ToUInt16 en Windows/x86 (little-endian), devuelve módulo 2048 y su setter reemplaza ese componente. El ejecutable inspeccionado asigna el arreglo de 220 bytes directamente en las rutas analizadas, sin byte-swap observado.
- Por lo tanto, no usar los getters/setters de la DLL para escribir directamente índices de recursos PS3. Preservar las dos palabras crudas.

Referencias:
- [Auditoría de índices HairSlot/Faces.txt](../../PLAYER10_HAIRSLOT_FACES_INDEX_AUDIT.md)
- [Revisión de endianess de accesores](../../PLAYER10_SLOT_ACCESSOR_ENDIAN_REVIEW.md)
- [Comparación raw frente a accesores](../../PLAYER10_SLOT_RAW_VS_ACCESSOR_AUDIT.md)
- [Distribución Aoki de slots](../../PLAYER10_SLOT_DISTRIBUTION_AOKI.md)
- [Flujo de carga/guardado del editor](../../PLAYER10_EDITOR_RAW_RECORD_FLOW_AUDIT.md)

### 3.5 SkinColor: setter no seguro

- get_SkinColor lee byte 212.
- set_SkinColor escribe byte 208.
- Simular set_SkinColor(get_SkinColor()) cambia byte 208 en 4.105 de 6.678 registros del CSV histórico.
- No se ha demostrado que el ejecutable invoque ese setter al guardar.
- No usar el setter ni modificar 208/212 en el escritor PS3.

Referencia: [Impacto de set_SkinColor](../../PLAYER10_SKINCOLOR_SETTER_IMPACT_AUDIT.md).

### 3.6 Barba y bigote

No hay getters/setters Beard/Mustache/Moustache/FacialHair en Player10. El mapa AFS contiene una previsualización de vello facial del menú Edit, pero no una tabla de barba por jugador. Los bytes 206–211 siguen sin asignación semántica demostrada.

Referencia: [Auditoría de vello facial](../../PLAYER10_FACIAL_HAIR_AUDIT.md).

## 4. Correcciones y trampas que no deben reabrirse sin evidencia nueva

1. **No volver a inferir FaceMode a partir de nombres de cadenas.** Las reglas exactas están en el informe IL.
2. **No tratar Activation/ActivationDefault como booleanos ni como simples máscaras independientes.** La DLL compara rangos y aplica transformaciones.
3. **No usar 4.026 como conteo HasLinkedHair.** El fallback fue corregido a false; el conteo válido sobre 6.743 registros es 4.
4. **No afirmar que los cinco bits bajos de los slots son flags de enlace.** La correlación no lo respalda.
5. **No explicar la discrepancia de slots por un byte-swap automático dentro de Player10.** set_PlayerByte solo asigna el arreglo y el flujo OF inspeccionado asigna el registro directamente.
6. **No usar los setters HairSlot/FaceSlot de la DLL para escribir códigos de recurso PS3.** La codificación física y la API DLL no coinciden.
7. **No usar set_SkinColor.** Su destino de escritura es byte 208, no 212.
8. **No convertir ausencia de propiedades Beard en prueba de que el juego no tiene barba.**
9. **No confundir los 6.678 registros del CSV histórico con los 6.743 registros físicos del BIN.**
10. **No volver a analizar el DLL adjunto como una versión nueva:** su blob SHA coincide con el DLL ya versionado.

## 5. Estado de investigación y próximos pasos

### Cerrado a nivel estático
- Formato base de 220 bytes y offsets principales.
- Inventario general de accesores Player10.
- Reglas IL de FaceMode, HasLinkedFace, HasLinkedHair y Tape.
- Inicialización de flags privados y orden de sincronización en las rutas de guardado inspeccionadas.
- Correlación principal de HairSlot/FaceSlot con Faces.txt y Map_AFS_PES2010.
- Discrepancia entre codificación física de slots y accesores de la DLL.
- Flujo de carga/guardado raw del editor en las rutas auditadas.
- Desajuste del setter SkinColor (212→208).
- Recuento completo de 6.743 registros Aoki.

### Pendiente real — prioridad

**P1. Validación del efecto en el juego PS3**
- Diseñar un experimento controlado con un único jugador y una copia del EDIT.BIN.
- Cambiar una sola variable por prueba.
- Registrar el hash, ID, offset y bytes antes/después.
- Comprobar en juego el resultado visual y conservar el original.
- No hacer escritura masiva mientras no se valide el contrato de cada campo.

**P2. Resolver low5 de HairSlot/FaceSlot**
- Agrupar por índice principal y comparar low5 dentro del mismo recurso.
- Buscar pares controlados del mismo jugador con solo low5 distinto.
- Necesita una fuente diferencial o pruebas visuales; las frecuencias existentes no bastan.

**P3. Bytes 206–211 / vello facial**
- Obtener dos archivos de la misma edición, uno con un cambio exclusivo de barba/bigote.
- Comparar los 220 bytes del mismo ID.
- Hasta entonces mantener esos bytes opacos.

**P4. Verificar el contrato de SkinColor**
- Identificar si el editor llama a set_SkinColor en el guardado.
- No corregir el offset por intuición.

**P5. Rutas no auditadas del editor**
- Solo ampliar el análisis a handlers alternativos si se identifica una ruta que no esté cubierta por Read_data_players_OF, Save_Players_OF y Save_Players_04.

## 6. Protocolo para continuar sin caer en círculos

Antes de cada nueva sesión:
1. Leer este índice.
2. Leer la sección **Estado** del informe especializado pertinente.
3. Leer las últimas entradas de PLAYER10_RESEARCH_LOG.md.
4. Comprobar si el nuevo archivo/binario tiene hash distinto de las fuentes ya registradas.
5. Escribir primero qué pregunta nueva se intenta resolver y qué evidencia nueva existe.
6. Si no hay nueva evidencia, no repetir el análisis: indicar el bloqueo y pasar al siguiente pendiente independiente.

Cada nueva entrada debe incluir:
- fecha;
- pregunta concreta;
- archivos y hashes usados;
- método;
- resultado;
- qué queda demostrado y qué no;
- archivo de informe actualizado;
- próximo paso no redundante.

**Política de cambios:** solo documentación y herramientas de análisis. Los BIN originales se mantienen sin modificar. Los experimentos deben operar sobre copias y generar archivos de salida nuevos.

## 7. Historial de documentación relacionada

- [Revisión crítica de codificación Aoki PS3 ↔ Player10 PC](../../docs/AOKI_FIELD_ENCODING_REASSESSMENT.md): correcciones a las hipótesis preliminares de edad, altura, peso, estadísticas y nacionalidad.
- [Registro cronológico de investigación](../../PLAYER10_RESEARCH_LOG.md)
- [Formato del registro](../../PLAYER10_RECORD_FORMAT.md)
- [Auditoría general de accesores](../../PLAYER10_ACCESSORS_AUDIT.md)
- [Reconstrucción de FaceMode](../../PLAYER10_FACEMODE_RECONSTRUCTION.md)
- [Flujo raw del editor](../../PLAYER10_EDITOR_RAW_RECORD_FLOW_AUDIT.md)

---
Este índice consolida el estado conocido a 2026-12-14. Si una fuente posterior contradice este documento, no borrar el hallazgo anterior: registrar la discrepancia, identificar qué fuente es más fuerte y corregir con un historial explícito.


## 8. Auditoría comparativa Python ↔ C# (2026-12-13)

Se comparó `aoki_pc_bridge.py` de `fix/option-file-id-mapping` con `PlayerTransferMapper.cs`, `PlayerTransferProfile.cs`, `PlayerRecord.cs` y las pruebas de `dev/we2010ps3`.

Conclusión: son componentes con responsabilidades distintas. Python convierte contenedores completos PC ↔ PS3 y exporta solo nombres +4..+111 y HairSlot/FaceSlot +164..+167. C# aplica un perfil neutral a un registro de 220 bytes en memoria; no lee formatos de origen ni genera EDIT.BIN.

Puntos que deben mantenerse visibles:
- Python convierte CallName +112 para lectura en PC, pero no lo incluye en los campos exportables; cambios de CallName se descartan.
- C# `ImportName` escribe solo nombre latino +50..+95; nombre japonés +4..+49 se conserva.
- C# estadísticas/altura/peso usa reglas de la DLL Player10 PC; la equivalencia con la codificación interpretada por PS3 no está validada. Mantener esos bloques desactivados hasta prueba diferencial o in-game.
- C# nacionalidad y apariencia no están implementadas; sus opciones activas lanzan `NotSupportedException`.
- No hay adaptadores de origen WE/PES 2008/2009; el perfil neutral es una estructura, no una importación terminada.
- Las pruebas C# son sintéticas y no se declara compilación/ejecución ni validación con EDIT.BIN real.

Informe completo: [Auditoría comparativa del puente Python y el mapper C#](../../docs/PYTHON_CSHARP_BRIDGE_COMPARATIVE_AUDIT.md).

No se modificó código ni se fusionaron ramas. Próximo paso: validar manualmente la apertura/guardado de una copia Aoki con el puente Python; para C#, empezar con una prueba real limitada a nombre latino y camiseta, sin activar campos físicos.


## 9. Revalidación del workflow y bloqueo manual (2026-12-13)

Se verificó el workflow `Option File bridge tests` después de las últimas actualizaciones documentales: run `49195343422`, commit `39f99c5bb45a54a6d330da7941d3c481b6582cea`, resultado `success`. Los pasos de tests sintéticos, CLI y los tres BIN (vanilla y dos Aoki) terminaron correctamente.

No cambia el límite de evidencia: GitHub Actions valida los binarios en el pipeline automatizado, pero no abre ni guarda el Option File en PRO EVO Editing Studio y no prueba el BIN en PS3. La siguiente validación requiere Windows/editor y archivos locales; no se puede simular desde el repositorio.


## 10. Incidencia de selección de jugadores en el editor (2026-12-13)

La validación GUI previa del Option File Aoki registró `.NET ArgumentOutOfRangeException` en `Afficher_Player(Int32 SI)`, línea 6351, al seleccionar Messi (valor 71) y Abe, ID 72 (valor 119). El flujo IL conecta el control `NUDAge` con `Age`; la DLL PC calcula edad como byte +218 +15. La hipótesis Aoki `(raw >> 3) + 15` da edades plausibles, pero no está validada y no debe aplicarse al BIN.

La próxima prueba manual debe distinguir apertura/listado de selección de jugador y documentar qué jugador dispara el error. No corregir +218 por conjetura.


## 11. Campo Age (+218) y control NUDAge — auditoría 2026-12-14

Informe especializado: [Inicialización de NUDAge y campo Age](../../docs/PLAYER10_NUDAGE_INITIALIZATION_AUDIT.md).

Estado consolidado:
- DLL PC: `get_Age = raw[218] + 15`; `set_Age = Age - 15`.
- Formulario principal `Editeur`: `Afficher_Player` asigna la columna DataTable `Age` a `NUDAge`; `Save_Players_1` lee el control para guardar `Age`.
- No hay setters explícitos `Minimum/Maximum` en el IL de `Editeur.InitializeComponent`, pero sí llamadas de aplicación de recursos. Sin inspeccionar los recursos embebidos, los límites reales siguen desconocidos.
- El valor 99 hallado en la inicialización de `BAL_Editor` no describe el máximo del control del formulario principal. No usar 99 ni 100 como máximo confirmado.
- La hipótesis `(raw >> 3) + 15` explica de forma plausible los ejemplos Aoki (Messi ID 7511: 56→22; Abe ID 72: 104→28) y la distribución 16–44, pero aún no está demostrada por par diferencial ni prueba in-game.
- El puente Python conserva +218 sin transformación y no exporta ese byte. No cambiar esta conducta hasta validar la codificación.

Siguiente tarea: extraer recursos .NET embebidos del EXE para resolver `NUDAge.Minimum/Maximum` y obtener un par diferencial de edad del mismo ID. Mantener los BIN originales intactos.


## 12. Recursos embebidos de Editeur — 2026-12-14

Se confirmó en la estructura PE/CLR del EXE que existe el recurso administrado `PROEVOEditeur2010.Editeur.resources`. La cabecera del contenedor .resources declara 31.253 entradas y 20 tipos. Esto permite buscar los valores de diseño de `NUDAge` sin depender solo del IL.

Extractor de solo lectura: [`tools/Inspect-DotNetResources.ps1`](../../tools/Inspect-DotNetResources.ps1). Ejecutarlo en Windows desde la raíz del repositorio; genera un inventario de claves y candidatos NUDAge/Age/Minimum/Maximum. Todavía no se ha ejecutado en Windows y no se conocen los valores efectivos del control. Ver el informe [PLAYER10_NUDAGE_INITIALIZATION_AUDIT.md](../../docs/PLAYER10_NUDAGE_INITIALIZATION_AUDIT.md).


## 13. Límite de edad del editor resuelto; formato PS3 pendiente

El recurso embebido `PROEVOEditeur2010.Editeur.resources` contiene ocho claves `NUDAge`, sin `Minimum` ni `Maximum`. La extracción IL tampoco establece esos límites. El control conserva los valores por defecto WinForms: **0–100**.

Por eso Abe ID 72 (raw +218=104; getter PC=119) dispara `ArgumentOutOfRangeException`. Messi ID 7511 (raw=56; getter=71) queda dentro del intervalo. Esto resuelve la causa inmediata del fallo de interfaz, pero no demuestra la codificación de edad PS3. Mantener +218 sin transformación hasta una prueba diferencial/in-game.

Detalles y evidencias: [auditoría NUDAge](../../docs/PLAYER10_NUDAGE_INITIALIZATION_AUDIT.md).


## 14. Confirmación cruzada de +218 en segundo BIN PS3

`BLJM60176EEDIT.BIN` contiene también Abe ID 72 con raw +218 = 104 y Messi ID 7511 con raw +218 = 56. Coincide con los BIN Aoki ya comparados; no es una pareja diferencial. La codificación de edad PS3 continúa pendiente. [Detalle](../../docs/PLAYER10_NUDAGE_INITIALIZATION_AUDIT.md).


## 15. Distribución de +218 en segundo BIN PS3

En `BLJM60176EEDIT.BIN`, 6.678/6.678 bytes +218 son múltiplos de 8. `(raw >> 3) + 15` produce 16–44 años, moda 23. Reproduce el patrón de los 6.743 Aoki (13.421 registros combinados), pero sigue siendo evidencia estadística, no una prueba diferencial. [Detalle y límites](../../docs/PLAYER10_NUDAGE_INITIALIZATION_AUDIT.md).


## 16. Cierre de la auditoría NUDAge y estado del byte +218 — 2026-12-14

**Rango del control principal del editor PC: resuelto.** El recurso `PROEVOEditeur2010.Editeur.resources` contiene ocho claves NUDAge, sin propiedades Minimum/Maximum; el IL tampoco establece esos límites. Windows Forms aplica los valores predeterminados **0–100**.

- Abe (アベ), ID 72: raw +218 = 104 → getter PC = 119 → supera el máximo y explica la excepción.
- Messi, ID 7511: raw +218 = 56 → getter PC = 71 → está dentro del rango.
- La DLL PC calcula `Age = raw + 15`; esto describe la DLL, no el formato PS3.

**Hipótesis PS3:** `(raw >> 3) + 15` produce edades plausibles. En el segundo BIN, 6.678/6.678 valores +218 son múltiplos de 8; junto con los 6.743 registros Aoki, el patrón se repite en 13.421 registros. Sigue siendo evidencia estadística, no demostración: no hay pareja diferencial del mismo jugador con cambio exclusivo de edad ni prueba controlada in-game.

**Puente:** no se implementó conversión de +218. `ps3_to_pc_record()` mantiene el byte crudo y la exportación inversa no permite escribirlo. No agregar aún `ps3_to_pc_editor_record()` ni cambiar tests/código hasta validar la semántica PS3.

Informe de detalle: [PLAYER10_NUDAGE_INITIALIZATION_AUDIT.md](../../docs/PLAYER10_NUDAGE_INITIALIZATION_AUDIT.md).

### Próximo paso no redundante

Conseguir dos Option Files de la misma edición con el mismo ID y una modificación exclusiva de edad, comparar el byte +218 y documentar hash/offset/valor antes y después. Si no se consigue esa pareja, diseñar una prueba controlada dentro del juego usando copias. Mantener los originales intactos.

## 17. Capa de visualización de edad y nacionalidad en el puente — 2026-12-15

**Decisión del usuario:** integrar `(raw >> 3) + 15` para la edad y la nacionalidad `>> 3` como **vista de solo lectura** en `aoki_pc_bridge.py` (`ps3_to_pc_editor_record()`), para que el editor pueda seleccionar jugadores. Esto actualiza el aviso de la sección 16 ("no agregar aún `ps3_to_pc_editor_record()`") **solo para la vista**: la exportación no escribe edad ni nacionalidad y el BIN original no se modifica.

- La edad sigue siendo hipótesis con evidencia estadística (16–44 años; Abe 28, Messi 22); el próximo paso no redundante de la sección 16 (par diferencial) sigue vigente.
- Con la DLL real: sin vista, `Age` va de 23 a 247 (3.353 de 6.743 fuera de 0..100); con vista, de 16 a 44.
- Nacionalidad: valor × 8 en `u16` big-endian (los 6.743 valores tienen los 3 bits bajos en 0); 6.693 de 6.743 tienen nombre en `nationality.ini`; 50 (ids 1040 y 1141) quedan sin nombre y se conservan.
- Altura, peso y estadísticas siguen sin convertirse. Su comparación PC↔PS3 por ID aparece en `OPTION_FILE_BRIDGE_STATUS.md`, sección 9.3, como hipótesis.

Detalle, pruebas y límites: [OPTION_FILE_BRIDGE_STATUS.md](../../OPTION_FILE_BRIDGE_STATUS.md), sección 9.

## 18. Auditoría integral del proyecto — 2026-12-15

La consolidación transversal de jugadores, puente Option File, prototipo C# y Master League está en [AUDITORIA_INTEGRAL_2026-12-15.md](../../AUDITORIA_INTEGRAL_2026-12-15.md). El orden de pruebas se mantiene en [ROADMAP_PRIORIDADES_2026-12-15.md](../ROADMAP_PRIORIDADES_2026-12-15.md) y las correcciones históricas en [PROJECT_DECISIONS_2026-12-15.md](../PROJECT_DECISIONS_2026-12-15.md).

Puntos que deben prevalecer:
- El puente actual sí contiene `ps3_to_pc_editor_record()` como vista temporal de edad/nacionalidad de solo lectura (sección 9 de `OPTION_FILE_BRIDGE_STATUS.md`); esto no valida la semántica nativa PS3 ni habilita exportación.
- El recuento Aoki consolidado es 6.743; el CSV histórico de 6.678 es incompleto. Algunos informes cruzados conservan cifras anteriores y deben revisarse contra hashes antes de reutilizarlos.
- El campo de camiseta +96 ocupa 16 bytes, no 46.
- El script histórico `WE2010_Latinizar.py` es obsoleto y no debe ejecutarse.
- La línea Master League está documentada en `research/money_editor/WE2010_PS3_MONEY_EDITOR_RESEARCH.md`; el editor opera sobre DATA.BIN extraído, no sobre el contenedor PS3 completo.


## 19. Rotación reversible de HairSlot/FaceSlot en la vista del editor — 2026-12-18

**Decisión autorizada:** corregir la presentación de los índices de cara y pelo dentro de la capa de vista del puente, sin modificar setters, flags ni el formato PS3 original. La conversión inversa aislada en exportación queda autorizada para que los slots editados desde la vista puedan volver al BIN sin corrupción.

- Campos: `HairSlot +164` y `FaceSlot +166`, palabras de 16 bits big-endian en el registro PS3 de 220 bytes.
- Rotación PS3 → vista PC: `pc = ((ps3 & 0x001F) << 11) | (ps3 >> 5)`.
- Rotación inversa vista PC → PS3: `ps3 = ((pc & 0x07FF) << 5) | (pc >> 11)`.
- La vista conserva el índice de 11 bits en la zona baja que consulta el getter del editor (`slot & 0x07FF`) y conserva los 5 bits bajos originales en la zona alta. No se descartan ni se reinterpretan esos 5 bits: su significado continúa desconocido.
- La inversa es exacta para los 65.536 valores posibles de 16 bits. Ejemplo comprobado: `0x4A20 → 0x0251 → 593 → 0x4A20`.
- La conversión se aplica a ambos slots solo cuando se genera la vista normal del editor. `view=False` mantiene la conversión anterior de orden de bytes, sin rotación.
- Al exportar, se compara cada slot contra su representación en la vista. Solo si cambió, se aplica la rotación inversa y se escribe big-endian sobre una copia del registro PS3 original. Un slot no editado permanece byte por byte intacto.
- No se modifican setters de la DLL, `FaceMode`, `Activation`, flag `+163`, byte `+215`, ni ningún otro flag. Tampoco se afirma que los flags sean innecesarios para que el motor PS3 aplique una cara/pelo: eso requiere prueba en consola.

### Pruebas añadidas

- Biyectividad y roundtrip de la rotación para el ejemplo `0x4A20` y para todos los valores de 16 bits.
- Presentación de HairSlot y FaceSlot rotados en el archivo temporal del editor.
- `view=False` conserva los slots sin rotación.
- Edición independiente de HairSlot y FaceSlot mantiene intacto el otro slot.
- Edición simultánea de ambos slots se desrota correctamente y pasa `verify_export`.
- La exportación continúa partiendo del BIN PS3 original y no cambia los campos no exportables.

### Límites y validación pendiente

1. No se conoce todavía el significado de los 5 bits bajos originales; se preservan íntegramente.
2. No se ha probado todavía en PS3 si cambiar únicamente el índice de cara/pelo es suficiente para que el juego muestre el recurso.
3. No se deben activar ni alterar flags por inferencia. Probar por separado índice solo, índice + flag Special y HairSlot solo, siempre con copias, hashes, diff y posibilidad de restauración.
4. Esta conversión corrige la vista/roundtrip del puente; no demuestra el formato interno de los recursos de `dtoc.img` ni resuelve la correspondencia completa entre índices y recursos.

Código y pruebas: [`aoki_pc_bridge.py`](../../aoki_pc_bridge.py) y [`test_aoki_pc_bridge.py`](../../test_aoki_pc_bridge.py).


## 20. Variación low5 dentro de índices FaceSlot/HairSlot — 2026-12-18

Nueva comparación sobre los 6.743 registros de `BLJM60224EEDIT.BIN`:

- HairSlot: 1.094 índices principales; 227 muestran más de un low5 (5.870 registros en esos grupos; máximo 14 variantes por índice).
- FaceSlot: 1.003 índices principales; solo el índice 1 muestra más de un low5 (5.741 registros y 15 variantes). Los otros 1.002 índices observados tienen un único low5 cada uno.
- HairSlot.low5 y FaceSlot.low5 coinciden en 2.036/6.743 jugadores (30,19%).
- Las combinaciones índice + Activation (+163) todavía presentan varios low5 en 464 grupos HairSlot y 13 FaceSlot; índice + ActivationDefault (+215), en 843 grupos HairSlot y 37 FaceSlot.

Esto aporta una diferencia estructural entre ambos slots, pero no identifica el significado de low5 ni demuestra que el índice FaceSlot 1 sea un recurso «por defecto». Mantener todos los bits intactos.

Informe y método: [Comparación de low5 dentro del mismo índice principal](FACE_SLOT_VIEW_ROTATION.md#comparación-de-low5-dentro-del-mismo-índice-principal).


La comparación controlada adicional encontró que, dentro de FaceSlot índice 1, 799 de 1.466 valores HairSlot exactos se asocian con varios FaceSlot.low5; en 334 grupos la variación persiste aun fijando Activation (+163) y ActivationDefault (+215). No asignar significado semántico a low5. Ver el detalle en [FACE_SLOT_VIEW_ROTATION.md](FACE_SLOT_VIEW_ROTATION.md).


### Comparación byte a byte de FaceSlot.low5 — 2026-12-18

Dentro de FaceSlot índice principal 1, se encontraron 545 subgrupos con la misma tupla `(HairSlot completo, Activation +163, ActivationDefault +215)` y más de un FaceSlot.low5. Son 334 grupos HairSlot distintos y contienen 1.560 pares cruzados. Ningún par difiere solo en FaceSlot: el par más parecido sigue presentando 46 diferencias adicionales en offsets 112–219 y 29 en offsets 0–111. Por lo tanto, el BIN de una sola edición no permite aislar el significado de low5 por correlación. Ver [el informe de comparación byte a byte](FACE_SLOT_VIEW_ROTATION.md#comparación-byte-a-byte-de-los-grupos-controlados).


### Comparación exacta entre ediciones de FaceSlot.low5 — 2026-12-18

La comparación directa por ID entre las tablas principales de `BLJM60176EEDIT.BIN` (6.676 registros) y `BLJM60224EEDIT.BIN` (6.678 registros) emparejó 5.708 jugadores. Los 45 FaceSlot completos que cambian corresponden a cambios del índice principal (`word >> 5`); **FaceSlot.low5 (`word & 0x1F`) no cambia en ninguno de los 5.708 pares**.

Como control, HairSlot.low5 sí cambia en un caso: DE SUTTER (ID 38838), de 0 a 31. Esto confirma que no debe generalizarse la estabilidad observada en FaceSlot a HairSlot. La comparación no determina la semántica de low5; conservar los bits intactos.

Informe: [resultado exacto de FaceSlot.low5 entre BLJM60176 y BLJM60224](FACE_SLOT_CROSS_EDITION_LOW5_RESULT.md).


### Flujo de llamadas a slots y modo facial en ambas rutas de guardado — 2026-12-18

Se reexaminó el IL de `PRO EVO Editing Studio 2010.exe` y se confirmó que `Read_data_players_OF`, `Save_Players_OF` y `Save_Players_04` copian registros de 220 bytes y los asignan directamente a `Player10.playerData`, sin byte-swap observado en esas rutas. Los dos guardados llaman a HairSlot y FaceSlot, luego a HasLinkedFace y HasLinkedHair, y finalmente a FaceMode. Los setters de enlace almacenan booleanos privados que consume `set_FaceMode`; este último es quien transforma Activation (+163) y ActivationDefault (+215).

Esto confirma que el orden de las llamadas importa para reproducir el comportamiento del editor, pero no valida el contrato de escritura little-endian de los slots como formato PS3. Se mantiene el puente con conversión reversible propia y preservación de low5; no usar directamente los setters DLL para escribir los índices PS3.

Informe: [confirmación del flujo de llamadas a slots y apariencia](SLOT_ACCESSOR_CALLER_FLOW_CONFIRMATION.md).
