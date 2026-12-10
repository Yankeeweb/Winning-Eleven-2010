# Player10: posiciones, atributos secundarios y habilidades (offsets 116–159)

## Alcance y método

Auditoría estática de solo lectura de los cuerpos IL de la clase `PES2010Lib.Player10`, usando el volcado `Player10_il.txt` (315 métodos). Se revisaron getters y setters para separar los valores crudos de las transformaciones que presenta el editor.

**Regla de interpretación:** las fórmulas describen el comportamiento de la DLL. No convierten automáticamente cada campo en un byte independiente ni demuestran por sí solas que el motor PS3 use exactamente la misma interfaz semántica. Los setters suelen sumar o restar el componente que editan; no deben sustituirse por escrituras completas del byte.

## 1. Resumen de los campos

| Offset | Propiedades observadas | Estructura |
|---:|---|---|
| 116 | StrongerFoot, FavouredSide, PenaltyKickStyle, FreeKickStyle | Varios subcampos |
| 117 | Registered, DribblingStyle, DropKickStyle | Posición principal + dos estilos |
| 118–143 | 26 estadísticas y 26 getters de rol/habilidad | Valor numérico y estado adicional codificado |
| 144 | Injury, WeakFootFreq | Dos componentes y bits bajos sin getter |
| 145 | ConditionFitness, WeakFootAcc, FavouredSide | Tres componentes |
| 146 | Ocho habilidades booleanas | Ocho bits |
| 147 | GoalCelebration1, S21 | Valor de celebración y estado adicional |
| 148 | GoalCelebration2, LongThrow | Valor de celebración y estado adicional |
| 149 | Reputation, FlipFlap, Cruyff_Turn | Valor bajo y estados adicionales |
| 150 | GrowthType | Byte directo |
| 151 | CR7, One_Footed_Roulette, Classical_Roulette, Special_Curling_Shot | Componentes dentro del byte |
| 152 | Chip_Ball, Special_Step_Over | Dos bits bajos identificados |
| 153 | P03, P02, P01, C01_Def, C01_Bal, C01_Att, B153_02, B153_01 | Ocho componentes; C01_Att tiene getter agregado |
| 154 | P04–P11 | Ocho bits |
| 155 | P12–P19 | Ocho bits |
| 156 | B156 | Acceso crudo |
| 157 | P20, P21, B157 | Dos bits identificados y acceso crudo |
| 158–159 | Sin propiedad nombrada localizada | Pendiente |

## 2. Bytes 116–117: pie, posición y estilos

### Offset 116

- `StrongerFoot`: calcula `(byte116 % 32) % 2`; valor impar = Left, par = Right.
- `PenaltyKickStyle`: `floor(byte116 / 32) + 1`.
- `FreeKickStyle`: `floor((byte116 % 32) / 2) + 1`.
- `FavouredSide` también consulta el bit bajo de este byte para decidir cuál de los lados se considera primero.

Los cuatro métodos comparten el byte. El setter de cada estilo conserva los componentes que no está editando mediante restas y sumas.

### Offset 117

- `Registered`: `floor(byte117 / 16)`, traducido a la posición principal:

| Cociente | Valor |
|---:|---|
| 0 | GK |
| 1 | Sin caso explícito; el getter termina usando el fallback GK |
| 2 | SWP |
| 3 | CB |
| 4 | SB |
| 5 | DMF |
| 6 | WB |
| 7 | CMF |
| 8 | SMF |
| 9 | AMF |
| 10 | WF |
| 11 | SS |
| 12 | CF |
| Otros | Fallback GK |

- `DribblingStyle`: `((byte117 % 16) % 4) + 1`.
- `DropKickStyle`: `floor((byte117 % 16) / 4) + 1`.

El byte 117 no es una posición escalar simple: el nibble alto contiene el código principal y el nibble bajo contiene los dos estilos.

### FavouredSide

El getter calcula `byte145 / 64` y lo interpreta así:

| Resultado | Valor devuelto |
|---:|---|
| 0 | Lado asociado a StrongerFoot |
| 1 | Lado opuesto |
| 2 | Both |
| 3 o superior | Nothing |

Por eso, la lectura de FavouredSide necesita ambos bytes, 116 y 145.

## 3. Bytes 118–143: los atributos también exponen estados de rol/habilidad

Además de los 26 getters numéricos, la clase contiene getters booleanos que leen estos mismos bytes y devuelven true cuando el valor crudo es **mayor que 99**.

