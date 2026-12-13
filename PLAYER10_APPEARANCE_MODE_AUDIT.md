# Auditoría de apariencia y modos de rostro/cabello de Player10

**Proyecto:** Winning Eleven 2010 PS3 — edición Aoki Samurai no Chousen (BLJM60224)  
**Alcance:** auditoría estática de solo lectura de `PES2010Lib.dll`, clase `PES2010Lib.Player10`, y correlación con registros Aoki de 220 bytes.  
**Estado:** hallazgos de getters/setters confirmados en IL; semántica final de los bytes aún en investigación.

## 1. Contexto del registro

El registro `.player10` mide 220 bytes. La disposición relevante es:

| Offset | Tamaño | Campo |
|---:|---:|---|
| +0 | 4 | ID big-endian |
| +4 | 46 | Nombre japonés UTF-8 |
| +50 | 46 | Nombre latino |
| +96 | 16 | Nombre de camiseta |
| +112 | 108 | Datos binarios |

En el BIN Aoki, la tabla principal empieza en `0xFC`, usa stride de 220 bytes y contiene 6.678 registros. Los slots de cabello y rostro son valores de 16 bits. La interpretación empírica de los slots usa:

- `base_index = slot >> 5`
- `low5 = slot & 0x1F`

Para `FaceSlot`, el índice base `slot >> 5` coincide con el número de línea **1-based** de `Faces.txt` en los registros comprobados. Esta convención no se ha demostrado para `HairSlot`. Los cinco bits bajos no son ruido: aparecen valores 0–7 y 25–31; su significado sigue pendiente.

## 2. Campos de apariencia identificados por la DLL

La inspección de los accesores de `PES2010Lib.Player10` encontró:

| Offset | Propiedad / uso | Hallazgo |
|---:|---|---|
| 163 | Activation / parte del modo de rostro | Getter y setter acceden directamente al byte 163. |
| 164–165 | HairSlot | Slot de cabello de 16 bits. |
| 166–167 | FaceSlot | Slot de rostro de 16 bits. |
| 201 | SkinTexture | Acceso a byte 201. |
| 212 | SkinColor | Getter lee byte 212, divide por 32 y resta 1. |
| 215 | ActivationDefault / parte del modo de rostro | Getter y setter acceden directamente al byte 215. |

**Precaución de endianess:** la DLL de PC utiliza `BitConverter.ToUInt16` / `GetBytes`, que en Windows es little-endian. Los valores de los slots extraídos del BIN PS3 se han correlacionado empíricamente en big-endian. No trasladar el orden de bytes de la DLL al BIN sin validación.

No se encontraron métodos con nombres Beard, Mustache, Moustache o FacialHair en la clase `Player10`. Esto no demuestra que el juego carezca de esos rasgos: podrían estar incluidos en recursos de rostro, modos o datos no expuestos por esta clase.

## 3. FaceMode: lógica exacta del getter

El getter de `FaceMode` lee dos bytes:

- `A = playerData[163]`
- `D = playerData[215]`

Devuelve los siguientes textos según los rangos:

| Resultado | Byte 163 | Byte 215 |
|---|---|---|
| Default | 1–8 o 129–144 | 0–31 o 96–127 |
| Special | 17–24, 81–88, 145–152 o 209–216 | 0–31 |
| Build | Cualquier valor | exactamente 128 |
| Scan | 33–40, 97–104, 161–168 o 225–232 | 0–31 |
| Default (fallback) | Cualquier otra combinación | Cualquier otro valor |

Aplicado a los 6.678 registros de `Players_AOKI.csv`:

| FaceMode | Registros |
|---|---:|
| Default | 6.335 |
| Special | 22 |
| Build | 149 |
| Scan | 172 |
| **Total** | **6.678** |

Ejemplos identificados en el conjunto: Special incluye P. Neville, Zenden, Babos, Bowyer y Scaloni; Scan incluye Carr, Bellamy, Munitis, Baraja y Ramé; Build incluye Wielaert, Marius Niculae y Penders.

