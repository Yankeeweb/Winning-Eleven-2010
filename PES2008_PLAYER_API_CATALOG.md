# Catálogo de API de jugadores: PES2008Lib

## Fuente y método

Se inspeccionó el archivo de documentación XML `PES2008Lib.xml` del repositorio:

- Tamaño: 511.781 bytes.
- Blob SHA: `d7c06509669e449b5e63ffe3d1ed690f589a30e7`.
- Miembros XML totales: 1.531.
- Miembros bajo el espacio `PESLib.Player.`: 268.
- De esos, 179 son propiedades documentadas.

Esto es un catálogo de la API documentada, no una reconstrucción de offsets. El XML describe nombres de clases, propiedades y algunos propósitos; no expone los cuerpos IL ni demuestra cómo se codifican los campos del archivo fuente.

## 1. Clases y familias identificadas

| Clase | Miembros documentados | Área |
|---|---:|---|
| `Main` | 24 | Buffer de jugador y helpers de conversión |
| `BasicSettingsClass` | 7 | Nacionalidad, edad, pie fuerte, lesión, crecimiento |
| `PositionClass` | 16 | Posiciones registradas y roles |
| `PhysiqueClass` | 17 | Altura, peso y medidas corporales |
| `AppearanceClass` | 92 | Rostro, cabello, piel, barba y rasgos faciales |
| `SpecialAbilitiesClass` | 25 | Habilidades especiales |
| `AbilitiesClass` | 31 | 26 estadísticas y tres atributos secundarios |
| `MotionClass` | 10 | Estilos de movimiento, tiros libres y celebraciones |
| `AccessoriesClass` | 17 | Botas, muñequeras, guantes y uniforme |
| `PlayerNameClass` | 9 | Nombre, camiseta, índice y comentario |
| `Player` | 18 | Objeto raíz y subclases |

Los conteos incluyen tipos, constructores, campos y propiedades; no representan cantidades de campos binarios.

## 2. Datos básicos

La clase `BasicSettingsClass` documenta:

- `Nationality`
- `Age`
- `StrongerFoot` (Right o Left)
- `Injury`
- `GrowthType`

**Advertencia importante:** el propio XML indica que `GrowthType` no funciona y siempre devuelve -1. No usar esta propiedad como fuente fiable para importar el tipo de crecimiento.

## 3. Posiciones

`PositionClass` documenta los roles:

- GK, SW, CB, SB, DM, WB, CM, SM, AM, WF, SS, CF.
- `Registered`: posición principal.
- `FavoriteSide`: Right, Left o Both.

En Player10 PS3 se documentaron más subcampos en offsets 116–117 y 145, incluyendo `FavouredSide` con un estado `Nothing`. La API de PES2008 no documenta ese cuarto estado. No asumir equivalencia directa de enumeraciones ni de índices.

## 4. Estadísticas y habilidades

`AbilitiesClass` expone las 26 estadísticas clásicas:

Attack, Defense, Body, Stamina, TopSpeed, Acceleration, Response, Agility, DribbleAcc, DribbleSpeed, ShortPassAcc, ShortPassSpd, LongPassAcc, LongPassSpd, ShotAcc, ShotPower, ShotTech, FKAcc, Swerve, Header, Jump, Teamwork, Technique, Aggression, Mentality y GKSkill.

También documenta Condition, WeakFootFreq y WeakFootAccurancy.

`SpecialAbilitiesClass` expone habilidades que tienen correspondencia conceptual con Player10:

- Dribbling, TacticalDribbling, Position, Reaction, Playmaking, Passing.
- Scoring, Scoring1on1, PostPlayer, DFPositioning, LongShooting, Side, Centre, Penalties.
- OneTouchPass, Outside, Marking, SlideTackle, Covering, DFControl, PenaltyStopper, Stopper1on1 y LongThrow.

La correspondencia de nombres es útil para construir un perfil neutral. No demuestra que los bytes, escalas o máscaras de PES2008 sean iguales a los de WE2010 PS3.

## 5. Apariencia

La API de PES2008 es considerablemente más granular que el perfil neutral actual:

