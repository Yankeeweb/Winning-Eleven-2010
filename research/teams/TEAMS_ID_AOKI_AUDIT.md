# Aoki PS3 — índice preliminar de IDs de equipos

## Fuente y alcance

- BIN: `BLJM60224EEDIT.BIN`
- SHA/blob reportado por GitHub: `60514e384d59b3bbce003cd0fba1cf61e6aaa274`
- Tamaño decodificado del BIN: **5,726,460 bytes**
- Índice de nombres/IDs: `IDTeams.ini`
- SHA del archivo INI: `e2d41bc9565b3786145d8c69c2e8a92a4ce3d5a8`
- Entradas del INI procesadas: **341**
- IDs distintos: **336**
- Coincidencias ASCII exactas encontradas en el BIN: **324**
- Entradas sin coincidencia ASCII exacta: **17**

Este CSV es una primera tabla de inventario: conserva el orden del INI, cada ID y cada nombre sin fusionar duplicados. Incluye todos los IDs de equipos que aparecen en `IDTeams.ini`, también los equipos ocultos de Master League.

## Importante: qué significa una coincidencia

Se buscó cada nombre literal del INI como secuencia ASCII dentro del BIN de Aoki. La columna de offsets registra todas las apariciones exactas. Esto sirve para localizar cadenas, pero **no significa que cada aparición sea un registro de equipo distinto**: hay copias, campos localizados y coincidencias incidentales, especialmente en nombres muy cortos.

Los nombres con acentos/caracteres no ASCII pueden no coincidir literalmente aunque el equipo exista en el BIN con otra codificación o transliteración. Por eso una fila sin coincidencia no se elimina ni se considera inexistente.

## Casos relevantes

- `MASTERLEAGUE DEFAULT` (ID 140)
- `MASTERLEAGUE HIDE1` (ID 141)
- `MASTERLEAGUE HIDE2` (ID 142)
- `MASTERLEAGUE HIDE3` (ID 869)
- `MASTERLEAGUE HIDE4` (ID 1408)
- `MASTERLEAGUE HIDE5` (ID 1409)

Se mantienen como IDs independientes. No deben traducirse ni editarse mediante sustitución global por nombre.

## Nombres repetidos con IDs diferentes

- `JAPAN`: 52, 52
- `LIVERPOOL FC`: 103, 3017
- `MANCHESTER UNITED`: 100, 3000
- `GIRONDINS DE BORDEAUX`: 115, 3003
- `OLYMPIQUE DE MARSEILLE`: 113, 3020
- `INTER`: 119, 3004
- `JUVENTUS F.C.`: 120, 3022
- `A.C. MILAN`: 121, 3028
- `AZ`: 242, 3029
- `FC BARCELONA`: 108, 3018
- `REAL MADRID C.F.`: 109, 3009
- `SEVILLA F.C.`: 265, 3030
- `STANDARD DE LIÈGE`: 1197, 3031
- `FC PORTO`: 192, 3011
- `UNIREA URZICENI`: 1747, 3032
- `RANGERS FOOTBALL CLUB`: 132, 3035
- `BESIKTAS JK`: 273, 3036
- `FC DYNAMO KYIV`: 134, 3027

Estos duplicados son intencionales en el inventario: por ejemplo, una misma denominación puede representar una entrada de catálogo general y otra de una competición/modo. No se fusionan.

## Filas sin coincidencia ASCII literal

- ID 7: `SPAIN`
- ID 1051: `CÔTE D'IVOIRE`
- ID 215: `MONTPELLIER HÉRAULT SC`
- ID 213: `LOSC LILLE MÉTROPOLE`
- ID 219: `FC SOCHAUX-MONTBÉLIARD`
- ID 111: `R.C. DEPORTIVO LA CORUÑA`
- ID 172: `C. ATLÉTICO MADRID`
- ID 1197: `STANDARD DE LIÈGE`
- ID 1832: `BRØNDBY IF`
- ID 1695: `WISLA KRAKÓW`
- ID 1227: `IFK GÖTEBORG`
- ID 273: `BESIKTAS JK`
- ID 197: `FENERBAHÇE SK`
- ID 3031: `STANDARD DE LIÈGE`
- ID 3036: `BESIKTAS JK`
- ID 3513: `C14`
- ID 3514: `C15`

Se deben resolver inspeccionando la codificación/nombre real del BIN, no borrando la entrada.

## Próxima fase técnica

1. Delimitar en Aoki cada bloque de catálogo y sus copias; no asumir que cada aparición de texto es un registro independiente.
2. Identificar el campo ID dentro de la estructura Aoki. El offset del nombre por sí solo no demuestra dónde está almacenado el ID.
3. Extraer nombres de equipos que existan en el BIN pero no estén en `IDTeams.ini`, incluidos ocultos o variantes.
4. Cruzar los IDs con las plantillas de 164 bytes y comprobar referencias reales.
5. Producir el índice final normalizado con columnas: ID, nombre original, nombre traducido, categoría/modo, oculto/visible, offsets, plantilla asociada y nivel de verificación.

**Estado:** inventario inicial basado en `IDTeams.ini` + búsqueda de cadenas en Aoki. Todavía no es el volcado definitivo de todos los registros internos del BIN.
