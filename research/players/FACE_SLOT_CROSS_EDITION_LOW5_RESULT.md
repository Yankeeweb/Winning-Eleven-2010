# Resultado exacto de FaceSlot.low5 entre BLJM60176 y BLJM60224

## Alcance y método

Auditoría estrictamente de solo lectura. Se recuperaron los dos BIN desde el repositorio y se procesaron en memoria, emparejando registros por el ID big-endian de cuatro bytes al inicio del registro. No se escribieron ni modificaron BIN/CSV.

- `BLJM60176EEDIT.BIN`: tabla desde `0x2B4`, 6.676 registros × 220 bytes, final `0x166BE4`.
- `BLJM60224EEDIT.BIN`: tabla principal desde `0xFC`, 6.678 registros × 220 bytes, final `0x166BE4`.
- El archivo BLJM60224 contiene además 65 registros adicionales contiguos después de ese límite (índices 6678–6742). Se mantuvieron fuera de la comparación principal.
- IDs compartidos dentro de las dos tablas principales: **5.708**.

## Resultado decisivo: FaceSlot

Campo leído como UInt16 big-endian en +166; índice principal = `word >> 5`; low5 = `word & 0x1F`.

| Métrica, 5.708 IDs compartidos | Resultado |
|---|---:|
| FaceSlot completo diferente | 45 |
| Índice principal diferente | 45 |
| FaceSlot.low5 diferente | **0** |
| FaceSlot.low5 idéntico | **5.708** |

Los 45 cambios del valor completo de FaceSlot corresponden al índice principal; **ninguno modifica los cinco bits inferiores**. Esto convierte la estimación anterior de “hasta 39 candidatos” en un resultado exacto: no hay cambios de FaceSlot.low5 entre estas dos ediciones para los 5.708 IDs compartidos.

## Control paralelo: HairSlot

| Métrica, 5.708 IDs compartidos | Resultado |
|---|---:|
| HairSlot completo diferente | 52 |
| Índice principal diferente | 51 |
| HairSlot.low5 diferente | 1 |

Único cambio low5 observado:

| ID | Jugador | BLJM60176 | BLJM60224 |
|---:|---|---:|---:|
| 38838 | DE SUTTER | `0x16C0` (low5=0) | `0x16DF` (low5=31) |

En ese registro, Activation (+163) permanece en 128 y ActivationDefault (+215) cambia de 192 a 132. Esta única diferencia no permite asignar semántica a low5 ni extrapolar una regla.

## Conclusiones

1. En la comparación cruzada de 5.708 IDs, FaceSlot.low5 se conserva íntegramente, incluso cuando cambia el índice facial.
2. La variación de FaceSlot entre ediciones afecta exclusivamente a los 11 bits del índice principal en los 45 casos observados.
3. HairSlot no muestra el mismo patrón absoluto: hay un caso con cambio low5 (DE SUTTER, 0 → 31).
4. La preservación de FaceSlot.low5 en dos ediciones es evidencia de estabilidad entre esas bases, pero **no revela qué representan esos bits** ni demuestra que tengan el mismo comportamiento en todas las ediciones o en el juego.
5. No normalizar, borrar ni sobrescribir los cinco bits inferiores.

## Límite y trazabilidad

La auditoría principal usa exactamente 6.676 y 6.678 registros, porque ambos bloques terminan en el mismo offset absoluto `0x166BE4`. Los 65 registros posteriores de BLJM60224 son una extensión separada y no agregaron IDs compartidos con BLJM60176 en este emparejamiento.

Fuentes: `BLJM60176EEDIT.BIN`, `BLJM60224EEDIT.BIN`, y `PLAYER10_CROSS_VERSION_OPAQUE_BYTES_AUDIT.md`.

**Modo de trabajo:** solo lectura. No se modificaron BIN, CSV ni archivos de juego. No se realizaron pruebas en PS3.