Estos son los valores que devuelve el editor DLL. Todavía no se ha demostrado que los nombres sean una descripción exacta de la semántica que usa el motor del juego.

## 4. Getters HasLinkedFace y HasLinkedHair

### HasLinkedFace

El getter devuelve true únicamente si byte 163 está en 17–24, 145–152, 81–88 o 209–216, y byte 215 está en 0–31.

En los 6.678 registros:
- true: 22
- false: 6.656

Los 22 registros coinciden exactamente con los clasificados como `FaceMode=Special`.

### HasLinkedHair

El getter tiene ramas explícitas y un fallback que devuelve una variable local inicializada en cero. El método **no** devuelve el byte 215 convertido a booleano.

- Devuelve true explícito para byte 163 en 81–88, 209–216, 97–104 o 225–232, con byte 215 en 0–31.
- Devuelve false explícito para byte 163 en 1–8 o 129–144 con byte 215 en 0–31 o 96–127; y para 17–24, 145–152, 33–40 o 161–168 con byte 215 en 0–31.
- En cualquier otra combinación devuelve false mediante el local de fallback.

Conteo en 6.678 registros:
- true por ramas explícitas: 4
- false por ramas explícitas: 1.316
- false por fallback: 5.358
- **true total: 4**
- **false total: 6.674**

La interpretación anterior del fallback como `byte215 != 0` queda descartada tras revisar el cuerpo IL completo hasta su instrucción final `ldloc.2; ret`.

## 5. set_FaceMode: transformaciones reconstruidas

La inspección del cuerpo IL (3.403 bytes) muestra que el setter consulta los campos internos `HasLinkedFace2` y `HasLinkedHair2`, y escribe en los bytes 163 y 215.

**Importante:** el setter contiene ramas explícitas para `Special`, `Build` y `Scan`, pero no contiene una comparación para `Default`. Solicitar `Default` a este setter no ejecuta una transformación explícita.

Definimos:
- `A`: byte 163 actual.
- `F`: campo interno `HasLinkedFace2`.
- `H`: campo interno `HasLinkedHair2`.

### 5.1 Special

Para los estados listados, byte 215 termina en cero:

| Byte 163 de origen | Byte 215 permitido | F=true y H=true | F=true y H=false |
|---|---:|---:|---:|
| 1–8 | 0–31 o 96–127 | A + 80 | A + 16 |
| 129–144 | 0–31 o 96–127 | A + 80 | A + 16 |
| 33–40 | 0–31 | A + 48 | A − 16 |
| 161–168 | 0–31 | A − 80 | A − 144 |
| 97–104 | 0–31 | A − 16 | A − 80 |
| 225–232 | 0–31 | A − 144 | A − 208 |

La selección depende únicamente de F: si F=true y H=true, el desplazamiento es +80; si F=true y H=false, es +16. Si F=false, la transformación Special no se ejecuta, independientemente de H.

### 5.2 Build

No consulta F ni H. Escribe byte 215 = 128.

- Desde byte 163 en 1–8 o 129–144, con byte 215 en 0–31 o 96–127: conserva byte 163.
- Desde Special, normaliza byte 163 restando el desplazamiento del grupo:
  - 17–24: −16
  - 145–152: −144
  - 81–88: −80
  - 209–216: −208
- Desde Scan:
  - 33–40: −32
  - 161–168: −160
  - 97–104: −96
  - 225–232: −224

### 5.3 Scan

Escribe byte 215 = 0. Usa `F && !H` para seleccionar el desplazamiento 32; todas las demás combinaciones F/H seleccionan 96:

- Si F es true y H es false, el desplazamiento efectivo corresponde a 32.
- En cualquier otra combinación de F/H, corresponde a 96.

Transformaciones reconstruidas:

| Estado de origen | F=true y H=false | Otras combinaciones |
|---|---:|---:|
| 1–8 | A + 32 | A + 96 |
| 17–24 | A + 16 | A + 80 |
| 145–152 | A − 112 | A − 48 |
| 81–88 | A − 48 | A + 16 |
| 209–216 | A − 176 | A − 112 |
| 33–40 | A | A + 64 |
| 161–168 | A − 128 | A − 64 |
| 97–104 | A − 64 | A |
| 225–232 | A − 192 | A − 128 |

