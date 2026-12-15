# Auditoría integral — Winning Eleven 2010 PS3

**Fecha de corte:** 2026-12-15  
**Rama de consolidación:** `audit/integral-2026-12-15`  
**Base:** `fix/option-file-id-mapping`  
**Método:** revisión documental, lectura de fuentes del repositorio y comparación de conclusiones entre los 23 documentos aportados al proyecto y los informes versionados. No se modificaron BIN, EXE, DLL, partidas ni ISO.

> Este informe consolida evidencia. No convierte hipótesis históricas en hechos y no sustituye las pruebas manuales en Windows ni las pruebas dentro de PS3.

## 1. Resultado ejecutivo

El repositorio ya contiene tres líneas técnicas diferenciadas:

1. **Formato y edición de jugadores PS3:** reconstrucción de registros de 220 bytes, IDs, nombres, atributos, apariencia, traducción y protección CRC.
2. **Puente PS3 ↔ Option File PC:** conversión por ID para reutilizar PRO EVO Editing Studio 2010, con una capa de visualización de edad y nacionalidad de solo lectura.
3. **Master League / dinero:** localización del saldo en el DATA.BIN extraído y una herramienta Windows multimoneda que recalcula CRC y guarda una copia.

Además hay investigación de plantillas, selecciones, jugadores ficticios y un prototipo C# para transferencia entre juegos. Estas líneas no tienen el mismo nivel de madurez.

### Estado general

| Área | Estado real al corte |
|---|---|
| Cabecera EDIT.BIN / DATA.BIN y CRC32 | Confirmado para las muestras documentadas |
| Registro de jugador de 220 bytes | Confirmado |
| Recuento Aoki | 6.743 en la consolidación más reciente; hay documentos históricos con conteos anteriores que deben marcarse como obsoletos |
| Nombres y límites de campos | Identificados; el campo camiseta es de 16 bytes, no 46 |
| HairSlot / FaceSlot | Codificación física PS3 identificada; subcampo low5 sin semántica |
| FaceMode / flags | Reconstrucción estática del IL de PC; no equivale a validación del motor PS3 |
| Estadísticas, altura y peso | Accesores PC identificados; equivalencia PS3 no validada |
| Edad y nacionalidad en puente | Vista temporal de solo lectura implementada; semántica nativa PS3 aún no probada in-game |
| Puente Option File | Pruebas sintéticas y round-trip binario automatizado; GUI y PS3 pendientes |
| Equipos y plantillas | Estructuras candidatas/identificadas y cruce por ID; algunos campos semánticos pendientes |
| Mapper C# | Prototipo de registro en memoria; no es importador completo ni escritor EDIT.BIN |
| Dinero Master League | Offset, tipo, escalas de cuatro monedas y CRC confirmados sobre cuatro muestras |
| Money Editor | Código fuente presente en main; validación en consola y empaquetado del save pendientes |

## 2. Jerarquía de evidencia obligatoria

Para evitar confundir resultados de PC con el formato PS3, se adopta esta jerarquía:

1. **Binario PS3 original:** demuestra bytes, offsets, longitudes, IDs y diferencias observadas.
2. **IL de DLL / EXE:** demuestra lo que hace esa biblioteca o aplicación de PC, no automáticamente el motor PS3.
3. **Comparación por ID entre archivos:** demuestra qué cambió para el mismo jugador o guardado, siempre que la identidad se empareje por ID y la variante esté controlada.
4. **Correlación con índices y tablas externas:** respalda mapeos, pero requiere comprobar variante y edición.
5. **Frecuencias y distribuciones:** generan hipótesis; no prueban semántica.
6. **Prueba en la interfaz del editor:** demuestra el comportamiento de la aplicación Windows.
7. **Prueba dentro del juego PS3:** necesaria para afirmar que el cambio tiene el efecto esperado en el juego.

