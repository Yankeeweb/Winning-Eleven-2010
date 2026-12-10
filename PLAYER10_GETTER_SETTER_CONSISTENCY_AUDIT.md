# Player10: auditoría de consistencia entre getters y setters

## Alcance

Se compararon los métodos `get_*` y `set_*` de la clase `PES2010Lib.Player10` a partir de `Player10_il.txt` (315 métodos). La comparación busca detectar casos en que el getter lee un offset y el setter escribe en otro.

Resultado del inventario:

- 156 métodos setter.
- 155 setters tienen un getter homónimo.
- En 154 de esos getters se pudo recuperar un primer offset de lectura directo.
- En 136 setters se pudo recuperar un offset de destino directo mediante el patrón IL usado por el setter.
- 19 pares no expusieron un destino simple mediante la heurística automática; se revisaron manualmente sus cuerpos IL.
- Se encontraron cuatro diferencias entre el primer offset de lectura del getter y el primer destino identificado del setter.

Esta es una auditoría estática preliminar: una diferencia no es automáticamente un bug si la propiedad usa varios bytes.

## 1. Diferencias encontradas

| Propiedad | Primer offset leído por getter | Primer destino detectado en setter | Interpretación |
|---|---:|---:|---|
| FavouredSide | 116 | 145 | Campo compuesto: el getter consulta ambos; el setter actualiza el componente de byte 145 y usa byte 116 para orientar Left/Right |
| FaceMode | 163 | 215 | Campo compuesto: getter/setter trabajan con bytes 163 y 215 |
| Boot | 204 | 205 | Campo compuesto: getter/setter trabajan con bytes 204 y 205 |
| **SkinColor** | **212** | **208** | **Desajuste sospechoso: el getter lee 212, pero el setter almacena en 208** |

Las tres primeras diferencias corresponden a propiedades que usan más de un byte y no deben clasificarse como errores por comparar únicamente el primer acceso.

## 2. SkinColor: única discrepancia simple detectada

El método `get_SkinColor`:

1. Lee `playerData[212]`.
2. Calcula `floor(byte / 32) + 1`.

El método `set_SkinColor`:

1. Lee el valor anterior de `playerData[212]`.
2. Calcula el nuevo componente de 32 unidades.
3. Ejecuta la escritura con destino `playerData[208]`.

La instrucción IL de destino es `ldc.i4 208`; la operación termina en `stelem.i1`. No hay una escritura posterior a 212 dentro de ese setter.

**Conclusión:** el setter no es simétrico con el getter. Puede alterar byte 208 y dejar sin cambios el byte que el getter utiliza. Esto se documenta como un probable error de offset de la DLL, no como una corrección ya probada del formato PS3.

## 3. Implicaciones para la herramienta PS3

- No copiar automáticamente todos los setters de la DLL.
- Para cada propiedad, comparar el offset de lectura, todos los offsets de escritura y los campos compartidos.
- No corregir el setter SkinColor a 212 sin validar el formato binario y una prueba controlada.
- Mantener byte 208 y byte 212 intactos en herramientas de escritura hasta resolver el caso.
- Completar manualmente los 19 pares en los que el índice de escritura se resuelve mediante variables locales o rutas compuestas.

## Estado

- Diferencia SkinColor 212 → 208: **confirmada en el IL**.
- FavouredSide, FaceMode y Boot: **propiedades compuestas; diferencias esperadas**.
- Resto de los pares: **sin otra discrepancia simple detectada en la parte resuelta**.
- Revisión manual de los 19 pares no resueltos por la heurística: **completada; no se detectó otro desajuste simple**.
- Comportamiento en la aplicación original y en el juego PS3: **pendiente de prueba**.

## Fuentes

- `Player10_il.txt` — IL de Player10.
- `PLAYER10_APPEARANCE_ACCESSORIES_AUDIT.md` — campos de apariencia y SkinColor.
- `PLAYER10_UNMAPPED_BYTES_AUDIT.md` — distribución de bytes opacos, incluido 208.


## 4. Revisión manual de los 19 pares restantes

Los 19 setters que no exponían el destino con el patrón automático fueron revisados por su IL:

- `PlayedID` y `CallName`: usan `BlockCopy` con los segmentos correspondientes del registro.
- `Spacing`, `Age`, `GrowthType`, `Reputation` y `Offset115`: escriben sus offsets directos.
- `HasLinkedHair` y `HasLinkedFace`: actualizan campos privados de la instancia, no bytes del registro; sus getters públicos calculan el resultado desde los bytes de apariencia.
- `Activation` y `ActivationDefault`: escriben los bytes 163 y 215, respectivamente.
- `B147`, `B151`, `B152`, `B153`, `B154`, `B155`, `B156` y `B157`: son accesores crudos de sus offsets homónimos.

No apareció una segunda discrepancia simple de lectura/escritura en esos 19 métodos. Las propiedades compuestas FavouredSide, FaceMode y Boot siguen clasificadas como diferencias esperadas porque leen y actualizan más de un byte.
