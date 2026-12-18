# Player10: confirmación del flujo de slots y estado de apariencia en los guardados del editor

Fecha: 2026-12-18

## Objetivo

Cerrar la comprobación pendiente del llamador de `PES2010Lib.Player10`: verificar cómo se copian los registros de 220 bytes, en qué orden se llaman los setters de apariencia y si las rutas Option File y DB comparten ese contrato.

Análisis estático de solo lectura sobre `PRO_EVO_DB_ROUTE_IL.txt` y `Player10_il.txt`. No se modificaron BIN, CSV ni archivos del juego. No se ejecutó el editor ni se probó en PS3.

## 1. Lectura: bytes físicos entregados directamente a Player10

En `Editeur::Read_data_players_OF` (RVA `0xbf712c`), el IL:

1. Copia 220 bytes del registro de entrada al arreglo del jugador (`Buffer::BlockCopy`, instrucción `00bf5687`).
2. Asigna el arreglo a `Player10::playerData` directamente (`stfld`, `00bf569a`).
3. No aparece un byte-swap entre esa copia y la asignación.

Después, la tabla de datos se rellena llamando a `get_HairSlot` y `get_FaceSlot`. Por tanto, en esta ruta de lectura los getters reciben el registro tal como fue copiado desde el buffer; no se observa una normalización previa de los bytes de slots.

Esto coincide con la auditoría de flujo anterior y elimina la necesidad de volver a plantear el byte-swap como explicación de esta ruta concreta. No permite generalizar a rutas no inspeccionadas.

## 2. Guardado Option File: orden exacto de las llamadas

En `Editeur::Save_Players_OF` (RVA `0xbfde48`), el registro se copia primero al arreglo de 220 bytes y se asigna directamente a `Player10::playerData` (`00bfc2b8`–`00bfc2cb`).

En el bloque de guardado, el orden observado es:

| Orden | Llamada | Dirección IL |
|---:|---|---|
| 1 | `Player10::set_HairSlot` (una de las ramas de selección) | `00bfd56f` y ramas relacionadas |
| 2 | `Player10::set_FaceSlot` (una de las ramas de selección) | `00bfd77b` y ramas relacionadas |
| 3 | `Player10::set_HasLinkedFace` | `00bfd86c` |
| 4 | `Player10::set_HasLinkedHair` | `00bfd897` |
| 5 | `Player10::set_FaceMode` | `00bfd8c2` |
| 6 | Copia del registro actualizado de vuelta al buffer | `00bfdc69` |

Las ramas anteriores a las llamadas de slots seleccionan qué valor de la grilla se entrega al setter; la tabla no implica que todos los setters de slot se ejecuten incondicionalmente en cada jugador.

## 3. Guardado DB: mismo orden

En `Editeur::Save_Players_04` (RVA `0xcc161c`), se repite el mismo patrón:

- copia de 220 bytes y asignación directa a `playerData` (`00cbfa8d`–`00cbfaa0`);
- `set_HairSlot` (`00cc0d1b` y ramas);
- `set_FaceSlot` (`00cc0f2d` y ramas);
- `set_HasLinkedFace` (`00cc101e`);
- `set_HasLinkedHair` (`00cc1049`);
- `set_FaceMode` (`00cc1074`);
- copia final del registro al buffer (`00cc141b`).

Por tanto, la secuencia no es exclusiva del guardado Option File: también aparece en el flujo DB inspeccionado.

## 4. Qué significa realmente ese orden

Los cuerpos de `Player10` muestran que:

- `set_HairSlot` escribe los dos bytes desde offset 164.
- `set_FaceSlot` escribe los dos bytes desde offset 166.
- Ambos setters usan `BitConverter.ToUInt16`, calculan el residuo módulo 2048, sustituyen ese componente por el valor recibido y escriben con `BitConverter.GetBytes`.
- `set_HasLinkedFace` y `set_HasLinkedHair` no escriben los bytes 163/215: guardan los booleanos en campos privados de la instancia (`HasLinkedFace2` y `HasLinkedHair2`).
- `set_FaceMode` consulta esos dos campos privados y modifica los bytes 163 y/o 215 según el modo y los rangos del estado previo.

La consecuencia es importante: el setter de modo depende del estado privado cargado por las dos llamadas anteriores. Reordenar esas llamadas en una futura reimplementación podría cambiar la transformación de Activation/ActivationDefault.

## 5. Lo que queda demostrado y lo que no

### Demostrado por IL

1. Las rutas `Read_data_players_OF`, `Save_Players_OF` y `Save_Players_04` copian el registro de 220 bytes y asignan el arreglo directamente a `playerData`.
2. No se observa byte-swap en las secuencias de copia/asignación examinadas.
3. Las dos rutas de guardado llaman a slots antes que a los booleanos de enlace y a `FaceMode`.
4. Los setters de slots y los setters de enlace tienen responsabilidades distintas: slots escriben offsets 164–167; enlaces actualizan estado privado; FaceMode transforma offsets 163/215.

### No demostrado

- Que el contrato little-endian de la DLL sea el formato correcto para escribir índices de recurso PS3.
- Que los valores del DataRow sean siempre equivalentes a los índices `slot >> 5` de los bytes físicos.
- Que cambiar solo el índice de slot sea suficiente para que el motor PS3 muestre otro modelo.
- Que el editor original no tenga otras rutas de guardado o transformación no cubiertas por estos tres métodos.
- Que el resultado se comporte igual en el juego PS3.

## 6. Decisión de implementación

Mantener la implementación del puente actual:

- usar la conversión reversible de vista ya documentada para presentar los índices de recursos;
- preservar los cinco bits físicos desconocidos;
- aplicar la conversión inversa solo al exportar un slot efectivamente modificado;
- no invocar ni emular directamente los setters de slots de la DLL para producir bytes PS3;
- no alterar Activation (+163), ActivationDefault (+215), ni los estados de enlace por inferencia.

La siguiente validación de mayor valor sigue siendo un ensayo controlado con una copia del Option File y, finalmente, una prueba visual en juego. Sin esa evidencia no se debe ampliar la escritura de campos de apariencia.

## Fuentes del repositorio

- `PRO_EVO_DB_ROUTE_IL.txt`: `Read_data_players_OF`, `Save_Players_OF`, `Save_Players_04`.
- `Player10_il.txt`: getters/setters HairSlot, FaceSlot, HasLinkedFace, HasLinkedHair y FaceMode.
- `PLAYER10_EDITOR_RAW_RECORD_FLOW_AUDIT.md`.
- `PLAYER10_FACEMODE_RECONSTRUCTION.md`.
- `PLAYER10_SLOT_ACCESSOR_ENDIAN_REVIEW.md`.
- `FACE_SLOT_VIEW_ROTATION.md`.

Alcance: análisis estático de IL y documentos del repositorio. No se alteraron BIN/CSV ni se realizaron pruebas en consola.
