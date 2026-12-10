# Auditoría del CRC32 y prueba en seco de traducción — EDIT BIN PS3

## Alcance

Auditoría de solo lectura de los archivos EDIT del repositorio. Se verificó el checksum de la cabecera, el tamaño declarado, el bloque final y la integridad de la tabla de jugadores. También se simuló en memoria la copia de los nombres latinos al campo japonés, sin escribir ningún BIN.

## 1. CRC32 de cabecera

El campo `0x08–0x0B` almacena un CRC32 IEEE de 32 bits en big-endian.

Algoritmo verificado:

1. Copiar el archivo completo.
2. Poner temporalmente a cero los bytes `0x08–0x0B`.
3. Calcular CRC32 IEEE sobre el archivo completo.
4. Guardar el resultado en `0x08–0x0B`, big-endian.

La comprobación se realizó leyendo nuevamente los BIN del repositorio y calculando el CRC sobre sus bytes, no reutilizando los valores del informe previo.

| Archivo | Tamaño | CRC almacenado | CRC recalculado | Resultado |
|---|---:|---|---|---|
| `BLJM60224EEDIT.BIN` | 5.632.584 | `C4566C52` | `C4566C52` | Coincide |
| `BLJM60176EEDIT.BIN` | 5.259.784 | `C4A7DA02` | `C4A7DA02` | Coincide |
| `DATA_166Duplicado.BIN` | 5.632.584 | `7E0FE777` | `7E0FE777` | Coincide |

**Estado: confirmado para estos tres archivos.** El checksum cubre el archivo completo, incluidas las regiones posteriores a la tabla de jugadores.

## 2. Campo de tamaño de cabecera

El entero big-endian de `0x04–0x07` coincide en los tres archivos con:

```
tamaño_declarado = tamaño_real - 32
```

| Archivo | Tamaño real | Valor de `0x04–0x07` |
|---|---:|---:|
| `BLJM60224EEDIT.BIN` | 5.632.584 | 5.632.552 |
| `BLJM60176EEDIT.BIN` | 5.259.784 | 5.259.752 |
| `DATA_166Duplicado.BIN` | 5.632.584 | 5.632.552 |

Una traducción que no cambie la longitud del archivo debe conservar este campo.

## 3. Bloque final

Se comprobó el patrón de los últimos 4.200 bytes en los tres archivos:

- 30 registros consecutivos de 140 bytes (`0x8C`).
- Los primeros 138 bytes de cada registro son cero.
- Los dos últimos bytes de cada registro son `FF FF`.

Offsets de inicio observados:

| Archivo | Inicio del bloque final |
|---|---:|
| `BLJM60224EEDIT.BIN` | `0x55E1E0` |
| `DATA_166Duplicado.BIN` | `0x55E1E0` |
| `BLJM60176EEDIT.BIN` | `0x5031A0` |

El significado funcional de esos 30 registros sigue pendiente. Deben conservarse íntegros.

## 4. Tabla de jugadores del archivo DATA_166Duplicado

Se verificó el bloque de jugadores con:

- Inicio: `0xFC`.
- Tamaño de registro: 220 bytes (`0xDC`).
- Cantidad: 6.678 registros.
- IDs: 6.678 valores no nulos y únicos.

La comparación byte a byte de los 6.678 registros de `DATA_166Duplicado.BIN` contra `BLJM60224EEDIT.BIN` no encontró diferencias dentro de la tabla de jugadores. Las diferencias entre ambos archivos están fuera de ese bloque: 4 bytes de cabecera y 738 bytes posteriores a la tabla.

**Corrección de alcance:** en el bloque fijo de registros de 220 bytes de este archivo hay 6.678 jugadores, no 6.743. Cualquier cifra distinta debe referirse a otra región o a otra variante de archivo y demostrarse por separado.

## 5. Prueba en seco de la traducción de nombres

Se simuló en memoria la operación prevista para una futura herramienta:

- Leer el nombre latino desde `+50`, con capacidad de 46 bytes.
- Copiar esos bytes al campo japonés `+4`, también de 46 bytes.
- Rellenar el resto del campo `+4` con ceros.
- No modificar el campo latino `+50`, el nombre de camiseta `+96` ni los demás datos.
- Recalcular el CRC32 al final.

Resultados sobre `DATA_166Duplicado.BIN`:

