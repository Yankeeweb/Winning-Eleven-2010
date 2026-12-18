# Registro de decisiones y correcciones — 2026-12-15

## Decisiones vigentes

1. La identidad de jugadores se correlaciona por ID, nunca por posición ni por nombre aproximado.
2. El registro Player10 PS3 mide 220 bytes.
3. La longitud del campo de camiseta +96 es 16 bytes; no reutilizar el tamaño de 46 bytes de los campos +4/+50.
4. HairSlot/FaceSlot PS3 son palabras big-endian; índice principal raw >> 5; preservar los cinco bits bajos.
5. El puente puede presentar edad y nacionalidad transformadas en el Option File temporal, pero no exporta esos bytes.
6. Estadísticas, altura, peso y apariencia no resuelta permanecen sin conversión/escritura.
7. La exportación del puente parte del BIN PS3 original y aplica solo los campos permitidos.
8. Money Editor trabaja sobre DATA.BIN extraído y guarda una copia nueva; no opera sobre el contenedor PS3 completo.
9. Las ramas Python bridge y C# cross-version se mantienen separadas.
10. Los BIN, EXE, DLL, saves e ISO originales no se sobrescriben.

## Hipótesis retiradas

- Edad PS3 como raw + 15 directamente: solo es el getter de la DLL PC; no es contrato PS3.
- Altura PS3 = raw >> 2: retirada.
- Peso PS3 = raw >> 1: retirada.
- Estadísticas PS3 = raw >> 1 global: retirada.
- Nacionalidad como simple swap16 sin validar: retirada.
- low5 de HairSlot/FaceSlot como flags de enlace: no respaldado.
- SkinColor getter/setter como campo simétrico: falso en la DLL inspeccionada (lee +212, escribe +208).

## Hipótesis aún activas

- Edad PS3: raw +218 >> 3, y el getter PC añade 15. Evidencia estadística fuerte en 13.421 registros, pero requiere par diferencial o prueba in-game.
- Nacionalidad: palabra PS3 +216 big-endian dividida por 8 para la vista PC. El puente obtiene nombres para 6.693/6.743; aún requiere prueba de motor.
- Campo numérico previo al ID de equipo como número de camiseta: correlación alta, pero no universal.

## Correcciones de conteos

- El CSV histórico Players_AOKI.csv contiene 6.678 filas; la consolidación posterior agrega 65 registros para 6.743.
- Los informes históricos de variantes tienen recuentos incompatibles para BLJM60224EEDIT.BIN. El índice maestro actualizado usa 6.743; PLAYER10_CROSS_VERSION_OPAQUE_BYTES_AUDIT.md conserva un recuento anterior y debe revisarse contra hashes antes de citarlo.
- HasLinkedHair=true: el conteo válido por la reconstrucción de IL es 4; el antiguo 4.026 queda descartado.
- Coincidencias Fakes.ini iniciales (175/25/903) y mapeo posterior por plantilla (61 equivalencias candidatas de los 65 extras) corresponden a fases/métodos distintos; no mezclarlos como si fueran una sola métrica.

## Scripts/artefactos obsoletos o no verificados

- WE2010_Latinizar.py: obsoleto e inseguro por tamaño fijo de tabla y longitud incorrecta de camiseta.
- DATA_166Duplicado_ES.BIN / DATA_TRADUCIDO_6743_CORREGIDO.BIN: enlaces históricos no verificables en este corte; no afirmar que están disponibles.
- Money ML 2010 Tool PC: referencia, no editor PS3.
- Los enlaces sandbox de transcripciones son históricos y no prueban que el archivo siga disponible.