Etiquetas usadas:
- **Confirmado:** evidencia binaria o prueba directa reproducible.
- **Identificado:** localizado en código/IL o estructura, pero no necesariamente validado en PS3.
- **Hipótesis:** explicación plausible pendiente de prueba diferencial o in-game.
- **Pendiente:** falta la prueba o el archivo.
- **Retirado:** hipótesis anterior refutada o reemplazada.

## 3. Contenedor EDIT.BIN y cabecera

En las muestras documentadas, la cabecera ocupa 0xFC bytes y la tabla principal comienza en 0xFC.

| Offset | Tamaño | Interpretación | Estado |
|---|---:|---|---|
| 0x00–03 | 4 | Firma/versión observada: 01 00 0F 01 | Identificada; significado completo pendiente |
| 0x04–07 | 4 | Tamaño del archivo menos 32, big-endian | Confirmado en muestras |
| 0x08–0B | 4 | CRC32 IEEE big-endian | Confirmado |
| 0x0C–0F | 4 | Ceros en muestras | Observado |
| 0x24–2C | 9 | Texto japonés ダミー | Observado |
| 0x52–56 | 5 | DUMMY | Observado |
| 0x80–84 | 5 | DUMMY | Observado |
| 0xBC / 0xED | 1 cada uno | Bytes que difieren entre variantes | Significado pendiente |

**CRC32 de EDIT.BIN:** poner 0x08–0x0B en cero, calcular CRC32 IEEE sobre el archivo completo y guardar el resultado big-endian en esos cuatro bytes. Las tres muestras históricas documentadas coincidieron exactamente:
- BLJM60224EEDIT.BIN: C4566C52.
- DATA_166Duplicado.BIN: 7E0FE777.
- BLJM60176EEDIT.BIN: C4A7DA02.

El campo 0x04–0x07 coincide con longitud del archivo menos 32 en las muestras. No modificar bytes desconocidos de cabecera por inferencia.

### Bloque final

Una auditoría histórica describe 30 registros de 140 bytes, con 138 bytes cero y marcador final FF FF, en un bloque de 4.200 bytes. Es un patrón observado en los BIN comparados, pero su significado semántico no está resuelto. Conservarlo intacto. Otra herramienta/muestra puede presentar una región final distinta; no extrapolar sin verificar el archivo concreto.

## 4. Registro Player10 de 220 bytes

El registro físico tiene 220 bytes (0xDC). La tabla se recorre por stride 220 y se delimita por el ID cero de terminación en las variantes que usa el lector actual.

### Identidad y nombres

| Offset relativo | Tamaño | Campo | Estado |
|---:|---:|---|---|
| +0 | 4 | ID jugador, big-endian en PS3 | Confirmado |
| +4 | 46 | Nombre japonés UTF-8 | Confirmado |
| +50 | 46 | Nombre latino UTF-8 | Confirmado |
| +96 | 16 | Nombre de camiseta UTF-8, hasta 15 bytes + NUL | Confirmado en README/módulo actual |
| +112 | 2 | CallName / palabra asociada | Accesor identificado; conversión endianess para vista PC |

**Corrección crítica:** los tres campos de nombres no tienen la misma longitud. El campo de camiseta (+96) ocupa 16 bytes, no 46. El script histórico `WE2010_Latinizar.py` que trata +96 como 46 bytes puede sobrescribir CallName y bytes posteriores. Ese script queda **obsoleto y no debe utilizarse**. También fijaba 6.678 registros, por lo que no sirve como lector general de Aoki.

### Estadísticas y otros campos

La DLL Player10 enumera 26 atributos en +118..+143:

| Offset | Propiedad DLL |
|---:|---|
| 118 | Attack |
| 119 | Defence |
| 120 | BodyBalance |
| 121 | Stamina |
| 122 | TopSpeed |
| 123 | Acceleration |
| 124 | Response |
| 125 | Agility |
| 126 | DribbleAcc |
| 127 | DribbleSpeed |
| 128 | ShortPassAcc |
| 129 | ShortPassSpeed |
| 130 | LongPassAcc |
| 131 | LongPassSpeed |
| 132 | ShootAcc |
| 133 | ShootPower |
| 134 | ShootTechnique |
| 135 | FKAcc |
| 136 | Swerve |
| 137 | Header |
| 138 | Jump |
| 139 | TeamWork |
| 140 | Technique |
| 141 | Aggression |
| 142 | Mentality |
| 143 | GKSkill |

