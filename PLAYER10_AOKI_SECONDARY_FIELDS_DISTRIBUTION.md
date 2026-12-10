# Player10: distribución empírica de atributos secundarios y apariencia (Aoki)

## Fuente y método

Se recorrieron los **6.678 registros** de `Players_AOKI.csv` (61 columnas; SHA del blob: `fe468987326d971eb4ca185fd08135aaa3a6d4df`). Se usaron los bytes crudos exportados en el CSV y se aplicaron las fórmulas de getters reconstruidas desde `Player10_il.txt`.

No se modificó ningún archivo de juego. Las cifras siguientes describen los registros Aoki del CSV, no todos los jugadores posibles del formato.

## 1. Offset 117: posición principal

El getter calcula `floor(byte117 / 16)`.

| Código | Resultado del getter | Registros |
|---:|---|---:|
| 0 | GK | 5.938 |
| 1 | Fallback GK (sin caso explícito) | 32 |
| 2 | SWP | 38 |
| 3 | CB | 46 |
| 4 | SB | 332 |
| 5 | DMF | 0 |
| 6 | WB | 1 |
| 7 | CMF | 0 |
| 8 | SMF | 175 |
| 9 | AMF | 0 |
| 10 | WF | 9 |
| 11 | SS | 0 |
| 12 | CF | 107 |
| **Total** | | **6.678** |

El código 1 aparece en 32 registros, pero el getter no tiene una rama para él y termina devolviendo GK.

## 2. Offsets 144–145: lesión, pie débil, condición y lado preferido

### Injury (offset 144)

| Código crudo `floor(byte144 / 64)` | Resultado | Registros |
|---:|---|---:|
| 0 | C | 33 |
| 1 | B | 4.114 |
| 2 | A | 2.298 |
| 3 | Fallback C | 233 |

### WeakFootFreq (offset 144)

| Valor mostrado | Registros |
|---:|---:|
| 1 | 7 |
| 2 | 897 |
| 3 | 1.857 |
| 4 | 56 |
| 5 | 13 |
| 6 | 1.591 |
| 7 | 2.193 |
| 8 | 64 |

### WeakFootAcc (offset 145)

| Valor mostrado | Registros |
|---:|---:|
| 1 | 9 |
| 2 | 974 |
| 3 | 1.966 |
| 4 | 107 |
| 5 | 10 |
| 6 | 1.439 |
| 7 | 2.086 |
| 8 | 87 |

### ConditionFitness (offset 145)

| Valor mostrado | Registros |
|---:|---:|
| 1 | 1.150 |
| 2 | 107 |
| 3 | 2.509 |
| 4 | 0 |
| 5 | 992 |
| 6 | 43 |
| 7 | 1.877 |
| 8 | 0 |

Los valores 4 y 8 no aparecen en este conjunto Aoki.

### FavouredSide

Calculado combinando byte 116 y byte 145 mediante el getter:

| Resultado | Registros |
|---|---:|
| Left | 3.588 |
| Right | 56 |
| Both | 2.810 |
| Nothing | 224 |

## 3. Getters de rol/habilidad superpuestos a los atributos 118–143

Cada getter booleano devuelve true cuando el byte crudo correspondiente es mayor que 99.

| Offset | Getter | True |
|---:|---|---:|
| 118 | GK | 5.747 |
| 119 | CWP | 4.829 |
| 120 | CB | 6.663 |
| 121 | SB | 6.669 |
| 122 | DMF | 6.669 |
| 123 | WB | 6.671 |
| 124 | CMF | 6.651 |
| 125 | SMF | 6.678 |
| 126 | AMF | 6.523 |
| 127 | WF | 6.531 |
| 128 | SS | 6.540 |
| 129 | CF | 6.580 |
| 130 | Penalties | 6.596 |
| 131 | Centre | 6.641 |
| 132 | Dribbling | 5.915 |
| 133 | TacticalDribbling | 6.665 |
| 134 | Positionning | 5.982 |
| 135 | Reaction | 5.920 |
| 136 | Playmaking | 5.884 |
| 137 | Passing | 6.039 |
| 138 | Scoring | 6.664 |
| 139 | Shot1on1 | 6.641 |
| 140 | PostPlayer | 6.391 |
| 141 | DFPositionning | 6.631 |
| 142 | ShootFromDistance | 6.677 |
| 143 | Side | 6.678 |

