# Auditoría de archivos SAVEDATA auxiliares — Winning Eleven 2010 PS3

**Estado:** inspección estructural de solo lectura. No se modificó ningún archivo del juego ni ningún guardado.

## Objetivo

Determinar si los ZIP históricos del repositorio contienen una segunda copia del estado de selecciones desbloqueadas o una referencia limpia comparable con la base maestra BLJM60224.

## 1. Hallazgo principal: `SAVEDATA_SelDesblo.zip`

Archivo del repositorio: `SAVEDATA_SelDesblo.zip`

- Tamaño ZIP: 5.850.176 bytes.
- Git blob SHA: `60bf6c234cb08661967a74adea98f64adddd5cc3`.
- Contiene las carpetas `BLJM60224EEDIT` y `BLJM60224EOPTION`.
- Contiene ambos `DATA.BIN`, además de ICON0.PNG, PARAM.PFD y PARAM.SFO para cada carpeta.
- Los dos DATA.BIN están almacenados sin compresión dentro del ZIP (método ZIP 0).

| Entrada | Tamaño | CRC32 declarado en ZIP |
|---|---:|---|
| `BLJM60224EEDIT/DATA.BIN` | 5.632.592 | `D585F9DF` |
| `BLJM60224EOPTION/DATA.BIN` | 47.648 | `4CF85FA1` |

Los CRC32 se recalcularon sobre los bytes de las entradas y coinciden con los valores declarados por ZIP.

## 2. Diferencia frente a la base maestra desbloqueada

Los DATA.BIN extraídos de la base maestra documentada en `BASE_MAESTRA_SELECCIONES_DESBLOQUEADAS.md` tienen:

| Entrada | Base maestra | SAVEDATA_SelDesblo |
|---|---:|---:|
| EDIT/DATA.BIN | 5.632.584 bytes | 5.632.592 bytes |
| OPTION/DATA.BIN | 47.640 bytes | 47.648 bytes |

Las dos entradas del archivo auxiliar son exactamente 8 bytes más largas que los DATA.BIN de la base maestra.

Además, los primeros 32 bytes de ambas entradas auxiliares no presentan la cabecera PS3 reconocida en los DATA.BIN extraídos de la base maestra. Los bytes iniciales observados son:

- EDIT: `DD 76 AD 97 D7 A2 F2 1C 58 8D 9A 55 64 32 F5 8C 89 CE 90 46 00 6F 69 47 B1 CA 18 B7 0A E3 F8 B2`
- OPTION: `C1 21 6E F0 46 AE F1 56 85 D4 01 B2 3A 9F 10 8F CE BC AB 47 C0 C0 F9 02 DC 06 0E 5F 3E 08 31 48`

Esto demuestra que no son directamente intercambiables con los DATA.BIN ya extraídos y validados. Es compatible con una representación cifrada o con una envoltura adicional, pero **el mecanismo no está identificado**. No se afirma que sea cifrado AES ni se asigna significado a esos ocho bytes adicionales.

## 3. Otros ZIP históricos: no son referencias limpias de BLJM60224

Se inspeccionaron los directorios internos de:

- `SAVEDATAenc.zip`: contiene `BLJM60176EEDIT` y `BLJM60176EOPTION`.
- `SAVEDATAdec.zip`: contiene `BLJM60176EEDIT` y `BLJM60176EOPTION`.

Son paquetes de la edición BLJM60176, no de la edición Aoki BLJM60224. Pueden servir en una investigación independiente de la representación de guardados, pero no son una comparación válida para aislar los desbloqueos de la base maestra Aoki.

## 4. Clasificación de resultados

| Observación | Clasificación |
|---|---|
| `SAVEDATA_SelDesblo.zip` contiene EDIT y OPTION de BLJM60224 | **Confirmado** por nombres de entradas |
| Sus dos DATA.BIN son 8 bytes más largos que los DATA.BIN de la base maestra | **Confirmado** |
| Los CRC32 ZIP de las dos entradas se validan | **Confirmado** |
| Los primeros 32 bytes no coinciden con la cabecera de los DATA.BIN extraídos | **Confirmado** |
| El archivo auxiliar es una representación cifrada/envoltorio de la base maestra | **Hipótesis**, no demostrada |
| El archivo auxiliar representa un estado bloqueado | **Desconocido** |
| Los ocho bytes adicionales contienen flags de desbloqueo | **No demostrado** |

## 5. Decisión de conservación

1. Mantener `SAVEDATA_SelDesblo.zip` como evidencia auxiliar sin modificar.
2. No usarlo como plantilla ni como reemplazo de los dos ZIP maestros.
3. No comparar sus offsets internos con los offsets de los DATA.BIN extraídos hasta identificar y revertir su representación.
4. No considerarlo una partida bloqueada: el nombre del ZIP no demuestra qué progreso contiene.
5. Para identificar los flags de desbloqueo sigue siendo necesaria una comparación controlada entre dos estados de BLJM60224: uno con las selecciones bloqueadas y otro con las mismas selecciones desbloqueadas, idealmente generados desde la misma instalación y sin cambios adicionales.

## 6. Próximo paso técnico

Investigar el proceso de empaquetado/desempaquetado de estos SAVEDATA y comprobar si `SAVEDATA_SelDesblo.zip` puede convertirse de forma verificable a la misma representación binaria que los DATA.BIN de la base maestra. Solo después se podrá realizar una comparación byte a byte útil.

**Regla:** la base maestra BLJM60224 desbloqueada continúa siendo la fuente de todos los proyectos derivados. Esta auditoría no modifica ni reemplaza esa decisión.
