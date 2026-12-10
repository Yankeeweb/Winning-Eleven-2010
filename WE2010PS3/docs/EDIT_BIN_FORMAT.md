# Formato EDIT.BIN PS3

## Cabecera conocida

- Longitud: 252 bytes (`0xFC`).
- Offset `0x04–0x07`: tamaño almacenado; en las muestras auditadas corresponde al tamaño del archivo menos 32 bytes.
- Offset `0x08–0x0B`: CRC32 IEEE, almacenado big-endian. Para el cálculo auditado, esos cuatro bytes se ponen temporalmente a cero y el CRC se calcula sobre el archivo completo.

La clase `EditBin` expone dos comprobaciones independientes:
- `HasValidStoredSize`: compara el valor de cabecera con `FileLength - 32`.
- `HasValidCrc32`: calcula CRC32 IEEE después de poner temporalmente a cero los bytes 8–11.

Estas comprobaciones se han contrastado con las muestras documentadas del repositorio. La biblioteca no modifica la cabecera ni reescribe el archivo.

## Tabla de jugadores

- Comienza en `0xFC`.
- Cada registro observado mide 220 bytes (`0xDC`).
- El lector exige que el llamador indique explícitamente el número de registros. No deduce el conteo a partir del tamaño porque se han observado bloques finales y diferencias entre variantes.

## Variantes y límites

Una variante Aoki auditada contiene 6.678 registros; no asumir ese total para otros EDIT.BIN. Se han observado bloques finales de 30 registros de 140 bytes en una muestra concreta, pero no se considera una regla universal.

## Política de integridad

- Nunca sobrescribir el archivo fuente.
- Conservar los bytes desconocidos.
- Antes de habilitar escritura: validar varias variantes, conteo, CRC, offsets, encoding y efectos colaterales.
- No inferir perfiles automáticamente ni reutilizar CRC precalculados.
- La CLI actual es de inspección; no escribe ni exporta CSV.