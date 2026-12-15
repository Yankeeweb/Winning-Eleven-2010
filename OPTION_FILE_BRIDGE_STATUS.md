# Puente Option File PC ↔ EDIT.BIN PS3 — estado técnico

**Rama de trabajo:** `fix/option-file-id-mapping`  
**Base:** `main`  
**Alcance:** puente experimental de la tabla de jugadores PS3 a Option File PC, con emparejamiento por ID. La prueba real histórica registrada abajo utiliza el BIN **vanilla**; se añadió ahora una prueba separada para Aoki.

## 1. Corrección aplicada

La implementación anterior recorría PS3 y PC usando el mismo índice de registro. Esa suposición no es válida: el informe `DB_ROUTE_HALLAZGOS.md` registra ID 41 como primer jugador PC y ID 72 como primer jugador PS3. También documenta que los IDs PS3 existen en el archivo PC, pero no que compartan el orden.

El puente ahora construye un índice `ID → offset absoluto` para las ranuras PC y busca cada jugador PS3 por ID:

- PS3: tabla desde `0xFC`, ID big-endian.
- PC: primer registro vacío en el offset absoluto 416; primera ranura real en 636; ID little-endian.
- Se inspeccionan hasta 8.159 ranuras PC.
- Los registros PC sin ID (ID 0) se omiten.
- Los IDs duplicados en PC producen un error.
- Si falta en PC un ID del BIN PS3, se asigna a una ranura vacía o, si la plantilla está completa, a una ranura cuyo ID no existe en el BIN PS3. Nunca se usa una coincidencia posicional.

La exportación inversa también crea el índice PC por ID. Si el editor cambia un ID, el ID original deja de estar disponible y la exportación se rechaza con un error de correlación, en lugar de aplicar cambios a otro jugador.

## 2. Conversión conservadora

### PS3 → PC

- Comprueba el EDIT.BIN PS3, el tamaño exacto requerido por el Option File y el CRC de la plantilla.
- Conserva la ranura de cada ID que ya existe en la plantilla PC.
- Asigna los IDs PS3 ausentes a ranuras vacías o reemplaza registros PC exclusivos; los registros comunes no se mueven ni se sobrescriben.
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
9. Una plantilla con ranuras libres permite insertar IDs PS3 ausentes.
10. Una plantilla PC completa permite reutilizar ranuras de jugadores que no existen en el BIN PS3.

Se agregó el workflow `.github/workflows/option-file-bridge.yml` para ejecutar estas pruebas con Python 3.12, comprobar que el CLI arranca y validar por separado el BIN vanilla y las dos variantes Aoki (`BLJM60224EEDIT.BIN` y `DATA_166Duplicado.BIN`). Para Aoki, los IDs ausentes en la plantilla PC se asignan primero a ranuras libres (ID 0). La comprobación real encontró 969 IDs Aoki ausentes y cero ranuras libres; por eso el algoritmo ahora reutiliza ranuras de jugadores exclusivos de PC, preservando todos los IDs que sí coinciden con PS3. Si no hay suficientes ranuras reutilizables o existen IDs duplicados, se aborta. La pérdida de esos registros PC ocurre solo en el Option File temporal, no en el BIN original.

**Pruebas sintéticas históricas:** GitHub Actions ejecutó correctamente las 8 pruebas anteriores y el chequeo del CLI en Python 3.12 (run `49175328186`). Se añadieron tres casos nuevos: BIN de origen extendido del tamaño exacto Aoki (5.632.584 bytes), asignación a ranura vacía y reutilización de ranuras PC exclusivas cuando la plantilla está completa. GitHub Actions confirmó los 10 tests en Python 3.12 (run `49178041547`): `Ran 10 tests`, `OK`.

**Prueba real — BIN vanilla:** GitHub Actions ejecutó `python aoki_pc_bridge.py check --ps3 BLJM60176EEDIT.BIN --template PES2010_EDIT.bin` (run `49175389867`, commit `59a6260`). Resultado: `BIN válido: 6678 jugadores. Conversión de ida y vuelta idéntica byte a byte: sí`.

**Prueba real — BIN Aoki `BLJM60224EEDIT.BIN`:** GitHub Actions ejecutó `python aoki_pc_bridge.py check --ps3 BLJM60224EEDIT.BIN --template PES2010_EDIT.bin` (run `49178041547`). Resultado: `BIN válido: 6743 jugadores. Conversión de ida y vuelta idéntica byte a byte: sí`. El chequeo arma el Option File temporal en memoria y lo exporta de vuelta sin escribir archivos.