| Offset | Getter booleano |
|---:|---|
| 118 | GK |
| 119 | CWP |
| 120 | CB |
| 121 | SB |
| 122 | DMF |
| 123 | WB |
| 124 | CMF |
| 125 | SMF |
| 126 | AMF |
| 127 | WF |
| 128 | SS |
| 129 | CF |
| 130 | Penalties |
| 131 | Centre |
| 132 | Dribbling |
| 133 | TacticalDribbling |
| 134 | Positionning |
| 135 | Reaction |
| 136 | Playmaking |
| 137 | Passing |
| 138 | Scoring |
| 139 | Shot1on1 |
| 140 | PostPlayer |
| 141 | DFPositionning |
| 142 | ShootFromDistance |
| 143 | Side |

Los getters numéricos de las estadísticas usan la misma condición `raw > 99`: cuando se cumple, devuelven `raw - 128`; de lo contrario devuelven el byte sin esa resta.

**Consecuencia:** estos offsets no se deben editar como si el byte contuviera exclusivamente una estadística. La DLL superpone una interpretación booleana de rol/habilidad sobre el mismo valor. Los valores crudos 100–127 merecen una validación específica: el getter numérico también les resta 128, aunque esa resta produzca un resultado negativo.

## 4. Offset 144: lesión y frecuencia del pie débil

- `Injury`: `floor(byte144 / 64)`; el getter traduce 0 = C, 1 = B, 2 = A y usa C como fallback para otros valores.
- `WeakFootFreq`: `floor((byte144 % 64) / 8) + 1`, valores presentados de 1 a 8.
- Los tres bits inferiores de byte 144 no son expuestos por estos dos getters.

Los setters de Injury y WeakFootFreq usan operaciones de preservación parcial; no escribir un valor completo de Injury o WeakFootFreq sobre el byte.

## 5. Offset 145: condición, precisión del pie débil y lado preferido

- `ConditionFitness`: `(byte145 % 64) % 8 + 1`.
- `WeakFootAcc`: `floor((byte145 % 64) / 8) + 1`.
- `FavouredSide`: `floor(byte145 / 64)`, combinado con el bit bajo de byte 116 según la sección 2.

La estructura separa los bits bajos para ConditionFitness, los siguientes tres para WeakFootAcc y la parte alta para FavouredSide. Los setters observados conservan los otros componentes al cambiar cada propiedad.

## 6. Offset 146: ocho habilidades booleanas

Los getters extraen los siguientes valores individuales y los setters correspondientes suman/restan el incremento indicado:

| Getter | Incremento | Componente |
|---|---:|---|
| OneTouchPass | 1 | bit 0 |
| OutsideOfTheBoot | 2 | bit 1 |
| Marking | 4 | bit 2 |
| SlidingTackle | 8 | bit 3 |
| Covering | 16 | bit 4 |
| DFControl | 32 | bit 5 |
| PenaltyStopper | 64 | bit 6 |
| Stopper1on1 | 128 | bit 7 |

Para este byte, la correspondencia de los ocho componentes está respaldada directamente por los getters y setters IL. Al editar conviene usar los setters equivalentes o una operación que preserve todos los bits no seleccionados.

## 7. Bytes 147–148: celebraciones, S21 y LongThrow

### Offset 147

- `GoalCelebration1`: devuelve el byte crudo si es `<= 71`; si es `> 71`, devuelve `byte - 128`.
- `S21`: devuelve true cuando `floor(byte147 / 128) > 0`; su setter suma o resta 128.
- `set_GoalCelebration1` conserva el estado detectado por el umbral `> 71`: escribe el nuevo valor directamente si el byte actual es `<= 71`, o escribe `nuevo + 128` si es `> 71`.

### Offset 148

- `GoalCelebration2`: aplica la misma regla de `<= 71` / `> 71` y resta 128 en el segundo caso.
- `LongThrow`: el getter devuelve true cuando `byte148 > 71`; el setter suma 128 para activarlo si el valor actual es `< 72`, y resta 128 para desactivarlo si el valor actual es `> 71`.

**Precaución:** los umbrales del getter son exactamente 71/72, no una comprobación genérica del bit 7. En valores fuera del rango normal esperado (por ejemplo, 72–127), el setter que resta 128 puede provocar underflow. No normalizar estos bytes sin comprobar antes los valores reales de los registros.

## 8. Bytes 149–152: reputación y habilidades especiales

### Offset 149

- `Reputation`: `byte149 % 8`.
- `FlipFlap`: getter `floor(byte149 / 64) > 0`; setter suma/resta 64.
- `Cruyff_Turn`: el getter extrae el componente 32 dentro de los siete bits inferiores; setter suma/resta 32.

La condición del getter FlipFlap es literalmente `byte / 64 > 0`, no una prueba aislada de un solo bit para cualquier byte arbitrario. La representación normal debe validarse antes de tratarlo como una máscara simple.

