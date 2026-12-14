# Base maestra — Winning Eleven 2010 PS3 (selecciones clásicas desbloqueadas)

## Decisión de proyecto

A partir del 14-12-2026, el conjunto de guardados aportado por el usuario como **selecciones clásicas desbloqueadas** es la base maestra de todos los trabajos derivados de Winning Eleven 2010 PS3.

La base maestra es el **par completo**:

- `BLJM60224EEDIT_Selecciones_Desbloqueadas.zip`
- `BLJM60224EOPTION_Selecciones_Desbloqueadas.zip`

Los dos ZIP están versionados en la raíz del repositorio y sus Git blob SHA coinciden exactamente con los archivos adjuntados para esta auditoría. No sustituirlos por los BIN Aoki históricos, por `DATA_166Duplicado.BIN`, por un Option File de otra edición ni por una exportación generada durante una prueba.

## Identificación e integridad

### EDIT — base de jugadores

Ruta dentro del ZIP: `BLJM60224EEDIT/DATA.BIN`

| Propiedad | Valor |
|---|---|
| Tamaño | 5.632.584 bytes |
| SHA-256 del DATA.BIN | `272edc39a72624953e6546ac9051304e5fca29bfefd2495d2609d7b007f87301` |
| SHA-1 del DATA.BIN | `f215f9764fcce982c4478355c96d89fc2d1af447` |
| Git blob SHA del DATA.BIN extraído | `3a57cd106e3cc63b1f084fbfa4dcb85829fd1a92` |
| CRC32 guardado/calculado | `DA0A812C` / `DA0A812C` |
| Inicio de Player10 | `0xFC` |
| Tamaño de registro | 220 bytes (`0xDC`) |
| Registros con ID válido | 6.743 |
| IDs únicos | 6.743 |
| Primer ID | 72 (ABE) |
| Último ID | 106567 (BRANCO / BREVEL en los campos de nombre observados) |
| Terminador ID cero | `0x16A3C0` |

La tabla completa de 6.743 registros pasa la comprobación de unicidad de ID. El archivo contiene datos de nombres y jugadores ya personalizados; no debe regenerarse desde el BIN Aoki histórico ni normalizarse automáticamente.

### OPTION — datos de sistema

Ruta dentro del ZIP: `BLJM60224EOPTION/DATA.BIN`

| Propiedad | Valor |
|---|---|
| Tamaño | 47.640 bytes |
| SHA-256 del DATA.BIN | `f3ee047dbaeca36413d6efc65025eaa42866290bfae5d7119f98330a3f62209a` |
| SHA-1 del DATA.BIN | `651adb6a5667d3c9e3cf4d2f3382a77c96c74ebf` |
| Git blob SHA del DATA.BIN extraído | `ed6d9f576e9e7ccb11e41d2f5df53a17a3d88063` |
| CRC32 guardado/calculado | `37FB3E52` / `37FB3E52` |

El contenido interno de OPTION aún no está reconstruido semánticamente. Por eso se conserva completo y se mantiene unido al EDIT como parte del mismo estado maestro. No atribuir todavía los indicadores de desbloqueo a offsets concretos.

## Identidad del guardado

Los dos `PARAM.SFO` identifican la edición japonesa:

- Product / savedata directories: `BLJM60224EEDIT` y `BLJM60224EOPTION`.
- Título: `WORLD SOCCER Winning Eleven 2010 蒼き侍の挑戦`.
- Subtítulos: `エディットデータ` (EDIT) y `システムデータ` (OPTION).

## Verificación de los paquetes versionados

| Paquete | Tamaño | Git blob SHA | SHA-256 |
|---|---:|---|---|
| `BLJM60224EEDIT_Selecciones_Desbloqueadas.zip` | 807.667 | `97b7a9b8b62d388eade58cb5d7aed93c88809969` | `5eddba1d92cf90c732c5e15d616bdd1d2fe52e7378af240efcaa146c2e2f635f` |
| `BLJM60224EOPTION_Selecciones_Desbloqueadas.zip` | 86.700 | `60c241ad42abe9c55aa7a79f1e8a0c84a3c2d5c6` | `300f3f4b3f17e10ea0dac6f2d08774ff1b16a1e3dd75ba2c6cfd6d7acbc20831` |

Los Git blob SHA de ambos ZIP coinciden con los adjuntos de esta sesión: los paquetes del repositorio son exactamente los mismos archivos aportados.

## Reglas obligatorias para todos los proyectos

1. **No modificar la base maestra.** Los ZIP y sus contenidos originales son de solo lectura.
2. **Trabajar siempre sobre copias derivadas.** Cada proyecto, conversión o experimento recibe una copia de EDIT y OPTION, con su propia carpeta y manifiesto de origen.
3. **Mantener el par.** No reemplazar EDIT o OPTION por archivos de otra partida, edición o región. Si una prueba solo necesita uno, el otro se conserva igualmente en el respaldo del proyecto.
4. **No perder los desbloqueos.** Ninguna herramienta puede reconstruir, sustituir o regenerar el guardado maestro a partir de un BIN limpio.
5. **Validar antes y después.** Registrar tamaño, SHA-256 y CRC32 de cada DATA.BIN. Una exportación solo se acepta si se sabe qué bytes cambiaron y por qué.
6. **No tocar PARAM.PFD ni PARAM.SFO** en las pruebas binarias. Son parte del paquete de guardado y se preservan sin cambios.
7. **Documentar la procedencia.** Todo BIN generado debe indicar que deriva de esta base maestra, qué archivo se tomó como entrada, qué offsets cambiaron y cómo se verificó.

## Separación respecto de las bases históricas

`BLJM60224EEDIT.BIN` (Aoki original) y `DATA_166Duplicado.BIN` siguen siendo referencias útiles para comparar estructuras, registros, planteles y formatos. No son sustitutos de la partida maestra con los desbloqueos del usuario.

La documentación `AOKI_PLAYERS_DATABASE.md` sigue describiendo la base técnica Aoki y sus exportaciones. Este documento establece una prioridad distinta: **la conservación del estado desbloqueado del usuario prevalece sobre cualquier BIN histórico o plantilla de investigación**.

## Pendiente

- Identificar con comparación controlada los campos exactos que representan los desbloqueos clásicos, si en algún momento se necesita editarlos.
- Hasta entonces, conservar ambos DATA.BIN completos, sin reinterpretar ni modificar sus bytes.
