# Player10: auditoría de barba y bigote — recursos frente a datos del jugador

## Objetivo

Determinar si la evidencia disponible permite asignar un campo del registro PS3 de 220 bytes a barba/bigote, o si únicamente identifica recursos gráficos de la interfaz de edición.

## 1. Evidencia directa del mapa AFS

En `Map_AFS_PES2010.txt`, dentro del bloque `dt06.img`, aparecen estas entradas consecutivas:

| ID | Descripción del mapa |
|---:|---|
| 36 | Edit menu-Hair previews |
| 37 | Edit menu-Hair previews |
| 38 | Edit menu-Hair previews |
| 39 | Edit menu-Facial hair previews |

La descripción literal de la entrada 39 la clasifica como **previsualizaciones de vello facial del menú Edit**. El mapa no la describe como tabla de asignaciones de jugadores, modelo facial en tiempo real ni campo de Player10.

En el mismo bloque aparece también `96: Edit menu-Face guide`. Esto confirma que el mapa distingue recursos gráficos de ayuda/previsualización del menú de edición. No se encontró en el mapa otra entrada descrita explícitamente como barba/bigote de jugadores.

**Conclusión limitada:** hay un recurso gráfico identificado como previsualización de vello facial en `dt06.img`; su existencia no demuestra por sí sola que el registro de 220 bytes contenga un selector de barba ni permite deducir su offset.

## 2. Evidencia de la clase Player10 de PES2010

La auditoría disponible de `PES2010Lib.Player10` revisa 315 métodos y no encuentra identificadores `Beard`, `Mustache`, `Moustache` o `FacialHair`.

La clase sí expone campos de apariencia como `HairSlot`, `FaceSlot`, `FaceMode`, `SkinTexture` y `SkinColor`, pero no un getter/setter facial de barba con nombre reconocible.

Esto solo establece un límite de la API examinada. No excluye que el juego almacene el dato en un campo sin nombre, en otra estructura o directamente en recursos/modelos.

## 3. Referencia comparativa PES2008 — no transferible

`PES2008Lib.xml` documenta `PESLib.Player.AppearanceClass.BeardClass` y tres propiedades:

- `BeardType`: tipo de barba.
- `RGB`: color de barba como objeto Color RGB.
- `NumericRGB`: color de barba como entero.

Esta documentación acredita que otra biblioteca/edición modelaba la barba como tipo y color. No contiene offsets del registro PS3 WE2010, fórmulas de serialización ni equivalencias de recursos. Por lo tanto, no se deben trasladar nombres de propiedades ni posiciones de memoria de PES2008 a Player10.

## 4. Bytes opacos que podrían merecer una prueba, pero no una asignación

Los offsets 206–211 del registro de 220 bytes siguen sin getters nombrados en Player10. La auditoría estadística muestra que todos son no uniformes en los 6.678 registros Aoki y la comparación entre dos EDITs encontró variaciones en esos bytes para decenas de jugadores.

Eso los convierte en candidatos razonables para una prueba diferencial, pero **no hay evidencia que identifique ninguno como BeardType, color de barba o bigote**. La independencia observada entre bytes 208 y 212 también impide tratar 208 como una copia de SkinColor.

No se debe editar ni renombrar esos offsets por analogía con PES2008.

## 5. Estado de las conclusiones

| Proposición | Estado | Base |
|---|---|---|
| Existe un recurso de previsualización de vello facial en dt06.img | Confirmado por descripción del mapa | Map_AFS_PES2010.txt, dt06.img ID 39 |
| Player10 de PES2010 expone un getter Beard/Mustache con ese nombre | No encontrado en los 315 métodos revisados | Player10_il.txt / auditoría de accesores |
| PES2008 modela barba como tipo y color | Documentado | PES2008Lib.xml |
| Un byte concreto de 206–211 es el selector de barba | Desconocido | Sin correlación diferencial controlada |
| El recurso dt06.img ID 39 es el modelo usado por el jugador en partido | No demostrado | El mapa lo llama preview del menú |
| El registro PS3 de 220 bytes contiene necesariamente un campo de barba | No demostrado | No hay prueba de serialización |

## 6. Prueba que resolvería la cuestión

La prueba de mayor valor es un cambio controlado desde el editor de la misma edición PS3:

1. Respaldar el EDIT.BIN original y seleccionar un jugador de prueba.
2. Cambiar únicamente el tipo de barba/vello facial en el editor, sin tocar cabello, rostro, piel ni accesorios.
3. Guardar como un segundo archivo, sin sobrescribir el original.
4. Localizar el mismo jugador por ID y comparar los 220 bytes completos.
5. Repetir el cambio con un segundo tipo y, si la interfaz lo permite, cambiar únicamente el color.
6. Correlacionar los bytes modificados con los recursos de dt06.img y comprobar el resultado visual en el juego.

Si la interfaz solo ofrece previews y no una selección asignable al jugador, esa ruta no podrá aislar un campo de Player10. En ese caso se necesitará un par de EDITs generado por una operación independiente o una inspección de los recursos/modelos de jugador.

## Fuentes internas

- `Map_AFS_PES2010.txt` — bloque dt06.img, IDs 36–39 y 96.
- `PLAYER10_ACCESSORS_AUDIT.md` y `Player10_il.txt` — métodos de Player10.
- `PLAYER10_UNMAPPED_BYTES_AUDIT.md` — offsets opacos.
- `research/players/PLAYER10_CROSS_VERSION_OPAQUE_BYTES_AUDIT.md` — variación de bytes 206–211 entre EDITs.
- `PES2008Lib.xml` — documentación de BeardClass.

## Política

Mantener 206–211 como datos opacos. No implementar todavía campos BeardType/BeardColor en el decodificador PS3. Separar siempre recurso de preview, interfaz de edición, dato serializado y apariencia renderizada.
