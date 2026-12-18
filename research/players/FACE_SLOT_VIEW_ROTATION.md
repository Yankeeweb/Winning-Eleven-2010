# Informe técnico — Rotación reversible de HairSlot/FaceSlot

**Fecha:** 2026-12-18  
**Estado:** código registrado en rama aislada; revisión estática realizada; CI y prueba en consola pendientes.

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
3. `view=False`: mantiene la conversión anterior de orden de bytes, sin rotar los slots. Si se exportan cambios creados en ese modo, también hay que usar `view=False`.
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
5. La opción `--no-view-conversion` debe coincidir al generar y exportar el archivo temporal; el formato PC no lleva una marca que permita detectar automáticamente un modo distinto.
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
