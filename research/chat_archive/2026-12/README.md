# Archivo y traspaso de la conversación anterior — Winning Eleven 2010 PS3

**Fecha de incorporación:** 2026-12-12  
**Repositorio:** https://github.com/Yankeeweb/Winning-Eleven-2010  
**Alcance:** respaldo documental de los 13 archivos de conversación recibidos en este chat.

## Qué se incorporó

Se copiaron a este directorio, como texto UTF-8, los 13 documentos de conversación disponibles. Se conservaron sus contenidos sin reescribirlos ni corregir sus afirmaciones. Los nombres se numeraron para mantener el orden y distinguir los dos archivos que originalmente tenían el mismo nombre.

| Nº | Archivo archivado | Documento original |
|---:|---|---|
| 01 | [Reconstrucción inicial](01-new-chat-reconstruccion-inicial.txt) | New chat.txt |
| 02 | [Continuar reconstrucción técnica](02-seguir-reconstruccion-tecnica.txt) | Seguir reconstrucción técnica (1).txt |
| 03 | [Traducción de jugadores ficticios](03-traduccion-jugadores-ficticios.txt) | Traducción de jugadores ficticios.txt |
| 04 | [Auditoría de nombres](04-seguir-auditoria-nombres.txt) | Seguir auditoría de nombres.txt |
| 05 | [Jugadores y estadísticas](05-jugadores-y-estadisticas.txt) | Jugadores Y Estadísticas.txt |
| 06 | [Investigación de jugadores](06-seguir-investigacion-jugadores.txt) | Seguir investigación de jugadores.txt |
| 07 | [Reglas de documentación y continuidad](07-reglas-documentacion-y-continuidad.txt) | Continuar investigación jugadores.txt |
| 08 | [Investigación Player10](08-continuar-investigacion-player10.txt) | Continuar investigación Player10.txt |
| 09 | [Reconstrucción de slots A](09-segui-reconstruccion-slots-a.txt) | Seguí reconstrucción de slots (1).txt — primera copia |
| 10 | [Reconstrucción de slots B](10-segui-reconstruccion-slots-b.txt) | Seguí reconstrucción de slots (1).txt — segunda copia |
| 11 | [Reconstrucción de slots C y CRC](11-segui-reconstruccion-slots-c-crc.txt) | Seguí reconstrucción de slots (2).txt |
| 12 | [Auditoría de slots para Notepad](12-pasar-a-notepad-auditoria-slots.txt) | Pasar a Notepad (1).txt |
| 13 | [Normalización de nombres](13-normalizacion-de-nombres.txt) | Normalización de nombres.txt |

## Estado técnico consolidado para continuar

Esta sección es un índice de continuidad, no reemplaza los documentos originales. Los resultados siguientes son los que aparecen documentados en la conversación archivada y deben conservar su nivel de certeza.

### Formato de jugador

- Registro de jugador: **220 bytes (0xDC)**.
- Cabecera del EDIT: **252 bytes (0xFC)**; la tabla de jugadores de los archivos analizados comienza en 0xFC.
- En una conversación anterior se había propuesto 0x2B4 como inicio y 6.676 registros. El análisis posterior del archivo Aoki corrigió esa interpretación: 0x2B4 corresponde al tercer registro; los dos primeros son ABE (ID 72) y SATO (ID 80).
- En BLJM60224EEDIT.BIN se documentaron **6.678 registros**. En una variante duplicada se documentaron **6.743 jugadores con ID válido**. No mezclar conteos de variantes distintas.
- Campos de identidad documentados: +0 ID (4 bytes, big-endian), +4 nombre japonés, +50 nombre latino, +96 nombre de camiseta (su semántica/longitud exacta debe respetar la auditoría correspondiente).
- Los offsets 118–143 están asociados a las 26 propiedades de estadísticas de Player10, enumeradas en el documento 06. La codificación de valores y máscaras debe verificarse contra getters/setters; no asumir un byte independiente por estadística.
- Otros offsets identificados en la DLL y/o auditorías: 112 CallName, 114 Spacing, 115 ActiveCallname, 116 StrongerFoot, 117 Registered, 149 Reputation, 150 GrowthType, 160 Height, 161 Weight, 163 flags de apariencia, 164 HairSlot, 166 FaceSlot, 168–200 accesorios/apariencia, 201 SkinTexture, 204–205 Boot, 212 SkinColor, 213 UniformSocks, 216 Nationality, 218 Age. La evidencia individual de cada campo está en los archivos archivados y en la documentación técnica ya existente en la raíz del repositorio.

### FaceSlot / HairSlot

