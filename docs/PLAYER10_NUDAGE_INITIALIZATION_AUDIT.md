# Auditoría de inicialización de NUDAge y campo Age (+218)

**Fecha:** 2026-12-14  
**Rama:** `fix/option-file-id-mapping`  
**Tipo de cambio:** documentación; no se modifica código ni datos binarios.

## 1. Pregunta

Determinar qué puede probarse estáticamente sobre el control de edad del formulario principal `PROEVOEditeur2010.Editeur`, por qué el jugador Abe (ID 72) provoca el valor 119 y si el límite máximo del control ya está identificado.

## 2. Fuentes y alcance

Se revisaron:

- `WE2010_NUDAGE_IL.txt`, extracción IL del ejecutable del editor. Blob SHA: `aa096fd8029a8767b26267a34a7eb8fcacd59fb2`.
- `Player10_il.txt`, extracción IL de la biblioteca Player10. Blob SHA: `3dedcce6a5aafaef186c8f4ba959974445c8158d`.
- `aoki_pc_bridge.py`, rama `fix/option-file-id-mapping`. Blob SHA revisado: `23e3e1a8ddaac802e9a3dcaea273536de32ecba8`.
- `test_aoki_pc_bridge.py`, misma rama. Blob SHA revisado: `f77baf5c822a20179786a3877c1e3c265f2c9644`.
- `docs/AOKI_FIELD_ENCODING_REASSESSMENT.md`, datos de distribución y ejemplos Aoki.
- `OPTION_FILE_BRIDGE_STATUS.md`, historial de la excepción GUI y confirmación de Abe ID 72.

La extracción del IL identifica el formulario principal como `PROEVOEditeur2010.Editeur`, `InitializeComponent` RVA `0x00B606B0`, y el segundo formulario como `PROEVOEditeur2010.BAL_Editor`, `InitializeComponent` RVA `0x00CC9D20`.

## 3. Fórmula confirmada en Player10 (biblioteca PC)

El IL de `Player10_il.txt` demuestra:

```text
=== get_Age
ldarg.0
ldfld field:playerData
ldc.i4 218
ldelem.u1
ldc.i4.s 15
add.ovf
ret

=== set_Age
ldarg.0
ldfld field:playerData
ldc.i4 218
ldarg.1
ldc.i4.s 15
sub.ovf
conv.ovf.u1
stelem.i1
ret
```

Contrato de la propiedad de la DLL PC:

- Lectura: `Age = playerData[218] + 15`.
- Escritura: `playerData[218] = Age - 15`, convertido a byte.

Esto describe la interpretación de la DLL de PC. Por sí solo no demuestra la codificación que utiliza el motor PS3.

## 4. Flujo del formulario principal

En `WE2010_NUDAGE_IL.txt` se observan estas etapas:

1. En `Editeur.InitializeComponent`, el control se crea y se asigna al campo `NUDAge`:
   - `IL_2829: ldarg.0`
   - `IL_282e: callvirt set_NUDAge`
