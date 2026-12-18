# Informe técnico — Rotación reversible de HairSlot/FaceSlot

**Fecha:** 2026-12-18  
**Estado:** rama aislada. CI #83 aprobó la corrección de exportación `view=False`; CI #84 aprobó el código de inferencia de modo y validó los BIN reales, pero se ejecutó antes de que se añadieran las dos pruebas nuevas de detección. La suite de la punta actual de la rama y la prueba en consola siguen pendientes.

## Decisión y alcance

Se autorizó corregir la presentación de los índices de cara y pelo en la capa de vista del puente. Se permite una conversión inversa aislada al exportar para que los slots editados desde esa vista vuelvan al BIN sin corrupción.

- Campos: `HairSlot +164` y `FaceSlot +166`, palabras de 16 bits big-endian en registros PS3 de 220 bytes.
- No se modifican setters de la DLL, `FaceMode`, `Activation`, flag `+163`, byte `+215` ni ningún otro flag.
- El exportador sigue partiendo del registro PS3 original. Los campos no exportables no se copian desde la vista PC.

## Fórmulas

Rotación PS3 → vista PC:

```python
def rotate_ps3_slot_to_pc(slot):
    return ((slot & 0x001F) << 11) | (slot >> 5)
```

Rotación inversa vista PC → PS3:

```python
def rotate_pc_slot_to_ps3(slot):
    return ((slot & 0x07FF) << 5) | (slot >> 11)
```

Ejemplo: `0x4A20 → 0x0251`. El getter del editor consulta los 11 bits bajos (`0x0251 & 0x07FF = 593`). La inversa devuelve exactamente `0x4A20`.

La transformación es una permutación reversible de los 16 bits: los 11 bits del índice pasan a la zona baja y los 5 bits restantes pasan a la zona alta. Los cinco bits se conservan íntegramente; su significado continúa desconocido.

## Dónde se aplica

1. `ps3_to_pc_editor_record()`: convierte HairSlot y FaceSlot al formato que el getter del editor interpreta correctamente.
2. `export_to_ps3()`: compara cada slot editado con la vista base. Si cambió, deshace la rotación y lo escribe big-endian. Si no cambió, conserva el valor original del BIN.
3. `view=False`: mantiene la conversión anterior de orden de bytes, sin rotar los slots. Al exportar, el puente infiere el modo real comparando los slots con ambas representaciones. El argumento `view` queda como fallback si los votos empatan o no hay ninguno.
4. No se cambia `ps3_to_pc_record()` ni su contrato genérico de conversión de bytes.

## Pruebas incorporadas

- Roundtrip de ejemplo `0x4A20`.
- Biyectividad exhaustiva para los 65.536 valores de 16 bits.
- Presentación rotada de HairSlot y FaceSlot.
- Modo `view=False` sin rotación, incluida la exportación de slots editados sin aplicar la inversa.
- Detección del modo real cuando el indicador de exportación no coincide, incluso si el valor editado coincide con la representación alternativa.
- Edición simultánea de ambos slots y verificación de exportación.
- Pruebas preexistentes de edición individual de HairSlot/FaceSlot, conservación del slot no editado y preservación de campos no exportables.

**Importante:** estas son pruebas añadidas al código fuente; todavía no se declara que la suite haya pasado en CI. No se obtuvo ninguna ejecución de Actions asociada al commit al consultar GitHub.

## Cómo ejecutar la suite

Desde la raíz del repositorio, con Python 3.12 o compatible:

```bat
python -m unittest -v test_aoki_pc_bridge
python aoki_pc_bridge.py --help
```

También se puede iniciar manualmente el workflow `Option File bridge tests` desde la pestaña **Actions**, seleccionando la rama `feature/face-slot-view-rotation` y el evento **Run workflow**. El workflow ya incluye esa rama en sus disparadores de push.

## Límites y validación pendiente

1. Se desconoce el significado de los cinco bits preservados.
2. No se ha probado en PS3 si cambiar únicamente el índice de cara/pelo basta para que el juego muestre el recurso.
3. No activar ni alterar flags por inferencia. Los ensayos deben separar: índice de cara solo, índice de pelo solo e índice + flag Special.
4. La conversión no identifica la estructura interna de `dtoc.img` ni demuestra la correspondencia completa entre índices y recursos gráficos.
5. El Option File PC no lleva una marca de modo. El exportador infiere la representación por mayoría de slots que coinciden con el original; el argumento `view` solo resuelve empates o ausencia de votos. Si hay muy pocos slots intactos o una edición masiva, la inferencia puede no ser concluyente.
6. Antes de probar en consola: copia de seguridad, SHA-256, tamaño, CRC, diff binario y plan de restauración.

