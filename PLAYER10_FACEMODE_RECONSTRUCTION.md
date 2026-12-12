# Reconstrucción de `FaceMode`, `Activation` y enlaces de apariencia — Player10 PS3

## Estado de la investigación

**Estado: reconstrucción del comportamiento de los getters y de `set_FaceMode` completada a nivel de IL.**

La clase `PES2010Lib.Player10` utiliza dos bytes del registro de jugador para calcular el modo facial y los estados de vinculación:

- `playerData[163]`: `Activation` (A).
- `playerData[215]`: `ActivationDefault` (B).

Ambos accesores leen y escriben bytes completos. No son, en sí mismos, máscaras de bits. La DLL aplica comparaciones de rangos, sumas y restas. La excepción identificada es `Tape`, que sí utiliza el bit `0x80` de A.

Este documento separa:
1. comportamiento observado directamente en el IL;
2. interpretación estructural de los rangos;
3. validación sobre los datos Aoki;
4. limitaciones y precauciones para una futura herramienta de edición.

El análisis es de solo lectura sobre los archivos originales. La reimplementación descrita no modifica BIN ni archivos del juego.

## 1. Método de análisis

La DLL .NET se inspeccionó sin ILSpy ni monodis y sin depender de acceso a Internet durante el análisis. Se construyó un lector propio de metadatos .NET y un desensamblador/emulador de IL.

La clase `PES2010Lib.Player10` contiene 315 métodos y 3 campos según el parser empleado. Se localizaron los métodos que acceden a los índices 163 y 215 y se volcó su IL.

La reimplementación independiente de `set_FaceMode` se contrastó con un emulador del IL en:

- 4 valores de modo;
- 4 combinaciones de `HasLinkedFace2` y `HasLinkedHair2`;
- los 65.536 pares posibles de bytes A/B.

Total: **1.048.576 combinaciones**, con **cero discrepancias** entre la reimplementación y el emulador del IL.

La validación demuestra equivalencia con el IL emulado para el espacio de entradas probado. No equivale a una prueba de ejecución contra la interfaz original de la aplicación.

## 2. Accesos directos a los bytes

| Propiedad/método | Byte 163 (A) | Byte 215 (B) | Comportamiento |
|---|---:|---:|---|
| `Activation` get/set | Sí | — | Lee/escribe el byte completo |
| `ActivationDefault` get/set | — | Sí | Lee/escribe el byte completo |
| `B147` / `B151` | Sí | Sí | Accesos crudos |
| `Tape` get/set | Sí | — | Comprueba/modifica el bit `0x80` |
| `FaceMode` get/set | Sí | Sí | Clasifica y transforma combinaciones de A/B |
| `HasLinkedFace` getter | Sí | Sí | Calcula el resultado a partir de rangos |
| `HasLinkedHair` getter | Sí | Sí | Calcula el resultado a partir de rangos |

Los operadores `and` observados en las expresiones del IL combinan resultados booleanos de comparaciones (`clt`, `cgt`, `ceq`); no deben interpretarse automáticamente como operaciones de máscara sobre A o B.

### 2.1 Tape

El getter de `Tape` calcula si A contiene el valor 128 al dividir el byte por 128.

El setter suma 128 si ese componente no está presente y resta 128 si ya está presente. Por lo tanto, **`0x80` de A sí representa un bit real de Tape**.

### 2.2 Rangos de A

Los rangos observados se pueden agrupar estructuralmente de esta manera:

| Familia interpretada | Rangos de A sin Tape | Rangos con Tape |
|---|---|---|
| Default | 1–8 | 129–136 |
| Special | 17–24 y 81–88 | 145–152 y 209–216 |
| Scan | 33–40 y 97–104 | 161–168 y 225–232 |

La agrupación sugiere que:
- `0x10` distingue la familia Special;
- `0x20` distingue la familia Scan;
- `0x40` desplaza el rango a la variante asociada al enlace de pelo;
- `0x80` corresponde a Tape.

**Precisión terminológica:** la DLL compara rangos y opera con sumas/restas. No denomina estos componentes como flags independientes. La lectura de `0x10`, `0x20` y `0x40` como componentes de bits es una interpretación de los rangos, no un nombre de campo recuperado de los metadatos.

## 3. Getters: reglas exactas de clasificación

### 3.1 FaceMode

El getter consulta A y B. Las condiciones se evalúan en este orden:

| Resultado | Condición de A | Condición de B |
|---|---|---|
| `Default` explícito | 1–8 o 129–144 | 0–31 o 96–127 |
| `Special` | 17–24, 145–152, 81–88 o 209–216 | 0–31 |
| `Build` | Cualquier A no interceptado antes | exactamente 128 |
| `Scan` | 33–40, 161–168, 97–104 o 225–232 | 0–31 |
| `Default` de fallback | Cualquier combinación restante | Cualquier combinación restante |

