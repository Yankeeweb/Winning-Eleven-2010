# Auditoría de DATA_MessiCondition.BIN frente a DATA_166Duplicado.BIN

## Objetivo

Comprobar si `DATA_MessiCondition.BIN` aporta una tercera fuente útil para reconstruir los bytes secundarios de Player10. Se comparó el archivo completo contra `DATA_166Duplicado.BIN`, emparejando los registros por ID big-endian. No se modificó ninguno de los dos BIN.

## 1. Relación entre los archivos

Los dos archivos tienen:
- Tamaño: 5.632.584 bytes.
- Cabecera: 252 bytes (`0xFC`).
- Registros: 6.743.
- Stride: 220 bytes.
- IDs: 6.743/6.743 coincidentes, sin pérdida ni agregado de jugadores.
- Fin de tabla: offset exclusivo 1.483.712 (`0x16A3C0`).

La historia de Git aporta una relación directa: el commit que añadió `DATA_MessiCondition.BIN` tiene como padre una revisión que ya contenía `DATA_166Duplicado.BIN` con el mismo blob SHA `97113252a4d00b43ab5a2141ea9f9441a74a02cd`. Por tanto, la comparación base usada aquí es la copia exacta que estaba en el padre del commit de incorporación.

Huellas de los blobs actuales:
- `DATA_166Duplicado.BIN`: `97113252a4d00b43ab5a2141ea9f9441a74a02cd`.
- `DATA_MessiCondition.BIN`: `14f9f9a7d926c8176e874a4e7d9e9423d637e8d5`.

## 2. Integridad de cabecera

Ambos archivos conservan el mismo campo de tamaño:
- Tamaño real: 5.632.584.
- Tamaño almacenado en 0x04–0x07: 5.632.552 (archivo menos 32).

Los CRC32 IEEE recalculados sobre el archivo completo, poniendo 0x08–0x0B a cero, coinciden con los valores guardados:
- Base: almacenado/calculado `7E0FE777`.
- DATA_MessiCondition: almacenado/calculado `4C1123D5`.

La variante Messi tiene cabecera coherente con su contenido.

## 3. Diferencias exactas en el archivo completo

Se detectaron **16 bytes diferentes**:
- 4 bytes del CRC32 en la cabecera.
- 12 bytes dentro de un único registro de jugador.
- Ninguna otra región cambió.

El registro afectado:
- Índice de registro (base 0): 1.286.
- ID: **7511**.
- Nombre latino: MESSI.
- Inicio del registro: decimal 283.172 = `0x45224`.

Los cambios dentro del registro son:

| Offset relativo | Offset absoluto | Base | Variante Messi | Observación |
|---:|---:|---:|---:|---|
| +4..+12 | 0x45228..0x45230 | Nombre japonés UTF-8 | `Messi` + NUL | Reemplazo de nombre |
| +115 | 0x45297 | 0 | 1 | Byte ActiveCallname crudo |
| +145 | 0x452B5 | 118 (`0x76`) | 150 (`0x96`) | Campo compuesto |
| +157 | 0x452C1 | 0 | 16 (`0x10`) | Byte con significado parcial/no identificado |

Los otros 6.742 registros son idénticos byte por byte. Dentro del registro de Messi, todos los demás bytes también permanecen idénticos.

## 4. Decodificación del cambio en offset 145

El IL de Player10 permite calcular las propiedades expuestas por la DLL para ambos valores:

| Propiedad | Byte 145 = 118 (`0x76`) | Byte 145 = 150 (`0x96`) |
|---|---:|---:|
| ConditionFitness | 7 | 7 |
| WeakFootAcc | 7 | 3 |
| Componente usado por FavouredSide (`floor(byte/64)`) | 1 | 2 |
| FavouredSide | Left | Both |

El byte 116 del jugador permanece en 128; el getter StrongerFoot lo interpreta como Right. Con ese valor:
- Antes, el código 1 de FavouredSide devuelve el lado opuesto: Left.
- Después, el código 2 devuelve Both.

**Resultado importante:** el cambio de 118 a 150 no modifica ConditionFitness según el getter de la DLL. Modifica WeakFootAcc de 7 a 3 y FavouredSide de Left a Both. Por lo tanto, el nombre del archivo `DATA_MessiCondition.BIN` no alcanza para afirmar que se haya cambiado la propiedad ConditionFitness.

