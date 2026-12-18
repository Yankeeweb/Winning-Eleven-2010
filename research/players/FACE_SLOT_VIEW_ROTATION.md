# Informe técnico — Rotación reversible de HairSlot/FaceSlot

**Fecha:** 2026-12-18  
**Estado:** implementación propuesta en rama aislada; pendiente ejecución de suite y prueba en consola.


**Decisión autorizada:** corregir la presentación de los índices de cara y pelo dentro de la capa de vista del puente, sin modificar setters, flags ni el formato PS3 original. La conversión inversa aislada en exportación queda autorizada para que los slots editados desde la vista puedan volver al BIN sin corrupción.

- Campos: `HairSlot +164` y `FaceSlot +166`, palabras de 16 bits big-endian en el registro PS3 de 220 bytes.
- Rotación PS3 → vista PC: `pc = ((ps3 & 0x001F) << 11) | (ps3 >> 5)`.
- Rotación inversa vista PC → PS3: `ps3 = ((pc & 0x07FF) << 5) | (pc >> 11)`.
- La vista conserva el índice de 11 bits en la zona baja que consulta el getter del editor (`slot & 0x07FF`) y conserva los 5 bits bajos originales en la zona alta. No se descartan ni se reinterpretan esos 5 bits: su significado continúa desconocido.
- La inversa es exacta para los 65.536 valores posibles de 16 bits. Ejemplo comprobado: `0x4A20 → 0x0251 → 593 → 0x4A20`.
- La conversión se aplica a ambos slots solo cuando se genera la vista normal del editor. `view=False` mantiene la conversión anterior de orden de bytes, sin rotación.
- Al exportar, se compara cada slot contra su representación en la vista. Solo si cambió, se aplica la rotación inversa y se escribe big-endian sobre una copia del registro PS3 original. Un slot no editado permanece byte por byte intacto.
- No se modifican setters de la DLL, `FaceMode`, `Activation`, flag `+163`, byte `+215`, ni ningún otro flag. Tampoco se afirma que los flags sean innecesarios para que el motor PS3 aplique una cara/pelo: eso requiere prueba en consola.

### Pruebas añadidas

- Biyectividad y roundtrip de la rotación para el ejemplo `0x4A20` y para todos los valores de 16 bits.
- Presentación de HairSlot y FaceSlot rotados en el archivo temporal del editor.
- `view=False` conserva los slots sin rotación.
- Edición independiente de HairSlot y FaceSlot mantiene intacto el otro slot.
- Edición simultánea de ambos slots se desrota correctamente y pasa `verify_export`.
- La exportación continúa partiendo del BIN PS3 original y no cambia los campos no exportables.

### Límites y validación pendiente

1. No se conoce todavía el significado de los 5 bits bajos originales; se preservan íntegramente.
2. No se ha probado todavía en PS3 si cambiar únicamente el índice de cara/pelo es suficiente para que el juego muestre el recurso.
3. No se deben activar ni alterar flags por inferencia. Probar por separado índice solo, índice + flag Special y HairSlot solo, siempre con copias, hashes, diff y posibilidad de restauración.
4. Esta conversión corrige la vista/roundtrip del puente; no demuestra el formato interno de los recursos de `dtoc.img` ni resuelve la correspondencia completa entre índices y recursos.

Código y pruebas: [`aoki_pc_bridge.py`](../../aoki_pc_bridge.py) y [`test_aoki_pc_bridge.py`](../../test_aoki_pc_bridge.py).


## Contexto

El getter del editor PC interpreta el slot mediante los 11 bits bajos (`slot % 2048`). El valor PS3 guarda el índice en los 11 bits altos; el ejemplo `0x4A20` contiene el índice 593 (`0x4A20 >> 5`). Una simple inversión de bytes no coloca el índice donde el getter lo espera.

## Transformación

```python
def rotate_ps3_slot_to_pc(slot):
    return ((slot & 0x001F) << 11) | (slot >> 5)

def rotate_pc_slot_to_ps3(slot):
    return ((slot & 0x07FF) << 5) | (slot >> 11)
```

Es una permutación reversible de 16 bits. Ejemplo: `0x4A20 -> 0x0251`; el getter obtiene `0x0251 & 0x07FF = 593`. La inversa devuelve `0x4A20`.

## Alcance exacto

- Solo HairSlot +164 y FaceSlot +166.
- Se aplica en `ps3_to_pc_editor_record()` (vista del archivo temporal).
- La exportación detecta cambios comparando con la vista y aplica la inversa antes de escribir big-endian.
- Un slot no modificado se conserva desde el registro PS3 original.
- `view=False` no rota.
- No se modifican setters, flags, FaceMode, Activation, +163 ni +215.
- La edad y nacionalidad siguen siendo vistas de solo lectura no exportables.

## Verificación

La suite agrega cobertura de roundtrip, ambos slots, modo sin vista, edición simultánea y recorrido exhaustivo de los 65.536 valores. La rotación fue verificada matemáticamente en el análisis previo; la ejecución de la suite debe confirmarse con Python en el entorno del repositorio antes de considerar el cambio validado.

## Riesgos y preguntas abiertas

- El significado de los 5 bits bajos permanece desconocido; la operación los preserva exactamente.
- No hay todavía prueba in-game que confirme que basta con cambiar el índice.
- No se ha identificado `dtoc.img` ni la estructura del recurso gráfico.
- Los flags no se deben modificar sin experimento controlado separado.

## Prueba de consola recomendada

1. Respaldar el BIN y registrar SHA-256.
2. Cambiar únicamente FaceSlot de un jugador conocido y exportar.
3. Validar CRC, tamaño y diff: solo slot objetivo y CRC.
4. Probar en PS3; restaurar si falla.
5. Repetir por separado para HairSlot y, solo después, para índice + flag Special.