El método también contempla transiciones desde Build (byte 215 = 128). Para el estado 1–8 acepta byte 215 menor que 128; para los demás grupos exige byte 215 menor que 32.

## 6. Interpretación y límites

Lo demostrado directamente por IL:
1. Los offsets 163 y 215 participan en la codificación que el editor llama `FaceMode`.
2. Los getters `HasLinkedFace` y `HasLinkedHair` derivan booleanos mediante reglas distintas.
3. El setter `set_FaceMode` no cambia solo un nombre: transforma los dos bytes según el estado actual y dos campos internos.
4. Los slots HairSlot y FaceSlot son campos separados, situados en 164–167.

Lo que todavía NO está demostrado:
1. Cómo se inicializan `HasLinkedFace2` y `HasLinkedHair2` al construir/cargar un `Player10`.
2. Si los campos internos se calculan desde bytes 163/215, desde los slots 164–167, desde ambos o desde otra fuente.
3. Qué representan exactamente los cinco bits bajos de cada slot.
4. Qué significado visible en el motor tiene cada modo del editor.
5. Si los cambios que el editor escribe se interpretan de la misma forma por el juego PS3.

## 7. Próxima etapa de auditoría

La siguiente inspección debe centrarse en los constructores `.ctor`, inicializadores y métodos de carga/copia de `Player10`:

1. Localizar todos los constructores y sus firmas.
2. Localizar todas las escrituras (`stfld`) a `HasLinkedFace2` y `HasLinkedHair2`.
3. Resolver las llamadas a los getters públicos y determinar si se usan durante la inicialización.
4. Encontrar dónde se crea o reemplaza `playerData` y cómo se copian los 220 bytes.
5. Determinar si los flags internos se calculan al cargar, quedan en false por defecto o se actualizan solo al cambiar el modo.
6. Correlacionar los flags ya resueltos con `low5` de HairSlot/FaceSlot.

## 8. Archivos de referencia del repositorio

- [PLAYER10_RECORD_FORMAT.md](PLAYER10_RECORD_FORMAT.md)
- [PLAYER10_ACCESSORS_AUDIT.md](PLAYER10_ACCESSORS_AUDIT.md)
- [Players_AOKI.csv](Players_AOKI.csv)
- [Faces.txt](Faces.txt)
- [PES2010Lib.dll](PES2010Lib.dll)

**Método:** análisis estático de metadatos y código IL de la DLL, más correlación con la tabla Aoki. No se modificaron archivos del juego ni binarios originales.


## 9. Inicialización de Player10 y origen de los flags internos (inspección posterior)

Se inspeccionaron los constructores y todas las escrituras a los campos privados de la clase `PES2010Lib.Player10` en la DLL identificada por SHA/blob `20384736312a64e2c88cfdc4bd614d754549c48f`.

### 9.1 Constructor

La clase tiene un constructor `.ctor` sin parámetros. Su IL relevante es:

```il
ldarg.0
call System.Object::.ctor
ldarg.0
ldc.i4.0
newarr System.Byte
stfld playerData
ret
```

Por lo tanto, el constructor crea inicialmente un arreglo `byte[0]` y lo asigna a `playerData`. No escribe `HasLinkedFace2` ni `HasLinkedHair2`.

Los campos privados booleanos no asignados por el constructor quedan en su valor inicial CLR: **false**. Esto es inicialización por defecto del runtime, no una inferencia basada en los slots.

### 9.2 Únicas escrituras encontradas a los flags

La búsqueda de instrucciones `stfld` en todos los métodos de `Player10` encontró:

| Método | Campo escrito | Operación |
|---|---|---|
| `set_HasLinkedHair` | `HasLinkedHair2` | Copia el argumento booleano al campo privado. |
| `set_HasLinkedFace` | `HasLinkedFace2` | Copia el argumento booleano al campo privado. |