Otros offsets identificados en Player10:

| Offset | Campo / propiedad | Precaución |
|---:|---|---|
| 114 | Spacing | Accesor PC |
| 115 | ActiveCallname | Accesor PC |
| 116 | StrongerFoot | Accesor PC |
| 117 | Registered | Accesor PC |
| 144–145 | Estados/atributos auxiliares | No escribir sin mapa exacto |
| 149 | Reputation | Accesor PC |
| 150 | GrowthType | Accesor PC |
| 160 | Height | Regla PC identificada; equivalencia PS3 no validada |
| 161 | Weight / interacción Untucked_shirt | Regla PC identificada; equivalencia PS3 no validada |
| 163 | Activation / entrada de FaceMode | Bits/valores compuestos |
| 164–165 | HairSlot | Palabra física PS3 big-endian |
| 166–167 | FaceSlot | Palabra física PS3 big-endian |
| 168–200 | Accesorios y apariencia | Campos parcialmente identificados |
| 201 | SkinTexture | Accesor identificado |
| 204–205 | Boot | Accesor identificado |
| 206–211 | Bytes de apariencia no resueltos | Mantener opacos |
| 208 | Destino del setter SkinColor PC | No usar para escritura PS3 |
| 212 | SkinColor leído por getter PC | No asumir que setter lo actualiza |
| 213 | UniformSocks | Accesor identificado |
| 215 | ActivationDefault / entrada FaceMode | Valores compuestos |
| 216–217 | Nationality | Vista temporal en puente; semántica PS3 aún no validada |
| 218 | Age | Vista temporal en puente; semántica PS3 aún no validada |

Los offsets son relativos al registro, no absolutos del archivo.

## 5. Apariencia: slots, flags y recursos

### HairSlot / FaceSlot

La evidencia física PS3 respalda:
- HairSlot en +164..+165, big-endian.
- FaceSlot en +166..+167, big-endian.
- Índice principal correlacionado con Faces.txt: `slot >> 5`.
- Los cinco bits bajos se preservan al editar.

Los valores low5 observados se agrupan en 0–7 y 25–31; su significado no está resuelto. No tratarlos como flags de enlace. La DLL de PC interpreta las palabras mediante little-endian y aplica su propia lógica de accessor; no utilizar directamente sus setters para escribir códigos de recurso PS3.

La correlación con Faces.txt y Map_AFS_PES2010 respalda índices de recursos para los casos estudiados, pero no demuestra automáticamente que el catálogo sea idéntico entre todas las ediciones.

### FaceMode y flags

La reconstrucción de IL de PC documenta get/set FaceMode, HasLinkedFace, HasLinkedHair y Tape. La simulación del setter se comparó con 1.048.576 combinaciones sin discrepancias. Aplicando las reglas de la DLL a los 6.743 registros:
- Default: 6.393.
- Special: 22.
- Build: 156.
- Scan: 172.
- HasLinkedFace=true: 22.
- HasLinkedHair=true: 4.

**Alcance:** son resultados de aplicar la lógica de la DLL PC a los registros; no son una prueba de cómo el motor PS3 dibuja los modelos. El conteo anterior 4.026 para HasLinkedHair queda descartado por el fallback corregido a false.

### SkinColor y barba

- get_SkinColor lee +212.
- set_SkinColor escribe +208.
- La comparación por ID entre dos EDITs muestra que +208 y +212 varían independientemente en varios registros.
- No usar set_SkinColor ni modificar +208/+212 con esa API.
- Player10 no expone getter/setter Beard/Mustache/Moustache/FacialHair.
- La ausencia de esas propiedades no demuestra que el juego carezca de barba; +206..+211 siguen opacos.

