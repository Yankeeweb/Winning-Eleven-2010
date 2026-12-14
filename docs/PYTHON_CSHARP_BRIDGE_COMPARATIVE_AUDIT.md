# Auditoría comparativa: puente Python y mapper C#

**Fecha:** 2026-12-13  
**Ramas:** `fix/option-file-id-mapping` (Python) y `dev/we2010ps3` (C#)  
**Método:** inspección estática de código y documentación versionados. No se modificaron fuentes ni archivos de juego; no se ejecutó compilación ni prueba en PS3.

## 1. Conclusión ejecutiva

Los dos componentes no implementan la misma operación y no son sustitutos directos:

- `aoki_pc_bridge.py` convierte una tabla completa de registros PS3 de 220 bytes a un Option File de PC y exporta de vuelta un subconjunto conservador de cambios, correlacionando jugadores por ID.
- `PlayerTransferMapper.cs` aplica un perfil neutral de un juego de origen a un registro PS3 de 220 bytes ya existente y devuelve un arreglo nuevo en memoria. No lee fuentes WE/PES 2008/2009, no genera un EDIT.BIN completo y no escribe archivos.

La arquitectura C# puede servir como base para importación entre versiones, pero no debe usarse todavía para escribir estadísticas o datos físicos en registros PS3: las reglas implementadas proceden de accesores de la DLL de PC y su equivalencia semántica con el motor PS3 no está validada.

## 2. Comparación funcional

| Capacidad | Python bridge | C# mapper |
|---|---|---|
| Unidad de trabajo | EDIT.BIN y Option File completos | Registro individual de 220 bytes |
| Correspondencia | Índice por ID PS3/PC | Recibe el registro destino; no busca ni asigna ID |
| Conversión de contenedor | Sí, PS3 ↔ estructura PC | No |
| ID | Convierte endianess al preparar PC; preserva ID destino al exportar | Conserva los cuatro bytes del destino |
| Nombre japonés +4..+49 | Conserva; exporta cambios en el bloque de nombres | No lo modifica |
| Nombre latino +50..+95 | Copia y exporta | Importa desde `source.Name` |
| Nombre de camiseta +96..+111 | Copia y exporta | Importa desde `source.ShirtName` |
| CallName +112..+113 | Convierte endianess hacia PC, pero no lo exporta | No implementado |
| Estadísticas +118..+143 | No convierte; descarta cambios | Opt-in; aplica regla derivada de Player10 PC, pendiente de validar en PS3 |
| Altura/peso +160/+161 | No convierte; descarta cambios | Opt-in; aplica reglas de Player10 PC, pendientes de validar en PS3 |
| HairSlot/FaceSlot +164..+167 | Conversión endianess para PC y exportación de vuelta | Conserva apariencia; no los importa |
| Nacionalidad +216..+217 | No convierte ni exporta | No implementada; la opción activa lanza NotSupportedException |
| Apariencia restante | Conserva bytes originales | Conserva; importación bloqueada |
| Escritura de archivo completo | Sí, con salida nueva y CRC | No |
| Adaptadores de origen | No aplica: usa BIN PS3 existente | Todavía no existen |
| Validación real registrada | Pruebas Python sintéticas y checks binarios en memoria para vanilla y Aoki | Solo pruebas sintéticas descritas; sin compilación/ejecución confirmada |

## 3. Hallazgos concretos en Python

Archivo: `aoki_pc_bridge.py`, blob `23e3e1a8ddaac802e9a3dcaea273536de32ecba8`.

### 3.1 Correlación y conservación

- Los registros PS3 se leen desde `0xFC`, con tamaño 220 bytes.
- Los IDs se interpretan big-endian en PS3 y little-endian en PC.
- El Option File se indexa por ID, no por posición.
- Si faltan IDs PS3 en la plantilla PC, se usan ranuras vacías o ranuras de jugadores PC que no existen en el BIN PS3.
- La exportación vuelve a correlacionar por ID y aborta si faltan IDs o hay duplicados.
- Al exportar, parte siempre del registro PS3 original. Los cambios no autorizados no contaminan otros campos.

### 3.2 Diferencia CallName

El puente incluye offset 112 en `SWAP16`, por lo que convierte esa palabra para que el editor PC la lea. Sin embargo, `EXPORTABLE` solo permite `(4,108)` y `(164,4)`. Por eso, cualquier cambio hecho en CallName por el editor se descarta al exportar. No es una corrupción silenciosa, pero sí una limitación funcional que debe quedar visible para quien use el puente.

### 3.3 Evidencia de validación

`OPTION_FILE_BRIDGE_STATUS.md` registra:
- 10 pruebas sintéticas Python en GitHub Actions.
- Ida y vuelta byte a byte para el BIN vanilla de 6.678 jugadores.
- Ida y vuelta byte a byte para `BLJM60224EEDIT.BIN` Aoki de 6.743 jugadores.
- Ida y vuelta byte a byte para `DATA_166Duplicado.BIN` de 6.743 jugadores.

Estas pruebas se realizan en memoria. La propia documentación aclara que aún falta abrir/guardar el archivo temporal en PRO EVO Editing Studio 2010 y probar el resultado en PS3. No equivalen a una validación gráfica ni in-game.

## 4. Hallazgos concretos en C#

Archivos revisados en `dev/we2010ps3`:
- `WE2010PS3/WE2010PS3Lib/PlayerTransferMapper.cs`
- `WE2010PS3/WE2010PS3Lib/PlayerTransferProfile.cs`
- `WE2010PS3/WE2010PS3Lib/PlayerRecord.cs`
- `WE2010PS3/WE2010PS3Tests/Program.cs`
- `WE2010PS3/docs/CROSS_VERSION_PLAYER_IMPORT.md`

### 4.1 Nombres

`ImportName` escribe `source.Name` en +50..+95 (nombre latino), no en +4..+49. `ImportShirtName` escribe +96..+111. El nombre japonés +4..+49 permanece como estaba en el registro destino. Esto es consistente con los offsets y los nombres de propiedades del código, pero el nombre `ImportName` puede inducir a pensar que importa todos los campos de nombre; la implementación solo importa el latino.

### 4.2 Campos físicos y estadísticas: riesgo de semántica no demostrada

- Estadísticas: el mapper escribe +118..+143 y preserva el marcador raw>99 del registro destino. Esta regla coincide con el setter de la DLL Player10 de PC, pero el índice físico del byte PS3 no demuestra que el motor PS3 interprete el valor igual.
- Altura: usa las ramas de la DLL PC (raw ≤57 → +148; raw >57 → +84) y exige mantener la misma rama del byte destino. No existe aún prueba in-game que valide esa escritura.
- Peso: preserva el bit alto interpretado por la DLL PC como `Untucked_shirt`. La interpretación del bit en el motor PS3 tampoco está validada por esta prueba.
- Nacionalidad: la opción activa provoca `NotSupportedException`; no se escribe.
- Apariencia: la opción activa también provoca `NotSupportedException`; HairSlot/FaceSlot y flags se conservan del destino.

La documentación de origen reconoce que las reglas de estadísticas y datos físicos provienen de Player10 PC y que la equivalencia con PS3 requiere validación. Por eso, estos bloques deben seguir desactivados por defecto.

### 4.3 Perfil neutral y adaptadores ausentes

`PlayerTransferProfile` contiene SourceGame, SourcePlayerId, Name, ShirtName, Nationality, PreferredFoot, 26 estadísticas y datos físicos opcionales. Pero el mapper no consume Nationality ni PreferredFoot y no hay lectores de origen implementados para WE/PES 2008/2009. El modelo define una interfaz conceptual, no una cadena de importación terminada.

### 4.4 Pruebas C#

El programa de pruebas cubre:
- ID big-endian y lectura de nombre latino.
- CRC32 IEEE conocido.
- Cabecera y lectura sintética de un registro.
- Conservación del ID, apariencia y buffer original.
- Opciones conservadoras por defecto.
- Preservación de marcador de estadística y bit alto del peso.
- Codificación de altura en ambas ramas.
- Rechazo de estadística neutral fuera de 0–99.

No cubre:
- Lectura de un EDIT.BIN Aoki real.
- Importación desde un archivo WE/PES 2008 o 2009 real.
- Comparación de jugadores entre ediciones.
- Codificación de nacionalidad, pie preferido o apariencia.
- Escritura/reapertura de un EDIT.BIN completo.
- Prueba visual en editor o en juego.

El proyecto apunta a .NET Framework 3.5. La documentación declara que no se ha ejecutado un compilador C#/.NET en la revisión que la escribió; esta auditoría tampoco ejecutó compilación o tests.

## 5. Decisión técnica

1. Mantener Python como puente de contenedor y herramienta de intercambio PC ↔ PS3. No duplicar esa responsabilidad en el mapper C#.
2. Mantener C# como prototipo separado de importación de perfiles entre juegos.
3. No activar importación de estadísticas, altura o peso hacia PS3 hasta conseguir una prueba diferencial o in-game que valide cada campo.
4. No implementar CallName export en Python sin resolver antes el contrato del campo; documentar que actualmente se descarta.
5. Añadir lectores por edición/plataforma antes de llamar al C# un importador funcional de WE/PES 2008/2009.
6. No fusionar las ramas: representan objetivos distintos y no hay motivo técnico para mezclarlas ahora.

## 6. Próximas pruebas de mayor valor

**Python / puente**
- Abrir una copia Aoki generada por `to-pc` en el editor y comprobar los 6.743 jugadores.
- Guardar con otro nombre y ejecutar `from-pc`.
- Verificar en diff que solo se aplican nombres, HairSlot, FaceSlot y CRC.
- Registrar explícitamente CallName como campo convertido solo para lectura, salvo que se diseñe y valide una exportación independiente.

**C# / transferencia**
- Crear un caso real con un registro PS3 destino conocido y un perfil neutral pequeño.
- Probar primero solo nombre latino y camiseta, manteniendo estadísticas y datos físicos apagados.
- Comparar los 220 bytes antes/después y verificar que solo cambian +50..+111.
- Después, para cada campo físico, construir una pareja de archivos de la misma edición con una única variable modificada o realizar una prueba controlada en PS3.
- Implementar un adaptador de origen solo cuando se pueda leer una fuente WE/PES concreta y validar su escala.

## 7. Fuentes

- `aoki_pc_bridge.py` — rama `fix/option-file-id-mapping`.
- `OPTION_FILE_BRIDGE_STATUS.md`.
- `PLAYER10_ACCESSORS_AUDIT.md`.
- `PLAYER10_EDITOR_RAW_RECORD_FLOW_AUDIT.md`.
- `WE2010PS3/WE2010PS3Lib/PlayerTransferMapper.cs` — rama `dev/we2010ps3`.
- `WE2010PS3/WE2010PS3Lib/PlayerTransferProfile.cs`.
- `WE2010PS3/WE2010PS3Lib/PlayerRecord.cs`.
- `WE2010PS3/WE2010PS3Tests/Program.cs`.
- `WE2010PS3/docs/CROSS_VERSION_PLAYER_IMPORT.md`.

**Política:** auditoría documental solamente. No se modificaron scripts, proyecto C#, ramas, BIN, DLL, EXE ni archivos del juego.