No hay escrituras a esos campos en el constructor ni en `set_PlayerByte`. La propiedad `PlayerByte` solo reemplaza la referencia `playerData`; no recalcula los flags internos.

Además, dentro de la propia DLL no se encontraron llamadas a `set_HasLinkedHair`, `set_HasLinkedFace`, `set_FaceMode` ni `set_PlayerByte` desde otros métodos. Esto no excluye llamadas desde el ejecutable editor u otro ensamblado.

### 9.3 Consecuencia importante

Los getters públicos `get_HasLinkedHair` y `get_HasLinkedFace` calculan sus resultados directamente a partir de `playerData[163]` y `playerData[215]`. En cambio, `set_FaceMode` consulta los campos privados `HasLinkedHair2` y `HasLinkedFace2`.

Por tanto, **los getters públicos y los flags internos no son automáticamente la misma fuente de verdad**:

- Después de construir un `Player10`, ambos flags internos comienzan en false.
- Reemplazar `PlayerByte` con un registro de 220 bytes no los sincroniza.
- Los getters públicos pueden devolver true a partir de los bytes aunque los flags internos sigan en false.
- El setter `set_FaceMode` tomará decisiones usando los flags internos hasta que algún código externo invoque explícitamente los setters booleanos.

Esto explica por qué no era seguro asumir que las ramas de `set_FaceMode` se basaban directamente en el resultado de los getters.

### 9.4 Qué falta verificar

1. Inspeccionar el ejecutable `PRO EVO Editing Studio 2010.exe` para localizar llamadas a `set_HasLinkedHair` y `set_HasLinkedFace`.
2. Determinar si la interfaz calcula esos flags con los getters y luego los copia a las propiedades, o si usa otra lógica.
3. Determinar en qué orden carga `PlayerByte`, configura los flags y permite cambiar `FaceMode`.
4. Comprobar si el importador/exportador de `.player10` pasa por esa misma inicialización o solo sustituye los bytes.

**Conclusión provisional firme:** los flags internos no se derivan automáticamente de los bytes al construir o asignar el registro en la clase `Player10`; se inicializan en false y solo se modifican mediante sus setters. La procedencia de los valores que les asigna el programa editor queda pendiente de auditar en el ejecutable.


## 10. Flujo real del ejecutable editor: sincronización de flags antes de set_FaceMode

Se inspeccionó el IL de `PRO EVO Editing Studio 2010.exe` (SHA/blob `0c641b1dedd64f0c7d29fbc8199c9a2b748b2ba5`) y se resolvieron referencias a los métodos de `PES2010Lib.Player10`.

### 10.1 Métodos que consultan los getters de apariencia

Se encontraron llamadas a getters públicos en estas rutinas del ejecutable:

| Método | Getters observados |
|---|---|
| `Read_data_players_OF` | `get_FaceMode`, `get_HairSlot`, `get_HasLinkedHair`, `get_FaceSlot`, `get_HasLinkedFace` |
| `LireDataPlayer` | Los mismos getters de modo, slots y flags |
| `ChargerOF2` | Los mismos getters de modo, slots y flags |
| `Read_data_players_DB` | Los mismos getters de modo, slots y flags |

El IL confirma que estas rutinas consultan las propiedades de apariencia del objeto `Player10`. Por sus nombres y patrón de lectura, corresponden a rutas de lectura/carga de datos del editor. La asignación exacta de cada valor a un control visual todavía no está reconstruida.

### 10.2 Métodos que escriben los valores en Player10

Dos métodos del ejecutable llaman a los tres setters relevantes:

- `Save_Players_OF`
- `Save_Players_04`

En ambos, el orden de llamadas es:

1. `set_HasLinkedFace`
2. `set_HasLinkedHair`
3. `set_FaceMode`

En `Save_Players_OF`, estas llamadas aparecen después de procesar los valores de `HairSlot` y `FaceSlot`. Los booleanos se convierten desde los valores de la fila/modelo de datos y luego se pasan a los setters; después se pasa el texto del modo a `set_FaceMode`.