Se agregó una tercera validación para `DATA_166Duplicado.BIN`, que comparte tamaño y tabla de 6.743 jugadores con `BLJM60224EEDIT.BIN`, pero difiere en estructuras intermedias. GitHub Actions confirmó también: `BIN válido: 6743 jugadores. Conversión de ida y vuelta idéntica byte a byte: sí` (run `49178227798`). Así, las dos variantes Aoki y la vanilla pasan la prueba binaria en memoria.

## 4. Límites que siguen vigentes

- El Option File de salida sigue teniendo el tamaño fijo de 5.260.168 bytes. El BIN PS3 de origen ya no necesita medir 5.259.784 bytes: se lee la tabla de jugadores desde `0xFC` hasta el ID cero y se copia a ranuras PC.
- La variante Aoki `BLJM60224EEDIT.BIN` y `DATA_166Duplicado.BIN` miden 5.632.584 bytes. La implementación admite el tamaño extendido y extrae los registros por la tabla delimitada en `0xFC`. La ejecución real inicial encontró 969 IDs Aoki ausentes y cero ranuras vacías. La implementación reutiliza 969 ranuras de jugadores exclusivos de PC para alojarlos; la validación de ida y vuelta ya pasó. Esto no valida aún la apertura y guardado del archivo en la interfaz gráfica.
- Las estadísticas, altura, peso, edad, nacionalidad, apariencia distinta de HairSlot/FaceSlot y demás bytes no se convierten ni se exportan.
- No se ha demostrado que el editor abra, interprete y guarde correctamente un archivo generado por este puente.
- No se ha probado el resultado dentro del juego PS3.
- La prueba de ida y vuelta es una validación binaria en memoria; no sustituye la apertura/guardado en el editor ni una prueba dentro del juego PS3.

## 5. Próxima validación manual

1. Generar una copia local para abrirla en el editor con Aoki:
   `python aoki_pc_bridge.py to-pc --ps3 BLJM60224EEDIT.BIN --template PES2010_EDIT.bin --out aoki_para_editor.bin`
2. Abrir `aoki_para_editor.bin` con PRO EVO Editing Studio 2010 y comprobar que carga los 6.743 jugadores sin errores. El archivo temporal reemplaza 969 registros exclusivos de la plantilla PC para alojar IDs Aoki; sus referencias de plantel PC no se reconstruyen. No editar planteles ni guardar encima de la plantilla original.
3. Guardar una copia con otro nombre desde el editor.
4. Probar la exportación inversa:
   `python aoki_pc_bridge.py from-pc --ps3 BLJM60224EEDIT.BIN --pc aoki_editado.bin --out BLJM60224EEDIT_nuevo.BIN`
5. Inspeccionar el informe de cambios y comprobar que solo se hayan aplicado nombres, HairSlot, FaceSlot y CRC. Después, probar el BIN resultante en PS3 con una copia de seguridad.


## 6. Revalidación CI del estado documentado — 2026-12-13

Después de publicar la auditoría comparativa y actualizar el índice/registro, se consultó GitHub Actions para el commit `39f99c5bb45a54a6d330da7941d3c481b6582cea` de esta rama.

- Workflow: `Option File bridge tests`.
- Run: `49195343422` (run number 36).
- Resultado: `completed / success`.
- Pasos completados correctamente: 10 pruebas sintéticas, CLI `--help`, validación vanilla, validación Aoki `BLJM60224EEDIT.BIN` y validación Aoki `DATA_166Duplicado.BIN`.

Esto confirma que el workflow completo volvió a pasar en el commit de documentación. No agrega una nueva prueba del editor gráfico ni del juego: los tres chequeos de BIN siguen siendo validaciones automatizadas del puente, sin abrir/guardar en PRO EVO Editing Studio y sin ejecutar el BIN en PS3.

El bloqueo real ahora es externo a CI: hace falta una prueba manual en Windows con el editor instalado y los archivos locales. No se debe afirmar que esa etapa está completada hasta recibir el resultado de esa prueba.


## 7. Incidencia GUI conocida que debe formar parte de la prueba manual

En la prueba previa con `aoki_para_editor.bin`, el editor llegó a abrir la base y mostrar la lista, pero al seleccionar determinados jugadores se registró `.NET ArgumentOutOfRangeException` dentro de `PROEVOEditeur2010.Editeur.Afficher_Player(Int32 SI)`, línea 6351:

- Messi: valor 71.
- Abe (アベ), ID 72: valor 119.

El IL de `Afficher_Player` vincula `NUDAge` con la columna `Age`; el getter PC `Player10.Age` interpreta el byte +218 como raw+15. Los registros Aoki observados tienen +218 múltiplo de 8 y `(raw >> 3) + 15` produce edades plausibles, pero esa conversión sigue siendo una hipótesis, no un formato PS3 confirmado.

**Consecuencia para el siguiente test:** no considerar la apertura de la lista como prueba suficiente. Registrar por separado si el archivo abre, si la lista se muestra y si al seleccionar jugadores concretos aparece la excepción. No intentar corregir +218 ni guardar datos desde el editor hasta validar la codificación de edad; conservar siempre el BIN original intacto.


## 8. Confirmación manual adicional de la excepción de edad — 2026-12-14

El usuario volvió a ejecutar la selección en PRO EVO Editing Studio 2010 sobre el archivo temporal generado por el puente y compartió el cuadro completo de excepción .NET.

Datos observados:
- Excepción: `System.ArgumentOutOfRangeException`.
- Mensaje: el valor `119` no es válido para la propiedad `Value`; debe estar entre `Minimum` y `Maximum`.
- Setter implicado: `System.Windows.Forms.NumericUpDown.set_Value(Decimal value)`.
- Método del editor: `PROEVOEditeur2010.Editeur.Afficher_Player(Int32 SI)`, línea 6351.
- Evento que conduce a la llamada: `listPlayer_SelectedIndexChanged`, línea 5772.
- Aplicación: PRO EVO Editing Studio 2010, ensamblado 2.0.0.0.
- Bibliotecas cargadas: PES2010Lib 1.0.0.0, PES2009Lib 1.5.0.0 y PES2008Lib 2.0.0.6.
- Runtime visible en el cuadro: CLR/mscorlib 2.0.50727.

Interpretación:
- Queda confirmado que el editor intenta asignar 119 a un control NumericUpDown y que Windows Forms rechaza el valor por quedar fuera del intervalo configurado.
- El cuadro no revela los valores concretos de `Minimum` y `Maximum`; no se debe inventar el máximo del control.
- El stack coincide con la incidencia anterior de valor 119. Como el usuario no identificó en este reporte el jugador seleccionado, no se atribuye esta repetición a un ID concreto.
- El fallo ocurre al seleccionar un elemento de la lista; no demuestra corrupción del registro ni invalidez de los 220 bytes.
- La asociación de `NUDAge` con `Age` y la regla del getter PC (+218 + 15) ya estaban identificadas en el análisis IL. La hipótesis Aoki `(raw >> 3) + 15` sigue sin validación.

Acción segura:
- No habilitar JIT: no es necesario para interpretar este mensaje y no resolvería el rango inválido.
- No editar +218, no ampliar límites del control mediante parches y no guardar el archivo desde el editor.
- Próxima investigación estática: recuperar del IL/diseñador del ejecutable la inicialización de `NUDAge` (Minimum, Maximum y asignación de Age) y rastrear el valor de entrada desde `Player10.Age`.
- Hasta conocer esos límites, la prueba manual queda registrada como: archivo abre/lista visible; selección de al menos un jugador falla al asignar edad 119.


### Identificación del registro que dispara 119 — aclaración del usuario, 2026-12-14

El usuario confirmó que el jugador seleccionado cuando aparece el valor 119 es **Abe (アベ), ID 72**. Por tanto, la excepción reproducida corresponde al mismo registro que ya había fallado en la prueba anterior; no es un jugador distinto ni un caso sin identificar.

La evidencia reproducible queda asociada a:
- Jugador: Abe (アベ).
- ID PS3: 72.
- Valor enviado a `NumericUpDown.Value`: 119.
- Resultado: `ArgumentOutOfRangeException` en `Afficher_Player(Int32 SI)`, línea 6351.

Esto acota el caso para el análisis del registro de Abe, pero todavía no demuestra que 119 sea su edad real ni confirma la codificación del byte +218. La hipótesis `(raw >> 3) + 15` permanece sin validar.


## 9. Auditoría estática de NUDAge y campo Age — 2026-12-14

Se incorporó [la auditoría de inicialización de NUDAge y campo Age](docs/PLAYER10_NUDAGE_INITIALIZATION_AUDIT.md).

