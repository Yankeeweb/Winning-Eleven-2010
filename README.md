# Winning-Eleven-2010
PS3 Editing

## Auditorías técnicas principales

- [Comparación binaria Aoki vs DATA](BIN_VARIANT_COMPARISON_AOKI_DATA.md): los 6.678 registros Player10 son idénticos; documenta las diferencias en planteles y catálogo de equipos.
- [Distribución de HairSlot y FaceSlot Aoki](PLAYER10_SLOT_DISTRIBUTION_AOKI.md): estadísticas de los 6.678 registros y correlación de FaceSlot con Faces.txt.
- [Reconstrucción de FaceMode y enlaces de apariencia](PLAYER10_FACEMODE_RECONSTRUCTION.md).
- [Formato del registro Player10](PLAYER10_RECORD_FORMAT.md).
- [Auditoría CRC32 de EDIT.BIN](PLAYER10_EDIT_BIN_CRC_AUDIT.md).
- [Auditoría de equipos y planteles](WE2010_EQUIPOS_PLANTELES_AUDIT.md).

## Auditorías de Player10

- [Auditoría general de getters y setters](PLAYER10_ACCESSORS_AUDIT.md).
- [Atributos secundarios, posiciones y habilidades (offsets 116–159)](PLAYER10_SECONDARY_ATTRIBUTES_SKILLS_AUDIT.md).
- [Distribución empírica de atributos secundarios y apariencia Aoki](PLAYER10_AOKI_SECONDARY_FIELDS_DISTRIBUTION.md).
- [Apariencia, accesorios y equipamiento (offsets 161–213)](PLAYER10_APPEARANCE_ACCESSORIES_AUDIT.md).
- [Auditoría de modos de apariencia](PLAYER10_APPEARANCE_MODE_AUDIT.md).
- [Reconstrucción de FaceMode](PLAYER10_FACEMODE_RECONSTRUCTION.md).
- [Bytes opacos y offsets sin propiedad identificada](PLAYER10_UNMAPPED_BYTES_AUDIT.md).
- [Consistencia entre getters y setters de Player10](PLAYER10_GETTER_SETTER_CONSISTENCY_AUDIT.md).
- [Registro cronológico de investigación Player10](PLAYER10_RESEARCH_LOG.md).
- [Reconstrucción del selector Boot 204–205](PLAYER10_BOOT_SELECTOR_RECONSTRUCTION.md): fórmula exacta del getter/setter, distribución de 6.678 registros y validación round-trip de 213.696 casos.
- [Cruce del selector Boot con Boots.ini](PLAYER10_BOOT_LABELS_CROSSCHECK.md): 25 etiquetas para un selector de 32 valores; equivalencias aún provisionales.
- [Revisión técnica de la rama WE2010PS3](WE2010PS3_CODE_REVIEW.md): hallazgos, correcciones del mapper y límites de la primera herramienta C#.
- [Catálogo de API de jugadores PES2008Lib](PES2008_PLAYER_API_CATALOG.md): 268 miembros documentados del modelo Player, con estadísticas, habilidades, apariencia, accesorios y movimiento; sin offsets confirmados.
- [Revisión del traductor DATA BIN](DATA_BIN_TRANSLATOR_REVIEW.md): validación de cabecera, CRC original/salida y estado de GitHub Actions.
- [Script seguro de traducción DATA BIN](tools/traducir_DATA_BIN.py): valida tamaño y CRC de origen, traduce nombres en un archivo nuevo y recalcula CRC.
- [Código de la herramienta WE2010PS3](https://github.com/Yankeeweb/Winning-Eleven-2010/tree/dev/we2010ps3/WE2010PS3): rama de desarrollo con lector C# de solo lectura y mapper experimental.
