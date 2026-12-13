# Player10: revisión ampliada de la codificación de HairSlot y FaceSlot

## 1. Hallazgo adicional en Player10 IL: PlayerByte no transforma los bytes

El método `set_PlayerByte` de `Player10_il.txt` contiene únicamente:

```
ldarg.0
ldarg.1
stfld field:playerData
ret
```

No intercambia bytes, no copia a un buffer normalizado y no recalcula los slots. Por tanto, **la clase Player10 no realiza por sí misma una conversión de endianess al asignar PlayerByte**. Si el editor pasa los bytes físicos del BIN directamente, los getters leen esos bytes tal cual. Una transformación previa en el código llamador sigue siendo posible, pero aún no está demostrada.

## 2. Semántica exacta de los getters/setters

Para ambos slots:

- HairSlot lee desde offset 164.
- FaceSlot lee desde offset 166.
- Getter: `BitConverter.ToUInt16(playerData, offset) % 2048`.
- Setter: calcula `word - (word % 2048) + nuevoValor`, convierte el resultado con `BitConverter.GetBytes` y copia dos bytes en el mismo offset.

En el entorno Windows/.NET little-endian, la propiedad manipula los 11 bits inferiores de la palabra interpretada little-endian y conserva los cinco bits superiores de esa misma palabra. Esto describe el contrato de la DLL, pero no demuestra que coincida con el empaquetado físico del BIN PS3.

## 3. Prueba concreta con ABE

Bytes físicos en el CSV: `4A20`.

- Interpretación big-endian: `0x4A20`.
- Recurso/lista: `0x4A20 >> 5 = 593`.
- `Faces.txt`, línea 593: ABE.
- Getter little-endian aplicado directamente: `0x204A % 2048 = 74`.
- `Faces.txt`, línea 74: Rivaldo.

La discrepancia no se resuelve afirmando simplemente que hay que invertir los dos bytes: el código de recurso físico usa una extracción `>> 5`, mientras que la DLL reemplaza el residuo módulo 2048 de la palabra little-endian. Son operaciones y distribuciones de bits distintas.

## 4. Distribución empírica de los cinco bits inferiores del código físico

Se examinó el CSV completo de 6.743 registros. Para cada slot físico, se calculó `raw_word & 31`.

| Métrica | HairSlot | FaceSlot |
|---|---:|---:|
| Registros | 6.743 | 6.743 |
| Valores distintos observados | 15 | 15 |
| Valores observados | 0–7 y 25–31 | 0–7 y 25–31 |
| Valor más frecuente | 0 (2.230) | 0 (3.006) |

Comparación entre los dos slots del mismo jugador:
- Ambos tienen los mismos cinco bits inferiores en 2.036 registros (30,2%).
- Ambos tienen el mismo índice calculado como `raw_word >> 5` en 1.469 registros (21,8%).
- Las dos palabras de 16 bits son idénticas en 1.124 registros (16,7%).

La distribución no permite asignar semántica a esos cinco bits. En particular, la coincidencia parcial entre FaceSlot y HairSlot no demuestra que sean flags de enlace ni variantes de barba/cabello.

## 5. Implicaciones para el análisis

1. El decodificador del BIN debe seguir preservando las palabras crudas de 16 bits.
2. La extracción `raw_word >> 5` se mantiene como interpretación del índice de recurso, porque está respaldada por Faces.txt y la tabla AFS.
3. Los valores de los getters de la DLL no deben etiquetarse como índices de recurso hasta reconstruir el código llamador.
4. El método `set_PlayerByte` descarta la hipótesis de que la propia propiedad PlayerByte haga automáticamente el byte-swap.
5. Los cinco bits inferiores físicos siguen sin identificar; no deben etiquetarse como flags.

## 6. Próximo paso

La prueba pendiente se concentra en el ejecutable editor, no en la clase Player10:

- encontrar cada llamada a `set_PlayerByte` y el origen del arreglo;
- comprobar si el lector del EDIT.BIN reordena los bytes antes de llamar al setter;
- comprobar el camino de guardado y si hay transformación inversa;
- validar el mismo comportamiento con otro campo de 16 bits conocido.

Si no existe transformación en el llamador, quedará documentada una incompatibilidad real entre la interpretación de los accesores de la DLL y los códigos de recurso físicos del BIN PS3.

## Fuentes

- `Player10_il.txt`: `set_PlayerByte`, getters y setters HairSlot/FaceSlot.
- `Players_AOKI_FULL_6743.csv`: 6.743 registros físicos.
- `Faces.txt`: índice de nombres.
- `Map_AFS_PES2010.txt`: correspondencia de recursos de rostro/cabello.
- `PLAYER10_HAIRSLOT_FACES_INDEX_AUDIT.md`.
- `PLAYER10_SLOT_ACCESSOR_ENDIAN_REVIEW.md`.