- `AppearanceClass`: FaceMode, FaceSlot, HairSlot, hasLinkedFace y hasLinkedHair.
- `BaseClass`: SkinColor, SkinTexture, WrinkleTexture, ProfileX/Y, HeadHeight/Width/Depth y FacePosition.
- `BrowsClass`: tipo, ángulo, ancho, altura, separación y profundidad.
- `EyeClass`: tipo, forma, ángulo, longitud, ancho, altura, separación, pupila y colores.
- `EarsClass`: forma, longitud, ancho y profundidad.
- `NoseClass` y `NostrillClass`: forma, longitud, ancho, tamaño, punta y fosas nasales.
- `MouthClass`: tipo, forma, ancho, posición, profundidad y parámetros de labios.
- `JawClass`: longitud, ancho y profundidad.
- `BeardClass`: tipo y color RGB.

Esta lista es una hoja de ruta para inspeccionar la DLL, no una lista de offsets del archivo PS3. Los IDs de FaceSlot/HairSlot son dependientes de recursos y no se deben copiar sin tablas de equivalencia.

## 6. Accesorios y movimiento

`AccessoriesClass` documenta:

- Boot.
- FriendshipBraceletRight/Left y sus colores.
- WristbandRight/Left y sus colores.
- Gloves, UnderShorts, UnderShortsColour, Tape, UniformSock y UniformSleeves.

`MotionClass` documenta:

- Dribble, FK, PK y DK.
- Goal1 y Goal2.
- FlipFlap y CRonaldoDribble.

Son áreas directamente relevantes para el mapa Player10 PS3 (offsets 116–117, 147–152, 161, 168–213), pero sus índices deben reconstruirse por versión. En particular, el selector Boot de PS3 tiene 32 valores y `Boots.ini` solo 25 etiquetas; no hay equivalencia confirmada con el enum PES2008.

## 7. Nombre e identidad

`PlayerNameClass` documenta:

- `Name`
- `Shirts`
- `Index`
- `LongIndex`
- `PlayerType` (Default, Extended o Edited)
- `Commentary`
- `Spacing`

Esto ayuda a separar nombre visible, nombre de camiseta, índice interno y comentario. No asumir que el índice fuente equivale al ID big-endian de 4 bytes del registro PS3: la tabla IDPlayers de cada edición es específica de esa base.

## 8. Helpers de codificación que merecen inspección

La clase `PESLib.Player.Main` documenta métodos genéricos:

- `GetValue` / `GetValue2`
- `SetValue` / `SetValue2`
- `Mask31` / `Mask15`
- `GetBinary` / `SetBinary`
- `FixValue`

Estos helpers probablemente centralizan lectura/escritura de campos codificados, pero el XML no da sus fórmulas. Inspeccionar sus cuerpos IL es la próxima acción técnica de mayor valor: permitiría identificar offsets y máscaras del formato PES2008 sin inferirlos por nombres de propiedades.

## 9. Qué puede pasar al perfil neutral actual

| Familia fuente PES2008 | Perfil neutral actual | Estado |
|---|---|---|
| Name | Name | Correspondencia conceptual; encoding por validar |
| Shirts | ShirtName | Correspondencia conceptual; longitud destino 16 bytes |
| 26 estadísticas | Statistics[26] | Correspondencia conceptual; escala y codificación fuente pendientes |
| Height / Weight | HeightCm / WeightKg | Correspondencia conceptual; escala/codificación fuente pendientes |
| Nationality | Nationality | Campo disponible, conversión destino bloqueada |
| StrongerFoot | PreferredFoot | Campo disponible, conversión destino bloqueada |
| Age | No implementado en el mapper | Campo destino 218 pendiente de codificación |
| Roles / SpecialAbilities | No implementado en el perfil | Requiere ampliar el modelo neutral |
| Face/Hair/Accessories/Motion | No implementado | Requiere tablas de recursos y codificación por edición |

## Conclusión

PES2008Lib ofrece un mapa semántico de jugador mucho más completo que el perfil neutral implementado hasta ahora. El mayor valor inmediato no es copiar datos, sino recuperar los cuerpos IL de `PESLib.Player.Main.GetValue/SetValue` y de los accesores de las clases Player. Con eso se podrá construir un lector fuente específico y después comparar jugador por jugador contra los registros PS3.

**No se ha demostrado todavía ningún offset de PES2008 a partir de este XML.**