2. En `Editeur.Afficher_Player`, RVA `0x00C11480`, el control `NUDAge` recibe el valor de la columna `Age` del DataTable:
   - `IL_01a1: callvirt get_NUDAge`
   - `IL_01b8: ldstr 'Age'`
   - `IL_01c2: call tok0a00049b`
   - `IL_01c7: callvirt ref:ObjectProvider`1`
3. En `Editeur.Save_Players_1`, el valor de `NUDAge` se vuelve a leer para escribir la columna `Age` del DataTable.

La asociación entre el campo de interfaz y la columna `Age` queda demostrada por el IL.

## 5. Minimum y Maximum: resultado negativo, no un valor supuesto

En la extracción del `InitializeComponent` del formulario principal `Editeur` no aparecen llamadas identificadas como `set_Minimum` ni `set_Maximum` para `NUDAge`.

Sí aparecen operaciones de aplicación de recursos asociadas al control, con la cadena `NUDAge`:

- `IL_161a2: get_NUDAge` / `IL_161a7: ldstr 'NUDAge'` / llamada a `tok0a000069`.
- `IL_161b2: get_NUDAge` / `IL_161b7: ldstr 'NUDAge'` / llamada a `ref:oft.VisualBasic`.

Por eso, la ausencia de setters explícitos en el IL no permite concluir que se use el máximo predeterminado de Windows Forms: los recursos pueden configurar propiedades del control. Los recursos embebidos del EXE no se han extraído ni inspeccionado en esta sesión.

**Conclusión en la etapa IL-only:** los valores efectivos todavía no podían determinarse sin leer los recursos. La inspección posterior del recurso embebido, documentada en las secciones 10 y 11, resolvió el intervalo como 0–100 por ausencia de overrides y valores predeterminados de Windows Forms. El 99 queda descartado.

### Corrección sobre el valor 99

La aparición de `99` que se había considerado como posible límite está dentro del segundo tipo, `PROEVOEditeur2010.BAL_Editor`, cuyo `InitializeComponent` tiene RVA `0x00CC9D20`. No pertenece al `InitializeComponent` del formulario principal `Editeur` (RVA `0x00B606B0`). Por tanto, ese 99 no es evidencia del máximo de `NUDAge` en el formulario que falla al seleccionar jugadores.

## 6. Relación con los registros Aoki

Los casos ya registrados en `OPTION_FILE_BRIDGE_STATUS.md` son:

| Jugador | ID PS3 | Byte físico +218 | Getter PC (+15) | Candidato `(raw >> 3) + 15` |
|---|---:|---:|---:|---:|
| Messi | 7511 | 56 | 71 | 22 |
| Abe (アベ) | 72 | 104 | 119 | 28 |

Abe ID 72 es el jugador que el usuario identificó al reproducir la excepción. El cuadro de Windows Forms confirmó que el editor intenta asignar 119 a `NumericUpDown.Value` y que ese valor queda fuera del intervalo configurado.

En la tabla Aoki de 6.743 registros, los valores observados en +218 son múltiplos de 8. La transformación candidata `(raw >> 3) + 15` produce una distribución entre 16 y 44 años, con concentración alrededor de 23. Los ejemplos de Messi y Abe también producen edades plausibles.

Esto es evidencia estadística y correlacional a favor de la hipótesis, no una prueba del formato PS3. No se dispone todavía de:
- un par diferencial del mismo jugador donde solo cambie su edad;
- una prueba controlada dentro del juego PS3 que valide el valor;
- una inspección de los recursos embebidos que determine el intervalo exacto del control.

**No aplicar todavía `raw >> 3` a los BIN originales.**

## 7. Estado del puente Python

La versión revisada de `aoki_pc_bridge.py` mantiene separadas estas operaciones:

- `ps3_to_pc_record()` intercambia el ID de 32 bits y las palabras de 16 bits listadas en `SWAP16`; no transforma el byte +218.
- `build_pc_file()` copia el registro convertido a la ranura PC por ID.
- `export_to_ps3()` solo exporta nombres (+4..+111), HairSlot (+164..+165) y FaceSlot (+166..+167). Los cambios en +218 y otros campos no exportables se descartan.
- La ida y vuelta binaria conserva los bytes originales de +218.

Las pruebas sintéticas existentes verifican mapeo por ID, round-trip, slots y errores de correlación. No contienen todavía un test específico de conversión de edad. No se modificó el puente ni se agregó la conversión propuesta `ps3_to_pc_editor_record()`.

## 8. Próximos pasos concretos

1. Ejecutar en Windows `tools/Inspect-DotNetResources.ps1` para obtener una segunda verificación independiente del inventario de claves ya leído directamente del contenedor.
2. Obtener una pareja diferencial del mismo jugador, misma edición y mismo ID, donde solo cambie la edad; comparar el byte +218.
3. Validar la hipótesis `(raw >> 3) + 15` mediante esa pareja diferencial o una prueba controlada dentro del juego PS3.
4. Solo después de validar la codificación, diseñar una conversión exclusiva para el archivo temporal que abre el editor, manteniendo intacta la conversión reversible y descartando cambios de edad al exportar a PS3 hasta que exista validación in-game.
5. Añadir tests sintéticos para los valores 56 y 104 y para la preservación byte a byte del +218 PS3 en el round-trip.

## 9. Seguridad y cambios realizados

- Solo se inspeccionaron archivos de texto y extracciones IL.
- No se modificó `aoki_pc_bridge.py`, `test_aoki_pc_bridge.py`, DLL, EXE, BIN, CSV ni Option File.
- Este informe registra evidencia, hipótesis y límites; no declara resuelta la codificación de edad.


## 10. Recursos .NET del formulario Editeur: localización del contenedor — 2026-12-14

Se recuperó el ejecutable original desde el repositorio mediante la API de contenidos de GitHub en codificación Base64, sin ejecutarlo ni modificarlo.

Identificación del archivo:
- Ruta: `PRO EVO Editing Studio 2010.exe`.
- Tamaño: 16.679.424 bytes.
- Git blob SHA: `0c641b1dedd64f0c7d29fbc8199c9a2b748b2ba5`.

Análisis PE/CLR:
- El ejecutable es un ensamblado .NET con directorio CLR y directorio de recursos administrados.
- El directorio CLR apunta a recursos en RVA `0x2050`, tamaño declarado 11.835.063 bytes.
- La tabla `ManifestResource` contiene 31 entradas.
- Se localizó el recurso embebido `PROEVOEditeur2010.Editeur.resources` (no es un archivo externo ni un recurso satélite).
- Su registro apunta al offset 1.313.282 dentro del bloque de recursos CLR. En el archivo PE, el registro comienza en el offset 1.314.386; después de su prefijo de longitud aparece la firma .NET Resources `0xBEEFCACE`.
- La cabecera del contenedor identifica `System.Resources.ResourceReader, mscorlib, Version=2.0.0.0`, `System.Resources.RuntimeResourceSet`, versión de formato 2, 31.253 entradas y 20 nombres de tipos.

Esto resuelve la incertidumbre anterior sobre dónde buscar: **los recursos del formulario principal están embebidos en el EXE y son accesibles**. Todavía no se ha confirmado qué claves concretas hay para `NUDAge`, ni si `Minimum` o `Maximum` aparecen como entradas de recursos. La cabecera del contenedor no demuestra los límites del control.

### Extractor agregado

Se añadió `tools/Inspect-DotNetResources.ps1`, un extractor de solo lectura para Windows PowerShell/.NET Framework:
- enumera los recursos del manifiesto;
- por defecto inspecciona `PROEVOEditeur2010.Editeur.resources`;
- registra todas las claves del recurso;
- busca claves que mencionen `NUDAge`, `Age`, `Minimum` o `Maximum`;
- utiliza `ResourceReader.GetResourceData` para recuperar el tipo y los bytes serializados, sin leer `Enumerator.Value` ni deserializar objetos;
- genera `manifest_resources.csv`, `Editeur_resource_keys.csv`, `NUDAge_candidates.csv` y `audit_report.txt`.

Ejecución desde la carpeta raíz del repositorio en Windows:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\tools\Inspect-DotNetResources.ps1
```

