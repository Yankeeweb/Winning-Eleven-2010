# Registro de investigación Player10 — 2026-12-10

Este archivo registra los avances incorporados durante la sesión para que la investigación pueda continuar desde el último estado verificado.

## 2026-12-10 — ampliación del mapa binario y auditoría de la DLL

### Documentos nuevos

- [Atributos secundarios, posiciones y habilidades (offsets 116–159)](PLAYER10_SECONDARY_ATTRIBUTES_SKILLS_AUDIT.md).
- [Apariencia, accesorios y equipamiento (offsets 161–213)](PLAYER10_APPEARANCE_ACCESSORIES_AUDIT.md).
- [Distribución empírica de atributos secundarios y apariencia en Aoki](PLAYER10_AOKI_SECONDARY_FIELDS_DISTRIBUTION.md).
- [Bytes opacos y offsets sin propiedad identificada](PLAYER10_UNMAPPED_BYTES_AUDIT.md).
- [Consistencia entre getters y setters](PLAYER10_GETTER_SETTER_CONSISTENCY_AUDIT.md).

### Campos identificados en IL

- Offset 116: StrongerFoot, PenaltyKickStyle y FreeKickStyle; FavouredSide combina los bytes 116 y 145.
- Offset 117: Registered, DribblingStyle y DropKickStyle.
- Offsets 118–143: 26 estadísticas y getters booleanos de rol/habilidad que consultan los mismos bytes con el umbral raw > 99.
- Offsets 144–145: Injury, WeakFootFreq, ConditionFitness, WeakFootAcc y FavouredSide.
- Offset 146: ocho componentes booleanos.
- Offsets 147–148: GoalCelebration1/2, S21 y LongThrow.
- Offset 149: Reputation, FlipFlap y Cruyff_Turn.
- Offsets 150–157: GrowthType, CR7 y otras habilidades/grupos P/C.
- Offset 161: Weight y Untucked_shirt comparten byte.
- Offset 172: Undershorts y UniformSleeves comparten byte.
- Offsets 168–200: banderas de guantes, muñequeras y pulseras, con colores en bytes separados.
- Offsets 201 y 212: SkinTexture y SkinColor como índices 1–8.
- Offsets 204–205: Boot es un selector compuesto aún no completamente descifrado.

### Validación empírica de los 6.678 registros Aoki

- Se midieron frecuencias de los campos 144–159, 161, 163, 168–201 y 212–213.
- Offsets 158–159: cero en los 6.678 registros, sin demostrar que sean reservados en otras variantes.
- Offset 162: 82 valores distintos.
- Offsets 202–203 y 206–211: distribuciones no uniformes; semántica pendiente.
- Offset 214: no uniforme; offset 215 mantiene su lógica ActivationDefault.
- Offset 219: cero en los 6.678 registros.
- Se identificaron 13 registros con byte 148 en 72–127, rango peligroso para `set_LongThrow(false)`.

### Errores y asimetrías de la DLL detectados

1. **SkinColor:** `get_SkinColor` lee byte 212, pero `set_SkinColor` escribe byte 208. No usar ese setter como referencia de escritura.
2. **CR7:** el getter usa raw/64 > 0; el setter resta 64 al desactivar. En 1.188 registros con byte 151 >=128, una resta no basta para que el getter devuelva false.
3. **FlipFlap:** misma asimetría de umbral y resta de 64. En 830 registros con byte 149 >=128, una resta no basta para desactivarlo.
4. **LongThrow:** 13 registros tienen byte 148 en 72–127; el setter resta 128 y puede producir underflow.
5. **C01_Att:** getter agregado sobre los componentes 4, 2 y 1; setter modifica solo el componente 4.

### Corrección de HasLinkedHair

Se revisó el método IL completo hasta el retorno final `ldloc.2; ret`. El local de fallback está inicializado a cero; no devuelve byte 215 como booleano.

Recuento final en Aoki:
- true: 4
- false explícito: 1.316
- false por fallback: 5.358
- false total: 6.674

Los informes que llegaron a indicar 4.026 true quedaron corregidos y esa interpretación se descarta.

### Corrección de set_FaceMode

Se corrigieron las condiciones documentadas:
- Special solo transforma cuando F=true; +80 si H=true y +16 si H=false.
- Scan usa +32 cuando F=true y H=false; en las demás combinaciones usa +96.

### Auditoría getter/setter

Se revisaron 155 pares homónimos. Las diferencias iniciales FavouredSide, FaceMode y Boot corresponden a propiedades compuestas que usan varios bytes. SkinColor 212 → 208 es la única discrepancia simple detectada. Los 19 pares que no resolvía la heurística automática se inspeccionaron manualmente y no revelaron otro desajuste simple.

## Próximo punto de continuación

1. Comparar los bytes opacos y los casos especiales en las otras variantes EDIT del repositorio.
2. Investigar la intención del setter SkinColor y el byte 208.
3. Completar la tabla semántica de Boot 204–205.
4. Validar las reglas de getters/setters contra el ejecutable/editor y, cuando sea posible, con pruebas visuales en el juego.
5. Después construir un decodificador de solo lectura para los registros, sin modificar los BIN originales.

**Regla permanente:** mantener separados los datos observados en BIN/CSV, el comportamiento de la DLL, las inferencias y las validaciones en juego. No promover una hipótesis a confirmación sin evidencia.
