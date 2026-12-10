# Auditoría de getters y setters de Player10 — Winning Eleven 2010 PS3

## Alcance y método

Auditoría de solo lectura de la biblioteca .NET `PES2010Lib.dll`, centrada en la clase `PES2010Lib.Player10`. Se inspeccionaron la tabla de metadatos .NET y los cuerpos IL de los métodos de acceso. La referencia de datos sigue siendo el registro de 220 bytes del BIN Aoki.

Fuentes y huellas observadas:

| Archivo | Tamaño | SHA/blob Git |
|---|---:|---|
| `PES2010Lib.dll` | 112.128 bytes | `20384736312a64e2c88cfdc4bd614d754549c48f` |
| `BLJM60224EEDIT.BIN` | 5.632.584 bytes | `60514e384d59b3bbce003cd0fba1cf61e6aaa274` |
| `Dummy.player10` | 220 bytes | `d88c27887e2e1c8a8df6605d211975fd04503361` |
| `Players_AOKI.csv` | 3.945.324 bytes | `fe468987326d971eb4ca185fd08135aaa3a6d4df` |

La clase `Player10` contiene un campo `playerData` (Field token `0x04000009`). Los getters examinados acceden a ese arreglo mediante índices constantes. La presencia de un acceso directo demuestra el offset leído, pero no implica que el valor de salida sea siempre idéntico al byte: varios métodos aplican conversiones, comprobaciones o máscaras.

## 1. Estadísticas principales: offsets confirmados por IL

Los 26 getters de estadísticas leen un byte de `playerData` mediante `ldelem.u1`. Los índices constantes corresponden exactamente a la secuencia siguiente:

| Offset | Getter de Player10 |
|---:|---|
| 118 | Attack |
| 119 | Defence |
| 120 | BodyBalance |
| 121 | Stamina |
| 122 | TopSpeed |
| 123 | Acceleration |
| 124 | Response |
| 125 | Agility |
| 126 | DribbleAcc |
| 127 | DribbleSpeed |
| 128 | ShortPassAcc |
| 129 | ShortPassSpeed |
| 130 | LongPassAcc |
| 131 | LongPassSpeed |
| 132 | ShootAcc |
| 133 | ShootPower |
| 134 | ShootTechnique |
| 135 | FKAcc |
| 136 | Swerve |
| 137 | Header |
| 138 | Jump |
| 139 | TeamWork |
| 140 | Technique |
| 141 | Aggression |
| 142 | Mentality |
| 143 | GKSkill |

**Estado: confirmado el índice de lectura de cada estadística.** Además, la inspección de los 26 getters y setters encontró la misma regla condicional en todos:

- Getter: lee el byte. Si el valor almacenado es mayor que 99, devuelve el valor menos 128; si no, devuelve el byte sin esa resta.
- Setter: comprueba el byte que ya estaba almacenado en esa posición. Si era mayor que 99, suma 128 al nuevo valor antes de escribirlo; si no, escribe el nuevo valor directamente.
- Los setters terminan escribiendo un byte en el índice correspondiente.

Esto demuestra una representación condicional en la DLL de PC. **No debemos aplicar automáticamente esa transformación a los bytes del BIN Aoki de PS3.** Por ejemplo, la fila ABE de `Players_AOKI.csv` contiene valores crudos como 126, 145 y 153; aplicar la regla del getter de PC a 126 daría -2. Esa diferencia exige una validación cruzada con una fuente de estadísticas conocida del mismo jugador y de la misma edición antes de afirmar que la codificación es idéntica.

Los cuerpos IL contienen lógica adicional y el CSV conserva deliberadamente los valores originales como bytes crudos.

## 2. Campos de identidad y control anteriores a las estadísticas

| Offset | Método / campo | Hallazgo IL | Estado |
|---:|---|---|---|
| 112–113 | CallName | El getter usa el bloque desde el índice 112 y una rutina auxiliar. | Identificado |
| 114 | Spacing | Getter y setter acceden a `playerData[114]`. | Confirmado offset |
| 115 | ActiveCallname | Getter y setter acceden a `playerData[115]`; hay conversión lógica. | Confirmado offset |
| 116 | StrongerFoot | Accede a `playerData[116]` y aplica operaciones de módulo/comparación. | Confirmado como campo codificado |
| 117 | Registered | Accede a `playerData[117]` y divide el valor para mapearlo a estados. | Confirmado como campo codificado |

El mapa de subcampos de StrongerFoot y Registered está reconstruido en [PLAYER10_SECONDARY_ATTRIBUTES_SKILLS_AUDIT.md](PLAYER10_SECONDARY_ATTRIBUTES_SKILLS_AUDIT.md): ambos comparten bytes con estilos y otros componentes.

## 3. Lesión, reputación y crecimiento

