# Revisión técnica de la rama WE2010PS3

## Identificación

- Repositorio: `Yankeeweb/Winning-Eleven-2010`.
- Rama revisada: `dev/we2010ps3`.
- Commit inicial revisado: `0f09e7c930dd85eae62bd0876aa9508226278849`.
- Commit de esta revisión: `be55c0f73f5eb2b4639d21fee3141ebb9a862830`.
- La rama es independiente de `main`; estos cambios no se integraron automáticamente en la rama principal.

## Qué se encontró

La rama incorpora una primera solución C# para EDIT.BIN PS3:

- Lector de cabecera de 252 bytes.
- Validación CRC32 IEEE sobre el archivo completo, poniendo bytes 8–11 a cero.
- Lectura explícita de registros Player10 de 220 bytes desde offset 0xFC.
- Decodificación de ID big-endian y campos de nombre.
- Perfil neutral y mapeador experimental para importar datos de otro juego.
- Pruebas sintéticas autocontenidas.

La arquitectura de lectura es conservadora: el lector clona los bytes, no modifica el archivo y exige que se indique el número de registros.

## Problemas detectados y correcciones subidas a dev/we2010ps3

### 1. Estadísticas 118–143: el byte no es una estadística plana

La primera versión copiaba los 26 valores directamente. La DLL Player10 también interpreta raw >99 como una marca booleana de posición/habilidad, y los setters conservan esa marca sumando 128 al nuevo valor.

**Corrección:** el mapper ahora acepta valores neutrales 0–99 y conserva el estado previo raw >99 del registro destino. Valores superiores a 99 se rechazan.

### 2. Altura 160: codificación por dos ramas

El getter observado en IL devuelve:
- raw <=57: raw + 148.
- raw >57: raw + 84.

Una asignación directa de centímetros al byte no representa la altura mostrada por la DLL.

**Corrección:** el mapper codifica con la rama que ya tenía el registro destino y rechaza valores que harían cruzar el umbral de 57. La fórmula procede de la DLL de PC; falta validarla visualmente en PS3.

### 3. Peso 161 comparte el bit alto con Untucked_shirt

El getter de Weight resta 128 cuando raw >127. Ese mismo bit alto es leído por `get_Untucked_shirt`.

**Corrección:** el mapper ahora preserva el bit alto al cambiar el peso y limita el peso neutral a 0–127.

### 4. Cabecera: faltaba exponer la validación del tamaño

La auditoría de EDIT.BIN confirma que el valor big-endian en 0x04–0x07 equivale al tamaño del archivo menos 32 en las muestras analizadas.

**Corrección:** `EditBin.HasValidStoredSize` compara esa relación y la CLI la informa junto con el CRC.

### 5. Documentación de funciones disponibles

El README inicial anunciaba exportación CSV, pero la CLI solo implementa `inspect`.

**Corrección:** el README ahora describe solo la inspección existente y aclara que no se exporta CSV ni se escribe EDIT.BIN.

## Pruebas añadidas

La suite ahora incluye pruebas sintéticas para:

- ID big-endian y nombre.
- CRC32 IEEE conocido.
- Tamaño de cabecera y lectura de un registro.
- Conservación del ID, apariencia y buffer original.
- Preservación de la marca raw >99 en estadísticas.
- Codificación de altura en ambas ramas.
- Preservación de Untucked_shirt al cambiar Weight.
- Rechazo de estadísticas neutrales fuera de 0–99.
- Comportamiento conservador por defecto: no sobrescribir estadísticas ni datos físicos sin opt-in explícito.

**No se declara que las pruebas hayan sido ejecutadas:** en el entorno de esta revisión no hay compilador `dotnet`, `csc`, `mcs`, `msbuild` ni `xbuild`. Los cambios son inspección estática y ampliación de la suite; requieren compilación local con .NET Framework 3.5. La importación de estadísticas y datos físicos queda desactivada por defecto para que un perfil incompleto no borre valores del destino.

## Límites actuales

- No hay lector de origen WE/PES 2008/2009.
- No hay normalización validada de escalas entre juegos.
- No hay importación de nacionalidad, pie preferido ni apariencia.
- No hay escritura de EDIT.BIN.
- No hay exportación CSV implementada.
- No hay prueba con BIN real ni validación en consola.
- Los nombres se decodifican como UTF-8; la codificación debe seguir contrastándose por variante.
- El mapper es un prototipo de transformación de un registro en memoria, no un importador intergeneracional listo para uso.

## Evaluación

La rama es una buena base para un **lector de solo lectura**. El mapeador inicial no era seguro para campos compuestos: podía perder marcas de rol/habilidad, cambiar la rama de altura y borrar el flag de camiseta por dentro/fuera. Esos tres riesgos se corrigieron en la rama de desarrollo y se agregaron pruebas sintéticas.

La prioridad antes de cualquier importación real es compilar, ejecutar las pruebas, validar contra registros reales y reconstruir adaptadores de origen. No habilitar escritura de BIN todavía.