## Experimento recomendado en PS3

1. Elegir un jugador conocido y respaldar el BIN original.
2. Cambiar únicamente FaceSlot y exportar.
3. Verificar que solo cambió el slot objetivo y el CRC.
4. Probar en consola y registrar el resultado visual.
5. Restaurar el original; repetir por separado con HairSlot.
6. Solo después, probar la variante con flag Special, como experimento distinto.

## Archivos relacionados

- [Puente PC/PS3](../../aoki_pc_bridge.py)
- [Pruebas del puente](../../test_aoki_pc_bridge.py)
- [Índice de investigación de jugadores](PLAYER10_INVESTIGATION_INDEX.md)

## Auditoría empírica de los cinco bits bajos (BIN Aoki real)

Se revisaron los 6.743 registros de 220 bytes de `BLJM60224EEDIT.BIN`, sin escribir cambios. Para cada slot se separaron el índice (`word >> 5`) y los cinco bits bajos (`word & 0x1F`).

- En HairSlot y FaceSlot, los 6.743 índices apuntan a una entrada existente de `Faces.txt` (1.500 líneas).
- HairSlot: los únicos valores bajos observados son 0–7 y 25–31. Recuento: 4.014 y 2.729 registros respectivamente.
- FaceSlot: los únicos valores bajos observados también son 0–7 y 25–31. Recuento: 4.707 y 2.036 registros respectivamente.
- Por lo tanto, en esta muestra los bits 4 y 3 de la palabra original siempre tienen el mismo valor. Esto es una regularidad empírica, no una interpretación semántica; no se deben normalizar ni borrar esos bits.
- Los cinco bits bajos de HairSlot y FaceSlot coinciden entre sí en 2.036 jugadores (30,19%). No hay base para asumir que sean un único flag compartido.

La correlación con Activation (+163) y ActivationDefault (+215) no permite asignar un significado simple a esos cinco bits: aparecen varios valores bajos dentro de distintas categorías de Activation. Mantenerlos intactos sigue siendo la decisión segura.

## Exportación: detección del modo real

El Option File PC no contiene una marca que indique si se generó con `view=True` o `view=False`. El exportador ahora compara los slots del archivo editado con las dos representaciones posibles de los slots originales y decide por mayoría entre los slots intactos. Si no hay votos suficientes (por ejemplo, si todos los slots fueron cambiados), utiliza el argumento `view` como fallback. Dos pruebas nuevas cubren el caso en que el indicador de exportación no coincide con el modo real del archivo temporal y el valor editado coincide con la representación alternativa.

**Límite:** en archivos sintéticos o casos extremos con muy pocos slots intactos, el consenso puede empatar; en ese caso no existe información intrínseca suficiente para deducir el modo y se aplica el fallback explícito.



## Comparación de low5 dentro del mismo índice principal (2026-12-18)

Se volvió a recorrer el BIN Aoki completo, agrupando por el índice principal `word >> 5` y contando los valores de `low5 = word & 0x1F` observados dentro de cada índice. Se cruzaron además los valores brutos de Activation (+163) y ActivationDefault (+215). Fuente: `BLJM60224EEDIT.BIN` (6.743 registros de 220 bytes; tabla desde `0xFC`, terminada por ID 0). Lectura exclusivamente; ningún BIN fue modificado.

### Resultado por slot

- **HairSlot:** 1.094 índices principales distintos. En 227 índices aparecen varios valores low5; esos grupos reúnen 5.870 registros. El índice con más variantes muestra 14 valores low5 diferentes.
- **FaceSlot:** 1.003 índices principales distintos. Solo el índice principal **1** aparece con más de un low5: concentra 5.741 registros y muestra 15 valores low5 diferentes. Los otros 1.002 índices FaceSlot observados aparecen cada uno con un único low5 en esta muestra.
- La igualdad HairSlot.low5 == FaceSlot.low5 ocurre en 2.036/6.743 jugadores (30,19%). Separando por FaceSlot: 1.338/5.741 (23,31%) cuando el índice FaceSlot es 1; 698/1.002 (69,66%) cuando es otro índice.

### Cruce con Activation y ActivationDefault

Se midió cuántas combinaciones `(índice principal, valor bruto del campo)` contienen más de un low5:

| Slot | Campo | Combinaciones observadas | Combinaciones con varios low5 |
|---|---|---:|---:|
| HairSlot | Activation +163 | 1.861 | 464 |
| HairSlot | ActivationDefault +215 | 2.633 | 843 |
| FaceSlot | Activation +163 | 1.017 | 13 |
| FaceSlot | ActivationDefault +215 | 1.042 | 37 |

Esto descarta que low5 sea una función simple y unívoca de cualquiera de esos campos junto con el índice principal, al menos en los registros observados. No descarta una relación más compleja ni demuestra el significado de ningún bit.

### Lectura prudente

La distribución de FaceSlot es muy distinta de HairSlot: la variabilidad se concentra casi por completo en el índice 1, mientras que HairSlot presenta variación low5 en 227 índices. Esto es una pista útil para diseñar comparaciones controladas, pero no autoriza a llamar al índice 1 «cara por defecto», ni a interpretar low5 como flags de enlace, activación, variante o estado. Los cinco bits deben seguir preservándose sin cambios.

**Siguiente comparación útil:** dentro del índice FaceSlot 1, buscar jugadores que compartan el mismo valor de HairSlot (índice y low5) pero difieran en FaceSlot.low5, y comparar sus campos +163/+215 y otros campos de apariencia sin atribuirles semántica de antemano. Para HairSlot, repetir el análisis por pares del mismo índice principal y misma combinación de +163/+215; las 464/843 colisiones muestran que esas dos variables por separado no bastan.


## Comparación controlada por HairSlot exacto dentro de FaceSlot índice 1

Se profundizó el grupo FaceSlot índice principal 1 (5.741 jugadores), agrupando por la palabra HairSlot completa (índice + low5):

- Hay 1.466 valores HairSlot exactos distintos dentro de ese grupo.
- En 799 de esos grupos aparecen dos o más valores FaceSlot.low5.
- En 334 grupos HairSlot exactos, la variación de FaceSlot.low5 persiste incluso dentro de al menos una misma combinación de Activation (+163) y ActivationDefault (+215).

Esto proporciona pares/grupos más controlados que comparar jugadores arbitrarios: comparten HairSlot completo y el mismo par de bytes de activación, pero difieren en FaceSlot.low5. Aun así, no son pares diferenciales del mismo jugador ni prueban qué representa el campo; otros datos del registro también pueden variar. El resultado descarta que FaceSlot.low5 quede determinado únicamente por HairSlot exacto más esos dos campos, dentro de esta muestra.



## Comparación byte a byte de los grupos controlados — 2026-12-18

Se volvió a examinar el conjunto FaceSlot índice principal 1, ahora agrupando por la tupla exacta `(HairSlot completo, Activation +163, ActivationDefault +215)` y comparando registros que tienen distinto `FaceSlot.low5`.

Resultados de la pasada:

- 545 grupos de esa tupla contienen al menos dos valores FaceSlot.low5 distintos.
- Esos 545 grupos pertenecen a 334 valores HairSlot completos distintos. Esto precisa el conteo anterior: **334 es el número de grupos HairSlot**, mientras que **545 es el número de subgrupos HairSlot + Activation + ActivationDefault**.
- Se encontraron 1.560 pares de registros con distinto FaceSlot.low5 dentro de esos subgrupos.
- **Ningún par difiere exclusivamente en los dos bytes de FaceSlot.** En todos los pares hay otras diferencias en el registro.
- Excluyendo el bloque de identidad/nombres (offsets 0–111) y los dos bytes de FaceSlot (166–167), el par más parecido todavía difiere en 46 offsets adicionales del tramo 112–219. Ese par es VORSBAHN (ID 53607) / RECHARD (ID 53757), HairSlot `0x1AFE`, FaceSlot.low5 3 frente a 1; además difieren en 29 offsets del tramo 0–111.

### Interpretación

La comparación no encontró un par diferencial que permita atribuir el cambio visual o funcional únicamente a FaceSlot.low5. Incluso después de fijar HairSlot, Activation y ActivationDefault, los registros siguen siendo demasiado distintos para inferir causalidad. Los offsets variables aparecen repartidos por el registro, incluidos campos aún opacos; no deben etiquetarse como efectos del slot.

**Conclusión:** la correlación está documentada, pero el significado de FaceSlot.low5 sigue sin resolverse. La siguiente vía válida requiere una fuente con registros equivalentes controlados (por ejemplo, la misma identidad en dos Option Files/ediciones donde solo cambie FaceSlot) o una prueba aislada en el juego. No modificar low5 ni otros flags a partir de esta estadística.
