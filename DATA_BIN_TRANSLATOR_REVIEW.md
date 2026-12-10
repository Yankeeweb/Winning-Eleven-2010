# Revisión del traductor DATA BIN y GitHub Actions

## Ramas y archivos revisados

- Rama de traducción: `data-bin-traducido-20261209`.
- Commit anterior con ejecución CI exitosa: `1f410336be07d7dc16589dfff072b6c78e7923bb`.
- Commit posterior con corrección CRC: `da2d08ab8e24e0ad9c5d1e5b9c4bcfaaeb02f5e1`.
- Script: [tools/traducir_DATA_BIN.py](https://github.com/Yankeeweb/Winning-Eleven-2010/blob/main/tools/traducir_DATA_BIN.py).
- Workflow: [build-data-bin.yml](https://github.com/Yankeeweb/Winning-Eleven-2010/blob/data-bin-traducido-20261209/.github/workflows/build-data-bin.yml).

## 1. Qué hace el traductor

El script toma `DATA_166Duplicado.BIN`, recorre los 6.678 registros de 220 bytes desde offset `0xFC` y copia el campo de nombre latino (`+50..+95`) sobre el campo japonés (`+4..+49`). Escribe un archivo separado `DATA_TRADUCIDO.BIN`; no sobrescribe el origen.

Las validaciones de datos incluyen:
- Tamaño total esperado: 5.632.584 bytes.
- Tabla de registros dentro del archivo.
- IDs no nulos/únicos (el código comprueba unicidad; el ID cero no está prohibido explícitamente).
- Nombre latino no vacío, terminado en cero y decodificable como UTF-8.
- Conservación de bytes fuera de los campos de nombre.

## 2. Problema crítico de la primera versión

La primera versión no recalculaba el CRC32 de cabecera después de cambiar los nombres. La auditoría de EDIT.BIN confirma que el CRC está en `0x08..0x0B` y cubre el archivo completo con esos cuatro bytes puestos a cero durante el cálculo.

Por lo tanto, una salida con nombres modificados y CRC antiguo no debe considerarse un EDIT.BIN válido, aunque el archivo mantenga su tamaño y los registros parezcan correctos.

## 3. Corrección subida

El script actualizado ahora:

1. Comprueba que el tamaño almacenado en `0x04..0x07` sea `longitud_archivo - 32`.
2. Calcula el CRC del archivo original con `0x08..0x0B` a cero y lo compara con el valor almacenado.
3. Rechaza el archivo si el CRC de origen no coincide.
4. Copia únicamente los 46 bytes del nombre latino sobre los 46 bytes del nombre japonés en cada registro.
5. Comprueba que no se hayan alterado bytes fuera de esos campos y del CRC.
6. Recalcula el CRC32 IEEE sobre la salida con el campo CRC a cero.
7. Escribe el nuevo CRC en big-endian y vuelve a verificarlo.
8. Mantiene la longitud y crea `DATA_TRADUCIDO.BIN` como archivo separado.

La versión corregida está en `main` y también en la rama `data-bin-traducido-20261209`.

## 4. Estado de GitHub Actions

Runs visibles del workflow:

| Run | Commit | Resultado |
|---|---|---|
| 48424018839 | `49b9a8c...` | Falló el paso de traducción |
| 48424020650 | `9546a25...` | Traducción OK; falló la subida del artefacto |
| 48424329558 | `1f41033...` | Workflow completo OK |

El run exitoso 48424329558 produjo el artefacto `DATA-TRADUCIDO` (ID 16344580815). **Ese run corresponde al commit anterior a la corrección CRC. El artefacto no debe usarse como salida final**, porque el script ejecutado entonces no recalculaba el CRC.

La versión actual corregida quedó en el commit `da2d08ab8e24e0ad9c5d1e5b9c4bcfaaeb02f5e1` y **sí se ejecutó correctamente** en GitHub Actions: [run 48627902010](https://github.com/Yankeeweb/Winning-Eleven-2010/actions/runs/48627902010). Los pasos de traducción y subida del artefacto finalizaron en `success`.

## 5. Evaluación

- Lógica de selección de los campos de nombre: respaldada por la auditoría del registro de 220 bytes.
- Protección del archivo fuente: correcta; escribe a otro nombre.
- Validación de tamaño/CRC original: añadida.
- Recalculo y verificación del CRC de salida: añadidos.
- Restricción de cambios a nombres y CRC: implementada.
- Artefacto de la versión anterior: no aprobado para uso.
- Artefacto de la versión corregida: generado correctamente (ID `16444819691`, nombre `DATA-TRADUCIDO`, ZIP SHA-256 `f28f87414a0549eb1b3ef23e91d2475ace0fadb1d547c650d42bdc95baef797a`, disponible hasta 2027-01-09).
- El script validó el CRC original, recalculó el CRC de salida y comprobó el valor antes de escribir el artefacto. El run exitoso confirma que el proceso terminó, aunque no reemplaza la aceptación dentro del juego.
- Aceptación dentro del juego PS3: pendiente.

**No se modificó ningún BIN original ni se descargó/instaló el artefacto antiguo como archivo de juego.**