Para recorrer todos los recursos .resources del ejecutable:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\tools\Inspect-DotNetResources.ps1 -AllResources
```

El script no modifica el EXE ni los BIN. Fue revisado estáticamente y publicado, pero todavía no se ejecutó en Windows; la validación de runtime queda pendiente. La salida de `NUDAge_candidates.csv` permitirá resolver si el diseñador almacenó límites como recursos y, si es así, decodificar sus valores según el tipo serializado.


## 11. Resultado de la lectura de Editeur.resources: límites por defecto confirmados — 2026-12-14

Se completó la lectura estructural del recurso `PROEVOEditeur2010.Editeur.resources` directamente desde el EXE. Se recorrieron los 31.253 nombres de recursos del contenedor y se encontraron exactamente ocho claves que contienen `NUDAge`:

- `>>NUDAge.Name`
- `>>NUDAge.Type`
- `>>NUDAge.Parent`
- `>>NUDAge.ZOrder`
- `NUDAge.Location`
- `NUDAge.Size`
- `NUDAge.TabIndex`
- `NUDAge.TextAlign`

No existe una clave `NUDAge.Minimum` ni `NUDAge.Maximum` en el recurso del formulario principal. El inventario tampoco contiene otras claves de propiedad para esos límites.

Se volvió a buscar en toda la extracción `WE2010_NUDAGE_IL.txt`: no hay instrucciones/cadenas `set_Minimum` ni `set_Maximum`. En `Editeur.InitializeComponent` tampoco aparecen esas llamadas. Por tanto, para el control principal no hay una configuración explícita de esos límites en el IL ni en sus recursos.

La documentación oficial de Windows Forms indica que un `NumericUpDown` nuevo tiene:
- `Minimum = 0`
- `Maximum = 100`

Fuente: [Microsoft Learn — NumericUpDown Control Overview (.NET Framework)](https://learn.microsoft.com/nb-no/dotnet/desktop/winforms/controls/numericupdown-control-overview-windows-forms?view=netframeworkdesktop-4.8) y [Microsoft Learn — NumericUpDown.Maximum (.NET Framework 4.0)](https://learn.microsoft.com/ka-ge/%20dotnet/api/system.windows.forms.numericupdown.maximum?view=netframework-4.0).

**Conclusión para el formulario Editeur:** salvo que exista una modificación dinámica no reflejada en el IL extraído (no se encontró ninguna), el intervalo efectivo es **0–100**, por los valores predeterminados de Windows Forms. El 99 queda definitivamente descartado como límite.

### Efecto sobre los ejemplos Aoki

| Jugador | ID | Byte +218 | Getter PC | Intervalo del control | Resultado |
|---|---:|---:|---:|---:|---|
| Messi | 7511 | 56 | 71 | 0–100 | Dentro del intervalo |
| Abe (アベ) | 72 | 104 | 119 | 0–100 | Fuera del intervalo; explica la excepción |

Esto identifica el motivo inmediato de la excepción de Abe: el getter PC entrega 119 y `NumericUpDown.Value` rechaza cualquier valor mayor que 100. El valor 71 de Messi sí está dentro del intervalo y no explica esta excepción concreta.

La hipótesis de codificación PS3 `(raw >> 3) + 15` sigue siendo una hipótesis fuerte (Abe 104 → 28; Messi 56 → 22), pero **no queda demostrada por haber resuelto el límite del control**. No modificar +218 en el puente ni en los BIN hasta obtener una pareja diferencial o una prueba controlada en el juego.

### Extractor

El análisis directo del contenedor confirmó las ocho claves anteriores. El script `tools/Inspect-DotNetResources.ps1` se ajustó para buscar claves `NUDAge` sin falsos positivos como `ImageAlign`. El script sigue pendiente de ejecución en Windows; su salida debe coincidir con el inventario estructural ya obtenido.


## 12. Cruce independiente de +218 en otro BIN PS3

Se examinó en solo lectura `BLJM60176EEDIT.BIN` (5.259.784 bytes), cuya tabla desde `0xFC` contiene 6.678 registros de 220 bytes con IDs crecientes. Se buscaron los mismos IDs de los ejemplos Aoki:

| Jugador | ID | Índice en BLJM60176 | Offset del registro | Byte +218 | Getter PC |
|---|---:|---:|---:|---:|---:|
| Abe (アベ) | 72 | 1 | `0x1D8` | 104 | 119 |
| Messi | 7511 | 1312 | `0x4687C` | 56 | 71 |

Los valores +218 coinciden con los observados en `BLJM60224EEDIT.BIN` / `DATA_166Duplicado.BIN` (la región de jugadores de estos dos últimos BIN ya fue demostrada idéntica byte por byte).

Esto demuestra que los bytes 104 y 56 no son una anomalía exclusiva del BIN Aoki ni un efecto de la exportación CSV. **No constituye un par diferencial**: ambos archivos mantienen el mismo valor para esos jugadores y no se modificó solo su edad. Por tanto, no valida `raw >> 3`.

Se intentó reconocer `PES2010_EDIT.bin` con el mismo esquema `0xFC + stride 220`, pero el primer ID en ese offset es cero; no se considera evidencia compatible con este formato y no se usó para el cruce.

Próximo paso para demostrar la codificación: conseguir dos Option Files de la misma edición con el mismo ID, donde una edición controlada cambie exclusivamente la edad, y comparar el byte +218.


## 13. Distribución independiente de edad en BLJM60176EEDIT.BIN

Se calcularon los 6.678 bytes +218 del segundo BIN PS3, sin usar CSV ni getters de la DLL:

- Registros examinados: 6.678.
- Bytes +218 divisibles por 8: **6.678/6.678 (100%)**.
- Mínimo raw: 8; máximo raw: 232.
- Aplicando solo como hipótesis `(raw >> 3) + 15`: edades entre 16 y 44.
- Edad derivada más frecuente: 23 años, con 852 registros.

La distribución derivada también concentra la mayor parte de los jugadores en edades adultas plausibles. Esto reproduce, en un BIN PS3 independiente de 6.678 registros, el patrón de divisibilidad por 8 y el rango 16–44 ya observado en los 6.743 registros Aoki.

**Evaluación:** la hipótesis de que +218 almacena `(edad - 15) << 3` queda reforzada por dos conjuntos independientes (13.421 registros en total), pero no alcanza el nivel de demostración: una distribución estadística no sustituye una edición diferencial donde solo cambie la edad. El puente sigue preservando el byte crudo.


## 14. Cierre de la auditoría del control NUDAge y estado del formato PS3 — 2026-12-14

La lectura estructural del recurso embebido `PROEVOEditeur2010.Editeur.resources` y la extracción IL completa permiten cerrar la pregunta sobre el rango del control principal:

- Se recorrieron 31.253 claves del recurso.
- Las ocho claves relacionadas con `NUDAge` son Name, Type, Parent, ZOrder, Location, Size, TabIndex y TextAlign.
- No existen claves `NUDAge.Minimum` ni `NUDAge.Maximum`.
- En el IL de `Editeur.InitializeComponent` tampoco aparecen llamadas `set_Minimum` o `set_Maximum`.
- Se aplican, por tanto, los valores predeterminados de Windows Forms: **Minimum = 0 y Maximum = 100**.

Esto confirma por qué Abe (アベ), ID 72, provoca la excepción: el byte PS3 +218 es 104 y el getter de Player10 PC devuelve 119. Ese valor excede el máximo 100. Messi, ID 7511, tiene raw 56 y el getter devuelve 71, dentro del intervalo.

### Refuerzo estadístico del candidato de codificación PS3

El segundo BIN, `BLJM60176EEDIT.BIN`, contiene 6.678 registros; los 6.678 bytes +218 son divisibles por 8. En ese conjunto, raw va de 8 a 232 y el candidato `(raw >> 3) + 15` produce valores de 16 a 44, con moda 23 (852 registros).

Sumado a los 6.743 registros Aoki, el patrón se observa en **13.421 registros**. Es un refuerzo estadístico independiente, pero no prueba el contrato del motor PS3. Los valores de Abe y Messi coinciden en ambos BIN; no son una pareja diferencial porque no se cambió únicamente la edad entre los archivos.

### Estado operativo actualizado

- **Rango de NUDAge en el editor PC: resuelto, 0–100.**
- **Getter de Player10 PC: confirmado, raw + 15.**
- **Codificación de edad en el BIN PS3: pendiente.** `(raw >> 3) + 15` sigue siendo hipótesis.
- **Puente Python: sin cambios.** `ps3_to_pc_record()` conserva +218; `export_to_ps3()` no exporta ese byte.
- **BIN/EXE originales: no modificados.**

No aplicar `raw >> 3` ni introducir una adaptación temporal en el puente todavía. El siguiente paso que puede confirmar la semántica es una pareja diferencial del mismo ID, en la misma edición, con un cambio exclusivo de edad, o una prueba controlada dentro del juego PS3.