### 10.3 Resolución de la aparente contradicción

La inspección de la DLL estableció que el constructor deja los flags internos en false y que asignar `PlayerByte` no los recalcula. Los getters públicos, en cambio, derivan sus resultados de los bytes 163/215; `set_FaceMode` usa los campos internos.

El ejecutable conecta ambas partes:

1. Las rutinas de lectura consultan `get_HasLinkedFace` y `get_HasLinkedHair`.
2. Esos resultados se incorporan al modelo de datos que procesa el editor.
3. Al guardar, `Save_Players_OF` / `Save_Players_04` toman los booleanos procesados y llaman a `set_HasLinkedFace` y `set_HasLinkedHair`.
4. Solo después llaman a `set_FaceMode`.

**Conclusión:** en estas rutas de lectura y guardado, los flags internos quedan sincronizados antes de ejecutar las transformaciones del modo. No lo hace el constructor ni la asignación de `PlayerByte`; lo hace el flujo del ejecutable.

### 10.4 Alcance y límites

- **Confirmado por IL:** cuatro métodos de lectura invocan getters de apariencia y dos métodos de guardado invocan los setters booleanos antes de `set_FaceMode`.
- **Confirmado por IL:** el orden en ambos métodos de guardado es Face flag, Hair flag y finalmente FaceMode.
- **Inferencia respaldada por nombres y llamadas:** los getters alimentan los valores booleanos que después se guardan en el objeto.
- **Pendiente:** reconstruir la asignación exacta de columnas/celdas de la grilla y verificar si todas las rutas de edición pasan por estas rutinas. Un camino alternativo que invoque `set_FaceMode` sin sincronizar los flags puede producir resultados diferentes.


## 11. Correlación de low5 con los flags calculados en los 6.678 jugadores

Se cruzaron los cinco bits bajos de `HairSlot` y `FaceSlot` con los resultados de los getters reconstruidos a partir de los bytes 163/215 y con el `FaceMode` devuelto por la DLL.

### 11.1 Resultado principal

Los valores `low5` aparecen tanto en jugadores con flag true como false. Por lo tanto, **low5 no es por sí solo el booleano HasLinkedHair ni HasLinkedFace**.

- HairSlot low5 en los grupos HasLinkedHair=false: 0–6 y 25–31.
- HairSlot low5 en los grupos HasLinkedHair=true: 0–7 y 25–31.
- FaceSlot low5 en HasLinkedFace=true (los 22 Special): 0, 1, 5 y 26–31.
- FaceSlot low5 en HasLinkedFace=false: también aparecen valores de los grupos 0–7 y 25–31.

La amplia superposición descarta una lectura simple del tipo “bit bajo activo = linked”. El valor 7 aparece en HairSlot true, pero no en los grupos false de esta base; con esta muestra no alcanza para asignarle un significado especial.

### 11.2 Conteos de control — CORREGIDO

**No usar el conteo 4.026 true / 2.652 false que figuraba en esta sección.** Ese resultado es inválido porque interpretaba incorrectamente el fallback de get_HasLinkedHair.

La revisión completa del IL estableció que el método retorna un local inicializado a cero cuando ninguna rama coincide. El fallback es false. La corrección detallada está registrada en la sección 16 de este mismo documento.

Conteos válidos para el CSV histórico de 6.678 filas:
- HasLinkedHair: **4 true / 6.674 false**.
- HasLinkedFace: **22 true / 6.656 false**.
- FaceMode: 6.335 Default / 22 Special / 149 Build / 172 Scan.

Para la tabla física completa de 6.743 registros, consultar la sección 17 y PLAYER10_FACEMODE_RECONSTRUCTION.md. La correlación se hizo con los valores raw; no se usó el contenido de los slots para calcular los flags.

### 11.3 Interpretación y siguiente hipótesis de trabajo

Los cinco bits bajos parecen codificar una dimensión adicional del slot (variante, subíndice o atributo del recurso), independiente del booleano de enlace calculado por los getters. Todavía no es posible escoger entre esas posibilidades.

