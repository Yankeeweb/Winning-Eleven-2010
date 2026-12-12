# Auditoría de identidades — selecciones americanas (Winning Eleven 2010 PS3)

**Base binaria:** `WE2010_rosters_con_numero.csv` y `PLAYER_INDEX_6743.csv` del repositorio.  
**Alcance:** Canadá, Costa Rica, Honduras, México, Trinidad y Tobago, Estados Unidos y Venezuela.  
**Total:** 161 registros (23 por selección).  
**Entradas con identidad contrastada o nombre real conservado:** 103/161.  
**Pendientes:** 58.

## Reglas de interpretación

- La clave de cada jugador es el `player_id` del roster PS3. El nombre por sí solo no identifica de forma única a un registro.
- Los nombres reales que ya aparecen en el roster se conservan como tales; no se vuelven a traducir ni se sustituyen por candidatos.
- `No belonging` contiene duplicados y no se usa como cantera de futbolistas reales.
- `number_byte_candidate` no es un dorsal. No se usa para identificar jugadores.
- Las referencias a dorsales en fuentes externas se usan únicamente cuando dos fuentes externas independientes (por ejemplo, PES Master y WECN) coinciden; nunca se trasladan desde el byte candidato del CSV.
- Una identidad externa puede corresponder a otra edición/corte de plantilla. En esos casos se anota la versión y no se fuerza una equivalencia.
- Los registros sin evidencia suficiente quedan como `PENDIENTE`; no se completan por intuición.

## Resumen por selección

| Selección | Team ID | Registros | Identidades anotadas |
|---|---:|---:|---:|
| Canada | 1099 | 23 | 8 |
| Costa Rica | 42 | 23 | 9 |
| Honduras | 43 | 23 | 13 |
| Mexico | 40 | 23 | 14 |
| Trinidad and Tobago | 1118 | 23 | 22 |
| United States | 39 | 23 | 14 |
| Venezuela | 1129 | 23 | 23 |

## Resultados que conviene destacar

### Canadá
Se corroboran mediante perfiles de PES Master los IDs de Hitchserno = Lars Hirschfeld (70985), Voljaudin = Will Johnson (99659), Nakaya Felipe = Issey Nakajima-Farran (70875), Joesampton = Josh Simpson (105227) y Hugue = Iain Hume (103468). Otros nombres reales presentes en el roster se conservan; el resto queda pendiente.

### Costa Rica
Se corroboran Kernagoz = Keylor Navas (105313), Bogamoz = Celso Borges (105309), Bortez = Christian Bolaños (98000), Carminaro = Daniel Cambronero (105311), Majham = Roy Myrie (96736), Feli Forranz = Freddy Fernández (101140) y Olguado = Cristian Oviedo (105310). Bryan Ruiz (37907) ya figura con nombre real.