El orden importa: Build se reconoce por B = 128 después de la comprobación de Default y Special; Scan se evalúa después de Build.

### 3.2 HasLinkedFace

El getter devuelve verdadero exactamente cuando:

- A está en 17–24, 145–152, 81–88 o 209–216; y
- B está entre 0 y 31.

En las demás combinaciones devuelve falso.

### 3.3 HasLinkedHair

El getter tiene ramas explícitas y un fallback final que devuelve una variable local inicializada en cero. No devuelve el byte 215 convertido a booleano.

- False explícito cuando A está en 1–8 y B en 0–31; A está en 1–8 y B en 96–127; A está en 129–144 y B en 0–31; A está en 129–144 y B en 96–127; o A está en 17–24, 145–152, 33–40 o 161–168 con B en 0–31.
- True explícito cuando A está en 81–88, 209–216, 97–104 o 225–232 y B está en 0–31.
- Si ninguna rama coincide, devuelve false mediante el local de fallback.

En los 6.678 registros Aoki: 4 true por las ramas explícitas, 1.316 false por ramas explícitas y 5.358 false por fallback. Total: **4 true y 6.674 false**.

## 4. Estado interno de los setters de enlace

Los métodos:

- `set_HasLinkedFace`;
- `set_HasLinkedHair`;

no escriben directamente en `playerData[163]` ni en `playerData[215]`.

Guardan los booleanos en campos privados de la instancia:

- `HasLinkedFace2` (Field token `0x0400000A`);
- `HasLinkedHair2` (Field token `0x0400000B`).

Los getters públicos `HasLinkedFace` y `HasLinkedHair` calculan su resultado desde A/B; no leen esos campos privados.

En cambio, `set_FaceMode` consulta los dos campos internos para decidir cómo codificar A y B. Por eso, una reimplementación independiente debe recibir explícitamente esos dos booleanos como entradas.

No se identificó una llamada de la propia DLL a `FaceMode` que permita deducir el orden de operaciones de la aplicación. No está establecido si la interfaz fija primero los booleanos y después el modo, o viceversa.

## 5. Reconstrucción de set_FaceMode

### 5.1 Convenciones

- A: byte 163.
- B: byte 215.
- A′/B′: valores después de ejecutar el setter.
- `base`: inicio del rango de origen menos 1.
- T: desplazamiento de destino.

Para Special:
- T = 16 cuando `HasLinkedHair2` es false.
- T = 80 cuando `HasLinkedHair2` es true.

Para Scan:
- T = 32 cuando `HasLinkedFace2` es true y `HasLinkedHair2` es false.
- T = 96 en cualquier otro caso.

Las constantes son operaciones observadas en el IL. La interpretación de sus componentes como bits se describe en la sección 2.2.

### 5.2 Special

Special solo actúa si `HasLinkedFace2` es true.

| B de entrada | A de entrada | A′ | B′ |
|---|---|---|---|
| 0–31 | 1–8 o 129–144 | A + T | 0 |
| 0–31 | Scan: 33–40, 97–104, 161–168 o 225–232 | A − base + T | 0 |
| 0–31 | Special: 17–24, 81–88, 145–152 o 209–216 | Sin cambio | Sin cambio |
| 96–127 | 1–8 o 129–144 | A + T | 0 |
| exactamente 128 | Cualquier A | A + T | 0 |
| Otros valores | Cualquier A | Sin cambio | Sin cambio |

Si `HasLinkedFace2` es false, la rama Special no realiza la transformación.

### 5.3 Build

Build no depende de `HasLinkedFace2` ni de `HasLinkedHair2`.

| B de entrada | A de entrada | A′ | B′ |
|---|---|---|---|
| 0–31 o 96–127 | 1–8 o 129–144 | Sin cambio | 128 |
| 0–31 | Special o Scan (los ocho rangos correspondientes) | A − base | 128 |
| Otros valores | Cualquier A | Sin cambio | Sin cambio |

### 5.4 Scan

| B de entrada | A de entrada | A′ | B′ |
|---|---|---|---|
| 0–31 | 1–8 | A + T | 0 |
| 0–31 | Special: 17–24, 81–88, 145–152 o 209–216 | A − base + T | 0 |
| 32–127 | 1–8 | A + T | 0 |
| exactamente 128 | Cualquier A | A + T | 0 |
| Otros valores | Cualquier A | Sin cambio | Sin cambio |

### 5.5 Default y valores no reconocidos

