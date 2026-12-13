# Player10: cruce de HairSlot con Faces.txt y Map_AFS_PES2010

## Objetivo

Comprobar si el índice principal de `HairSlot` puede resolverse mediante `Faces.txt`, y determinar cómo se relaciona esa lista con los identificadores de recursos de `dtoc.img` documentados en `Map_AFS_PES2010.txt`.

Análisis de solo lectura sobre la tabla física de 6.743 registros de `DATA_166Duplicado.BIN` / `BLJM60224EEDIT.BIN`, exportada en `Players_AOKI_FULL_6743.csv`. No se modificaron BIN, CSV ni recursos del juego.

## 1. Método

Para cada registro:

- Se leyó `HairSlot` desde `hair_slot_164_165_hex` como palabra big-endian, según la correlación ya establecida para el BIN PS3.
- Se calculó el índice principal: `hair_index = slot >> 5`.
- Se consultó la línea `hair_index` de `Faces.txt`, usando numeración 1-based.
- Se comparó el nombre de esa línea con `name_latin`, normalizando mayúsculas, acentos y signos de puntuación.

Se aplicó el mismo procedimiento a `FaceSlot` para comparar ambos campos.

## 2. Resultado sobre los 6.743 registros

| Métrica | Resultado |
|---|---:|
| Registros examinados | 6.743 |
| Líneas de `Faces.txt` | 1.500 |
| Índices principales distintos de HairSlot | 1.094 |
| Rango de índices HairSlot | 1–1.483 |
| HairSlot con índice 1 | 467 |
| HairSlot con índice mayor que 1 | 6.276 |
| Etiqueta de HairSlot que coincide con el nombre del jugador | 904 |
| Etiqueta de FaceSlot que coincide con el nombre del jugador | 904 |
| Registros donde FaceSlot y HairSlot tienen índices distintos | 5.274 |

Los 6.743 índices HairSlot caen dentro de las 1.500 líneas disponibles. La comparación encontró 904 coincidencias normalizadas entre la etiqueta de la línea indicada por HairSlot y el nombre latino del jugador. Las mismas 904 filas coinciden también por FaceSlot; en esta muestra no apareció una coincidencia de nombre propio aislada de uno solo de los dos slots.

Esto no significa que los otros 5.839 registros sean inválidos: en numerosos casos el cabello reutiliza una entrada cuyo nombre corresponde a otro jugador, y algunos índices pueden apuntar a etiquetas genéricas o marcadores.

## 3. Evidencia directa de reutilización de entradas de cabello

Los siguientes registros tienen FaceSlot en el índice 1, pero HairSlot apunta a otra línea identificable de `Faces.txt`:

| Jugador | ID | HairSlot crudo | Índice | Línea de Faces.txt |
|---|---:|---:|---:|---|
| DELAP | 737 | `0BBD` | 93 | ANDERSON |
| BARMBY | 814 | `0C00` | 96 | Ribeiro |
| PHILLIPS | 828 | `013E` | 9 | GONZALO |
| ESTEBAN | 873 | `18A1` | 197 | Rensing |
| RAMÉ | 895 | `16C0` | 182 | Schneider |
| ZUBERBÜHLER | 940 | `1203` | 144 | Lauren |
| MAGNIN | 951 | `1CBE` | 229 | Gravgaard |
| CELESTINI | 956 | `1340` | 154 | BLAŽEK |
| ŘEPKA | 987 | `0DBE` | 109 | BERBATOV |
| JAROŠÍK | 998 | `0E61` | 115 | MÜLLER |

Ejemplo desarrollado — BARMBY:

- HairSlot crudo: `0C00`.
- Interpretación big-endian: `0x0C00`.
- Índice principal: `0x0C00 >> 5 = 96`.
- Línea 96 de `Faces.txt`: `Ribeiro`.
- FaceSlot crudo: `003C`; su índice principal es 1.

Esto respalda que HairSlot no es una copia de FaceSlot y que su índice principal puede seleccionar una entrada diferente de la lista.

## 4. Relación con Map_AFS_PES2010