- La interpretación **big-endian** de los slots PS3 está respaldada por la correspondencia con Faces.txt; la DLL de PC usa BitConverter.ToUInt16 en entorno Windows little-endian y no debe trasladarse sin conversión.
- Los índices de Faces.txt se obtienen con slot >> 5; los cinco bits inferiores deben conservarse.
- En el cruce documentado, FaceSlot coincidió por nombre en 732 registros, HairSlot en 669, y ambos en 639. Estos conteos son coincidencias de nombres normalizados, no prueba universal de que todo modelo corresponda a un jugador homónimo.
- Los métodos Activation, ActivationDefault, FaceMode, HasLinkedHair y HasLinkedFace consultan los bytes 163 y 215. Las máscaras y la semántica de los subcampos continúan pendientes de reconstrucción exacta.
- Los cinco bits inferiores observados toman valores 0–7 y 25–31; no se asigna significado semántico todavía.
- Barba/bigote: sin offset confirmado en los documentos archivados.

### Cabecera y CRC del EDIT

La auditoría archivada documenta CRC32 estándar IEEE:
1. tomar el archivo completo;
2. poner temporalmente a cero 0x08–0x0B;
3. calcular CRC32;
4. escribir el valor big-endian en 0x08–0x0B.

Valores registrados como coincidencias exactas:
- BLJM60224EEDIT.BIN: C4566C52.
- DATA_166Duplicado.BIN: 7E0FE777.
- BLJM60176EEDIT.BIN: C4A7DA02.

El campo de tamaño en 0x04–0x07 fue documentado como tamaño real menos 32. El bloque final de una de las variantes fue descrito como 4.200 bytes: 30 registros de 140 bytes, cada uno con 138 ceros y FF FF final. Su significado funcional no está identificado.

### Plantillas y equipos: material histórico

Los documentos 04 y 10 contienen una investigación anterior sobre registros de equipos y plantillas. Después, el usuario pidió concentrarse exclusivamente en jugadores y dejar equipos/formaciones fuera del alcance inmediato. Se archiva esa investigación para no perderla, pero **no es la prioridad activa** salvo nueva instrucción.

### Traducción y archivos BIN generados en conversaciones anteriores

Se mencionan históricamente los nombres:
- DATA_166Duplicado_ES.BIN
- DATA_TRADUCIDO_6743_CORREGIDO.BIN

Los enlaces sandbox:/mnt/data/... que aparecen en los textos archivados son referencias históricas y **no se consideran enlaces activos ni prueba de que esos binarios estén disponibles ahora**. No se subieron esos binarios en esta operación. Tampoco se modificó ningún archivo del juego.

## Reglas de continuidad del proyecto

1. Antes de investigar, revisar la documentación y los archivos existentes en GitHub.
2. No repetir una investigación ya resuelta sin comprobar primero qué existe.
3. Marcar cada hallazgo como confirmado, identificado, hipótesis o descartado.
4. Registrar evidencia, archivo, offset, método de validación y pendientes.
5. No modificar archivos originales del juego.
6. No convertir hipótesis en hechos ni inferir identidad por nombre solamente.
7. La investigación activa vuelve a centrarse en los jugadores y el registro de 220 bytes.

## Documentación técnica existente

Antes de iniciar una nueva auditoría, consultar como mínimo:
- PLAYER10_ACCESSORS_AUDIT.md
- PLAYER10_RECORD_FORMAT.md
- PLAYER10_FACEMODE_RECONSTRUCTION.md
- PLAYER10_EDIT_BIN_CRC_AUDIT.md
- PLAYER10_APPEARANCE_MODE_AUDIT.md
- PLAYER10_APPEARANCE_ACCESSORIES_AUDIT.md
- PLAYER10_RESEARCH_LOG.md
- BIN_VARIANT_COMPARISON_AOKI_DATA.md
- Conciliacion_6678_vs_6743.md

---

**Integridad del archivo:** los 13 textos originales se archivaron por separado y sin corrección editorial. Este índice resume el estado y señala expresamente las diferencias entre variantes y las hipótesis aún abiertas.


## Nota de conciliación con el estado actual del repositorio

Al momento de archivar la conversación, el README principal del repositorio ya documenta una implementación Python de lectura/escritura segura con validaciones adicionales: tabla detectada de forma dinámica (6.743 registros en la muestra citada), terminación por ID 0, campo de camiseta de 16 bytes, y edición de HairSlot/FaceSlot preservando los cinco bits inferiores. También advierte que ciertos bloques finales no se verificaron en esa muestra. Esos datos actuales del repositorio tienen prioridad operativa sobre instrucciones antiguas de los textos archivados. El archivo histórico se conserva literalmente para trazabilidad; no debe tratarse como la especificación vigente cuando contradiga el código o la documentación técnica más reciente.