El setter no contiene una rama de transformación para `Default`. Si se le asigna ese valor, deja A y B intactos. Lo mismo ocurre con cualquier valor de modo no implementado por las ramas Special, Build y Scan.

Esto describe el setter de la DLL; no implica que una aplicación externa no tenga otra lógica para volver a Default.

## 6. Efectos secundarios y casos destructivos

La emulación fiel del setter reproduce también sus efectos secundarios. No debe asumirse que cambiar FaceMode conserva todos los datos de apariencia.

### 6.1 Pérdida de Tape

El setter puede eliminar el componente `0x80` de A en los siguientes casos:

- **Build:** pierde Tape para A = 145–152, 161–168, 209–216 y 225–232.
- **Special:** al convertir desde Scan con Tape, pierde Tape para A = 161–168 y 225–232.
- **Scan:** al convertir desde Special con Tape, pierde Tape para A = 145–152 y 209–216.

En las transformaciones indicadas para rangos Default 129–144, Special y Build conservan el valor de Tape según la operación descrita. Scan no convierte el rango Default con Tape 129–144.

### 6.2 Casos que pueden terminar en Default

- Special aplicado a A = 137–144 produce A′ = 153–160 o 217–224, según T. Esos rangos no corresponden a las familias reconocidas por el getter, por lo que el getter devuelve Default.
- Si A ya pertenece a la familia destino, el setter puede dejarlo intacto aunque los flags internos soliciten otra variante. Por ejemplo, Special sobre un A que ya está en rango Special no realinea necesariamente la variante de pelo; Scan sobre un A que ya está en rango Scan tampoco la realinea.

### 6.3 Scan y enlace de pelo

Scan suma 96 en todos los casos salvo cuando `HasLinkedFace2` es true y `HasLinkedHair2` es false; en esa combinación suma 32.

Por tanto, la variante resultante depende de los dos booleanos internos, no solamente del nombre del modo.

### 6.4 Posible OverflowException

En la rama con B = 128, la operación A + T puede superar 255. La emulación del setter puede producir `OverflowException` en 416 combinaciones.

En registros normales observados, B = 128 suele acompañarse de valores A restringidos, pero esto no elimina el riesgo para entradas arbitrarias o datos corruptos. Una herramienta propia debe decidir explícitamente si replica la excepción de la DLL o valida/rechaza el estado antes de escribir.

## 7. Validación sobre Players_AOKI.csv

Se volvió a parsear el CSV respetando campos entre comillas y se aplicaron las condiciones de los getters a todos los registros.

Resultado:

| FaceMode | Registros |
|---|---:|
| Default | 6.335 |
| Special | 22 |
| Build | 149 |
| Scan | 172 |
| **Total** | **6.678** |

Los resultados de los getters de vinculación fueron:

| Getter | Verdaderos |
|---|---:|
| HasLinkedFace | 22 |
| HasLinkedHair | 4 |

Los cuatro registros que el getter clasifica con `HasLinkedHair = true` son:

| Jugador | A | B |
|---|---:|---:|
| B. MENDY | 87 | 0 |
| BATLLES | 81 | 4 |
| CIRILLO | 81 | 4 |
| MARESCA | 81 | 4 |

Los 22 registros Special coinciden con los 22 casos de `HasLinkedFace = true`.

**Conclusión de esta validación:** las reglas reconstruidas de los getters explican los 6.678 registros del CSV Aoki, sin registros sobrantes ni faltantes. Esto valida la clasificación de los datos reales; no valida por sí solo el comportamiento visual de los modelos dentro del juego.

Fuente de datos: [Players_AOKI.csv](Players_AOKI.csv).

## 8. Ejemplo: Dummy.player10

En el archivo de prueba analizado:

- A (offset 163) = `0x58` = 88.
- B (offset 215) = `0x00` = 0.

Los getters devuelven:

- `FaceMode = Special`;
- `HasLinkedFace = true`;
- `HasLinkedHair = true`;
- `Tape = false`.

Con esos bytes, el emulador produce, por ejemplo:
- Build: (A′, B′) = (8, 128).
- Scan con ambos flags internos false: (A′, B′) = (104, 0).

Estos resultados ilustran la dependencia de los flags internos y el hecho de que las conversiones pueden cambiar la codificación de A.

## 9. Recomendaciones para herramientas de edición

Hay que mantener dos modos de operación claramente separados.

### 9.1 Compatibilidad exacta con la DLL

Una reimplementación que busque reproducir la DLL debe:
- recibir `HasLinkedFace2` y `HasLinkedHair2` como estado externo;
- aplicar las condiciones y operaciones descritas en la sección 5;
- conservar los casos sin cambios;
- reproducir los casos de overflow de forma explícita;
- aceptar que ciertas conversiones pierdan Tape o produzcan rangos que el getter clasifica como Default.