## 6. Variantes y recuentos: discrepancia que debe quedar visible

Los documentos históricos no siempre cuentan la misma región/variante. Se han registrado:
- BLJM60176EEDIT.BIN: una auditoría de comparación cruzada describe 6.676 registros desde 0x2B4.
- BLJM60224EEDIT.BIN: documentos iniciales describieron 6.678 registros desde 0xFC.
- DATA_166Duplicado.BIN: auditoría posterior describe 6.743 registros desde 0xFC, terminando en 0x16A3C0.
- El índice maestro actualizado declara que los BIN Aoki comparados contienen 6.743 registros físicos y que el CSV histórico de 6.678 omitía 65.

La consolidación más reciente usa 6.743 registros para la base Aoki y conserva el CSV histórico como subconjunto. Sin embargo, `PLAYER10_CROSS_VERSION_OPAQUE_BYTES_AUDIT.md` aún contiene un recuento anterior para BLJM60224EEDIT.BIN. **No borrar esa discrepancia:** antes de reutilizar ese informe, volver a verificar hashes y límites de tabla directamente en las muestras. El recuento no debe fijarse a mano en código; detectar por ID cero y validar CRC/estructura.

## 7. Jugadores ficticios, nombres reales y plantillas

Fuentes utilizadas: Fakes.ini, IDPlayers.ini, IDTeams.ini, registros Player10 y estructuras de plantillas.

Hallazgos documentados:
- Fakes.ini enumera 46 equipos/selecciones y 1.103 nombres de jugadores.
- Cruce textual inicial: 175 coincidencias únicas, 25 ambiguas y 903 sin coincidencia exacta.
- Las estructuras de plantillas permitieron resolver algunos homónimos mediante equipo + posición + ID.
- Auditoría posterior: 46 equipos × 23 posiciones = 1.058 puestos; 1.058 IDs vinculados a registros válidos en el análisis descrito.
- La estructura de catálogo de equipos tiene un stride candidato/observado de 1.896 bytes; la estructura de plantilla es de 164 bytes.
- El registro de plantilla contiene ID de equipo de 16 bits big-endian y 23 IDs de jugadores (92 bytes). Hay 23 bytes anteriores asociados a un campo numérico candidato a camiseta; su semántica no es universalmente confirmada.
- Para los 65 registros adicionales Aoki, 63 aparecen en plantillas; 61 tienen equivalencia candidata exacta en Fakes.ini por equipo y número. Dos jugadores —KHAMLENKO (106138) y RAVSKYI (106374)— no aparecen en esos puestos. Cuatro casos de mapeo quedan sin resolver en el cruce descrito.
- Ejemplos resueltos por ID de plantilla: Lazovic Serbia 5617; Uche Nigeria 9277; Hutchinson Canadá 33962. Venezuela/Acosta sigue pendiente.

No convertir coincidencias por nombre en equivalencias definitivas sin ID y contexto de plantilla. Los conteos del cruce inicial y los posteriores no miden exactamente la misma etapa del proceso; deben mantenerse diferenciados.

## 8. Traducción de nombres: estado y riesgos

Los campos japoneses y latinos se pueden usar para construir una traducción conservadora, pero el proceso debe:
1. leer y validar cabecera/CRC;
2. detectar el número real de registros;
3. respetar límites individuales de campo;
4. conservar el nombre de camiseta separado;
5. modificar solo los bytes autorizados;
6. recalcular CRC32;
7. reabrir el resultado y comprobar diff byte a byte.

El archivo histórico `DATA_166Duplicado_ES.BIN` y el enlace sandbox citado en las conversaciones no están disponibles como fuente verificable en esta auditoría. No afirmar que el artefacto actual existe ni que su hash fue revalidado. No volver a usar el script de 6.678 registros y camiseta de 46 bytes.

## 9. Puente Option File PC ↔ PS3

