# Auditoría complementaria — catálogo Team10 PS3 (1.896 bytes)

**Estado:** lectura estática del archivo `DATA_166Duplicado.BIN`. No se modificó el BIN ni se validó dentro del juego.

## Fuente y método

- Archivo: `DATA_166Duplicado.BIN`
- SHA/blob del repositorio: `97113252a4d00b43ab5a2141ea9f9441a74a02cd`
- Tamaño: 5.632.584 bytes.
- Ancla inicial: nombre ASCII/UTF-8 `AUSTRIA` en `0x1F9AC2`.
- Paso: `0x768` = 1.896 bytes.
- Se recorrió el bloque registro a registro y se decodificó el nombre UTF-8, el campo de ID inmediatamente anterior y la abreviatura en +1120.

## 1. Delimitación del bloque

Se encontraron **283 registros consecutivos** con paso exacto de 1.896 bytes:

- Primer registro: `0x1F9AC2` (AUSTRIA).
- Último registro: `0x27C352` (MASTERLEAGUE HIDE5).
- Fin exclusivo calculado: `0x27CABA`.
- Los 64 bytes inspeccionados desde `0x27CABA` son cero.

La extensión calculada es `283 × 1.896 = 536.568 bytes`. La secuencia no se corta en CAMEROON: continúa por todo el catálogo, clubes, equipos ficticios y bloques Master League hasta MASTERLEAGUE HIDE5.

## 2. Corrección del IDTeam

El ID **sí aparece en el registro de 1.896 bytes**: está en los dos bytes inmediatamente anteriores al nombre principal, como entero big-endian.

Pruebas directas:

| Equipo | Offset del nombre | Bytes anteriores | ID decimal | IDTeams.ini |
|---|---:|---:|---:|---|
| AUSTRIA | `0x1F9AC2` | `00 15` | 21 | 21 |
| BELGIUM | `0x1FA22A` | `00 09` | 9 | 9 |
| BOSNIA AND HERZEGOVINA | `0x1FA992` | `04 92` | 1170 | 1170 |
| CAMEROON | `0x20A562` | `00 24` | 36 | 36 |
| REAL MADRID C.F. | `0x24A372` | `00 6D` | 109 | 109 |

En Real Madrid, `00 6D` = 109. Esto resuelve la aparente ausencia del ID: la búsqueda limitada a los bytes internos del registro no incluía el prefijo de dos bytes previo al nombre.

**Importante sobre IDTeams.ini:** contiene nombres repetidos asociados a IDs alternativos/duplicados. Por ejemplo, REAL MADRID C.F. aparece también con 3009; LIVERPOOL FC también aparece con 3017. Una comparación que convierta el INI directamente en un diccionario nombre→ID y conserve la última aparición puede producir falsos “mismatch”. Hay que conservar todas las apariciones y distinguir el ID de catálogo de los IDs alternativos.

## 3. Campos confirmados en el registro

- Nombre principal: offset del ancla del registro.
- Campos de nombre localizados: repetición de posiciones con paso de 70 bytes; la asignación exacta de todos los idiomas debe seguir contrastándose con la DLL y los datos.
- Abreviatura: `+1120`, 3 bytes. Ejemplos: AUSTRIA `AUT`, BELGIUM `BEL`, REAL MADRID C.F. `RMA`.
- ID de equipo: `-2` respecto del nombre principal, u16 big-endian.

Esto confirma los offsets de nombre y abreviatura observados en la vista PC, pero **no** valida que los campos restantes de Team10 PC (logo, colores, estadio, cantos) tengan el mismo significado o endianidad en PS3.

## 4. Diferencia con la inspección inicial de 37 equipos

Los primeros 37 registros, desde AUSTRIA hasta CAMEROON, son solo el comienzo del catálogo. ALGERIA aparece como registro siguiente, con ID 1040, aunque no aparece en el fragmento actual de `IDTeams.ini` inspeccionado. No debe usarse ese corte de 37 como límite de tabla.

## 5. Patrón de 1.140 bytes

Queda **sin identificar**. El dato “299 coincidencias” no basta para asignarle semántica: falta documentar el offset inicial, qué bytes o estructura se usaron como patrón, y la distribución de las coincidencias. No se debe etiquetar todavía como Team10DB, plantel, formación ni tabla de logos.

Siguiente análisis necesario:
1. Registrar el offset inicial y el criterio exacto de las 299 coincidencias.
2. Extraer una muestra de al menos 5 bloques consecutivos de 1.140 bytes.
3. Comparar esos bloques con los registros de 1.896 bytes y los bloques de plantel de 164 bytes ya documentados.
4. Comprobar si contienen IDs de equipo, IDs de jugador o referencias a índices; no inferirlo por el paso solamente.

## Conclusión

El catálogo PS3 de equipos de 1.896 bytes queda delimitado estáticamente como un bloque de 283 registros desde `0x1F9AC2` hasta `0x27CABA`. El ID está en el prefijo de dos bytes antes del nombre, big-endian. La estructura PC Team10 sirve como guía parcial para nombres y abreviatura, pero no para transferir automáticamente los campos restantes. El patrón de 1.140 bytes permanece abierto.