Estos resultados refuerzan que los bytes contienen dos interpretaciones: el getter numérico y el getter booleano de rol/habilidad.

## 4. Offset 146: habilidades booleanas

| Getter | Registros true |
|---|---:|
| OneTouchPass | 82 |
| OutsideOfTheBoot | 58 |
| Marking | 117 |
| SlidingTackle | 282 |
| Covering | 253 |
| DFControl | 397 |
| PenaltyStopper | 589 |
| Stopper1on1 | 266 |

## 5. Offsets 147–148: celebraciones y LongThrow

### Offset 147

- `GoalCelebration1` tiene byte crudo mayor que 71 en 82 registros.
- 50 registros tienen valores 72–127.
- 32 registros tienen valores 128 o superiores.
- `S21` devuelve true en 32 registros.

Los 50 casos 72–127 son relevantes porque el getter de GoalCelebration1 no resta 128 en ese rango, mientras que sí lo hace a partir de 128.

### Offset 148

- `LongThrow` devuelve true en 16 registros.
- 13 de esos registros tienen valores crudos 72–127.
- 3 tienen valores 128 o superiores.
- No hay valores 200 o superiores en este conjunto.

**Riesgo confirmado por la combinación de datos e IL:** el setter `set_LongThrow(false)` resta 128 a cualquier valor mayor que 71. En los 13 registros con valores 72–127, esa resta produce underflow en un byte. No ejecutar ese setter sin validar el rango.

## 6. Offsets 149–157: reputación y habilidades

### Offset 149

| Getter/valor | Resultado |
|---|---:|
| Reputation = 0 | 6.546 |
| Reputation = 1 | 31 |
| Reputation = 2 | 7 |
| Reputation = 3 | 0 |
| Reputation = 4 | 76 |
| Reputation = 5 | 15 |
| Reputation = 6 | 3 |
| Reputation = 7 | 0 |
| FlipFlap true | 2.497 |
| Cruyff_Turn true | 2.541 |

El getter de FlipFlap es `floor(byte149 / 64) > 0`, y el setter resta solo 64 al desactivarlo. Hay **830** registros con byte 149 igual o superior a 128; al restar 64, el resultado sigue siendo 64 o superior y el getter continúa devolviendo true. Es una asimetría del setter que debe respetarse en cualquier editor.

### Offset 150: GrowthType

El getter devuelve el byte completo. Valores más frecuentes:

| Valor crudo | Registros |
|---:|---:|
| 3 | 1.070 |
| 198 | 420 |
| 52 | 354 |
| 58 | 254 |
| 47 | 252 |
| 42 | 249 |
| 53 | 206 |
| 54 | 162 |
| 48 | 157 |
| 4 | 150 |
| 87 | 133 |
| 56 | 128 |
| 63 | 120 |
| 76 | 111 |
| 55 | 103 |

No se asigna significado futbolístico a estos códigos sin otra fuente.

### Offset 151

| Getter | Registros true |
|---|---:|
| CR7 | 1.205 |
| One_Footed_Roulette | 347 |
| Classical_Roulette | 6.391 |
| Special_Curling_Shot | 69 |

El getter CR7 calcula `floor(byte151 / 64) > 0`, no una prueba aislada de 0x40. Hay **1.188** registros con byte 151 igual o superior a 128. El setter desactiva restando 64; en esos 1.188 registros el resultado sigue siendo 64 o superior, por lo que el getter continúa devolviendo true. La propiedad no debe implementarse como un bit booleano ordinario sin reproducir y probar esta anomalía.

### Offset 152

| Getter | Registros true |
|---|---:|
| Chip_Ball | 4.620 |
| Special_Step_Over | 3.286 |

### Offset 153

| Getter | Registros true |
|---|---:|
| P03 | 2.858 |
| P02 | 4.037 |
| P01 | 1.711 |
| C01_Def | 1.393 |
| C01_Bal | 3.928 |
| C01_Att (getter agregado: componentes 4, 2 o 1) | 43 |
| B153_02 | 11 |
| B153_01 | 14 |

Los 43 casos de C01_Att se desglosan en 18 con componente 4, 11 con componente 2 y 14 con componente 1; no hubo solapamiento entre esos tres grupos en estos datos. El getter agregado y el setter que solo cambia el componente 4 siguen siendo comportamientos distintos.