| Comprobación | Resultado |
|---|---:|
| Registros procesados | 6.678 |
| Nombres latinos no vacíos | 6.678 |
| Nombres que caben en 46 bytes | 6.678 |
| Longitud máxima observada | 17 bytes |
| Campos de nombre japonés que cambiarían | 6.678 |
| Bytes modificados fuera de `+4..+49` y CRC | 0 |
| CRC original | `7E0FE777` |
| CRC de la salida simulada | `BAFEC07A` |

La simulación no creó ni sobrescribió ningún archivo. El CRC `BAFEC07A` es el resultado calculado para esa transformación concreta sobre la versión actual de `DATA_166Duplicado.BIN`; no debe aplicarse a otra variante o a un archivo que haya sufrido cambios adicionales.

**Decisión para el traductor:** copiar los bytes originales del campo latino sin aplicar `.title()` ni normalización de mayúsculas. Así se conservan exactamente las grafías almacenadas en el BIN.

## 6. Requisitos de una futura herramienta

1. Validar tamaño mínimo y estructura esperada antes de procesar.
2. Validar el CRC original antes de modificar.
3. Procesar exactamente los 6.678 registros de esta variante, sin escanear el resto del archivo como si fueran jugadores.
4. Copiar `+50..+95` a `+4..+49`, sin modificar `+50..+111`.
5. Conservar todos los bytes fuera de los campos `+4..+49` y del CRC `0x08..0x0B`.
6. Recalcular y volver a validar el CRC.
7. Escribir un archivo nuevo, nunca sobrescribir el original.
8. Informar el hash y el CRC de la salida.

## 7. Fuentes

- `BLJM60224EEDIT.BIN` — blob Git: `60514e384d59b3bbce003cd0fba1cf61e6aaa274`.
- `BLJM60176EEDIT.BIN` — blob Git: `46e86244592dd9f21e166d41c9ea0562a35a747c`.
- `DATA_166Duplicado.BIN` — blob Git: `97113252a4d00b43ab5a2141ea9f9441a74a02cd`.
- `PLAYER10_RECORD_FORMAT.md` — formato del registro de 220 bytes.
- `PLAYER10_ACCESSORS_AUDIT.md` — auditoría de accesores de Player10.

## Estado

- CRC32 de los tres BIN: **confirmado**.
- Campo de tamaño: **confirmado**.
- Patrón de los últimos 4.200 bytes: **confirmado**.
- 6.678 registros únicos en la tabla de jugadores de DATA: **confirmado**.
- Prueba de traducción: **simulada en memoria; no se escribió ningún BIN**.
- Significado de los 30 registros finales: **pendiente**.
- Prueba de aceptación del BIN traducido dentro del juego: **pendiente**.

No se modificaron archivos del juego.


## 8. Comparación binaria ampliada: Aoki vs DATA_166Duplicado

Se realizó una comparación byte a byte independiente entre `BLJM60224EEDIT.BIN` y `DATA_166Duplicado.BIN` del repositorio.

- Ambos archivos miden 5.632.584 bytes.
- Los 6.678 registros Player10 (`0xFC–0x166BE3`) son idénticos byte a byte.
- No hay diferencias en los IDs de la tabla ni en ningún otro byte de esos 220-byte records.
- Se encontraron 742 bytes distintos en todo el archivo: 4 bytes del CRC de cabecera, 166 bytes en referencias de jugadores de planteles y 572 bytes en un campo de dos bytes del catálogo de equipos.
- Las 166 referencias modificadas pasan de `00 01 xx xx` en Aoki a `00 00 xx xx` en DATA; las 1.058 referencias de DATA coinciden con `WE2010_rosters_con_numero.csv`.
- Las otras 572 diferencias son 286 ocurrencias de `F5 80` → `FE 00`, alineadas con el paso de 1.896 bytes del catálogo, en el offset relativo `+0x764` desde el ancla de nombre `0x1F9AC2`. El significado de ese campo sigue pendiente.
- Los últimos 4.200 bytes son idénticos.

El informe completo, con offsets, ejemplos, hashes y limitaciones, está en [BIN_VARIANT_COMPARISON_AOKI_DATA.md](BIN_VARIANT_COMPARISON_AOKI_DATA.md).

**Importante:** esta comparación no modifica ni normaliza los BIN. Los dos archivos comparten la tabla de jugadores, pero no son idénticos en las referencias de plantel ni en el campo repetido del catálogo.