### 9.2 Edición segura del registro

Una futura herramienta de edición puede ofrecer una transformación alternativa que preserve Tape y valide el resultado antes de escribir. Esa transformación **no sería idéntica a la DLL** y debe documentarse como modo seguro propio.

No se debe modificar A/B con operaciones de máscara simplificadas sin conservar también la información de los rangos y la dependencia del byte B. Tampoco se debe asumir que los booleanos privados `HasLinkedFace2`/`HasLinkedHair2` están almacenados en el registro de 220 bytes: son estado de la instancia de la DLL.

## 10. Límites y trabajo pendiente

Completado:
- offsets de Activation y ActivationDefault;
- lógica de getters FaceMode, HasLinkedFace, HasLinkedHair y Tape;
- lógica de `set_FaceMode` reconstruida;
- comparación exhaustiva de la reimplementación con el emulador del IL: 1.048.576 casos, cero discrepancias;
- clasificación de los 6.678 registros de Players_AOKI.csv.

Pendiente:
1. Validar visualmente en el juego qué diferencias producen las familias de FaceMode y las variantes de enlace.
2. Determinar cómo la interfaz de PRO-EVO Editing Studio establece el orden entre los flags internos y `FaceMode`.
3. Inspeccionar `DATA_166Duplicado.BIN` y determinar si contiene registros comparables y si aporta evidencia adicional.
4. Comprobar si otros componentes externos a `PES2010Lib.Player10` influyen en barba, bigote u otros elementos faciales. La ausencia de getters con esos nombres en esta clase no demuestra que tales datos no existan en otra parte.

## 11. Fuentes del repositorio

- [PES2010Lib_b64.txt](PES2010Lib_b64.txt) — DLL representada en Base64 y usada para la inspección.
- [PLAYER10_ACCESSORS_AUDIT.md](PLAYER10_ACCESSORS_AUDIT.md) — auditoría general de accesores de Player10.
- [PLAYER10_RECORD_FORMAT.md](PLAYER10_RECORD_FORMAT.md) — formato del registro de 220 bytes.
- [AOKI_PLAYERS_DATABASE.md](AOKI_PLAYERS_DATABASE.md) — procedencia y estructura de la base Aoki.
- [Players_AOKI.csv](Players_AOKI.csv) — registros Aoki analizados.
- [Dummy.player10](Dummy.player10) — registro de prueba de 220 bytes.
- [DATA_166Duplicado.BIN](DATA_166Duplicado.BIN) — archivo inspeccionado y comparado con BLJM60224EEDIT.BIN; ver `PLAYER10_AOKI_6743_BIN_COMPARISON.md`.

**Alcance:** documentación de ingeniería inversa basada en la DLL y en la base Aoki disponibles en el repositorio. No se modificaron BIN originales ni datos del juego.


## Distribución empírica de los slots

Los conteos de HairSlot y FaceSlot de los 6.678 registros Aoki, la correlación de `FaceSlot >> 5` con `Faces.txt` y las distribuciones de los cinco bits inferiores se documentan en [PLAYER10_SLOT_DISTRIBUTION_AOKI.md](PLAYER10_SLOT_DISTRIBUTION_AOKI.md). Ese informe separa la correlación estadística del significado visual, que todavía requiere validación.


## 12. Corrección del alcance de la muestra: 6.743 registros físicos

La referencia anterior a 6.678 registros corresponde al número de filas de `Players_AOKI.csv`. Una comparación binaria directa de `BLJM60224EEDIT.BIN` y `DATA_166Duplicado.BIN` demuestra que ambos contienen 6.743 registros físicos consecutivos de 220 bytes desde `0xFC`, con terminador ID cero en `0x16A3C0`. Los 6.743 registros son idénticos byte por byte entre ambos BIN.

Los 65 registros omitidos por el CSV están en índices 6.678–6.742. Aplicando los getters reconstruidos a los 6.743 registros, los resultados actualizados son Default 6.393, Special 22, Build 156 y Scan 172; HasLinkedFace true 22 y HasLinkedHair true 4. Los 65 adicionales son 58 Default y 7 Build, sin casos de vinculación.

El análisis y el CSV complementario están en [PLAYER10_AOKI_6743_BIN_COMPARISON.md](PLAYER10_AOKI_6743_BIN_COMPARISON.md) y [Players_AOKI_EXTRA_65.csv](Players_AOKI_EXTRA_65.csv). La validación exhaustiva del setter contra el IL no cambia; lo que cambia es el tamaño de la muestra física.