El puente `aoki_pc_bridge.py`:
- lee tabla PS3 desde 0xFC con stride 220 y termina en ID cero;
- valida firma, tamaño y CRC;
- crea índice PC por ID y no por posición;
- convierte ID y palabras CallName/HairSlot/FaceSlot para la vista PC;
- conserva IDs comunes y coloca los ausentes en ranuras vacías o de jugadores exclusivos PC;
- para Aoki se documentaron 969 IDs no presentes en la plantilla PC; se reutilizan ranuras de jugadores exclusivos solo en el Option File temporal;
- al exportar vuelve a correlacionar por ID, rechaza IDs faltantes/duplicados y parte siempre del BIN PS3 original;
- exporta nombres +4..+111 y HairSlot/FaceSlot +164..+167;
- no exporta CallName +112 ni estadísticas, altura, peso, edad, nacionalidad u otros campos.

### Vista de edad y nacionalidad (decisión 2026-12-15)

La implementación actual contiene `ps3_to_pc_editor_record()` para presentar al editor temporal:
- edad: raw +218 >> 3; el getter PC añade 15, dando (raw >> 3) + 15;
- nacionalidad: palabra PS3 big-endian +216 >> 3, entregada al editor en little-endian.

Es una vista no reversible. Los tres bits inferiores se pierden en el temporal; la exportación nunca escribe esos campos y conserva los bytes PS3 originales. La opción `--no-view-conversion` permite reproducir la vista cruda anterior.

Resultados documentados:
- 6.743 registros Aoki; todos los +218 observados son múltiplos de 8.
- Edad derivada: 16–44; Abe ID 72 raw 104 → 28; Messi ID 7511 raw 56 → 22.
- 6.693/6.743 nacionalidades obtienen nombre de nationality.ini.
- 50 jugadores quedan sin nombre de nacionalidad, asociados a IDs 1040 y 1141; se conservan como desconocidos.
- Exportar cambios temporales en +216/+218 no altera el BIN PS3.
- La DLL real se utilizó para comprobar el resultado de visualización en los registros extraídos.

**Límite:** esto hace más usable el Option File temporal; no demuestra por sí solo que la fórmula sea la codificación nativa del motor PS3. Sigue pendiente una pareja diferencial o prueba in-game de edad y nacionalidad.

### Pruebas automatizadas

El estado de rama registra 26 pruebas correctas: 10 anteriores, 12 sintéticas nuevas y 4 basadas en archivos reales. Se registró también round-trip idéntico para vanilla y dos variantes Aoki en GitHub Actions. Estas pruebas validan lógica binaria en memoria; no sustituyen:
- abrir el archivo en PRO EVO Editing Studio;
- seleccionar y editar jugadores;
- guardar el Option File desde la GUI;
- importar el resultado a PS3 y probarlo en juego.

**Pendiente manual prioritario:** ejecutar en Windows una prueba GUI completa con una copia Aoki y documentar apertura, conteo de jugadores, selección de Abe/Messi, edición de un único nombre, guardado, exportación y diff final.

## 10. Puente C# de transferencia entre versiones

La rama `dev/we2010ps3` contiene un prototipo C# separado:
- `PlayerRecord.cs`, `PlayerTransferProfile.cs`, `PlayerTransferMapper.cs`;
- proyecto .NET Framework 3.5;
- pruebas sintéticas.

No es un reemplazo del puente Python:
- trabaja sobre un registro de 220 bytes en memoria;
- no lee un Option File ni un EDIT.BIN completo;
- no contiene adaptadores reales de origen WE/PES 2008/2009;
- no genera ni escribe un EDIT.BIN completo;
- nacionalidad y apariencia no están implementadas;
- estadísticas, altura y peso usan reglas derivadas de la DLL PC y no deben escribirse a PS3 sin prueba;
- la auditoría disponible no acredita compilación/ejecución con BIN real ni validación in-game.

Mantener esta línea separada. No fusionar ramas ni activar campos físicos por ahora.

## 11. Master League: saldo y editor multimoneda

