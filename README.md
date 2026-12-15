# we2010ps3 — lectura y escritura segura de EDIT.BIN (Winning Eleven 2010, PS3)

Módulo Python sin dependencias externas (Python 3.8+). Es la **Etapa 1–2 parcial** del proyecto:
validación de variante, lectura de jugadores y edición segura de nombres, HairSlot y FaceSlot.

## Uso
    python -m we2010ps3 info  EDIT.BIN
    python -m we2010ps3 list  EDIT.BIN --search abe
    python -m we2010ps3 show  EDIT.BIN 72
    python -m we2010ps3 edit  EDIT.BIN 72 --name-latin "ABE Yuki" --hair-index 700 --out EDIT_nuevo.BIN

`edit` escribe siempre en un archivo nuevo (`--out`), crea una copia de seguridad con marca de
tiempo junto al original, recalcula tamaño y CRC32, reabre el resultado y comprueba que solo
cambiaron los campos pedidos y el CRC. Si `--out` existe o es el original, se niega.

## Pruebas
    python -m unittest discover -s tests -t . -v
Las pruebas con el BIN real usan `WE2010_SAMPLE_BIN` (por defecto `/mnt/user-data/uploads/DATA_166Duplicado.BIN`)
y se omiten si no existe; nunca escriben sobre él (trabajan sobre copias temporales).

## Qué está validado
- Cabecera 0xFC; tamaño en 0x04 = longitud − 32; CRC32 IEEE en 0x08 (big-endian, con esos 4 bytes a cero).
- Tabla desde 0xFC, registros de 220 bytes, ID de 32 bits big-endian, IDs estrictamente crecientes, termina en ID 0.
  La cantidad se detecta (6.743 en la muestra), no se fija.
- Nombres UTF-8 terminados en NUL: japonés +4 (46 B), latino +50 (46 B), camiseta +96 (16 B, máx. 15 de texto).
- HairSlot +164 / FaceSlot +166: 16 bits big-endian, índice = slot >> 5, los 5 bits bajos se conservan al editar.

## Solo lectura / pendiente (se conservan los bytes originales)
- Estadísticas (118–143), edad (218), altura, peso, nacionalidad, pie, botas, piel, bytes 163 y 215: se muestran **crudos**.
  Las reglas de la DLL de PC no se cumplen en PS3 (ver `auditoria/Informe_bytes_163_215.md` y `Informe_modificaciones.md`).
- Barba y bigote: no implementados.
- Bloques finales de 30×140 bytes: no se pudieron verificar en la muestra (la zona final está en cero); el módulo nunca escribe fuera de la tabla de jugadores.
- Lista de modelos de `Faces.txt`: no disponible aquí; `set_hair_index/set_face_index` aceptan un conjunto `allowed` para validarla.


## Índice maestro de Player10

- [Índice maestro de investigación Player10](research/players/PLAYER10_INVESTIGATION_INDEX.md): estado consolidado, fuentes canónicas, correcciones que no deben repetirse, pendientes y protocolo anti-círculos.

## Archivo de continuidad de la investigación

Se incorporó el respaldo íntegro de los 13 documentos de la conversación anterior, junto con un índice técnico que distingue resultados históricos, variantes de BIN y pendientes:

- [Archivo de la conversación anterior y traspaso técnico](research/chat_archive/2026-12/README.md)

Los textos originales se conservan individualmente en el mismo directorio. Los enlaces sandbox mencionados dentro de esos textos son históricos y no garantizan que los binarios sigan disponibles.

## Auditoría de selecciones asiáticas y clásicas

- [Auditoría de selecciones asiáticas y clásicas](research/selecciones/AUDITORIA_SELECCIONES_ASIA_CLASICAS.md): IDs, alias PS3, seis coincidencias asiáticas exactas, discrepancias de dorsales, identificaciones clásicas corroboradas y pendientes.


## Puente con PRO EVO Editing Studio 2010

