# Puente Option File PC ↔ EDIT.BIN PS3 — estado técnico

**Rama de trabajo:** `fix/option-file-id-mapping`  
**Base:** `main`  
**Alcance:** corrección del emparejamiento de jugadores y pruebas sintéticas del puente `aoki_pc_bridge.py`. La prueba real registrada aquí utiliza el BIN **vanilla**, no la variante Aoki.

## 1. Corrección aplicada

La implementación anterior recorría PS3 y PC usando el mismo índice de registro. Esa suposición no es válida: el informe `DB_ROUTE_HALLAZGOS.md` registra ID 41 como primer jugador PC y ID 72 como primer jugador PS3. También documenta que los IDs PS3 existen en el archivo PC, pero no que compartan el orden.

El puente ahora construye un índice `ID → offset absoluto` para las ranuras PC y busca cada jugador PS3 por ID:

- PS3: tabla desde `0xFC`, ID big-endian.
- PC: primer registro vacío en el offset absoluto 416; primera ranura real en 636; ID little-endian.
- Se inspeccionan hasta 8.159 ranuras PC.
- Los registros PC sin ID (ID 0) se omiten.
- Los IDs duplicados en PC producen un error.
- Si falta en PC un ID del BIN PS3, la conversión se detiene; no se usa una coincidencia posicional como alternativa.

La exportación inversa también crea el índice PC por ID. Si el editor cambia un ID, el ID original deja de estar disponible y la exportación se rechaza con un error de correlación, en lugar de aplicar cambios a otro jugador.

## 2. Conversión conservadora

### PS3 → PC

- Comprueba el EDIT.BIN PS3, el tamaño exacto requerido por el Option File y el CRC de la plantilla.
- Conserva el orden y las ranuras de la plantilla PC.
- Reemplaza únicamente la ranura correspondiente a cada ID PS3.
- Convierte el ID de 32 bits y las palabras de 16 bits de CallName (+112), HairSlot (+164) y FaceSlot (+166) al orden que lee la DLL de PC.
- Copia los demás bytes del registro sin reinterpretarlos.
- Recalcula el CRC del cuerpo PC y vuelve a validar el resultado.

Los nombres (+4, +50 y +96) se conservan byte a byte.

### PC → PS3

Solo se exportan:

- Los bytes de nombres `+4..+111`.
- HairSlot `+164..+165`.
- FaceSlot `+166..+167`.

Los nombres se copian byte a byte. Cada slot modificado se convierte individualmente a big-endian. Un slot que no cambió permanece intacto desde el registro PS3 original; no se copia accidentalmente su versión little-endian.

Los cambios en otros campos se informan como ignorados y no se escriben en PS3. El CRC PS3 se recalcula solo si hubo cambios exportables.

## 3. Pruebas agregadas

Archivo: `test_aoki_pc_bridge.py`.

Casos cubiertos por las pruebas sintéticas:

1. PS3 ordena IDs 72, 80, 135; PC usa otro orden e incluye un jugador adicional (ID 41).
2. PS3 → PC ubica los registros por ID y conserva el jugador exclusivo de PC.
3. Una conversión de ida y vuelta sin ediciones reproduce el BIN PS3 byte a byte.
4. La exportación de un nombre modificado encuentra el jugador correcto aunque las posiciones difieran.
5. Modificar solo HairSlot conserva FaceSlot big-endian.
6. Modificar solo FaceSlot conserva HairSlot big-endian.
7. Cambiar un ID de jugador en PC provoca rechazo por ID faltante.
8. Un ID duplicado en PC provoca rechazo.
9. Una plantilla sin uno de los IDs PS3 provoca rechazo.

Se agregó el workflow `.github/workflows/option-file-bridge.yml` para ejecutar estas pruebas con Python 3.12 y comprobar que el CLI arranca.

**Pruebas sintéticas:** GitHub Actions ejecutó correctamente las 8 pruebas y el chequeo del CLI en Python 3.12 (run `49175328186`). Resultado: `8 tests`, `OK`.

**Prueba con archivos reales — BIN vanilla:** GitHub Actions ejecutó `python aoki_pc_bridge.py check --ps3 BLJM60176EEDIT.BIN --template PES2010_EDIT.bin` (run `49175389867`, commit `59a6260`). Resultado registrado en el log: `BIN válido: 6678 jugadores. Conversión de ida y vuelta idéntica byte a byte: sí`. El archivo `BLJM60176EEDIT.BIN` probado es de la versión vanilla, no de Aoki. La rutina construyó el Option File temporal en memoria, validó tamaño/CRC y exportó de vuelta sin escribir ningún archivo. Esto confirma la correlación por ID y la conversión no-op únicamente para esta pareja de archivos vanilla; no valida la base Aoki ni confirma todavía que el editor gráfico abra o guarde correctamente el archivo.

## 4. Límites que siguen vigentes

- La ruta está limitada al BIN PS3 de 5.259.784 bytes que, con el prefijo PC de 384 bytes, alcanza los 5.260.168 bytes exigidos por el editor.
- La variante `DATA_166Duplicado.BIN` de 5.632.584 bytes sigue fuera de esta ruta.
- Las estadísticas, altura, peso, edad, nacionalidad, apariencia distinta de HairSlot/FaceSlot y demás bytes no se convierten ni se exportan.
- No se ha demostrado que el editor abra, interprete y guarde correctamente un archivo generado por este puente.
- No se ha probado el resultado dentro del juego PS3.
- Las pruebas sintéticas no sustituyen la prueba con `BLJM60176EEDIT.BIN` y `PES2010_EDIT.bin` reales.

## 5. Próxima validación manual

1. Generar una copia local para abrirla en el editor (esta prueba sigue siendo con el BIN vanilla):
   `python aoki_pc_bridge.py to-pc --ps3 BLJM60176EEDIT.BIN --template PES2010_EDIT.bin --out vanilla_para_editor.bin`
2. Abrir `aoki_para_editor.bin` con PRO EVO Editing Studio 2010 y comprobar que carga los jugadores sin errores. No guardar encima de la plantilla original.
3. Guardar una copia con otro nombre desde el editor.
4. Probar la exportación inversa:
   `python aoki_pc_bridge.py from-pc --ps3 BLJM60176EEDIT.BIN --pc vanilla_editado.bin --out BLJM60176EEDIT_nuevo.BIN`
5. Inspeccionar el informe de cambios y comprobar que solo se hayan aplicado nombres, HairSlot, FaceSlot y CRC. Después, probar el BIN resultante en PS3 con una copia de seguridad.
