> **Aviso de revisión (2026-12-13):** las inferencias preliminares de `>>2` para altura, `>>1` para peso/estadísticas y el byte-swap de nacionalidad fueron retiradas. La edad `>>3` queda como hipótesis fuerte, no confirmada. Leer primero [la revisión crítica](AOKI_FIELD_ENCODING_REASSESSMENT.md), que tiene prioridad sobre las hipótesis de este documento.

# Auditoría de codificación de campos: Aoki PS3 ↔ Player10 PC

**Estado:** investigación estática; no se modifica el puente ni se afirma compatibilidad completa con el editor.  
**Rama:** `fix/option-file-id-mapping`  
**Fuentes principales:**
- `Players_AOKI_FULL_6743.csv` — SHA/blob: `e5505e415389dfae452ce25601f19293fb81e6b9` (6.743 registros).
- `Player10_il.txt` en `dev/we2010ps3` — SHA/blob: `3dedcce6a5aafaef186c8f4ba959974445c8158d`.
- `aoki_pc_bridge.py` — SHA/blob auditado: `23e3e1a8ddaac802e9a3dcaea273536de32ecba8`.

## Resumen ejecutivo

La auditoría confirma una incompatibilidad de codificación en **edad** (+218). También encontró patrones sólidos, pero todavía no concluyentes, de desplazamiento de bits en **altura** (+160) y **peso** (+161). La **nacionalidad** (+216..217) requiere conservar el intercambio de endianess ya aplicado por el puente. Las estadísticas (+118..143) no deben considerarse compatibles por copia directa.

| Campo PS3 | Getter PC de `Player10` | Hallazgo sobre Aoki | Estado |
|---|---|---|---|
| Edad +218 | byte + 15 | Los 6.743 valores son múltiplos de 8; `(raw >> 3) + 15` produce 16–44 años. | **Confirmado** |
| Altura +160 | si raw ≤57: raw+148; si no: raw+84 | 6.630/6.743 valores son múltiplos de 4; `raw >> 2` produce 11–57, que el getter PC convierte en 159–205 cm. | **Hipótesis fuerte; validar** |
| Peso +161 | si raw ≤127: raw; si no: raw−128 | 6.371/6.743 valores son pares; `raw >> 1` produce 51–110 kg. | **Hipótesis fuerte; validar** |
| Nacionalidad +216..217 | lee UInt16 y aplica reglas especiales | El BIN PS3 contiene la palabra en big-endian; el puente la invierte para el formato PC little-endian. No se ha validado todavía el significado de cada código. | **Endianess confirmado; semántica pendiente** |
| Estadísticas +118..143 | getters individuales, con reglas y rangos propios | La copia directa genera valores incompatibles con algunos getters PC; por ejemplo, Attack y Defence restan 128 cuando el byte supera 99. | **No convertir por copia directa** |

## 1. Edad: conversión demostrada

El getter de la biblioteca PC es:

```text
get_Age:
  playerData[218] + 15
```

El setter PC guarda `edad - 15` en el byte 218.

En los 6.743 registros del CSV Aoki, **los 6.743 valores de +218 son divisibles por 8**. Al decodificarlos como `(raw >> 3) + 15`, el rango resultante es 16–44 años.

Casos que coinciden con los errores observados en el editor:
- Messi, ID 7511: raw 56 (`0x38`). Sin conversión, el getter devuelve 71; con `(56 >> 3) + 15`, devuelve 22.
- Abe, ID 72: raw 104 (`0x68`). Sin conversión, el getter devuelve 119; con `(104 >> 3) + 15`, devuelve 28.

Los valores 71 y 119 coinciden con las excepciones `ArgumentOutOfRangeException` registradas al seleccionar esos jugadores. El método de interfaz `Afficher_Player` enlaza el control `NUDAge` con la columna `Age`, y los métodos de lectura de jugadores rellenan esa columna desde `Player10.Age`.

**Transformación PS3 → PC propuesta y respaldada:** `pc[218] = ps3[218] >> 3`.

**Transformación inversa para una futura escritura de edad:** `ps3[218] = (pc[218] << 3) & 0xFF`. No debe activarse en la exportación actual: el puente restaura del registro PS3 original todos los campos no exportables.

## 2. Altura: patrón de cuatro unidades, pendiente de validación

El getter PC de `Height` lee +160:
- raw ≤57: devuelve raw + 148;
- raw >57: devuelve raw + 148 − 64.

El setter PC aplica la transformación inversa correspondiente.

En Aoki:
- 6.630 de 6.743 valores de +160 son divisibles por 4.
- El desplazamiento candidato `raw >> 2` da valores 11–57.
- Esos valores entran en la primera rama del getter PC y producen 159–205 cm.

Ejemplos del CSV:
- Abe: 116 → 29 → 177 cm.
- Sato: 88 → 22 → 170 cm.
- Nakazawa: 156 → 39 → 187 cm.
- Ishikawa: 108 → 27 → 175 cm.

La coherencia del rango y de estos ejemplos respalda `pc[160] = ps3[160] >> 2`, pero **113 registros no son múltiplos exactos de 4**. Antes de implementar la conversión hay que determinar si los dos bits inferiores contienen banderas, otra subestructura o una variante de codificación, y comparar contra alturas verificadas en el juego/editor.

## 3. Peso: patrón de dos unidades, pendiente de validación

El getter PC de `Weight` devuelve el byte directamente si es ≤127; si es mayor, resta 128. El setter usa la rama correspondiente para conservar esa representación.

