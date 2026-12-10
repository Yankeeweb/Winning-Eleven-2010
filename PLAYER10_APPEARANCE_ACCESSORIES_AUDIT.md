# Player10: apariencia, accesorios y equipamiento (offsets 161–213)

## Alcance

Auditoría estática de los getters/setters de apariencia de `PES2010Lib.Player10` en `Player10_il.txt`. Este documento registra las fórmulas observadas en la DLL y separa los campos identificados de los que siguen necesitando validación.

No se modificó ningún BIN ni se hizo una prueba de escritura en el juego. Los valores aquí descritos son la representación que expone la biblioteca .NET.

## 1. Mapa de campos identificados

| Offset | Propiedad | Lectura del getter |
|---:|---|---|
| 161 | Weight | Byte completo; si es >127, devuelve byte − 128 |
| 161 | Untucked_shirt | true si byte / 128 > 0 |
| 163 | Tape | true si byte / 128 > 0 |
| 168 | Gloves | true si byte / 128 > 0 |
| 169 | UndershortsColour | floor(byte / 32) + 1 |
| 172 | Undershorts | byte % 2 > 0 |
| 172 | UniformSleeves | floor(((byte % 128) % 8) / 2) |
| 173 | WristbandRightColour | floor(byte / 32) + 1 |
| 190 | WristbandLeftColour | floor(byte / 32) + 1 |
| 191 | FriendshipBraceletRightColour | floor(byte / 32) + 1 |
| 193 | WristbandRight | true si byte / 128 > 0 |
| 195 | WristbandLeft | true si byte / 128 > 0 |
| 197 | FriendshipBraceletRight | true si byte / 128 > 0 |
| 199 | FriendshipBraceletLeft | true si byte / 128 > 0 |
| 200 | FriendshipBraceletLeftColour | floor(byte / 32) + 1 |
| 201 | SkinTexture | floor(byte / 32) + 1 |
| 204–205 | Boot | Selector compuesto; ver sección 5 |
| 212 | SkinColor | floor(byte / 32) + 1 |
| 213 | UniformSocks | floor((byte % 64) / 32) |

## 2. Campos compartidos

### Offset 161: Weight + Untucked_shirt

El getter Weight aplica esta regla:

- Si byte 161 es 0–127, devuelve el valor sin cambios.
- Si byte 161 es 128–255, devuelve byte − 128.

El getter Untucked_shirt devuelve true cuando byte 161 / 128 es mayor que cero. Por tanto, la interpretación del peso y la bandera de camiseta por fuera comparten el mismo byte: la parte alta funciona como estado adicional y el peso se obtiene descontando 128.

El setter de Weight conserva ese estado al escribir el nuevo peso. El setter de Untucked_shirt suma o resta 128. No sobrescribir byte 161 con el peso sin conservar la bandera.

### Offset 172: Undershorts + UniformSleeves

- `Undershorts` consulta `byte172 % 2`: corresponde al componente de valor 1.
- `UniformSleeves` calcula `floor(((byte172 % 128) % 8) / 2)`: corresponde al componente de valor 2.

Los dos getters comparten el byte y leen componentes distintos. Los setters respectivos modifican el byte mediante incrementos/decrementos, por lo que una herramienta debe preservar el otro componente y los bits no identificados.

## 3. Banderas booleanas de equipamiento

Los siguientes getters utilizan la condición `floor(byte / 128) > 0`, y sus setters activan/desactivan el componente sumando o restando 128:

| Offset | Propiedad |
|---:|---|
| 161 | Untucked_shirt |
| 163 | Tape |
| 168 | Gloves |
| 193 | WristbandRight |
| 195 | WristbandLeft |
| 197 | FriendshipBraceletRight |
| 199 | FriendshipBraceletLeft |

En los offsets 193, 195, 197 y 199, el color se almacena en un byte separado. Por ejemplo, el color de la pulsera derecha de amistad está en 191, mientras que su bandera está en 197.

## 4. Colores, textura y piel

Los siguientes getters aplican `floor(byte / 32) + 1`. El resultado expuesto por la DLL está en el rango 1–8:

| Offset | Propiedad |
|---:|---|
| 169 | UndershortsColour |
| 173 | WristbandRightColour |
| 190 | WristbandLeftColour |
| 191 | FriendshipBraceletRightColour |
| 200 | FriendshipBraceletLeftColour |
| 201 | SkinTexture |
| 212 | SkinColor |

Los setters de los campos de color enumerados conservan el resto del byte y sustituyen el componente de 32 unidades, **con una excepción crítica: `set_SkinColor`**. El getter `get_SkinColor` lee el offset 212, pero el setter escribe en el offset 208 después de leer el valor anterior desde 212. Por tanto, el setter no actualiza el byte que consulta el getter y sobrescribe un byte distinto. No utilizar `set_SkinColor` de esta DLL como referencia de escritura hasta validar si se trata de un error de la biblioteca o de una particularidad del formato.

La fórmula de lectura no debe confundirse con una conversión de color RGB: identifica un índice/código de la biblioteca, no el color visual final del modelo.

### Offset 213: UniformSocks

El getter calcula `floor((byte213 % 64) / 32)`, por lo que devuelve 0 o 1. La propiedad ocupa el componente de valor 32 dentro de los seis bits inferiores. No se debe asumir que el byte completo es un booleano.

