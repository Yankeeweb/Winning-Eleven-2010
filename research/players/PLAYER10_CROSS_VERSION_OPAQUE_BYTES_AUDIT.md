# Comparación cruzada de bytes de apariencia entre EDITs — Player10

## Objetivo

Contrastar campos todavía opacos de Player10 entre dos archivos EDIT distintos del repositorio y comprobar, en particular, si el byte 208 puede ser el mismo dato que el byte 212 usado por el getter `SkinColor` de `PES2010Lib.Player10`.

El análisis es de solo lectura. Los dos BIN se leyeron desde GitHub en memoria; no se escribieron archivos ni se modificaron los originales.

## 1. Archivos y límites de las tablas

| Archivo | Tamaño | Inicio de tabla | Registros | Stride |
|---|---:|---:|---:|---:|
| `BLJM60176EEDIT.BIN` | 5.259.784 | `0x2B4` | 6.676 | 220 bytes |
| `BLJM60224EEDIT.BIN` | 5.632.584 | `0xFC` | 6.678 | 220 bytes |

Ambas tablas terminan en el mismo offset absoluto: **1.469.412 (`0x166BE4`)**.

Huellas de los blobs en GitHub:

- `BLJM60176EEDIT.BIN`: `46e86244592dd9f21e166d41c9ea0562a35a747c`
- `BLJM60224EEDIT.BIN`: `60514e384d59b3bbce003cd0fba1cf61e6aaa274`

## 2. Método de emparejamiento

Se leyó el ID big-endian de cuatro bytes al comienzo de cada registro.

- Los 6.676 IDs de BLJM60176 son únicos.
- Los 6.678 IDs de BLJM60224 son únicos.
- Hay **5.708 IDs presentes en ambas tablas**.
- El emparejamiento se hizo por ID, no por nombre ni por posición de registro.
- En 5.628 de los 5.708 pares, el campo de nombre latino (+50, 46 bytes) también coincide byte por byte. Los otros 80 pares conservan el mismo ID, pero tienen alguna diferencia en ese campo.

Este criterio evita resolver homónimos por aproximación de nombres y permite comparar el mismo identificador entre las dos bases.

## 3. Comparación de offsets seleccionados

Los offsets de la tabla son relativos al comienzo de cada registro de 220 bytes. La columna «sin cambios» cuenta pares cuyo byte tiene el mismo valor en ambos EDITs.

| Offset | Sin cambios | Cambiados | Observación |
|---:|---:|---:|---|
| 158 | 5.708 | 0 | Cero en ambos conjuntos emparejados |
| 159 | 5.708 | 0 | Cero en ambos conjuntos emparejados |
| 162 | 5.659 | 49 | Campo variable |
| 163 | 5.662 | 46 | Activation / apariencia |
| 164 | 5.657 | 51 | HairSlot, primer byte |
| 165 | 5.665 | 43 | HairSlot, segundo byte |
| 166 | 5.663 | 45 | FaceSlot, primer byte |
| 167 | 5.669 | 39 | FaceSlot, segundo byte |
| 201 | 5.708 | 0 | Variable, pero idéntico por ID en esta comparación |
| 202 | 5.707 | 1 | Casi siempre idéntico |
| 203 | 5.707 | 1 | Casi siempre idéntico |
| 206 | 5.662 | 46 | Campo variable |
| 207 | 5.662 | 46 | Campo variable |
| 208 | 5.660 | 48 | Campo variable |
| 209 | 5.663 | 45 | Campo variable |
| 210 | 5.662 | 46 | Campo variable |
| 211 | 5.658 | 50 | Campo variable |
| 212 | 5.693 | 15 | Campo leído por get_SkinColor |
| 214 | 5.707 | 1 | Casi siempre idéntico |
| 215 | 5.707 | 1 | ActivationDefault |
| 219 | 5.708 | 0 | Cero en ambos conjuntos emparejados |

### Lectura correcta de este resultado

- Los bytes 158, 159 y 219 son cero en los 5.708 registros comparables de ambos archivos. Esto amplía la observación a una segunda variante, pero **no demuestra que sean bytes reservados**.
- Los bytes 162, 206–211 y los slots 164–167 sí presentan diferencias entre las variantes. No se debe copiar esos valores entre ediciones sin una tabla de equivalencias.
- El byte 201 contiene valores variables, aunque no cambia en ninguno de los 5.708 pares emparejados. Esto es una observación de esta comparación, no una definición de su función.
- Los bytes 202, 203, 214 y 215 presentan una sola diferencia cada uno en los pares comparables. No se les asigna una semántica nueva por este resultado.

## 4. Comprobación específica: byte 208 frente a byte 212

La auditoría IL ya había establecido una asimetría en la DLL:

- `get_SkinColor` lee `playerData[212]`.
- `set_SkinColor` calcula el nuevo componente usando el byte 212, pero ejecuta la escritura en `playerData[208]`.

La comparación de los mismos IDs entre ambos EDITs muestra:

| Comportamiento por jugador emparejado | Registros |
|---|---:|
| Cambian 208 y 212 | 10 |
| Cambia 208, pero 212 permanece igual | 38 |
| Cambia 212, pero 208 permanece igual | 5 |
| No cambia ninguno | 5.655 |
| **Total** | **5.708** |

Por tanto, los bytes 208 y 212 **no son copias ni alias directos entre sí** en los datos observados. Hay 38 jugadores en los que el byte 208 cambia entre variantes mientras el byte 212 conserva exactamente su valor; también hay cinco casos con el comportamiento inverso.

Ejemplos del grupo «cambia 208, 212 permanece igual»:

| ID | Nombre almacenado | Byte 208 anterior → nuevo | Byte 212 anterior → nuevo |
|---:|---|---:|---:|
| 2515 | G. D'AGOSTINO | 0 → 222 | 232 → 232 |
| 4289 | GOVOU | 0 → 226 | 228 → 228 |
| 4882 | MILNER | 15 → 239 | 240 → 240 |
| 5410 | PAPADOPULOS | 0 → 226 | 0 → 0 |
| 6263 | VERMAELEN | 0 → 207 | 0 → 0 |

Ejemplos del grupo «cambia 212, 208 permanece igual»:

| ID | Nombre almacenado | Byte 208 anterior → nuevo | Byte 212 anterior → nuevo |
|---:|---|---:|---:|
| 1558 | M  RQUEZ | 207 → 207 | 2 → 1 |
| 67094 | MANATOZ | 207 → 207 | 2 → 1 |
| 68660 | TORADA | 206 → 206 | 2 → 1 |
| 98449 | GIL BRONCO | 0 → 0 | 2 → 1 |
| 99638 | ORGO | 237 → 237 | 2 → 1 |

### Conclusión sobre SkinColor

La comparación independiente refuerza que el destino 208 del setter no debe tratarse como una escritura equivalente al campo 212 leído por el getter.

**No queda demostrado qué representa el byte 208.** Tampoco queda demostrado si el setter contiene un error de offset, si fue diseñado para otra disposición interna o si existe una particularidad del editor. La conclusión operativa es conservar 208 y 212 y no utilizar ese setter para escribir un BIN PS3.

## 5. Consecuencias para la reconstrucción Face/Hair

Los bytes de HairSlot (164–165) y FaceSlot (166–167) cambian en 51 y 45 de los 5.708 pares por ID, respectivamente. Esto confirma que las asignaciones de recursos pueden variar entre estas dos bases aunque el ID del jugador se conserve.

La correlación de `FaceSlot >> 5` con `Faces.txt` sigue siendo válida como observación de BLJM60224/Aoki. Esta comparación no demuestra que la misma tabla ni los mismos índices sean aplicables a BLJM60176.

No se encontró aquí una tabla de barba o bigote ni una función semántica para los bytes 206–211. Esos campos siguen opacos.

## 6. Estado y próximos pasos

### Confirmado por comparación

1. Las dos tablas tienen stride de 220 bytes y terminan en el mismo offset absoluto.
2. Hay 5.708 IDs únicos compartidos entre los dos EDITs.
3. Los bytes 158, 159 y 219 son cero en todos esos pares.
4. Los bytes 208 y 212 varían independientemente en una parte de los registros emparejados.
5. HairSlot y FaceSlot no deben copiarse sin conversión entre estas variantes.

### Sigue sin resolverse

1. Significado del byte 208.
2. Semántica de los bytes 162, 202–203 y 206–211.
3. Si los bytes 158–159 y 219 son reservados o simplemente constantes en estas dos muestras.
4. Correspondencia visual de HairSlot y FaceSlot entre las dos ediciones.
5. Si existe información de barba/bigote fuera de la clase Player10 o dentro de recursos faciales.

### Próxima prueba de mayor valor

Buscar una tercera fuente independiente (otro EDIT con registros comparables, datos de jugador exportados por el editor o una prueba controlada en la aplicación) que permita aislar los cambios de apariencia. No inferir semántica de los bytes 208 ni 206–211 solamente a partir de diferencias entre versiones.

## Fuentes del repositorio

- `BLJM60176EEDIT.BIN`
- `BLJM60224EEDIT.BIN`
- `PLAYER10_ACCESSORS_AUDIT.md`
- `PLAYER10_APPEARANCE_ACCESSORIES_AUDIT.md`
- `PLAYER10_UNMAPPED_BYTES_AUDIT.md`
- `PLAYER10_GETTER_SETTER_CONSISTENCY_AUDIT.md`

**Modo de trabajo:** solo lectura. No se modificaron BIN, registros ni archivos de juego.


## 7. Pista comparativa sobre barba y rasgos faciales

Se contrastó la API documentada de `PES2008Lib.xml` con el modelo `PES2010Lib.Player10`:

- En PES2008 aparece `PESLib.Player.AppearanceClass.BeardClass`.
- Sus propiedades documentadas son `BeardType`, `RGB` y `NumericRGB`; el XML las describe como tipo y color de barba.
- En el volcado completo disponible de `PES2010Lib.Player10` (`Player10_il.txt`, 315 métodos) no aparecen identificadores `Beard`, `Mustache`, `Moustache` ni `FacialHair`.
- La búsqueda de esas cadenas en el ensamblado `PES2010Lib.dll` tampoco encontró coincidencias ASCII.

### Interpretación limitada

Esto demuestra una diferencia en la superficie de API documentada/expuesta: PES2008 tenía una clase de barba explícita; Player10 de PES2010 no presenta una propiedad equivalente con esos nombres.

**No demuestra que WE2010 PS3 no tenga barba o bigote.** La función podría estar integrada en los recursos de rostro, en otro bloque de datos, en una clase no incluida en el volcado disponible o en recursos externos al modelo Player10.

Tampoco se pueden trasladar los offsets o códigos de PES2008 a PS3. El XML de PES2008 no proporciona offsets, y no se ha reconstruido aquí el IL de sus accesores de barba.

### Próxima comprobación

Inspeccionar el modelo de apariencia de PES2008 solo como referencia estructural (incluidos los accesores de `BeardType` y color), y buscar en los recursos de WE2010 PS3 una tabla de variantes faciales o de barba. Cualquier posible equivalencia debe validarse contra registros y recursos de la edición PS3 antes de asignar offsets.