- [Estado técnico del puente Option File PC ↔ EDIT.BIN PS3](OPTION_FILE_BRIDGE_STATUS.md): conversión por ID, campos permitidos, pruebas sintéticas y validaciones pendientes.
- [Revisión crítica de codificación Aoki PS3 ↔ Player10 PC](docs/AOKI_FIELD_ENCODING_REASSESSMENT.md): corrige hipótesis preliminares sobre edad, altura, peso, estadísticas y nacionalidad; distingue DLL PC de formato PS3.

## Auditoría de la tabla completa de jugadores Aoki

- [Comparación de BIN y corrección del recuento a 6.743 jugadores](PLAYER10_AOKI_6743_BIN_COMPARISON.md): confirma los 6.743 registros físicos de 220 bytes en ambos BIN, identifica los 65 registros omitidos por el CSV histórico y documenta la comparación binaria.
- [Registros adicionales Aoki (65)](Players_AOKI_EXTRA_65.csv): exportación suplementaria de los registros 6.678–6.742, con el mismo esquema de columnas de `Players_AOKI.csv`.

- [CSV completo de jugadores Aoki (6.743)](Players_AOKI_FULL_6743.csv): tabla consolidada con los 65 registros que faltaban en el CSV histórico.
- [Cruce de los 65 registros adicionales con plantillas](Players_AOKI_EXTRA_65_ROSTER_MAP.csv): 63 coincidencias con 24 equipos y dos jugadores aún sin puesto en las 46 plantillas.
- [Índice completo de IDs Aoki](IDPlayers_AOKI_FULL.ini): 6.743 entradas en orden creciente, derivadas de la tabla física completa.
- [Documentación de la base Aoki](AOKI_PLAYERS_DATABASE.md): estado actualizado de CSV e índices completos e históricos.
- [Cruce de los 65 jugadores adicionales con Fakes.ini](Players_AOKI_EXTRA_65_FAKESINI_MAP.csv): 61 equivalencias candidatas exactas por equipo y número; cuatro casos permanecen sin resolver.
- [Validación del campo number_byte_candidate contra Fakes.ini](WE2010_FAKESINI_NUMBER_CROSSCHECK.csv): 894/1.058 puestos coinciden con una clave numérica de equipo; 115 son puestos Master League Hide con candidato 0 y 49 usan valores 24+ no presentes como claves.


## Auditoría de recursos internos de PRO EVO Editing Studio 2010

- [Auditoría de inicialización de NUDAge y campo Age](docs/PLAYER10_NUDAGE_INITIALIZATION_AUDIT.md): flujo de datos, fórmula de la DLL PC, límites aún desconocidos y localización del recurso .NET del formulario principal.
- [Extractor de recursos .NET para Windows PowerShell](tools/Inspect-DotNetResources.ps1): inspección de solo lectura del recurso `PROEVOEditeur2010.Editeur.resources`, con inventario de claves y candidatos `NUDAge/Age/Minimum/Maximum`.

## Auditoría integral y continuidad (2026-12-15)

- [Auditoría integral del proyecto](AUDITORIA_INTEGRAL_2026-12-15.md): consolida formato Player10, Aoki, apariencia, traducción, puente Option File, prototipo C# y Master League; registra contradicciones y límites de evidencia.
- [Roadmap priorizado](research/ROADMAP_PRIORIDADES_2026-12-15.md): pruebas concretas y criterios de cierre.
- [Registro de decisiones y correcciones](research/PROJECT_DECISIONS_2026-12-15.md): hipótesis retiradas, reglas vigentes y artefactos obsoletos.
- [Money Editor multimoneda](tools/WE2010_PS3_Money_Editor.py) y [su informe técnico](research/money_editor/WE2010_PS3_MONEY_EDITOR_RESEARCH.md): copiados desde `main` a esta rama para mantener reunida la línea Master League.

## Advertencia sobre el traductor histórico

`WE2010_Latinizar.py` no debe utilizarse: asumía un número fijo de 6.678 jugadores y una longitud de 46 bytes para el campo de camiseta +96, cuyo tamaño es 16 bytes. Consultar la auditoría integral y utilizar únicamente herramientas que validen variante, CRC y límites de campo.