## 5. Offset 204–205: Boot

El getter `Boot` lee ambos bytes. La primera parte calcula `floor(byte204 / 32)`. La segunda examina el valor de `byte205 % 128`, aplicando sucesivamente restos por 64, 32 y 16.

La rama final usa `byte205 % 16`:

| Residuo | Resultado calculado por el getter |
|---:|---|
| 0 | `floor(byte204 / 32)` |
| 1 | `floor((byte204 + 256) / 32)` |
| 2 | `floor((byte204 + 512) / 32)` |
| 3 | `floor((byte204 + 769) / 32)` |
| Otros | Retorno del local alternativo; no se asigna aquí un significado |

El setter es considerablemente más largo: separa tres ramas principales mediante el valor reducido de byte 205, modifica byte 204 con desplazamientos de 256, 512 o 768 y después actualiza byte 205. No es una asignación simple de un ID en un único byte.

**Estado:** estructura compuesta identificada; tabla semántica completa de los tipos/índices de bota pendiente. Conservar ambos bytes y no editar Boot mediante una escritura directa hasta terminar la enumeración de casos válidos.

## 6. Límites y precauciones

1. Weight y Untucked_shirt comparten el offset 161.
2. Undershorts y UniformSleeves comparten el offset 172.
3. Las banderas de pulseras y muñequeras usan bytes separados de sus códigos de color.
4. SkinTexture y SkinColor devuelven índices 1–8; no son valores RGB. El setter de SkinColor es inconsistente: lee 212 y escribe 208.
5. Boot depende de los dos bytes 204–205 y requiere reconstrucción adicional.
6. Los campos no listados en la tabla no deben recibir una función por analogía.
7. La presencia de un getter/setter en la DLL demuestra la interfaz de esa biblioteca, no una validación visual en el motor PS3.

## Estado

- Offsets y fórmulas de los getters enumerados: **identificados directamente en IL**.
- Componentes compartidos 161 y 172: **identificados**.
- Colores/skin como índices de 1–8: **identificados a nivel de DLL**.
- Selector Boot 204–205: **estructura parcial identificada; semántica pendiente**.
- Distribución estadística en los 6.678 registros Aoki: **pendiente**.
- Validación visual en PS3: **pendiente**.

## Fuentes

- `Player10_il.txt` — getters/setters de Player10.
- `PLAYER10_RECORD_FORMAT.md` — registro PS3 de 220 bytes.
- `PLAYER10_APPEARANCE_MODE_AUDIT.md` — offsets 163 y 215.
- `Players_AOKI.csv` — registros Aoki para futuras pruebas de distribución.


## 7. Error de offset en set_SkinColor

La inspección completa del método IL revela una discrepancia:

| Operación | Offset |
|---|---:|
| `get_SkinColor` lee | 212 |
| `set_SkinColor` lee el valor anterior | 212 |
| `set_SkinColor` escribe el resultado | **208** |

La instrucción de destino del setter es `ldc.i4 208`, seguida por el cálculo que utiliza el valor leído desde 212 y termina en `stelem.i1`. El getter continúa leyendo 212.

**Conclusión:** el setter no es simétrico con el getter. Su uso puede modificar el byte 208, que no tiene una propiedad nombrada en la clase, y dejar intacto el valor que muestra `get_SkinColor`. El comportamiento se considera un defecto o desajuste de la DLL hasta que una prueba contra la aplicación original demuestre otra cosa.

No corregir automáticamente el setter a 212 sin comparar la DLL y el formato PS3; para nuestra herramienta, el campo crudo 212 debe conservarse y cualquier escritura de SkinColor debe implementarse por separado y con validación.


## 9. Consistencia de getters/setters

La comparación de los pares de métodos y el desajuste SkinColor 212 → 208 están resumidos en [PLAYER10_GETTER_SETTER_CONSISTENCY_AUDIT.md](PLAYER10_GETTER_SETTER_CONSISTENCY_AUDIT.md).

## 10. Reconstrucción ampliada de Boot (204–205)

La estructura del selector ya fue reconstruida con los cuerpos completos de `get_Boot` y `set_Boot`, y contrastada con los 6.678 registros Aoki. El campo codifica un valor de 5 bits mediante el componente alto de byte 204 y el nibble bajo de byte 205. El setter conserva los cinco bits inferiores de byte 204 y el nibble alto de byte 205.

- Entradas válidas reconstruidas: 0–31.
- Round-trip simulado sobre 213.696 casos (6.678 registros × 32 valores): sin discrepancias.
- 6.113 registros tienen el nibble bajo de byte 205 en 0–3.
- 565 registros tienen valores 4–15, que el getter no decodifica como un selector válido; deben conservarse si no se editan.
- El caso r=3 usa la constante IL 769; no se observó byte204 % 32 = 31 en la muestra.

El significado visual de los 32 valores sigue sin estar identificado. Ver el informe completo: [PLAYER10_BOOT_SELECTOR_RECONSTRUCTION.md](PLAYER10_BOOT_SELECTOR_RECONSTRUCTION.md).

**Estado actualizado:** estructura de lectura/escritura Boot reconstruida a nivel de DLL y contrastada estadísticamente; validación visual en PS3 y equivalencias de modelos de botas pendientes.