La siguiente prueba útil es agrupar registros por `base_index = slot >> 5` y comparar, dentro de cada base de `Faces.txt`, las variantes `low5` con:
1. HairSlot frente a FaceSlot del mismo jugador.
2. `FaceMode` y los bytes 163/215.
3. Repeticiones del mismo jugador o de la misma base de recurso.
4. Casos conocidos con apariencia especial/escaneada/build.

No se debe cambiar ni normalizar `low5` al editar slots hasta conocer su función.


## 12. Distribución conjunta de FaceMode y flags derivados

El cruce de los 6.678 registros produce esta tabla:

| FaceMode | HasLinkedFace=true | HasLinkedFace=false | HasLinkedHair=true | HasLinkedHair=false |
|---|---:|---:|---:|---:|
| Default | 0 | 6.335 | **No conservar el desglose anterior** | **No conservar el desglose anterior** |
| Special | 22 | 0 | **No conservar el desglose anterior** | **No conservar el desglose anterior** |
| Build | 0 | 149 | **No conservar el desglose anterior** | **No conservar el desglose anterior** |
| Scan | 0 | 172 | **No conservar el desglose anterior** | **No conservar el desglose anterior** |

La distribución anterior de HasLinkedHair de esta tabla dependía del fallback incorrecto y queda invalidada por la corrección de la sección 16. No se reemplaza aquí por un desglose por FaceMode porque el informe consolidado disponible solo certifica el total global de 4 true en la muestra de 6.678 y 4 true en la tabla física de 6.743. El desglose por modo requiere un recálculo reproducible desde el CSV completo.

Los 22 registros Special siguen coincidiendo con HasLinkedFace=true. Los dos getters no son equivalentes y sus resultados se calculan desde las reglas IL de bytes 163/215, no desde los slots.

## 13. Cruce por base_index de los slots

Se agruparon los registros por base_index = slot >> 5 y se comprobó si un mismo índice aparece con ambos resultados del getter correspondiente.

| Slot | Bases distintas | Bases con registros true y false | Solo true | Solo false |
|---|---:|---:|---:|---:|
| HairSlot / HasLinkedHair | 1.093 | 215 | 42 | 836 |
| FaceSlot / HasLinkedFace | 1.003 | 1 | 9 | 993 |

En HairSlot, 215 índices base contienen jugadores con ambos estados de HasLinkedHair. Por lo tanto, ni siquiera el índice base del recurso determina por sí solo el flag.

En FaceSlot, los 22 registros HasLinkedFace=true se reparten entre 10 índices base; uno de esos índices también aparece en registros false y otros nueve aparecen solo en registros true. Esto descarta que HasLinkedFace sea simplemente una propiedad de un único índice fijo.

**Resultado:** los flags se derivan de la codificación de modo en bytes 163/215, no de una comparación directa del HairSlot/FaceSlot ni de su base_index. Los cinco bits bajos tampoco representan directamente esos booleanos.


## 14. Patrón adicional de slots iguales en los modos de apariencia

Se compararon los valores completos de HairSlot y FaceSlot en cada registro:

| FaceMode | Registros | HairSlot = FaceSlot | Slots diferentes |
|---|---:|---:|---:|
| Default | 6.335 | 1.058 | 5.277 |
| Special | 22 | 9 | 13 |
| Build | 149 | 0 | 149 |
| Scan | 172 | 57 | 115 |

En los 22 registros Special se observa una partición concreta:
- 9 tienen HairSlot y FaceSlot idénticos; en esos casos ambos slots también comparten el mismo base_index y low5=0.
- 13 tienen FaceSlot entre `0x0020` y `0x003F` (base_index 1, low5 variable) y HairSlot distinto.

Este patrón merece seguimiento porque podría reflejar dos formas de representar el rostro en registros Special: reutilizar el mismo slot de cabello/rostro o usar el bloque de FaceSlot con base 1 y una variante low5. Sin embargo, **no se asigna todavía un significado a base 1 ni a esos valores low5**. La igualdad de slots también aparece en Default y Scan, por lo que no es exclusiva de Special. En los 149 registros Build no hay ningún caso de igualdad.