La sección `FACE / HAIR - PLAYER` de `Map_AFS_PES2010.txt` contiene 961 pares de identificadores de recursos de `dtoc.img`.

Se comprobaron los 961 pares:

- `face_resource_id - 258` produce el índice de `Faces.txt`.
- `hair_resource_id - 3832` produce el mismo índice.
- `hair_resource_id - face_resource_id = 3574` en los 961 casos.
- El nombre de cada entrada coincide con la línea resultante de `Faces.txt`, tras normalizar mayúsculas, acentos y signos.

Resultado: **961/961 coincidencias; cero discrepancias**.

Ejemplos:

| Map_AFS: rostro/cabello | Índice resultante | Faces.txt |
|---|---:|---|
| `851 / 4425 - ABE` | 593 | ABE |
| `871 / 4445 - NAKAZAWA` | 613 | NAKAZAWA |
| `868 / 4442 - NAKAMURA` | 610 | NAKAMURA |
| `1633 / 5207 - YAMAGUCHI` | 1375 | YAMAGUCHI |

La relación entre el índice de la lista y los identificadores AFS queda validada para las 961 entradas presentes en el mapa. No se debe asumir que existe un recurso AFS para cada una de las 1.500 líneas: el mapa no contiene todas las entradas y documenta aparte los slots libres 1660–1758 para rostro y 5234–5332 para cabello.

## 5. Conclusiones y clasificación

### Confirmado por comparación de archivos

1. `HairSlot >> 5` genera, para los 6.743 registros, un índice 1-based dentro del rango de `Faces.txt`.
2. Los índices HairSlot y FaceSlot pueden ser distintos; se observan 5.274 registros con índices principales diferentes.
3. En ejemplos concretos, HairSlot resuelve a una línea de `Faces.txt` cuyo nombre corresponde a otro jugador, como BARMBY → Ribeiro y DELAP → ANDERSON.
4. Los 961 pares de `Map_AFS_PES2010.txt` se corresponden exactamente con líneas de `Faces.txt` mediante los desplazamientos 258 y 3832.

### Interpretación respaldada, pendiente de validación visual

- `Faces.txt` funciona como tabla de nombres/índices compartida para localizar entradas de rostro y cabello.
- HairSlot parece permitir reutilizar el recurso de cabello asociado a otra entrada de esa tabla.

### Sigue pendiente

- Verificar visualmente en el juego que cada entrada de HairSlot produce el cabello indicado por la etiqueta.
- Confirmar que los identificadores AFS del mapa pertenecen a la misma variante de recursos usada por el BIN PS3 que se está editando.
- Identificar el significado de los cinco bits inferiores (`slot & 0x1F`), que se conservaron en todos los cálculos.
- Determinar si los recursos de barba/bigote se encuentran dentro de esos modelos o en otra zona de `dtoc.img`.

## 6. Política para herramientas

- Decodificar el índice principal de HairSlot como `slot >> 5`, manteniendo la convención big-endian usada para el BIN PS3.
- Mostrar la línea correspondiente de `Faces.txt` como etiqueta de referencia, no como prueba del aspecto visual.
- Preservar siempre los dos bytes originales y, en particular, los cinco bits inferiores.
- No convertir automáticamente el índice en un identificador AFS para entradas que no estén presentes en `Map_AFS_PES2010.txt`.
- Mantener HairSlot y FaceSlot como campos independientes.

## Fuentes del repositorio

- `Players_AOKI_FULL_6743.csv` — 6.743 registros físicos y slots crudos.
- `Faces.txt` — lista de 1.500 entradas.
- `Map_AFS_PES2010.txt` — pares de recursos de `dtoc.img`.
- `PLAYER10_SLOT_DISTRIBUTION_AOKI.md` — distribución anterior de los slots.
- `PLAYER10_AOKI_6743_BIN_COMPARISON.md` — delimitación de la tabla física de 6.743 registros.

**Alcance:** cruce estático de archivos del repositorio. No se modificó ningún BIN ni se realizó una prueba visual en PS3.