El saldo está localizado en el DATA.BIN extraído del guardado:
- offset 0x33C714;
- entero sin signo de 32 bits, big-endian;
- CRC32 IEEE en 0x08–0x0B, con el campo temporalmente a cero;
- tamaño declarado en 0x04–0x07 igual a longitud del archivo menos 32 en las muestras.

### Cuatro monedas verificadas

| Moneda | Valor interno | Multiplicador | Saldo mostrado | CRC32 |
|---|---:|---:|---:|---|
| JPY | 1.924.520 | ×1.000 | 1.924.520.000 ¥ | C35B266E |
| USD | 24.049.612 | ×10 | 240.496.120 $ | BC31591C |
| EUR | 16.145.584 | ×10 | 161.455.840 € | 69B4581E |
| GBP | 19.428.852 | ×10 | 194.288.520 £ | 23642953 |

Las cuatro muestras documentadas tienen 6.994.740 bytes y CRC correcto. El máximo matemático del campo uint32 es 4.294.967.295 unidades internas. Eso no demuestra que el juego acepte el máximo; probar valores moderados primero.

### Herramienta

`tools/WE2010_PS3_Money_Editor.py`:
- Python 3.8+ y biblioteca estándar/Tkinter;
- abre un DATA.BIN ya extraído, no el contenedor completo PS3;
- valida tamaño, tamaño declarado y CRC antes de habilitar edición;
- presenta el saldo según moneda seleccionada por el usuario;
- escribe 0x33C714 y recalcula CRC;
- guarda en un archivo nuevo, rechaza sobrescritura y revalida el resultado.

**Limitaciones:** no extrae/descifra/reempaqueta el save PS3, no resigna PARAM.PFD y no sustituye el procedimiento de reintegración del DATA.BIN al guardado. La moneda se elige manualmente; no debe asumirse detección automática. La validación del máximo y la carga real del archivo modificado dentro del juego siguen pendientes.

### Money ML 2010 Tool de PC

El ZIP inspeccionado contiene un ejecutable .NET/VB y checksum.dll, con funciones específicas para saldo de Master League PC. Sirve como referencia de formato/código y CRC; no se ha demostrado compatibilidad directa con el save PS3. No utilizarlo sobre DATA.BIN PS3 sin una conversión demostrada.

## 12. Riesgos y correcciones que no deben perderse

1. No usar `WE2010_Latinizar.py`: fija 6.678 y trata camiseta +96 como 46 bytes; puede sobrescribir campos posteriores y no cubre la variante Aoki completa.
2. No tratar las reglas de Player10 PC como contrato nativo del motor PS3.
3. No aplicar `>>2` a altura, `>>1` a peso o estadísticas: esas hipótesis fueron retiradas.
4. No usar el setter SkinColor PC: getter +212 y setter +208.
5. No asignar semántica a +206..+211 ni a low5 de slots por frecuencia.
6. No confundir 6.678 históricos con 6.743 físicos de la base Aoki consolidada.
7. No confundir round-trip automatizado en memoria con prueba GUI o PS3.
8. No afirmar que el Money Editor trabaja sobre el save PS3 completo; solo opera sobre DATA.BIN extraído.
9. No tratar el máximo uint32 como máximo aceptado por el juego.
10. No atribuir nombres reales a ficticios sin ID y plantilla.
11. No sobrescribir BIN, Option File, save ni ISO originales.
12. No fusionar `dev/we2010ps3` con `fix/option-file-id-mapping` sin una razón técnica y pruebas de integración.

## 13. Prioridades siguientes

### P0 — Reproducibilidad y seguridad
- Mantener las validaciones de cabecera/CRC y las pruebas existentes.
- Verificar hashes de los BIN que se usen en cada experimento.
- Marcar el script de latinización antiguo como obsoleto en documentación de uso, sin borrar el historial.

### P1 — Prueba GUI del puente
- Crear copia temporal desde Aoki.
- Abrir en PRO EVO Editing Studio.
- Verificar 6.743 entradas, seleccionar Abe y Messi, cambiar solo un nombre.
- Guardar como archivo distinto y ejecutar exportación inversa.
- Revisar diff: solo campos permitidos y CRC.