Siguiente prueba: inspeccionar las rutinas del editor que procesan `HairSlot` y `FaceSlot` para ver si tratan de forma especial los valores `0x0020–0x003F`, si extraen low5 o si solo presentan el ushort completo como un valor de selección.


## 15. Corrección de condiciones de set_FaceMode

Una revisión directa de las ramas IL de `set_FaceMode` detectó dos condiciones que estaban simplificadas incorrectamente en una versión anterior de este informe. Las condiciones correctas son:

- **Special:** transforma únicamente cuando `HasLinkedFace2 = true`. Si `HasLinkedHair2 = true`, el desplazamiento de la familia es 80; si es false, es 16. Si `HasLinkedFace2 = false`, la transformación Special no se ejecuta.
- **Scan:** usa desplazamiento 32 únicamente cuando `HasLinkedFace2 = true` y `HasLinkedHair2 = false`. Cualquier otra combinación usa 96.

Por tanto, las expresiones anteriores `F || H` para Special y `F || !H` para Scan quedan descartadas. Esta corrección sigue las instrucciones `and`/ramas y las lecturas de `HasLinkedFace2` y `HasLinkedHair2` del método IL, no la distribución estadística de los registros.


## 16. Corrección del fallback de HasLinkedHair

La sección 4 queda corregida tras revisar el método IL completo: después de las ramas explícitas, el método retorna `ldloc.2`. Ese local no recibe una asignación en el cuerpo del método y está inicializado a cero por el método .NET.

Por tanto, el fallback es false, no `byte215 != 0`. En la muestra Aoki hay 4 resultados true, 1.316 false explícitos y 5.358 false de fallback. Se descartan los recuentos anteriores de 4.026 true.


## 17. Actualización: tabla física completa de 6.743 jugadores

La auditoría comparativa posterior demostró que los conteos anteriores de esta página se calcularon sobre las 6.678 filas disponibles en `Players_AOKI.csv`, no sobre la tabla física completa. Ambos BIN (`BLJM60224EEDIT.BIN` y `DATA_166Duplicado.BIN`) contienen 6.743 registros de 220 bytes idénticos entre sí. El CSV omitía los últimos 65.

Aplicando las mismas reglas IL a los 6.743 registros físicos:

| FaceMode | Registros |
|---|---:|
| Default | 6.393 |
| Special | 22 |
| Build | 156 |
| Scan | 172 |
| **Total** | **6.743** |

Los getters de enlace siguen dando 22 casos `HasLinkedFace = true` y 4 casos `HasLinkedHair = true`. Ninguno de los 65 registros adicionales cae en Special ni devuelve true en esos getters.

La tabla histórica de 6.678 sigue siendo válida como resultado del CSV, pero no debe describirse como el total del BIN. Ver [auditoría comparativa de los 6.743 registros](PLAYER10_AOKI_6743_BIN_COMPARISON.md) y [CSV suplementario de 65 registros](Players_AOKI_EXTRA_65.csv).


## 18. Límite de compatibilidad: getters de PC frente al motor PS3

Los conteos y clasificaciones de las secciones anteriores describen la ejecución de los getters reconstruidos desde `PES2010Lib.dll` sobre los bytes del CSV/BIN. No demuestran que el motor PS3 interprete los bytes 163 y 215 con las mismas reglas.

El módulo `we2010ps3` conserva actualmente esos bytes como datos crudos y no los escribe. Hasta validar una prueba controlada en PS3 o encontrar una implementación PS3 equivalente:

- tratar `Activation`, `ActivationDefault`, `FaceMode`, `HasLinkedFace` y `HasLinkedHair` como semántica de la DLL de PC;
- no usar sus setters para modificar el BIN PS3;
- conservar los bytes 163 y 215 si no se está realizando una prueba específica.

Los resultados estadísticos de esta auditoría siguen siendo útiles para describir cómo se distribuyen los bytes y cómo los clasifica la DLL, pero no deben presentarse como comportamiento confirmado del juego.