La transformación del byte 145 es compuesta: no debe interpretarse como una única propiedad.

## 5. Decodificación de los otros dos bytes

### Offset 115

El valor crudo cambia de 0 a 1. El getter `get_ActiveCallname` devuelve -1 únicamente cuando el byte vale 8; para 0 y 1 devuelve 0. Por tanto, el valor mostrado por ese getter no cambia en esta comparación. No se asigna otra semántica a la diferencia 0 → 1.

### Offset 157

El valor crudo cambia de 0 a 16. Los getters conocidos `P20` y `P21` consultan los componentes 1 y 2; ambos continúan en false para estos valores. El getter `B157` expone el byte completo. El componente 16 no tiene significado nombrado identificado en la auditoría actual.

No se debe etiquetar ese cambio como una habilidad o condición concreta sin una fuente adicional.

## 6. Qué permite concluir esta variante

### Confirmado

1. Es una variante derivada de la revisión que contenía `DATA_166Duplicado.BIN`.
2. Mantiene 6.743 IDs y el mismo tamaño/estructura de tabla.
3. Solo cambia un registro de jugador, además del CRC de cabecera.
4. El registro es Messi, ID 7511.
5. Los bytes 115, 145 y 157 son los únicos campos de jugador que cambian.
6. El CRC32 de la variante es válido.
7. Según los getters de Player10, ConditionFitness permanece en 7; WeakFootAcc cambia de 7 a 3 y FavouredSide de Left a Both.

### No demostrado

1. Qué operación concreta produjo la variante.
2. Si el archivo se generó después de editar un campo desde el juego, desde PRO-EVO Editing Studio o mediante otra herramienta.
3. Si el nombre del archivo refleja con precisión el cambio pretendido.
4. Qué representa el componente 16 de byte 157.
5. Si los cambios de 115 y 157 son consecuencias de la misma operación o modificaciones independientes.

## 7. Valor como prueba controlada y pregunta pendiente

La variante es mucho más útil que una segunda base independiente porque el cambio está aislado a un solo jugador. Sin embargo, contiene cuatro tipos de cambio en el registro (nombre, 115, 145 y 157), por lo que todavía no permite atribuir todos los deltas a una única acción.

**Dato de procedencia necesario:** confirmar qué modificación se hizo a Messi para producir `DATA_MessiCondition.BIN`. Si se recuerda que se cambió específicamente la condición, habría que comparar esa intención con el resultado de los getters: ConditionFitness no cambia, mientras que WeakFootAcc y FavouredSide sí.

## Fuentes

- `DATA_166Duplicado.BIN` — base.
- `DATA_MessiCondition.BIN` — variante.
- `Player10_il.txt` — getters de ActiveCallname, ConditionFitness, WeakFootAcc, FavouredSide, StrongerFoot, P20 y P21.
- `PLAYER10_SECONDARY_ATTRIBUTES_SKILLS_AUDIT.md`.
- `PLAYER10_AOKI_SECONDARY_FIELDS_DISTRIBUTION.md`.
- Historia de Git del commit `272d6ff2834858cca05f534d0d15a6acbbc1053c` y su revisión padre `54c50391790a7775155c91cee32f4a7f386b2e47`.

**Modo de trabajo:** lectura binaria en memoria y comparación por ID. No se modificaron los BIN originales.


## 8. Efecto sobre las frecuencias de la base

La comparación de las frecuencias de cada byte en los 6.743 registros confirma que los tres cambios producen estados nuevos o incrementan un valor existente en una sola unidad:

| Offset | Base DATA_166Duplicado | Variante DATA_MessiCondition | Lectura |
|---:|---|---|---|
| 115 | 0 en 6.743/6.743 | 0 en 6.742; 1 en Messi | El valor 1 aparece como único caso |
| 145 | 118 en 173 registros; 150 en 148 | 118 en 172; 150 en 149 | Un jugador pasa de 118 a 150 |
| 157 | 0: 6.698; 64: 24; 128: 21 | 0: 6.697; 16: 1; 64: 24; 128: 21 | El valor 16 aparece como único caso |

El valor 1 de byte 115 y el valor 16 de byte 157 no aparecen en la base. La variante introduce ambos en Messi y solo en Messi. Esto refuerza que se trata de una modificación aislada, pero no identifica qué controles o acciones originaron los valores.