### P2 — Validación en PS3
- Usar copia del EDIT.BIN / save.
- Probar primero un nombre y luego un slot de apariencia con low5 preservado.
- No activar escritura de estadísticas, edad, nacionalidad, altura o peso.

### P3 — Edad y nacionalidad nativas
- Obtener pareja diferencial del mismo ID, misma edición, con cambio exclusivo de edad/nacionalidad.
- Si no existe, diseñar experimento controlado in-game.
- Mantener la vista del puente como solo lectura hasta esa validación.

### P4 — Apariencia
- Resolver low5 de HairSlot/FaceSlot.
- Aislar cambios de barba/bigote para investigar +206..+211.
- Investigar contrato SkinColor sin invocar el setter defectuoso.

### P5 — Transferencia entre versiones
- Compilar y ejecutar el prototipo C# en entorno compatible.
- Probar primero nombre latino y camiseta en una copia real.
- Implementar adaptadores de origen WE/PES concretos antes de importar atributos.

### P6 — Master League
- Probar Money Editor con copia del save y saldo moderado.
- Reincluir DATA.BIN mediante el flujo habitual y comprobar carga en PS3.
- Probar cada moneda y documentar el saldo mostrado.
- Solo después probar límites superiores.

## 14. Fuentes canónicas del repositorio

- [Índice maestro Player10](research/players/PLAYER10_INVESTIGATION_INDEX.md)
- [Formato Player10](PLAYER10_RECORD_FORMAT.md)
- [Auditoría de accesores](PLAYER10_ACCESSORS_AUDIT.md)
- [Reconstrucción FaceMode](PLAYER10_FACEMODE_RECONSTRUCTION.md)
- [Distribución de slots Aoki](PLAYER10_SLOT_DISTRIBUTION_AOKI.md)
- [Comparación de bytes opacos](research/players/PLAYER10_CROSS_VERSION_OPAQUE_BYTES_AUDIT.md)
- [Reevaluación de codificación Aoki](docs/AOKI_FIELD_ENCODING_REASSESSMENT.md)
- [Auditoría NUDAge](docs/PLAYER10_NUDAGE_INITIALIZATION_AUDIT.md)
- [Estado del puente Option File](OPTION_FILE_BRIDGE_STATUS.md)
- [Auditoría Python ↔ C#](docs/PYTHON_CSHARP_BRIDGE_COMPARATIVE_AUDIT.md)
- [Comparación de los 6.743 registros Aoki](PLAYER10_AOKI_6743_BIN_COMPARISON.md)
- [Auditoría de equipos y plantillas](research/teams/WE2010_EQUIPOS_PLANTELES_AUDIT.md)
- [Money Editor: investigación](research/money_editor/WE2010_PS3_MONEY_EDITOR_RESEARCH.md)
- [Money Editor: código](tools/WE2010_PS3_Money_Editor.py)
- [Archivo histórico de conversaciones](research/chat_archive/2026-12/README.md)

## 15. Política de continuidad

Antes de cada nueva tarea:
1. Leer este informe y el índice maestro correspondiente.
2. Consultar el informe especializado, no repetir el análisis completo.
3. Identificar qué archivo/hash nuevo justifica la investigación.
4. Especificar la pregunta, método y resultado esperado.
5. Si no hay evidencia nueva, registrar el bloqueo y avanzar a otro pendiente independiente.
6. Documentar resultados y límites.
7. No modificar archivos del juego ni fusionar ramas sin autorización explícita.

**Conclusión:** el proyecto ya cuenta con una base binaria sólida, un puente conservador probado en automatización y un editor de dinero funcional a nivel de archivo extraído. El principal cuello de botella ya no es descubrir offsets básicos: es completar las pruebas manuales del editor/PS3 y validar semánticas nativas de campos que hasta ahora solo están interpretados mediante la DLL de PC.