### Offsets 154–155

| Getter | True | Getter | True |
|---|---:|---|---:|
| P04 | 10 | P12 | 9 |
| P05 | 24 | P13 | 19 |
| P06 | 18 | P14 | 20 |
| P07 | 27 | P15 | 14 |
| P08 | 31 | P16 | 14 |
| P09 | 17 | P17 | 19 |
| P10 | 19 | P18 | 22 |
| P11 | 15 | P19 | 20 |

### Offsets 156–159

- Offset 156: `B156` es acceso crudo; no se le asigna una semántica adicional.
- Offset 157: `P20 = 0` y `P21 = 0` en los 6.678 registros.
- El byte 157 aparece como 0 en 6.633 registros, 64 en 24 y 128 en 21.
- Los bytes 158 y 159 son cero en los 6.678 registros.

El hecho de que 158–159 sean cero en Aoki no demuestra que estén reservados en todas las variantes del formato.

## 7. Apariencia y equipamiento: frecuencias observadas

Los siguientes recuentos se calcularon aplicando los getters descritos en `PLAYER10_APPEARANCE_ACCESSORIES_AUDIT.md`.

| Propiedad | Registros true |
|---|---:|
| Untucked_shirt | 6.535 |
| Tape | 5.456 |
| Gloves | 1.281 |
| Undershorts | 2.778 |
| UniformSleeves | 3.929 |
| WristbandRight | 1.374 |
| WristbandLeft | 1.055 |
| FriendshipBraceletRight | 298 |
| FriendshipBraceletLeft | 1.062 |
| UniformSocks | 1.201 |

### Índices de color

Valores mostrados por `floor(byte / 32) + 1`:

| Propiedad | Índice 1 | Índice 2 | Índice 7 | Índice 8 |
|---|---:|---:|---:|---:|
| UndershortsColour | 3.441 | 72 | 447 | 2.718 |
| WristbandRightColour | 4.368 | 526 | 295 | 1.489 |
| WristbandLeftColour | 5.767 | 187 | 170 | 554 |
| FriendshipBraceletRightColour | 4.832 | 45 | 571 | 1.230 |
| FriendshipBraceletLeftColour | 5.255 | 43 | 257 | 1.123 |

No aparecen índices 3–6 en esos cinco campos dentro de esta muestra.

### Skin

| Propiedad | Índice 1 | Índice 2 | Índice 7 | Índice 8 |
|---|---:|---:|---:|---:|
| SkinTexture | 5.657 | 51 | 17 | 953 |
| SkinColor | 4.865 | 31 | 213 | 1.569 |

### Boot

- Se observaron **391 combinaciones crudas distintas** en bytes 204–205.
- Las combinaciones más frecuentes fueron `00D0` (1.343), `00D1` (1.111), `00D2` (736), `00D3` (545) y `00D4` (373).

Esto confirma que Boot no es un único índice de ocho bits. La tabla semántica sigue pendiente.

## 8. Conclusiones y próximos pasos

1. Los getters de roles/habilidades en 118–143 se aplican a los mismos bytes que las estadísticas; los datos reales muestran que esa superposición es masiva.
2. Los bytes 144–145 empaquetan lesión, pie débil, condición y lado preferido.
3. Los bytes 146 y 153–155 presentan componentes booleanos cuya frecuencia ya se puede medir en el conjunto Aoki.
4. Los getters CR7 y FlipFlap tienen una condición de lectura más amplia que el componente que sus setters suman/restan; los registros con byte >=128 no se desactivan con una sola resta de 64.
5. LongThrow presenta 13 registros en el rango 72–127, donde el setter de desactivación puede underflow.
6. Los bytes 158–159 son cero en Aoki, pero no deben declararse reservados sin comparar las otras variantes.
7. El próximo paso debe ser generar un validador independiente que calcule todos estos getters desde los bytes crudos y compare sus resultados con los campos exportados por la DLL o una muestra visual en el editor.

## Fuentes

- `Players_AOKI.csv` — 6.678 registros, SHA `fe468987326d971eb4ca185fd08135aaa3a6d4df`.
- `Player10_il.txt` — getters/setters de `PES2010Lib.Player10`.
- `PLAYER10_SECONDARY_ATTRIBUTES_SKILLS_AUDIT.md`.
- `PLAYER10_APPEARANCE_ACCESSORIES_AUDIT.md`.
