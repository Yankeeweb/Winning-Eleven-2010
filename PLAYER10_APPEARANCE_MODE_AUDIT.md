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

El índice base coincide con la línea correspondiente de `Faces.txt` para los nombres de cabello/rostro en numerosos registros. Los cinco bits bajos no son ruido: aparecen valores 0–7 y 25–31; su significado sigue pendiente.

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

El getter tiene ramas explícitas y una rama fallback:

- Devuelve true explícito para byte 163 en 81–88, 209–216, 97–104 o 225–232, con byte 215 en 0–31.
- Devuelve false explícito para byte 163 en 1–8 o 129–144 con byte 215 en 0–31 o 96–127; y para 17–24, 145–152, 33–40 o 161–168 con byte 215 en 0–31.
- En las demás combinaciones devuelve el byte 215 convertido a booleano.

Conteo en 6.678 registros:
- true por ramas explícitas: 4
- false por ramas explícitas: 1.316
- true por fallback: 4.022
- false por fallback: 1.336
- **true total: 4.026**
- **false total: 2.652**

Por lo tanto, el getter no equivale simplemente a “tiene HairSlot”: en la rama fallback considera verdadero cualquier byte 215 distinto de cero.

## 5. set_FaceMode: transformaciones reconstruidas

La inspección del cuerpo IL (3.403 bytes) muestra que el setter consulta los campos internos `HasLinkedFace2` y `HasLinkedHair2`, y escribe en los bytes 163 y 215.

**Importante:** el setter contiene ramas explícitas para `Special`, `Build` y `Scan`, pero no contiene una comparación para `Default`. Solicitar `Default` a este setter no ejecuta una transformación explícita.

Definimos:
- `A`: byte 163 actual.
- `F`: campo interno `HasLinkedFace2`.
- `H`: campo interno `HasLinkedHair2`.

### 5.1 Special

Para los estados listados, byte 215 termina en cero:

| Byte 163 de origen | Byte 215 permitido | Si F o H es true | Si ambos son false |
|---|---:|---:|---:|
| 1–8 | 0–31 o 96–127 | A + 80 | A + 16 |
| 129–144 | 0–31 o 96–127 | A + 80 | A + 16 |
| 33–40 | 0–31 | A + 48 | A − 16 |
| 161–168 | 0–31 | A − 80 | A − 144 |
| 97–104 | 0–31 | A − 16 | A − 80 |
| 225–232 | 0–31 | A − 144 | A − 208 |

La selección de fórmula equivale a `F || H`.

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

Escribe byte 215 = 0. Usa la condición `F || !H`:

- Si F es true o H es false, el desplazamiento efectivo corresponde a 32.
- Si F es false y H es true, corresponde a 96.

Transformaciones reconstruidas:

| Estado de origen | Si F o no H | Si no F y H |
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