Hallazgos nuevos:
- El IL de `Player10` confirma que la DLL PC lee `playerData[218] + 15` y escribe `Age - 15` en +218.
- El `Afficher_Player` del formulario principal `Editeur` carga la columna `Age` del DataTable en `NUDAge`; `Save_Players_1` lee el mismo control al guardar en el DataTable.
- En `Editeur.InitializeComponent` no aparecen llamadas explícitas a `set_Minimum` ni `set_Maximum` para `NUDAge`. Sí hay llamadas de aplicación de recursos asociadas al control; los recursos embebidos no se han extraído.
- **Corrección:** el valor 99 que se había considerado posible límite aparece en `BAL_Editor.InitializeComponent`, no en el formulario principal `Editeur`. No es evidencia del máximo de NUDAge que falla.
- Los límites efectivos `Minimum` y `Maximum` siguen desconocidos. No afirmar 99 ni 100.
- Messi ID 7511 (raw +218=56) produce 71 con el getter PC; Abe ID 72 (raw=104) produce 119. La hipótesis `(raw >> 3) + 15` produce 22 y 28, y concuerda con la distribución Aoki de 6.743 registros, pero sigue sin validación diferencial o in-game.

Estado del puente:
- `aoki_pc_bridge.py` no transforma +218; conserva el byte durante PS3→PC y la exportación no permite escribirlo de vuelta.
- No se añadió `ps3_to_pc_editor_record()`, ni se modificó código o tests.
- Las pruebas existentes no incluyen todavía un caso de conversión de edad.

Próximo paso: extraer los recursos .NET embebidos del EXE en Windows y buscar los valores de `NUDAge.Minimum/Maximum`; en paralelo, obtener una pareja diferencial del mismo jugador donde solo cambie la edad. No corregir +218 hasta validar el contrato PS3.


## 10. Recursos .NET de Editeur localizados — 2026-12-14

Se recuperó el EXE desde GitHub sin ejecutarlo ni modificarlo y se inspeccionó su estructura PE/CLR. Se confirmó que la tabla `ManifestResource` tiene 31 entradas y contiene `PROEVOEditeur2010.Editeur.resources`, embebido dentro del ejecutable. El contenedor usa `System.Resources.ResourceReader` de .NET Framework 2.0 y formato .resources versión 2; su cabecera declara 31.253 entradas y 20 tipos.

Esto confirma que el recurso del formulario principal existe y se puede inspeccionar. **Todavía no confirma que las claves `NUDAge.Minimum` o `NUDAge.Maximum` existan ni cuáles sean sus valores.**