### Offset 150

- `GrowthType`: getter y setter leen/escriben el byte completo.

### Offset 151

- `CR7`: getter `floor(byte151 / 64) > 0`; setter suma/resta 64.
- `One_Footed_Roulette`: componente 8.
- `Classical_Roulette`: componente 4.
- `Special_Curling_Shot`: componente 2.

Los tres últimos getters consultan los seis bits inferiores. No se encontró un getter nombrado para el componente 1 de este byte.

### Offset 152

- `Chip_Ball`: componente 2.
- `Special_Step_Over`: componente 1.

Los getters consultan los dos bits bajos; no asignar significado a los demás bits por analogía.

## 9. Bytes 153–157: grupos P y C

### Offset 153

| Getter | Componente |
|---|---:|
| P03 | 128 |
| P02 | 64 |
| P01 | 32 |
| C01_Def | 16 |
| C01_Bal | 8 |
| B153_02 | 2 |
| B153_01 | 1 |

`C01_Att` tiene una particularidad importante: su **getter** devuelve true si cualquiera de los componentes 4, 2 o 1 está activo. Su **setter**, sin embargo, consulta el componente 4 para decidir si suma o resta 4. Por tanto, getter y setter no describen un booleano aislado simétrico. No implementar C01_Att como una máscara independiente sin conservar y probar los componentes 1 y 2.

### Offset 154

| Getter | Componente |
|---|---:|
| P04 | 1 |
| P05 | 2 |
| P06 | 4 |
| P07 | 8 |
| P08 | 16 |
| P09 | 32 |
| P10 | 64 |
| P11 | 128 |

### Offset 155

| Getter | Componente |
|---|---:|
| P12 | 1 |
| P13 | 2 |
| P14 | 4 |
| P15 | 8 |
| P16 | 16 |
| P17 | 32 |
| P18 | 64 |
| P19 | 128 |

### Offsets 156–157

- Offset 156: `B156` lee y escribe el byte completo; no se encontró otro getter nombrado para ese byte.
- Offset 157: `P20` consulta el componente 1 y `P21` el componente 2. `B157` lee/escribe el byte completo.

No se asigna significado a los componentes restantes de 156–157.

## 10. Precauciones para una futura herramienta

1. Mantener siempre el byte crudo original junto al valor interpretado por el getter.
2. No escribir bytes completos cuando varios getters/setters comparten el mismo offset.
3. Preservar los componentes no modificados al cambiar una propiedad.
4. No confundir los getters booleanos de 118–143 con campos independientes: comparten byte con las estadísticas.
5. Validar los rangos de Injury, GoalCelebration y LongThrow antes de reproducir setters que pueden producir underflow/overflow.
6. Tratar C01_Att como caso especial: getter agregado y setter que modifica el componente 4.
7. Los offsets 158–159 permanecen sin propiedad nombrada en esta clase.

## Estado

- Offsets y operaciones descritos arriba: **identificados directamente en los cuerpos IL de Player10**.
- Interpretación de los componentes numéricos y booleanos del editor: **identificada a nivel de getter/setter**.
- Distribución estadística de estos valores en los 6.678 jugadores Aoki: **no calculada en este informe**.
- Equivalencia de todas estas representaciones con la interpretación del motor PS3: **pendiente de validación en juego**.

## Fuentes

- `Player10_il.txt` — volcado de los 315 métodos de `PES2010Lib.Player10`.
- `PLAYER10_ACCESSORS_AUDIT.md` — offsets y reglas generales de los accesores.
- `PLAYER10_RECORD_FORMAT.md` — formato de registro de 220 bytes.
- `Players_AOKI.csv` — datos crudos de los 6.678 registros.
- `PES2010Lib.dll` — biblioteca inspeccionada.


## 11. Empirical Aoki distribution and setter edge cases

The distribution of the 6,678 Aoki records is documented in [PLAYER10_AOKI_SECONDARY_FIELDS_DISTRIBUTION.md](PLAYER10_AOKI_SECONDARY_FIELDS_DISTRIBUTION.md).

Two setter asymmetries are important:

- `FlipFlap` getter is true for byte 149 >= 64, but its setter subtracts only 64. In 830 Aoki records byte 149 is >=128, so a single `set_FlipFlap(false)` leaves the getter true.
- `CR7` getter is true for byte 151 >= 64, but its setter subtracts only 64. In 1,188 Aoki records byte 151 is >=128, so a single `set_CR7(false)` leaves the getter true.

`LongThrow` also has 13 Aoki records with byte 148 in 72–127; the false setter subtracts 128 and can underflow on those records.