En Aoki:
- 6.371 de 6.743 valores de +161 son pares.
- El desplazamiento candidato `raw >> 1` da valores 51–110, un rango compatible con pesos en kg.

Ejemplos del CSV:
- Abe: 154 → 77.
- Sato: 136 → 68.
- Nakazawa: 156 → 78.
- Ishikawa: 138 → 69.

Esto respalda `pc[161] = ps3[161] >> 1` como hipótesis de trabajo. Sin embargo, **372 registros son impares**. No se debe descartar su bit menos significativo sin averiguar si contiene información adicional. Hace falta validar una muestra contra datos visibles del juego o contra una base PS3 de referencia.

## 4. Nacionalidad: endianess sí, decodificación todavía no

El getter PC lee un UInt16 desde +216 y aplica varias reglas condicionales con los umbrales 4.136, 4.137 y 5.647. El setter conserva esa lógica al actualizar la palabra.

El registro Aoki presenta esos dos bytes en big-endian. El puente los invierte en `SWAP16` para que la biblioteca .NET, que usa `BitConverter.ToUInt16` sobre el buffer PC, interprete el valor esperado en little-endian.

Por ahora, la conversión de orden de bytes está respaldada por la estructura del getter y el comportamiento de `BitConverter`; **no se ha demostrado una tabla completa de códigos de nacionalidad ni una conversión adicional de bits**. No alterar el valor numérico hasta correlacionar los códigos con países conocidos.

## 5. Estadísticas: la copia directa no es segura

Los getters no tratan todos los bytes como números simples. Por ejemplo:
- `get_Attack` lee +118 y, si el valor supera 99, resta 128.
- `get_Defence` hace lo mismo con +119.

En la muestra Aoki, Abe tiene +118 = 126 y +119 = 145. Si esos bytes se entregan sin conversión a esos getters PC, se obtendrían −2 y 17, respectivamente. El primer resultado es incompatible con una estadística normal y confirma que **no se puede declarar segura la copia directa del bloque +118..143**.

Hay que auditar getter y setter por getter y setter, incluyendo los campos empaquetados y los indicadores booleanos. No aplicar una transformación global al bloque.

## 6. Impacto en el puente actual

La versión auditada de `aoki_pc_bridge.py`:
- intercambia endianess en ID (+0), CallName (+112), HairSlot (+164) y FaceSlot (+166);
- copia sin conversión el resto del registro al crear el archivo PC;
- al exportar, solo devuelve nombres y HairSlot/FaceSlot; los demás bytes se restauran desde el BIN PS3 original.

Por lo tanto, el hallazgo de edad **explica el error al visualizar jugadores**, pero no significa que el puente actual ya convierta edad, altura, peso o estadísticas. Esta documentación no cambia el comportamiento del script.

## 7. Próximas comprobaciones

1. Reproducir la conversión de edad en una copia de trabajo y volver a abrir Messi y Abe en el editor.
2. Obtener alturas y pesos verificables para una muestra que incluya valores pares e impares, y determinar el significado de los bits bajos.
3. Auditar los 26 bytes de atributos +118..143 contra todos los getters/setters de `Player10`.
4. Correlacionar los códigos de nacionalidad con jugadores de países conocidos.
5. Solo después de esas comprobaciones, implementar conversiones campo por campo y agregar pruebas de ida/vuelta sin pérdida.

**Regla de seguridad:** hasta que esas pruebas terminen, no editar ni guardar estadísticas, altura, peso, edad o nacionalidad desde el editor usando el archivo convertido. Conservar siempre intactos el BIN PS3 original y la plantilla PC.


## 8. Estadísticas +118..143: nueva hipótesis de escala ×2

La inspección de `Player10_il.txt` permitió completar el patrón de los getters de las 26 estadísticas principales:
- Cada propiedad de +118 a +143 lee su byte correspondiente.
- El getter devuelve el byte sin cambios si es ≤99.
- Si supera 99, resta 128.
- Los setters aplican la operación inversa según la representación que ya tenga el byte.

Esto define el formato PC como un valor de 0–99 representado directamente o con 128 sumado. Al comparar ese contrato con los 6.743 registros Aoki, aparece un patrón adicional:

- En cada uno de los 26 offsets, todos los valores están entre 26 y 199 (los mínimos y máximos varían por offset).
- Al aplicar `raw >> 1`, cada columna queda dentro de 0–99.
- La cantidad de valores impares varía por atributo; por ejemplo, +118 tiene 793 impares y +120 tiene 1.637. Por eso no es válido afirmar que todos los campos contienen simplemente un entero duplicado sin información adicional.

Ejemplo del primer registro Aoki (Abe, ID 72):
- +118 Attack: 126 → candidato 63.
- +119 Defence: 145 → candidato 72 si se descarta el bit inferior.
- +120 BodyBalance: 153 → candidato 76.
- +121 Stamina: 161 → candidato 80.

La escala ×2 es una **hipótesis de trabajo plausible**, porque lleva las 26 columnas a los rangos aceptados por la biblioteca PC y explica por qué la copia directa produce valores imposibles. No está demostrada: los bits inferiores pueden codificar fracciones, redondeo, flags u otra información, y no se ha contrastado una muestra contra las estadísticas visibles de los mismos jugadores en el juego o en un editor PS3.

**No implementar todavía `>> 1` en bloque.** La siguiente prueba debe comparar jugadores identificables (incluidos los que ya provocaron errores) con una fuente independiente de estadísticas. También hay que verificar si las 26 propiedades comparten exactamente la misma regla en sus setters, no solo en los getters.