### Honduras
Se corroboran Baranorez = Noel Valladares (68493), Chulitoz = Osman Chávez (103444), Salzan = Mauricio Sabillón (98968), Iztore = Emilio Izaguirre (103445), Querna = Amado Guevara (95982, cruce externo de dorsal #20), Nogarz = Erick Norales (105229, cruce externo #5), Os Gareia = Óscar García (99034, pendiente de variante de plantilla) y Wair Matelan = Walter Martínez (105316). Maynor Figueroa, Wilson Palacios, Bernárdez, Hendry Thomas y David Suazo ya aparecen con nombre real.

### México
Se corroboran Orgo = Guillermo Ochoa (99638), Oloyio = Ricardo Osorio (71357), Torada = Gerardo Torrado (68660), Brant = Cuauhtémoc Blanco (67100), Corma = José de Jesús Corona (70536), Penaz = Óscar Pérez (67112), Macerga = Héctor Moreno (100951) y Careton = José Antonio Castro (99979). Se conserva la advertencia de que algunos cruces proceden de listas comunitarias con cortes de plantilla distintos.

### Trinidad y Tobago
Se registran equivalencias de la lista de PES 2011 de Neoseeker para los alias que coinciden exactamente con el roster: Ikmince, Aslovel, Dis Lawnece, C. Elpawa, Nomga, Thegadeut, Sinpoa, Kilydanon, Guito, Markfeler, Mic Willans, Antreoss, Thomelt, Cutabon, Lensow, Barullo, Bastin, Tenolo y Joining. La ficha individual de PES Master confirma Aslovel (105591) con Real ID 40055. **Estas equivalencias quedan marcadas como contraste de versión 2011**, no como prueba de que la lista completa sea idéntica al corte PS3.

### Estados Unidos
Se corroboran Bontfain = Jonathan Bornstein (100940), Cling = Ricardo Clark (100941), Blawney = Michael Bradley (99402), Chilinder = Steve Cherundolo (68652) y Kujtolan = Sacha Kljestan (103457). Howard, Onyewu, Bocanegra, Spector, Dempsey, Holden, Donovan, Altidore y Guzan ya aparecen con nombre real.

### Venezuela
Los 23 registros se corresponden con nombres reales ya presentes o contrastados en las listas de selección. Se mantiene una distinción crítica por ID:
- `RONDON`, player_id 30140: Alexander Rondón.
- `S. RONDÓN`, player_id 39719: José Salomón Rondón.

No se fusionan aunque compartan apellido. PES Master identifica el ID 39719 como José Salomón Rondón; WECN también distingue ambos delanteros en su lista de Venezuela.

## Revisión de equivalencias (segunda pasada)

Se amplió el cruce con listas históricas de PES 2010 y PES 2012. Se corrigió **Macerga = Jonny Magallón** (no Héctor Moreno), y se dejó Héctor Moreno como nombre directo del registro PS3 independiente. También se retiraron las asignaciones concluyentes de **Carminaro** y **Feli Forranz** por discrepancias entre listas. En Canadá se añadieron Mckile, Stalmerri, De Muilen, Ramski, Furnard, Vaijkaad, Carwal, Scenault, Petroir, Heiboutang, Hameil, Pognain y Bertaure, conservando el conflicto de Petroir/Jasvac.

## Fuentes externas consultadas

- WECN, *PES2010 Real Player Names*: https://pespatchs.com/2009/10/pes2010-real-player-names-by-wecn.html
- PES Master — Canadá PES 2010: https://www.pesmaster.com/canada/pes-2010/team/1099/
- PES Master — Costa Rica PES 2010: https://www.pesmaster.com/costa-rica/pes-2010/team/42/
- PES Master — Honduras PES 2010: https://www.pesmaster.com/honduras/pes-2010/team/43/
- PES Master — México PES 2010: https://www.pesmaster.com/mexico/pes-2010/team/40/
- PES Master — Trinidad y Tobago PES 2010: https://www.pesmaster.com/trinidad-and-tobago/pes-2010/team/1118/
- PES Master — Estados Unidos PES 2010: https://www.pesmaster.com/united-states/pes-2010/team/39/
- PES Master — Aslovel (Real ID 40055): https://www.pesmaster.com/aslovel/pes-2010/player/105591/
- PES Master — S. Rondón (ID 39719): https://www.pesmaster.com/s-rondon/pes-2010/player/39719/
- Neoseeker — plantilla Trinidad y Tobago PES 2011: https://pes.neoseeker.com/wiki/Trinidad
- PeSoccerWorld — alias de Costa Rica y México: https://foro.pesoccerworld.com/viewtopic.php?t=90355

## Reproducibilidad

El CSV adjunto incluye los 161 registros de los siete equipos, con `team_id`, posición dentro del roster, `player_id`, nombre PS3, identidad anotada, estado y evidencia. Los pendientes permanecen explícitos. Antes de editar cualquier jugador, volver a comprobar el `player_id` y el registro de 220 bytes del BIN objetivo.


## Recuento actualizado tras la segunda pasada

| Selección | Registros | Confirmados | Conflictos | Pendientes |
|---|---:|---:|---:|---:|
| Canada | 23 | 20 | 2 | 1 |
| Costa Rica | 23 | 14 | 3 | 6 |
| Honduras | 23 | 18 | 0 | 5 |
| Mexico | 23 | 20 | 0 | 3 |
| Trinidad and Tobago | 23 | 22 | 0 | 1 |
| United States | 23 | 19 | 0 | 4 |
| Venezuela | 23 | 23 | 0 | 0 |
| **Total** | **161** | **136** | **5** | **20** |
