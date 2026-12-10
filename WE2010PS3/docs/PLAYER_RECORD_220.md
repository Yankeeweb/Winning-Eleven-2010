# Registro de jugador PS3: 220 bytes

Base de trabajo: registros observados en EDIT.BIN PS3. Los offsets son relativos al inicio del registro.

| Offset | Longitud | Campo | Estado |
|---:|---:|---|---|
| 0 | 4 | Player ID, uint32 big-endian | Identificado |
| 4 | 46 | Nombre japonés | Campo identificado; codificación requiere validar por variante |
| 50 | 46 | Nombre latino | Campo identificado; codificación requiere validar por variante |
| 96 | 16 | Nombre de camiseta | Longitud confirmada |
| 112 | 2 | CallName | Identificado provisionalmente |
| 114 | 1 | Spacing | Identificado provisionalmente |
| 115 | 1 | ActiveCallname | Identificado provisionalmente |
| 116 | 1 | StrongerFoot | Identificado provisionalmente |
| 117 | 1 | Registered | Identificado provisionalmente |
| 118–143 | 26 | Estadísticas | Orden documentado en auditoría |
| 144–148 | 5 | Campos no resueltos | No editar |
| 149 | 1 | Reputation | Identificado |
| 150 | 1 | GrowthType | Identificado |
| 151–159 | 9 | Campos no resueltos | No editar |
| 160 | 1 | Height | Identificado |
| 161 | 1 | Weight | Identificado |
| 162 | 1 | Desconocido | No editar |
| 163 | 1 | Appearance Flags | Parcial; no aplicar máscaras sin reconstrucción |
| 164 | 2 | HairSlot | uint16 big-endian |
| 166 | 2 | FaceSlot | uint16 big-endian |
| 168–200 | 33 | Apariencia/accesorios | Parcial |
| 201 | 1 | SkinTexture | Identificado |
| 202–203 | 2 | Desconocidos | No editar |
| 204–205 | 2 | Boot | Identificado |
| 206–211 | 6 | Desconocidos | No editar |
| 212 | 1 | SkinColor | Identificado |
| 213–214 | 2 | Desconocidos | No editar |
| 215 | 1 | Campo empaquetado | Pendiente |
| 216 | 2 | Nationality | Identificado provisionalmente |
| 218–219 | 2 | Age | Codificación pendiente |

## Regla de seguridad

Esta primera biblioteca es de solo lectura. No se debe serializar de vuelta ni cambiar campos cuya semántica/codificación no esté demostrada. Los campos de nombre se exponen como texto decodificado de forma tentativa; validar la codificación real antes de usar para escritura.