Se agregó [`tools/Inspect-DotNetResources.ps1`](tools/Inspect-DotNetResources.ps1), que enumera las claves y recupera tipo/bytes serializados sin deserializar objetos. Ejecución:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\tools\Inspect-DotNetResources.ps1
```

El informe completo, los offsets PE/CLR y las limitaciones están en [la auditoría NUDAge](docs/PLAYER10_NUDAGE_INITIALIZATION_AUDIT.md). El script está publicado pero no fue ejecutado en Windows; queda pendiente recibir/inspeccionar sus CSV. No se cambió el puente ni se tocaron EXE/BIN originales.


## 11. Intervalo efectivo de NUDAge determinado — 2026-12-14

La inspección directa de `PROEVOEditeur2010.Editeur.resources` recorrió las 31.253 claves y encontró ocho relacionadas con `NUDAge`: Name, Type, Parent, ZOrder, Location, Size, TabIndex y TextAlign. No hay `NUDAge.Minimum` ni `NUDAge.Maximum`.

La extracción IL completa tampoco contiene `set_Minimum` ni `set_Maximum`; el `InitializeComponent` de `Editeur` no establece esos límites. Con los valores predeterminados documentados de Windows Forms, el intervalo efectivo es **0–100** (`Minimum=0`, `Maximum=100`).

Consecuencia:
- Abe ID 72: byte +218 = 104 → getter PC = 119 → supera 100 y causa la excepción confirmada.
- Messi ID 7511: byte +218 = 56 → getter PC = 71 → está dentro del intervalo y no explica esta excepción concreta.

El intervalo de la interfaz queda resuelto; la codificación real de edad en PS3 no. `(raw >> 3) + 15` sigue siendo hipótesis, no se aplica. Informe actualizado: [auditoría NUDAge](docs/PLAYER10_NUDAGE_INITIALIZATION_AUDIT.md). El filtro del extractor PowerShell se corrigió para evitar falsos positivos como `ImageAlign`; aún falta ejecutarlo en Windows. No se modificó el puente ni los BIN.


## 12. Cruce de edad en BLJM60176EEDIT.BIN — 2026-12-14

Se inspeccionó un segundo BIN PS3, `BLJM60176EEDIT.BIN` (6.678 registros). Los mismos IDs repiten los bytes +218 de los ejemplos Aoki:
- Abe ID 72: raw 104, getter PC 119.
- Messi ID 7511: raw 56, getter PC 71.

Esto descarta que esos dos valores sean exclusivos de `BLJM60224EEDIT.BIN` o del CSV Aoki, pero no es un par diferencial ni prueba `raw >> 3`: los valores permanecen iguales entre archivos. Ver [auditoría NUDAge, sección 12](docs/PLAYER10_NUDAGE_INITIALIZATION_AUDIT.md).


## 13. Patrón de +218 repetido en 6.678 registros de segundo BIN — 2026-12-14

En `BLJM60176EEDIT.BIN`, los 6.678 registros tienen el byte +218 divisible por 8 (6.678/6.678). El valor raw va de 8 a 232; la hipótesis `(raw >> 3) + 15` produce edades de 16 a 44, con pico en 23 (852 registros). El patrón coincide con el ya medido en los 6.743 registros Aoki.

La hipótesis gana apoyo estadístico independiente sobre 13.421 registros, pero sigue sin prueba diferencial. No cambiar +218 ni la conducta conservadora del puente. Ver [auditoría NUDAge, sección 13](docs/PLAYER10_NUDAGE_INITIALIZATION_AUDIT.md).


## 14. Rango NUDAge resuelto; codificación PS3 aún pendiente — 2026-12-14

La auditoría de `PROEVOEditeur2010.Editeur.resources` encontró ocho claves `NUDAge` (Name, Type, Parent, ZOrder, Location, Size, TabIndex y TextAlign), pero ninguna propiedad `Minimum` o `Maximum`. La extracción IL de `Editeur.InitializeComponent` tampoco establece esos límites. El control principal usa los valores predeterminados de Windows Forms: **0–100**.

La excepción queda explicada:
- Abe (アベ), ID 72: raw +218 = 104; getter de Player10 PC = 119; excede Maximum 100.
- Messi, ID 7511: raw +218 = 56; getter PC = 71; queda dentro del intervalo.

En `BLJM60176EEDIT.BIN`, los 6.678 registros tienen +218 divisible por 8. El candidato `(raw >> 3) + 15` produce 16–44 años, con moda 23. Junto con los 6.743 registros Aoki, el patrón aparece en 13.421 registros. Es evidencia estadística, no confirmación del formato PS3: los valores de Abe y Messi se repiten entre archivos y no forman una pareja diferencial.

**Decisión de implementación:** no modificar `aoki_pc_bridge.py` ni `test_aoki_pc_bridge.py` para convertir edad. El puente sigue preservando +218 en PS3→PC y descartando cambios de ese byte en PC→PS3. No introducir todavía `ps3_to_pc_editor_record()`; la hipótesis necesita validación diferencial o in-game.

La auditoría detallada está en [PLAYER10_NUDAGE_INITIALIZATION_AUDIT.md](docs/PLAYER10_NUDAGE_INITIALIZATION_AUDIT.md). No se modificaron BIN, EXE ni DLL originales.


## 9. Capa de visualización de edad y nacionalidad — 2026-12-15

**Decisión del usuario (2026-12-15):** integrar la edad y la nacionalidad como **capa de visualización de solo lectura** en este puente. Sustituye únicamente la decisión anterior de no tocar `aoki_pc_bridge.py` para la edad: la exportación no cambia y estos dos campos nunca se escriben en el BIN.

### 9.1 Qué hace

`ps3_to_pc_editor_record()` aplica lo mismo que `ps3_to_pc_record()` y, además, solo en el Option File temporal:

| Campo | Valor del BIN | Valor entregado al editor |
|---|---|---|
| Edad `+218` | byte bruto, múltiplo de 8 | `raw >> 3`; el getter de PC devuelve `(raw >> 3) + 15` |
| Nacionalidad `+216..217` | `u16` big-endian (valor × 8) | `u16` little-endian con `valor >> 3` |

- El BIN original no se modifica. El valor bruto se conserva en el diagnóstico (`diagnose`, o `to-pc --diagnostic-csv`).
- Es una **vista**, no una conversión reversible: pierde los 3 bits bajos de ambos campos (en los registros analizados valen 0). Por eso la exportación parte siempre del registro PS3 original y **no hay camino de escritura** de edad ni nacionalidad.
- Un valor de nacionalidad sin entrada en `nationality.ini` se conserva y se marca `DESCONOCIDO (id N)`; no se le asigna país.
- `--no-view-conversion` (en `to-pc`, `from-pc` y `check`) reproduce el comportamiento anterior con bytes crudos. Si se exporta con un indicador distinto al usado al generar el archivo, solo aparecen cambios «ignorados» en +216..+218: no se escribe nada.

### 9.2 Pruebas

`test_aoki_pc_bridge.py`: 26 pruebas correctas (10 anteriores, 12 sintéticas nuevas y 4 con los archivos reales). Se repitieron con la base maestra `BLJM60224EEDIT/DATA.BIN` (SHA-256 `272edc39…7301`) con el mismo resultado.

| Prueba | Resultado |
|---|---|
| Edad leída del BIN | 16 a 44 años; 0 fuera de 0..100 (sin la vista: 3.353 de 6.743) |
| Abe (ID 72) | byte 104 → edad 28 (sin la vista: 119) |
| Messi (ID 7511) | byte 56 → edad 22 (sin la vista: 71) |
| Abe, nacionalidad | `0x01A0` → 52 = JAPAN; Messi `0x0190` → 50 = ARGENTINA |
| Nacionalidad sin nombre | 50 jugadores: id 1040 (27) e id 1141 (23); se conservan y se marcan |
| BIN antes/después | 0 bytes modificados (`from-pc` sin ediciones es idéntico al original; SHA-256 de las entradas iguales) |
| Exportación | editar +216 o +218 en el temporal no cambia el BIN; editar un nombre conserva la edad y la nacionalidad crudas |

**Lectura con la DLL real** (Mono, `PES2010Lib.Player10`, 6.743 registros de la base maestra extraídos del temporal):

| | Sin vista | Con vista |
|---|---|---|
| Getter `Age` | 23 a 247; 3.353 fuera de 0..100 | 16 a 44; 0 fuera |
| Abe | 119, IRELAND | 28, JAPAN |
| Messi | 71, IRELAND | 22, ARGENTINA |
| Nacionalidades con nombre | 944 de 6.743 | 6.693 de 6.743 |

El primer renglón de la columna «sin vista» reproduce la excepción `NUDAge` y la bandera de Irlanda que se vieron en el editor. Esta verificación usa los getters de la DLL; **no sustituye** la apertura del archivo en el editor de Windows.

### 9.3 Evidencia estadística de apoyo (hipótesis, no prueba)

Comparando los mismos IDs entre `PES2010_EDIT.bin` (PC) y `BLJM60176EEDIT.BIN` (PS3), usando las fórmulas de los getters de la DLL:

| Campo | Coincidencia con el desplazamiento | Sin desplazar |
|---|---|---|
| Nacionalidad (`>> 3`) | 38,4 % | — |
| Altura (`>> 2`) | 31,5 % | 0,4 % |
| Peso (`>> 1`) | 30,6 % | 0,0 % |
| Estadísticas (`>> 1`, 26 bytes) | 20,0 % | 0,0 % |
| Edad | diferencia PS3 − PC de −3 años en el caso más frecuente | — |

El bit bajo de los bytes de estadística coincide con la marca «raw > 99» de PC en el 88,7 % de los casos. PC es otra base de datos y la jerarquía de evidencia de este repositorio sigue vigente: es estadística, no demuestra la codificación del motor PS3. Altura, peso y estadísticas **no** se convierten en el puente.

### 9.4 Límites y prueba manual pendiente

- No se ha abierto el archivo en PRO EVO Editing Studio 2010 desde esta integración. La prueba de la excepción es a nivel de getters de la DLL.
- No se sabe cómo reacciona el editor ante las 50 nacionalidades sin nombre; el diagnóstico las lista.
- Los 3 bits bajos nulos son una observación sobre los archivos disponibles, no una garantía: `diagnose` informa si alguno no lo es.
- Prueba manual: generar el temporal desde la base maestra (`to-pc`), abrirlo **sin guardar**, seleccionar a Abe y a Messi, recorrer jugadores de distintas posiciones y registrar por separado: carga, lista, selección sin excepción, bandera correcta y cualquier fallo con los 50 jugadores de nacionalidad desconocida.

