# Experimento controlado: Messi (nombre + Condición +1)

Archivos: `DATA_166Duplicado.BIN` (original) y `DATA_MessiCondition.BIN` (editado con otra herramienta).
Jugador: registro 1286, ID 7511, MESSI. El nuevo archivo es válido (6.743 jugadores, CRC correcto).

## Diferencias byte a byte (además del CRC)
| Offset relativo | Campo | Antes | Ahora | Lectura |
|---|---|---|---|---|
| +4..+49 | Nombre japonés | メッシ | `Messi` (+ NUL) | edición pedida |
| +145 | Byte 145 | `76` (0111 0110) | `96` (1001 0110) | bits 7-5: **3 → 4**; los otros 5 bits no cambian |
| +115 | ActiveCallname | 0 | 1 | efecto lateral de la herramienta, no pedido |
| +157 | Byte 157 | `00` | `10` | efecto lateral, sin explicar |

## Conclusiones
1. **Condición = bits 7-5 del byte 145 (VALIDADO).** La regla de la DLL de PC (bits 0-2, `+1`) daría 7 → 7: no explica el cambio. En PS3 el campo está en los 3 bits altos. Se implementa `condition_raw` y `set_condition_raw` conservando los otros 5 bits.
2. **Falta confirmar la equivalencia con el número del juego** (¿raw o raw+1?). Hace falta el valor de Messi antes y después, tal como se ve en el editor/juego.
3. **Reproducción exacta:** aplicando con este módulo nombre + condición, y copiando crudos los bytes +115 y +157, se obtiene el archivo de la otra herramienta **byte a byte, CRC incluido** (prueba automatizada). Esto valida también el cálculo de tamaño y CRC.
4. **Bytes +115 y +157:** siguen protegidos. Se necesita saber qué herramienta/acción los cambió; hasta entonces no se escriben.

## Hipótesis reforzadas con este jugador (solo lectura, sin experimento de escritura)
- **Estadísticas:** valor = byte >> 1, marca = byte & 1. 175.318 valores entre 13 y 99, ninguno mayor que 99. Messi: Attack 98, Dribble Acc/Speed 98, Agility 98, Technique 96, Defence 38.
- **Edad:** (byte 218 >> 3) + 15; los 3 bits bajos son siempre 0 en los 6.743 jugadores. Messi 22, ABE 28.
- **Patrón común con la DLL de PC:** los campos que comparten byte aparecen en orden inverso (PC los coloca desde los bits bajos; PS3 desde los altos). Es una hipótesis de trabajo, no una regla demostrada.

## Pendiente
Un segundo experimento: cambiar **una sola** estadística y la edad de un jugador conocido, sin tocar nada más, para pasar estas hipótesis a escritura.