| Offset | Propiedad | Hallazgo IL | Estado |
|---:|---|---|---|
| 144 | Injury / WeakFootFreq | Injury usa byte/64; WeakFootFreq usa (byte%64)/8 + 1. | Subcampos identificados |
| 149 | Reputation / FlipFlap / Cruyff_Turn | Reputation = byte%8; otros getters consultan componentes 32 y 64. | Subcampos identificados; setters con advertencias |
| 150 | GrowthType | Getter y setter acceden directamente a `playerData[150]`. | Confirmado offset |

El resto de los bytes 145–148 y 151–159 no queda explicado por esta inspección. No asignarles funciones por proximidad.

## 4. Altura, peso y edad

| Offset | Propiedad | Hallazgo IL |
|---:|---|---|
| 160 | Height | Acceso al byte 160; el getter/setter incluyen comprobaciones de rango. |
| 161 | Weight | Acceso al byte 161; el getter/setter incluyen comprobaciones de rango. |
| 218 | Age | Acceso al byte 218; el setter limita el valor. |

Los offsets quedan confirmados como puntos de acceso del modelo. Los rangos y transformaciones exactos deben documentarse por separado antes de construir un escritor binario.

## 5. Rostro y cabello: campos de dos bytes

Los métodos `get_HairSlot` y `set_HairSlot` trabajan desde el offset 164. Los métodos `get_FaceSlot` y `set_FaceSlot` trabajan desde el offset 166.

La evidencia IL identifica:

- `BitConverter.ToUInt16(byte[], int)` para leer los valores.
- `BitConverter.GetBytes(...)` y `Buffer.BlockCopy(...)` en las rutinas de escritura.

Por lo tanto:

| Offset | Tamaño | Propiedad | Estado |
|---:|---:|---|---|
| 164–165 | 2 bytes | HairSlot | Confirmado como palabra de 16 bits |
| 166–167 | 2 bytes | FaceSlot | Confirmado como palabra de 16 bits |

En el entorno x86/.NET del editor, `BitConverter` interpreta estos valores en little-endian. La interpretación de los bits internos y los rangos válidos de IDs todavía debe contrastarse con los recursos de modelos.

## 6. Flags de apariencia y modo facial

La inspección encontró los siguientes métodos de `Player10`:

- `get_Activation` / `set_Activation`: acceden a `playerData[163]` y llaman a rutinas auxiliares.
- `get_ActivationDefault` / `set_ActivationDefault`: acceden a `playerData[215]` y llaman a rutinas auxiliares.
- `get_FaceMode` / `set_FaceMode`: consultan y modifican combinaciones de bits que involucran los bytes 163 y 215.
- `get_HasLinkedHair` y `get_HasLinkedFace`: consultan ambos bytes y evalúan múltiples máscaras.
- Los setters `set_HasLinkedHair` y `set_HasLinkedFace` actualizan campos internos del objeto (`HasLinkedHair2` y `HasLinkedFace2`); no escriben directamente un byte de `playerData`.

Esto corrige la idea de que toda la apariencia estaría contenida en un único byte 163: hay al menos dos bytes implicados en los estados de activación/vinculación y modo facial, 163 y 215.

| Offset | Campo | Estado |
|---:|---|---|
| 163 | Activation / flags de apariencia | Confirmado como entrada del getter/setter |
| 215 | ActivationDefault / flags adicionales | Confirmado como entrada del getter/setter |

No se han identificado getters o setters llamados Beard, Mustache, Moustache o FacialHair en la clase Player10. Esto **no demuestra** que barba y bigote no existan en el juego: podrían estar incluidos en el modelo facial, en FaceMode o en datos de recursos externos.

## 7. Color de piel

`get_SkinColor` lee `playerData[212]`, divide el byte por 32 y resta 1 al resultado. Por tanto, el getter deriva el color de piel de la parte alta del byte 212; no utiliza el byte completo como un ID simple.

El setter también modifica el byte 212. La separación exacta de los bits restantes queda pendiente de contrastar con registros y modelos.

## 8. Nacionalidad

`get_Nationality` y `set_Nationality` usan `BitConverter.ToUInt16` y rutinas auxiliares desde el offset 216. El campo ocupa los bytes 216–217 y contiene subcampos/flags; no debe interpretarse como un byte independiente.

| Offset | Tamaño | Propiedad | Estado |
|---:|---:|---|---|
| 216–217 | 2 bytes | Nationality | Confirmado como palabra de 16 bits codificada |

## 9. Importación y exportación .player10: rutinas verificadas

Se inspeccionaron los cuerpos IL de estos handlers de la clase `PROEVOEditeur2010.Editeur` dentro de `PRO EVO Editing Studio 2010.exe`:

- `ImportPlayerFromplayer10FileToolStripMenuItem1_Click` (MethodDef row 8917).
- `ExportPlayerplayer10ToolStripMenuItem_Click` (MethodDef row 8920).

### Exportación

La rutina de exportación:

