# Extracción IL de la ruta DB del editor original

## Propósito

Obtener el cuerpo IL real de `Read_data_players_DB`, localizar sus callers y encontrar los métodos de apertura/guardado de la base de datos del ejecutable original PRO EVO Editing Studio 2010.

Este procedimiento es necesario porque la auditoría existente confirma que el método existe, pero no conserva todavía su cuerpo IL ni su relación con el selector DB.

## Archivos necesarios

Descargar estos tres archivos de la rama `dev/we2010ps3` y colocarlos juntos en una misma carpeta:

- `clr.py`: lector de metadatos CLR/PE.
- `il.py`: decodificador IL utilizado por la investigación anterior de Player10.
- `extract_editor_db_route.py`: extractor de métodos objetivo y callers.

El ejecutable original `PRO EVO Editing Studio 2010.exe` no se modifica.

## Ejecución en Windows

1. Instalar/usar Python 3 con Tkinter disponible.
2. Ejecutar `extract_editor_db_route.py` con doble clic o `python extract_editor_db_route.py`.
3. Seleccionar el ejecutable original `PRO EVO Editing Studio 2010.exe`.
4. Elegir dónde guardar `PRO_EVO_DB_ROUTE_IL.txt`.
5. Adjuntar ese TXT al proyecto para continuar la auditoría.

No hace falta instalar Linux ni compilar el editor.

## Qué extrae

- `Read_data_players_DB`
- `Read_data_players_OF`
- `LireDataPlayer`
- `ChargerOF2`
- `Save_Players_DB`, si existe con ese nombre
- `Save_Players_OF`
- `Save_Players_04`
- Métodos cuyo IL invoque alguno de los métodos objetivo.
- Métodos de la clase `Editeur` cuyo nombre sugiera apertura, DB o guardado.

El informe incluye RVA, clase, nombre del método, cuerpo IL y errores de decodificación.

## Limitaciones

- El decodificador `il.py` es una herramienta ligera, no un descompilador .NET completo. Los opcodes que no reconoce pueden aparecer como `opXX`; esos cuerpos deben revisarse con cautela.
- La detección de callers se basa en nombres de método resueltos desde los tokens IL. No detecta necesariamente invocaciones por reflexión, delegados construidos indirectamente o nombres almacenados como cadenas.
- El extractor no determina por sí solo qué ruta es segura para DATA.BIN. Esa conclusión requiere revisar el cuerpo de carga, sus callers y el guardado correspondiente.
- El script solo lee el EXE y escribe el informe TXT seleccionado. No altera el ejecutable, las DLL ni los BIN.

## Preguntas que resolverá el siguiente análisis

1. ¿Qué archivo abre el comando DB del menú?
2. ¿Qué estructura/offset entrega a `Read_data_players_DB`?
3. ¿La rutina recibe registros contiguos de 220 bytes o un buffer con cabecera?
4. ¿Cómo determina el número de jugadores?
5. ¿Qué método guarda la base y qué zonas escribe?
6. ¿Puede conectarse un adaptador PS3 antes de la rutina sin cambiar el editor original?

## Estado

**Herramienta de extracción añadida; extracción real todavía pendiente.** No se afirma que `Read_data_players_DB` soporte DATA.BIN hasta analizar el informe generado.