1. Crea un arreglo `System.Byte[220]` para el registro que va a exportar.
2. Calcula el desplazamiento del registro en el arreglo plano `Players_Data` como `220 * índice`.
3. Ejecuta `System.Buffer.BlockCopy` con longitud 220, copiando el registro completo al arreglo nuevo.
4. Escribe el arreglo mediante `FileSystemProxy.WriteAllBytes`.

**Confirmado:** la exportación genera un archivo de 220 bytes que contiene el registro completo, incluidos los cuatro bytes de ID.

### Importación

La rutina de importación:

1. Lee el archivo seleccionado mediante `System.IO.File.ReadAllBytes`.
2. Usa `System.Buffer.BlockCopy` con origen en el offset 4 del archivo y longitud 216.
3. Calcula el destino en `Players_Data` como `4 + (220 * índice)`.

Por tanto, el importador copia los bytes del archivo `+4..+219` al registro de destino `+4..+219`. **No copia los cuatro bytes iniciales del archivo importado**: conserva el ID que ya tenía el jugador de destino.

La llamada de copia requiere que el archivo de entrada tenga al menos 220 bytes. No se ha demostrado todavía una comprobación previa de tamaño exacto; cualquier byte posterior al 219 no participa en esta copia.

### Consecuencia

El formato exportado es un registro completo de 220 bytes, pero la importación es deliberadamente asimétrica: reemplaza nombre japonés, nombre latino, nombre de camiseta y datos +112..+219, mientras conserva el ID del registro de destino.

Esto demuestra la serialización práctica del archivo `.player10` para el editor. No demuestra que todos los programas externos deban interpretar el ID importado del mismo modo.

`Dummy.player10` tiene exactamente 220 bytes. Empieza con un ID nulo y el nombre japonés de prueba `ダミー` en +4; su bloque de datos empieza en +112.

## 10. Precauciones y tareas siguientes

1. No utilizar el CRC32 del script anterior sin seguir la auditoría específica de CRC32 y el alcance completo del archivo.
2. No escribir 46 bytes en +96: el nombre de camiseta ocupa 16 bytes.
3. No tratar como escalares simples StrongerFoot, Registered, Injury, Reputation, HairSlot, FaceSlot, SkinColor o Nationality; consultar las auditorías especializadas.
4. Usar las reconstrucciones de FaceMode, Activation y ActivationDefault en 163/215; quedan pendientes pruebas visuales en el juego.
5. Completar la investigación de los offsets opacos y revisar cualquier setter que dependa de índices locales.
6. No usar `set_SkinColor` de la DLL como referencia de escritura: lee 212 y escribe 208.
7. No implementar escritura en el BIN hasta que cada campo tenga una transformación documentada y una prueba de preservación de los demás bytes.

## Fuentes del repositorio

- [PES2010Lib.dll](https://github.com/Yankeeweb/Winning-Eleven-2010/blob/main/PES2010Lib.dll)
- [BLJM60224EEDIT.BIN](https://github.com/Yankeeweb/Winning-Eleven-2010/blob/main/BLJM60224EEDIT.BIN)
- [Dummy.player10](https://github.com/Yankeeweb/Winning-Eleven-2010/blob/main/Dummy.player10)
- [Players_AOKI.csv](https://github.com/Yankeeweb/Winning-Eleven-2010/blob/main/Players_AOKI.csv)
- [PLAYER10_RECORD_FORMAT.md](https://github.com/Yankeeweb/Winning-Eleven-2010/blob/main/PLAYER10_RECORD_FORMAT.md)
- [AOKI_PLAYERS_DATABASE.md](https://github.com/Yankeeweb/Winning-Eleven-2010/blob/main/AOKI_PLAYERS_DATABASE.md)

**Modo de trabajo:** solo lectura sobre los BIN originales. Este documento registra el análisis de la DLL; no modifica archivos del juego.


## 11. Auditorías específicas ampliadas

- [Posiciones, estadísticas secundarias y habilidades (116–159)](PLAYER10_SECONDARY_ATTRIBUTES_SKILLS_AUDIT.md).
- [Distribución empírica Aoki de atributos secundarios y apariencia](PLAYER10_AOKI_SECONDARY_FIELDS_DISTRIBUTION.md).
- [Apariencia, accesorios y equipamiento (161–213)](PLAYER10_APPEARANCE_ACCESSORIES_AUDIT.md).
- [Modos de apariencia y flags 163/215](PLAYER10_APPEARANCE_MODE_AUDIT.md).
- [Reconstrucción FaceMode y HasLinkedHair](PLAYER10_FACEMODE_RECONSTRUCTION.md).
- [Bytes opacos sin propiedad identificada](PLAYER10_UNMAPPED_BYTES_AUDIT.md).
- [Consistencia getter/setter](PLAYER10_GETTER_SETTER_CONSISTENCY_AUDIT.md).
