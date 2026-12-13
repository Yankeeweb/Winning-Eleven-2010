# Winning Eleven 2010 PS3 — auditoría de selecciones asiáticas y clásicas

**Estado:** investigación en curso · solo lectura · sin modificaciones del BIN ni de las fuentes originales.

**Fecha de incorporación:** 2026-12-12

## Objetivo y criterio

Cruzar las secciones de `Fakes.ini`, los IDs reales de `IDTeams.ini` y los bloques de jugadores exportados en `WE2010_rosters_con_numero.csv`. La tabla de este informe identifica, para cada selección, los 23 registros del bloque y su alias latino e ID de jugador.

Reglas:
- El ID de jugador y el alias se toman del CSV del repositorio.
- El número `number_byte_candidate` se conserva como dato crudo candidato. **No se considera dorsal confirmado.**
- El número de camiseta escrito en `Fakes.ini` se conserva como dato independiente.
- Las listas externas de nombres reales sirven como referencia histórica; no se fuerza una equivalencia cuando las variantes de plantel no coinciden.
- Una coincidencia de nombre solo se considera exacta tras normalizar mayúsculas, acentos y separadores.

## Fuentes del repositorio

- [`Fakes.ini`](../Fakes.ini): 46 secciones de selecciones/equipos ficticios, con 23 nombres por cada sección de selección.
- [`IDTeams.ini`](../IDTeams.ini): IDs reales de equipo.
- [`WE2010_rosters_con_numero.csv`](../WE2010_rosters_con_numero.csv): 23 registros por equipo, ID, alias, posición del bloque, byte candidato y offset del ID dentro del bloque.
- [`Players_AOKI.csv`](../Players_AOKI.csv): catálogo de registros de jugador de la variante AOKI; no se debe mezclar automáticamente con la exportación PS3 sin verificar variante.

## 1. Selecciones asiáticas

Los 13 equipos asiáticos presentes en `Fakes.ini` tienen 23 registros cada uno en la exportación:

| Equipo | ID de equipo (`IDTeams.ini`) | Registros |
|---|---:|---:|
| Bahrain | 1002 | 23 |
| China | 54 | 23 |
| Iran | 55 | 23 |
| Iraq | 1010 | 23 |
| Kuwait | 1013 | 23 |
| North Korea | 1012 | 23 |
| Oman | 1022 | 23 |
| Qatar | 1026 | 23 |
| Saudi Arabia | 56 | 23 |
| Syria | 1029 | 23 |
| Thailand | 1031 | 23 |
| UAE | 1032 | 23 |
| Uzbekistan | 1184 | 23 |

### 1.1 Coincidencias exactas entre nombre de `Fakes.ini` y alias del CSV

Se localizaron seis coincidencias exactas. La columna “camiseta” es el número que aparece en `Fakes.ini`; “posición” es el índice del jugador dentro del bloque PS3. No son necesariamente el mismo orden.

| Equipo | Nombre en Fakes.ini | Camiseta Fakes | Alias del CSV | ID jugador | Posición | Offset del ID en bloque |
|---|---|---:|---|---:|---:|---:|
| China | Zheng Zhi | 2 | ZHENG ZHI | 4801 | 16 | `0x1B8F28` |
| Irán | Teymourian | 7 | TEYMOURIAN | 33051 | 6 | `0x1B8FA4` |
| Irán | Nekounam | 6 | NEKOUNAM | 5892 | 18 | `0x1B8FD4` |
| Irán | Shojaei | 8 | SHOJAEI | 33041 | 19 | `0x1B8FD8` |
| Irak | Nashat Akram | 7 | NASHAT AKRAM | 30505 | 7 | `0x1B904C` |
| Omán | Al-Habsi | 1 | AL HABSI | 30560 | 1 | `0x1B92C4` |

**Resultado:** seis correspondencias de identidad exactas, no una reconstrucción completa de los 13 planteles. Las otras siete selecciones aún no tienen una equivalencia exacta documentada por este cruce.

### 1.2 Referencia externa WECN y discrepancias

La lista histórica [PES2010 Real Player Names by WECN](https://pespatchs.com/2009/10/pes2010-real-player-names-by-wecn.html) contiene nombres y dorsales para Bahrain, China, Irán, Irak, Kuwait, Corea del Norte, Omán, Qatar, Arabia Saudita, Siria, Tailandia, UAE y Uzbekistán.

La fuente es útil para proponer candidatos, pero **no debe usarse para asignar IDs por dorsal**. Hay diferencias explícitas entre esa lista y `Fakes.ini`:
- China: Zheng Zhi aparece con dorsal 7 en WECN y 2 en `Fakes.ini`.
- Omán: Al-Habsi aparece con dorsal 26 en WECN y 1 en `Fakes.ini`.
- Irak: Nashat Akram aparece con dorsal 5 en WECN y 7 en `Fakes.ini`.
- Irán: Nekounam y Teymourian coinciden en dorsales 6 y 7; Shojaei aparece como 21 en WECN y 8 en `Fakes.ini`.

Por lo tanto, las listas parecen representar variantes o convenciones distintas. La identificación por nombre exacto dentro del CSV es más sólida que una unión por dorsal.

### 1.3 Inventario de alias e IDs PS3

#### Bahrain (equipo 1002)

1. `JARAN` — ID `96533` (byte candidato: `1`; offset ID: `0x1B8E48`)
2. `HURES RAPA` — ID `96535` (byte candidato: `3`; offset ID: `0x1B8E4C`)
3. `ANIMAN` — ID `96536` (byte candidato: `2`; offset ID: `0x1B8E50`)
4. `ARBOMALE` — ID `105257` (byte candidato: `16`; offset ID: `0x1B8E54`)
5. `FOR AIKE` — ID `99062` (byte candidato: `11`; offset ID: `0x1B8E58`)
6. `SANMEI` — ID `96546` (byte candidato: `5`; offset ID: `0x1B8E5C`)
7. `MOHMOD JAI` — ID `96544` (byte candidato: `13`; offset ID: `0x1B8E60`)
8. `HUKONMER` — ID `96545` (byte candidato: `21`; offset ID: `0x1B8E64`)
9. `SALIK IGZA` — ID `96542` (byte candidato: `10`; offset ID: `0x1B8E68`)
10. `AFITOG` — ID `105354` (byte candidato: `4`; offset ID: `0x1B8E6C`)
11. `JONATHANG` — ID `105258` (byte candidato: `9`; offset ID: `0x1B8E70`)
12. `ALIKAMALA` — ID `105352` (byte candidato: `12`; offset ID: `0x1B8E74`)
13. `AN PASSOIN` — ID `96534` (byte candidato: `23`; offset ID: `0x1B8E78`)
14. `MKHAILO FURTO` — ID `103303` (byte candidato: `20`; offset ID: `0x1B8E7C`)
15. `A. MASTIQI` — ID `96537` (byte candidato: `8`; offset ID: `0x1B8E80`)
16. `ALI TADDEL` — ID `99065` (byte candidato: `22`; offset ID: `0x1B8E84`)
17. `EBON ALOU` — ID `99059` (byte candidato: `15`; offset ID: `0x1B8E88`)
18. `ALDARABEN` — ID `103306` (byte candidato: `6`; offset ID: `0x1B8E8C`)
19. `ALDOWAHDA` — ID `106304` (byte candidato: `18`; offset ID: `0x1B8E90`)
20. `HURES SALIK` — ID `96547` (byte candidato: `7`; offset ID: `0x1B8E94`)
21. `ALDARASIK` — ID `103304` (byte candidato: `14`; offset ID: `0x1B8E98`)
22. `A. RUBAIH` — ID `95744` (byte candidato: `19`; offset ID: `0x1B8E9C`)
23. `FURTO ALE` — ID `103307` (byte candidato: `17`; offset ID: `0x1B8EA0`)

#### China (equipo 54)

1. `YAO ZOU` — ID `75840` (byte candidato: `1`; offset ID: `0x1B8EEC`)
2. `DONG WAN` — ID `69434` (byte candidato: `17`; offset ID: `0x1B8EF0`)
3. `ZHANG PONG` — ID `75763` (byte candidato: `16`; offset ID: `0x1B8EF4`)
4. `ZHU LAOHAN` — ID `106341` (byte candidato: `15`; offset ID: `0x1B8EF8`)
5. `ROI HANG` — ID `105358` (byte candidato: `12`; offset ID: `0x1B8EFC`)
6. `WANG PUKUN` — ID `76121` (byte candidato: `10`; offset ID: `0x1B8F00`)
7. `JIA KUAN` — ID `76105` (byte candidato: `7`; offset ID: `0x1B8F04`)
8. `JIU NIYI` — ID `105361` (byte candidato: `5`; offset ID: `0x1B8F08`)
9. `LUN ZHOI` — ID `101403` (byte candidato: `14`; offset ID: `0x1B8F0C`)
10. `XU JINWEI` — ID `67324` (byte candidato: `4`; offset ID: `0x1B8F10`)
11. `LI JING` — ID `75659` (byte candidato: `6`; offset ID: `0x1B8F14`)
12. `ZEMA QING` — ID `97435` (byte candidato: `18`; offset ID: `0x1B8F18`)
13. `GUN DEN` — ID `101397` (byte candidato: `23`; offset ID: `0x1B8F1C`)
14. `MON JOUXIN` — ID `76172` (byte candidato: `2`; offset ID: `0x1B8F20`)
15. `SOI NAN` — ID `75182` (byte candidato: `22`; offset ID: `0x1B8F24`)
16. `ZHENG ZHI` — ID `4801` (byte candidato: `3`; offset ID: `0x1B8F28`)
17. `ZHANG XIRUI` — ID `72442` (byte candidato: `21`; offset ID: `0x1B8F2C`)
18. `HAU JARNAN` — ID `99091` (byte candidato: `13`; offset ID: `0x1B8F30`)
19. `YUN HOWE` — ID `100621` (byte candidato: `20`; offset ID: `0x1B8F34`)
20. `DAN ZHOXING` — ID `106342` (byte candidato: `9`; offset ID: `0x1B8F38`)
21. `ZHA LING` — ID `106343` (byte candidato: `11`; offset ID: `0x1B8F3C`)
22. `QIU GUO` — ID `69433` (byte candidato: `8`; offset ID: `0x1B8F40`)
23. `GAM LANG` — ID `99093` (byte candidato: `19`; offset ID: `0x1B8F44`)

#### Iran (equipo 55)

1. `KIRICAS` — ID `71443` (byte candidato: `22`; offset ID: `0x1B8F90`)
2. `AGADIY` — ID `97098` (byte candidato: `2`; offset ID: `0x1B8F94`)
3. `HOSSADONI` — ID `102295` (byte candidato: `5`; offset ID: `0x1B8F98`)
4. `HENBORI` — ID `105306` (byte candidato: `45`; offset ID: `0x1B8F9C`)
5. `HARANOFI` — ID `105307` (byte candidato: `20`; offset ID: `0x1B8FA0`)
6. `TEYMOURIAN` — ID `33051` (byte candidato: `6`; offset ID: `0x1B8FA4`)
7. `HIMENI` — ID `71433` (byte candidato: `15`; offset ID: `0x1B8FA8`)
8. `KHLOSNERI` — ID `105303` (byte candidato: `19`; offset ID: `0x1B8FAC`)
9. `MAGANUCHI` — ID `71429` (byte candidato: `28`; offset ID: `0x1B8FB0`)
10. `ZAQUIPERL` — ID `99747` (byte candidato: `47`; offset ID: `0x1B8FB4`)
11. `MERMEDAY` — ID `103290` (byte candidato: `27`; offset ID: `0x1B8FB8`)
12. `TAYRGER` — ID `98579` (byte candidato: `1`; offset ID: `0x1B8FBC`)
13. `MAHEINI` — ID `106305` (byte candidato: `12`; offset ID: `0x1B8FC0`)
14. `DAGAKA` — ID `71431` (byte candidato: `4`; offset ID: `0x1B8FC4`)
15. `NOROSZI` — ID `71427` (byte candidato: `3`; offset ID: `0x1B8FC8`)
16. `BERTHOJAD` — ID `103478` (byte candidato: `50`; offset ID: `0x1B8FCC`)
17. `AZUGHARI` — ID `105302` (byte candidato: `39`; offset ID: `0x1B8FD0`)
18. `NEKOUNAM` — ID `5892` (byte candidato: `9`; offset ID: `0x1B8FD4`)
19. `SHOJAEI` — ID `33041` (byte candidato: `21`; offset ID: `0x1B8FD8`)
20. `ZEZAK` — ID `71450` (byte candidato: `8`; offset ID: `0x1B8FDC`)
21. `MOL NOLADI` — ID `101276` (byte candidato: `67`; offset ID: `0x1B8FE0`)
22. `FOYLAOH` — ID `106306` (byte candidato: `11`; offset ID: `0x1B8FE4`)
23. `BOGODANI` — ID `72447` (byte candidato: `17`; offset ID: `0x1B8FE8`)

#### Iraq (equipo 1010)

1. `MULAKAZAM` — ID `105362` (byte candidato: `1`; offset ID: `0x1B9034`)
2. `HOSSANREYNA` — ID `99856` (byte candidato: `5`; offset ID: `0x1B9038`)
3. `SHEIK` — ID `96796` (byte candidato: `4`; offset ID: `0x1B903C`)
4. `ALEKHARAN` — ID `105363` (byte candidato: `34`; offset ID: `0x1B9040`)
5. `BAUN NADAS` — ID `96035` (byte candidato: `25`; offset ID: `0x1B9044`)
6. `MAJNERO` — ID `99855` (byte candidato: `14`; offset ID: `0x1B9048`)
7. `NASHAT AKRAM` — ID `30505` (byte candidato: `28`; offset ID: `0x1B904C`)
8. `AJIN MANDIK` — ID `96045` (byte candidato: `35`; offset ID: `0x1B9050`)
9. `JOKLI` — ID `101254` (byte candidato: `11`; offset ID: `0x1B9054`)
10. `ILSA MOHMMAD` — ID `96049` (byte candidato: `84`; offset ID: `0x1B9058`)
11. `YOUNAHS` — ID `96050` (byte candidato: `24`; offset ID: `0x1B905C`)
12. `NUE OBSI` — ID `96031` (byte candidato: `12`; offset ID: `0x1B9060`)
13. `UNSAY KAIU` — ID `96033` (byte candidato: `94`; offset ID: `0x1B9064`)
14. `YABSEM` — ID `105365` (byte candidato: `13`; offset ID: `0x1B9068`)
15. `DALOHAMRAB` — ID `105364` (byte candidato: `20`; offset ID: `0x1B906C`)
16. `KHAMGHA` — ID `99859` (byte candidato: `60`; offset ID: `0x1B9070`)
17. `SAI EDIR` — ID `96046` (byte candidato: `29`; offset ID: `0x1B9074`)
18. `DEIT AGMAL` — ID `96042` (byte candidato: `6`; offset ID: `0x1B9078`)
19. `HAUN MOHMAD` — ID `96043` (byte candidato: `18`; offset ID: `0x1B907C`)
20. `SASAMOHD` — ID `105366` (byte candidato: `64`; offset ID: `0x1B9080`)
21. `HABMEED` — ID `105367` (byte candidato: `41`; offset ID: `0x1B9084`)
22. `AZUHRA` — ID `105369` (byte candidato: `32`; offset ID: `0x1B9088`)
23. `SAMIROH` — ID `105368` (byte candidato: `50`; offset ID: `0x1B908C`)

#### Kuwait (equipo 1013)

1. `AN BANDOI` — ID `96144` (byte candidato: `1`; offset ID: `0x1B917C`)
2. `HAMFODOL` — ID `105371` (byte candidato: `22`; offset ID: `0x1B9180`)
3. `AN SEM` — ID `96146` (byte candidato: `4`; offset ID: `0x1B9184`)
4. `YAIB AGMALLAH` — ID `96149` (byte candidato: `6`; offset ID: `0x1B9188`)
5. `SHORAYON` — ID `97398` (byte candidato: `3`; offset ID: `0x1B918C`)
6. `ALAMOHL` — ID `106462` (byte candidato: `17`; offset ID: `0x1B9190`)
7. `AN LEDEA` — ID `96150` (byte candidato: `7`; offset ID: `0x1B9194`)
8. `ANHERGHA` — ID `99817` (byte candidato: `10`; offset ID: `0x1B9198`)
9. `AN MEMUT` — ID `96160` (byte candidato: `8`; offset ID: `0x1B919C`)
10. `AN KEDOU` — ID `96161` (byte candidato: `16`; offset ID: `0x1B91A0`)
11. `ANSULAMAD` — ID `106463` (byte candidato: `9`; offset ID: `0x1B91A4`)
12. `KARBOD` — ID `106464` (byte candidato: `23`; offset ID: `0x1B91A8`)
13. `AN GEOLI` — ID `96143` (byte candidato: `18`; offset ID: `0x1B91AC`)
14. `ALEDOM` — ID `106465` (byte candidato: `25`; offset ID: `0x1B91B0`)
15. `AN BOWANKI` — ID `96156` (byte candidato: `21`; offset ID: `0x1B91B4`)
16. `ALE SHERMA` — ID `99810` (byte candidato: `15`; offset ID: `0x1B91B8`)
17. `JIGLLA` — ID `99095` (byte candidato: `2`; offset ID: `0x1B91BC`)
18. `JESMAHN` — ID `96158` (byte candidato: `27`; offset ID: `0x1B91C0`)
19. `AREMAZI` — ID `105373` (byte candidato: `5`; offset ID: `0x1B91C4`)
20. `SIHOL` — ID `103331` (byte candidato: `14`; offset ID: `0x1B91C8`)
21. `KHALMAHDO` — ID `105374` (byte candidato: `20`; offset ID: `0x1B91CC`)
22. `AMARAB` — ID `106466` (byte candidato: `11`; offset ID: `0x1B91D0`)
23. `ARAHMED` — ID `103332` (byte candidato: `19`; offset ID: `0x1B91D4`)

#### North Korea (equipo 1012)

1. `RIN MIKLAN` — ID `103333` (byte candidato: `22`; offset ID: `0x1B9220`)
2. `PAL CHUNJAN` — ID `99070` (byte candidato: `4`; offset ID: `0x1B9224`)
3. `RIN JINYOO` — ID `103334` (byte candidato: `13`; offset ID: `0x1B9228`)
4. `RI KOUHAN` — ID `96358` (byte candidato: `2`; offset ID: `0x1B922C`)
5. `CHO JINHYOM` — ID `99071` (byte candidato: `43`; offset ID: `0x1B9230`)
6. `JI KUANSO` — ID `96366` (byte candidato: `27`; offset ID: `0x1B9234`)
7. `AN DOKHA` — ID `68994` (byte candidato: `18`; offset ID: `0x1B9238`)
8. `PAK UNDOK` — ID `96359` (byte candidato: `8`; offset ID: `0x1B923C`)
9. `MUN HANSAM` — ID `96360` (byte candidato: `48`; offset ID: `0x1B9240`)
10. `HONG TEYUNG` — ID `96368` (byte candidato: `17`; offset ID: `0x1B9244`)
11. `TIL TAIGA` — ID `80824` (byte candidato: `54`; offset ID: `0x1B9248`)
12. `JAN KUN MU` — ID `105375` (byte candidato: `1`; offset ID: `0x1B924C`)
13. `KINU MILGAN` — ID `99069` (byte candidato: `38`; offset ID: `0x1B9250`)
14. `AN CHONHIN` — ID `99072` (byte candidato: `51`; offset ID: `0x1B9254`)
15. `SO CHUNCHOK` — ID `96357` (byte candidato: `31`; offset ID: `0x1B9258`)
16. `YON YU JIN` — ID `105377` (byte candidato: `12`; offset ID: `0x1B925C`)
17. `RIN KAN HU` — ID `105376` (byte candidato: `3`; offset ID: `0x1B9260`)
18. `NAM HECHOK` — ID `96355` (byte candidato: `15`; offset ID: `0x1B9264`)
19. `PAL SOK CHU` — ID `105378` (byte candidato: `16`; offset ID: `0x1B9268`)
20. `KIM YANJA` — ID `96363` (byte candidato: `6`; offset ID: `0x1B926C`)
21. `KINU MUIL` — ID `103336` (byte candidato: `10`; offset ID: `0x1B9270`)
22. `KINU MILTON` — ID `103335` (byte candidato: `9`; offset ID: `0x1B9274`)
23. `CHA KAN CHEN` — ID `105379` (byte candidato: `7`; offset ID: `0x1B9278`)

#### Oman (equipo 1022)

1. `AL HABSI` — ID `30560` (byte candidato: `1`; offset ID: `0x1B92C4`)
2. `AHMAN` — ID `96100` (byte candidato: `13`; offset ID: `0x1B92C8`)
3. `RAGMEO` — ID `96099` (byte candidato: `3`; offset ID: `0x1B92CC`)
4. `ABAZISK` — ID `105382` (byte candidato: `5`; offset ID: `0x1B92D0`)
5. `YOUNOMEF` — ID `96105` (byte candidato: `2`; offset ID: `0x1B92D4`)
6. `AUSAD DID` — ID `96109` (byte candidato: `8`; offset ID: `0x1B92D8`)
7. `SALUHM` — ID `106348` (byte candidato: `9`; offset ID: `0x1B92DC`)
8. `ALEAMIE` — ID `103311` (byte candidato: `4`; offset ID: `0x1B92E0`)
9. `DOIRBAN` — ID `96108` (byte candidato: `11`; offset ID: `0x1B92E4`)
10. `RASLOW` — ID `105385` (byte candidato: `10`; offset ID: `0x1B92E8`)
11. `INBA AN` — ID `96114` (byte candidato: `12`; offset ID: `0x1B92EC`)
12. `ANOHS` — ID `105380` (byte candidato: `23`; offset ID: `0x1B92F0`)
13. `JAIA` — ID `96097` (byte candidato: `18`; offset ID: `0x1B92F4`)
14. `AROOK` — ID `96101` (byte candidato: `17`; offset ID: `0x1B92F8`)
15. `FOKLA` — ID `103314` (byte candidato: `19`; offset ID: `0x1B92FC`)
16. `AMURAKUM` — ID `105381` (byte candidato: `20`; offset ID: `0x1B9300`)
17. `MALON` — ID `106350` (byte candidato: `14`; offset ID: `0x1B9304`)
18. `ALAHALIN` — ID `106349` (byte candidato: `16`; offset ID: `0x1B9308`)
19. `AN DEHOSJRI` — ID `96110` (byte candidato: `21`; offset ID: `0x1B930C`)
20. `AL HALAM` — ID `106351` (byte candidato: `15`; offset ID: `0x1B9310`)
21. `BAMEN ROBERK` — ID `96115` (byte candidato: `6`; offset ID: `0x1B9314`)
22. `HAKAN MILEH` — ID `96117` (byte candidato: `7`; offset ID: `0x1B9318`)
23. `M. ROBERK` — ID `96118` (byte candidato: `22`; offset ID: `0x1B931C`)

#### Qatar (equipo 1026)

1. `BUTNEN` — ID `101163` (byte candidato: `26`; offset ID: `0x1B9368`)
2. `RADIGO` — ID `96125` (byte candidato: `25`; offset ID: `0x1B936C`)
3. `ALTOMAERO` — ID `102158` (byte candidato: `2`; offset ID: `0x1B9370`)
4. `ABAOURI` — ID `105387` (byte candidato: `5`; offset ID: `0x1B9374`)
5. `SHURANE` — ID `99830` (byte candidato: `17`; offset ID: `0x1B9378`)
6. `ADORFOLAN` — ID `105391` (byte candidato: `21`; offset ID: `0x1B937C`)
7. `AYAZAHD` — ID `105389` (byte candidato: `99`; offset ID: `0x1B9380`)
8. `ALAFOYR` — ID `105393` (byte candidato: `15`; offset ID: `0x1B9384`)
9. `SIQLA` — ID `103320` (byte candidato: `10`; offset ID: `0x1B9388`)
10. `FERCIMAR` — ID `105390` (byte candidato: `14`; offset ID: `0x1B938C`)
11. `MAGRO HANLAN` — ID `99364` (byte candidato: `20`; offset ID: `0x1B9390`)
12. `SAGEMO` — ID `96119` (byte candidato: `1`; offset ID: `0x1B9394`)
13. `AGUAL` — ID `99829` (byte candidato: `22`; offset ID: `0x1B9398`)
14. `JOREH` — ID `105386` (byte candidato: `4`; offset ID: `0x1B939C`)
15. `ALMUR` — ID `105388` (byte candidato: `3`; offset ID: `0x1B93A0`)
16. `MEY MARNAK` — ID `103317` (byte candidato: `11`; offset ID: `0x1B93A4`)
17. `MAND ALAND` — ID `97361` (byte candidato: `19`; offset ID: `0x1B93A8`)
18. `AN ILTESHI` — ID `97363` (byte candidato: `6`; offset ID: `0x1B93AC`)
19. `WALMUHADO` — ID `105392` (byte candidato: `12`; offset ID: `0x1B93B0`)
20. `KHAYAN IBIOM` — ID `97370` (byte candidato: `97`; offset ID: `0x1B93B4`)
21. `AHALAMU` — ID `105394` (byte candidato: `8`; offset ID: `0x1B93B8`)
22. `YUSAF AUSAD` — ID `97367` (byte candidato: `9`; offset ID: `0x1B93BC`)
23. `SERLEAN` — ID `103086` (byte candidato: `23`; offset ID: `0x1B93C0`)

#### Saudi Arabia (equipo 56)

1. `WAZERNA AN` — ID `97168` (byte candidato: `2`; offset ID: `0x1B940C`)
2. `OSLO HAMET` — ID `101160` (byte candidato: `6`; offset ID: `0x1B9410`)
3. `A.MEJIYAMYURI` — ID `72436` (byte candidato: `13`; offset ID: `0x1B9414`)
4. `SIAZOIL` — ID `97175` (byte candidato: `16`; offset ID: `0x1B9418`)
5. `ADLA GHAILI` — ID `101159` (byte candidato: `3`; offset ID: `0x1B941C`)
6. `AGI ZEIRAM` — ID `75188` (byte candidato: `17`; offset ID: `0x1B9420`)
7. `SOMARI` — ID `72435` (byte candidato: `10`; offset ID: `0x1B9424`)
8. `AN JILAN` — ID `96700` (byte candidato: `9`; offset ID: `0x1B9428`)
9. `NURUMI` — ID `69438` (byte candidato: `5`; offset ID: `0x1B942C`)
10. `ADOSHELTAN` — ID `99576` (byte candidato: `11`; offset ID: `0x1B9430`)
11. `AGI PAKARANI` — ID `72430` (byte candidato: `12`; offset ID: `0x1B9434`)
12. `AGI LQE` — ID `75186` (byte candidato: `1`; offset ID: `0x1B9438`)
13. `ZAGA` — ID `69444` (byte candidato: `22`; offset ID: `0x1B943C`)
14. `TARLAR` — ID `69436` (byte candidato: `4`; offset ID: `0x1B9440`)
15. `AGI SIBY` — ID `72429` (byte candidato: `8`; offset ID: `0x1B9444`)
16. `ADOROSSA` — ID `105396` (byte candidato: `21`; offset ID: `0x1B9448`)
17. `ALINOHADEER` — ID `72437` (byte candidato: `19`; offset ID: `0x1B944C`)
18. `ADALOF` — ID `96755` (byte candidato: `15`; offset ID: `0x1B9450`)
19. `ALGLORB` — ID `67368` (byte candidato: `20`; offset ID: `0x1B9454`)
20. `AUSAD AF` — ID `97182` (byte candidato: `14`; offset ID: `0x1B9458`)
21. `HAGAM` — ID `105400` (byte candidato: `23`; offset ID: `0x1B945C`)
22. `MAK AHSAI` — ID `97385` (byte candidato: `7`; offset ID: `0x1B9460`)
23. `BICSTRAN` — ID `99575` (byte candidato: `18`; offset ID: `0x1B9464`)

#### Syria (equipo 1029)

1. `BANTHOS` — ID `99893` (byte candidato: `1`; offset ID: `0x1B9554`)
2. `ISIM` — ID `96490` (byte candidato: `14`; offset ID: `0x1B9558`)
3. `DYARAWA` — ID `96488` (byte candidato: `22`; offset ID: `0x1B955C`)
4. `AHMEDOHMA` — ID `103327` (byte candidato: `2`; offset ID: `0x1B9560`)
5. `ALHESSAM` — ID `106323` (byte candidato: `12`; offset ID: `0x1B9564`)
6. `TARRES` — ID `106324` (byte candidato: `20`; offset ID: `0x1B9568`)
7. `JEGMT` — ID `96498` (byte candidato: `16`; offset ID: `0x1B956C`)
8. `KAMELOUN` — ID `96503` (byte candidato: `17`; offset ID: `0x1B9570`)
9. `AN HOAUHEN` — ID `96495` (byte candidato: `7`; offset ID: `0x1B9574`)
10. `AN MADAB` — ID `96506` (byte candidato: `10`; offset ID: `0x1B9578`)
11. `AVKUT` — ID `105405` (byte candidato: `11`; offset ID: `0x1B957C`)
12. `ALHEIZ` — ID `106325` (byte candidato: `23`; offset ID: `0x1B9580`)
13. `SYOKSIO` — ID `105401` (byte candidato: `18`; offset ID: `0x1B9584`)
14. `ATOYAR` — ID `105403` (byte candidato: `3`; offset ID: `0x1B9588`)
15. `DAKIM` — ID `103328` (byte candidato: `21`; offset ID: `0x1B958C`)
16. `HERGHAN` — ID `99821` (byte candidato: `5`; offset ID: `0x1B9590`)
17. `AMEL AGMAR` — ID `97230` (byte candidato: `6`; offset ID: `0x1B9594`)
18. `ASARO` — ID `105404` (byte candidato: `4`; offset ID: `0x1B9598`)
19. `SALMINI` — ID `103330` (byte candidato: `13`; offset ID: `0x1B959C`)
20. `SHORZ` — ID `106326` (byte candidato: `19`; offset ID: `0x1B95A0`)
21. `AN ELNA` — ID `96496` (byte candidato: `8`; offset ID: `0x1B95A4`)
22. `AN SHEI` — ID `96497` (byte candidato: `9`; offset ID: `0x1B95A8`)
23. `RAIGE` — ID `96505` (byte candidato: `15`; offset ID: `0x1B95AC`)

#### Thailand (equipo 1031)

1. `HAUNATAKUL` — ID `96188` (byte candidato: `1`; offset ID: `0x1B95F8`)
2. `WALGOWS` — ID `105408` (byte candidato: `5`; offset ID: `0x1B95FC`)
3. `PALTACKO` — ID `103341` (byte candidato: `3`; offset ID: `0x1B9600`)
4. `SUKHLO` — ID `103340` (byte candidato: `26`; offset ID: `0x1B9604`)
5. `NATTHERING` — ID `97459` (byte candidato: `7`; offset ID: `0x1B9608`)
6. `SUMINE` — ID `105409` (byte candidato: `32`; offset ID: `0x1B960C`)
7. `THOLENG` — ID `96203` (byte candidato: `13`; offset ID: `0x1B9610`)
8. `NUCKARUME` — ID `103343` (byte candidato: `27`; offset ID: `0x1B9614`)
9. `SRISOMKU` — ID `96208` (byte candidato: `6`; offset ID: `0x1B9618`)
10. `DENGJON` — ID `103350` (byte candidato: `10`; offset ID: `0x1B961C`)
11. `THOLTAYER` — ID `103351` (byte candidato: `18`; offset ID: `0x1B9620`)
12. `RPONGA` — ID `105406` (byte candidato: `22`; offset ID: `0x1B9624`)
13. `KAOZHU` — ID `106327` (byte candidato: `30`; offset ID: `0x1B9628`)
14. `SMARUS` — ID `106328` (byte candidato: `23`; offset ID: `0x1B962C`)
15. `SALSROI` — ID `103349` (byte candidato: `17`; offset ID: `0x1B9630`)
16. `SUMESONG` — ID `96197` (byte candidato: `4`; offset ID: `0x1B9634`)
17. `ARUPA` — ID `106330` (byte candidato: `11`; offset ID: `0x1B9638`)
18. `PEAKON` — ID `106329` (byte candidato: `14`; offset ID: `0x1B963C`)
19. `CHIUOCHI` — ID `96200` (byte candidato: `21`; offset ID: `0x1B9640`)
20. `RAHERIN` — ID `97468` (byte candidato: `36`; offset ID: `0x1B9644`)
21. `CHINCHUAN` — ID `96202` (byte candidato: `8`; offset ID: `0x1B9648`)
22. `ARKAN` — ID `106331` (byte candidato: `12`; offset ID: `0x1B964C`)
23. `TEEORABI` — ID `97043` (byte candidato: `24`; offset ID: `0x1B9650`)

#### UAE (equipo 1032)

1. `NALAANI` — ID `103291` (byte candidato: `18`; offset ID: `0x1B969C`)
2. `JURAMED` — ID `105416` (byte candidato: `20`; offset ID: `0x1B96A0`)
3. `MOHIT QASSIS` — ID `95993` (byte candidato: `6`; offset ID: `0x1B96A4`)
4. `MECRILU` — ID `105415` (byte candidato: `2`; offset ID: `0x1B96A8`)
5. `AABRON` — ID `105421` (byte candidato: `12`; offset ID: `0x1B96AC`)
6. `WALBUREHE` — ID `105417` (byte candidato: `15`; offset ID: `0x1B96B0`)
7. `SALME IMAA` — ID `95997` (byte candidato: `7`; offset ID: `0x1B96B4`)
8. `NAMR MARNAK` — ID `103299` (byte candidato: `8`; offset ID: `0x1B96B8`)
9. `AMIE MARNAK` — ID `103298` (byte candidato: `17`; offset ID: `0x1B96BC`)
10. `ALSHAINE` — ID `106467` (byte candidato: `10`; offset ID: `0x1B96C0`)
11. `I. MEITER` — ID `96004` (byte candidato: `45`; offset ID: `0x1B96C4`)
12. `ATALMOH` — ID `105413` (byte candidato: `1`; offset ID: `0x1B96C8`)
13. `MUTADOLEH` — ID `105414` (byte candidato: `40`; offset ID: `0x1B96CC`)
14. `HAL DELO DELI` — ID `96003` (byte candidato: `52`; offset ID: `0x1B96D0`)
15. `MAYTERE` — ID `105418` (byte candidato: `13`; offset ID: `0x1B96D4`)
16. `MALEBUREHE` — ID `105419` (byte candidato: `43`; offset ID: `0x1B96D8`)
17. `AWAYBA` — ID `105420` (byte candidato: `28`; offset ID: `0x1B96DC`)
18. `HETEL EED` — ID `97156` (byte candidato: `53`; offset ID: `0x1B96E0`)
19. `ALTO MARNAK` — ID `103297` (byte candidato: `19`; offset ID: `0x1B96E4`)
20. `AHADORAM` — ID `105422` (byte candidato: `22`; offset ID: `0x1B96E8`)
21. `SALE MKHAILO` — ID `103301` (byte candidato: `42`; offset ID: `0x1B96EC`)
22. `FAISIL KHELIE` — ID `97263` (byte candidato: `51`; offset ID: `0x1B96F0`)
23. `KHAMLLEH` — ID `105423` (byte candidato: `14`; offset ID: `0x1B96F4`)

#### Uzbekistan (equipo 1184)

1. `NENMANOV` — ID `96095` (byte candidato: `1`; offset ID: `0x1B9740`)
2. `GALEMAV` — ID `99594` (byte candidato: `2`; offset ID: `0x1B9744`)
3. `KANTEL TALIV` — ID `97270` (byte candidato: `4`; offset ID: `0x1B9748`)
4. `TURZAEV` — ID `105427` (byte candidato: `3`; offset ID: `0x1B974C`)
5. `DEKLAV` — ID `103322` (byte candidato: `14`; offset ID: `0x1B9750`)
6. `KATETESE` — ID `96092` (byte candidato: `17`; offset ID: `0x1B9754`)
7. `AGDALOV` — ID `99587` (byte candidato: `5`; offset ID: `0x1B9758`)
8. `DJEMSAV` — ID `96083` (byte candidato: `9`; offset ID: `0x1B975C`)
9. `HAMLAV` — ID `99607` (byte candidato: `20`; offset ID: `0x1B9760`)
10. `GEORUKH` — ID `96093` (byte candidato: `7`; offset ID: `0x1B9764`)
11. `FAROD TALIV` — ID `97282` (byte candidato: `10`; offset ID: `0x1B9768`)
12. `TEJUMALOV` — ID `105424` (byte candidato: `12`; offset ID: `0x1B976C`)
13. `KUZNETZ` — ID `106332` (byte candidato: `22`; offset ID: `0x1B9770`)
14. `FERDOCIUN` — ID `99604` (byte candidato: `8`; offset ID: `0x1B9774`)
15. `KARKADOV` — ID `106333` (byte candidato: `18`; offset ID: `0x1B9778`)
16. `ISANAV` — ID `96088` (byte candidato: `16`; offset ID: `0x1B977C`)
17. `HALGHALOV` — ID `103323` (byte candidato: `19`; offset ID: `0x1B9780`)
18. `IKRADAEV` — ID `99606` (byte candidato: `15`; offset ID: `0x1B9784`)
19. `ARDONEV` — ID `106334` (byte candidato: `13`; offset ID: `0x1B9788`)
20. `PISKOV` — ID `106335` (byte candidato: `6`; offset ID: `0x1B978C`)
21. `SONIMAV` — ID `96086` (byte candidato: `23`; offset ID: `0x1B9790`)
22. `NARNEV` — ID `106336` (byte candidato: `11`; offset ID: `0x1B9794`)
23. `SOMDOV` — ID `106337` (byte candidato: `21`; offset ID: `0x1B9798`)

## 2. Selecciones clásicas

Los siete equipos clásicos tienen 23 registros cada uno. Los IDs de equipo son los que figuran en `IDTeams.ini`.

| Equipo | ID equipo | Registros |
|---|---:|---:|
| Classic England | 902 | 23 |
| Classic France | 903 | 23 |
| Classic Germany | 904 | 23 |
| Classic Italy | 905 | 23 |
| Classic Netherlands | 906 | 23 |
| Classic Argentina | 908 | 23 |
| Classic Brazil | 907 | 23 |

### 2.1 Inventario PS3: alias e IDs

Esta tabla es un índice de los registros del CSV. **No implica que todos los alias ya estén identificados con un nombre real.** Para evitar repetir errores anteriores, solo se asigna nombre real cuando hay una fuente que identifica el alias exacto.

#### Classic England (equipo 902)

1. `SIYANEN` — ID `66344` (offset jugador: `0x130B5C`)
2. `ADION` — ID `66355` (offset jugador: `0x130DF0`)
3. `SUMERSLADE` — ID `66345` (offset jugador: `0x130C38`)
4. `KILCAN` — ID `66346` (offset jugador: `0x130D14`)
5. `SAINTPEALER` — ID `67472` (offset jugador: `0x13682C`)
6. `IMGHE` — ID `67868` (offset jugador: `0x138640`)
7. `PLYGUTS` — ID `96720` (offset jugador: `0x14D9B4`)
8. `MALMORAN` — ID `66360` (offset jugador: `0x130ECC`)
9. `GALBONE` — ID `68362` (offset jugador: `0x13D2BC`)
10. `IL RANCE` — ID `96721` (offset jugador: `0x14DA90`)
11. `SHIRARE` — ID `67493` (offset jugador: `0x136AC0`)
12. `SHELEARN` — ID `68355` (offset jugador: `0x13CF4C`)
13. `MOLNA` — ID `68366` (offset jugador: `0x13D550`)
14. `LE DOE` — ID `67435` (offset jugador: `0x1364BC`)
15. `SALTON` — ID `68358` (offset jugador: `0x13D028`)
16. `WALKERS` — ID `106566` (offset jugador: `0x16A208`)
17. `RODEN` — ID `68363` (offset jugador: `0x13D398`)
18. `HORNER` — ID `68361` (offset jugador: `0x13D1E0`)
19. `CHIRINGBONE` — ID `68368` (offset jugador: `0x13D62C`)
20. `SHILECON` — ID `67423` (offset jugador: `0x136228`)
21. `BURDNER` — ID `96722` (offset jugador: `0x14DB6C`)
22. `WAROL` — ID `68360` (offset jugador: `0x13D104`)
23. `LINDEN` — ID `68364` (offset jugador: `0x13D474`)

#### Classic France (equipo 903)

1. `BATHEZ` — ID `66410` (offset jugador: `0x131688`)
2. `DAIRSELL` — ID `66411` (offset jugador: `0x131764`)
3. `BRUIN` — ID `67667` (offset jugador: `0x13727C`)
4. `TELIN` — ID `66414` (offset jugador: `0x1319F8`)
5. `LIRAZAL` — ID `66413` (offset jugador: `0x13191C`)
6. `DEROEM` — ID `67525` (offset jugador: `0x136D54`)
7. `KATANYFU` — ID `68548` (offset jugador: `0x13E234`)
8. `POOROE` — ID `66415` (offset jugador: `0x131AD4`)
9. `ZIROM` — ID `66419` (offset jugador: `0x131C8C`)
10. `DJIUTALEFF` — ID `66418` (offset jugador: `0x131BB0`)
11. `DERRAI` — ID `67617` (offset jugador: `0x136FE8`)
12. `LINGNE` — ID `68057` (offset jugador: `0x13B4A8`)
13. `LEGHASCI` — ID `66412` (offset jugador: `0x131840`)
14. `BOLQUE` — ID `68313` (offset jugador: `0x13C268`)
15. `SAROMOL` — ID `67764` (offset jugador: `0x137CCC`)
16. `ARGU` — ID `68314` (offset jugador: `0x13C344`)
17. `CALMELA` — ID `66422` (offset jugador: `0x131D68`)
18. `PROQUINEI` — ID `68319` (offset jugador: `0x13C420`)
19. `KOPO` — ID `68327` (offset jugador: `0x13C6B4`)
20. `GUYRONTIN` — ID `100129` (offset jugador: `0x155A9C`)
21. `PUTAM` — ID `68320` (offset jugador: `0x13C4FC`)
22. `CALCOMA` — ID `68321` (offset jugador: `0x13C5D8`)
23. `FONTAIL` — ID `68331` (offset jugador: `0x13C790`)

#### Classic Germany (equipo 904)

1. `HUBER` — ID `66542` (offset jugador: `0x132C04`)
2. `KOLMANN` — ID `67746` (offset jugador: `0x137B14`)
3. `MALETZ` — ID `67867` (offset jugador: `0x138564`)
4. `BURCKLAND` — ID `67948` (offset jugador: `0x139BBC`)
5. `ZONER` — ID `75143` (offset jugador: `0x147604`)
6. `JERNISCH` — ID `67765` (offset jugador: `0x137DA8`)
7. `REUNSARA` — ID `69146` (offset jugador: `0x13EFF4`)
8. `ZIEDE` — ID `66557` (offset jugador: `0x132F74`)
9. `DARTLEY` — ID `66549` (offset jugador: `0x132CE0`)
10. `MEYNO` — ID `69984` (offset jugador: `0x140200`)
11. `BILKOS` — ID `66552` (offset jugador: `0x132E98`)
12. `KOETHLA` — ID `100130` (offset jugador: `0x155B78`)
13. `ITZMOLER` — ID `67861` (offset jugador: `0x1382D0`)
14. `BEHRENGAUNA` — ID `67940` (offset jugador: `0x139928`)
15. `HEMTON` — ID `100131` (offset jugador: `0x155C54`)
16. `BNARCK` — ID `67949` (offset jugador: `0x139C98`)
17. `SLOEGER` — ID `67782` (offset jugador: `0x137F60`)
18. `HOEITOR` — ID `73787` (offset jugador: `0x145C3C`)
19. `REWTELIZE` — ID `67941` (offset jugador: `0x139A04`)
20. `LISAGAWSKI` — ID `67955` (offset jugador: `0x139D74`)
21. `CLANTZGAN` — ID `67891` (offset jugador: `0x139090`)
22. `VAUNER` — ID `67956` (offset jugador: `0x139E50`)
23. `MJARNIE` — ID `67946` (offset jugador: `0x139AE0`)

#### Classic Italy (equipo 905)

1. `ZORU` — ID `68333` (offset jugador: `0x13C86C`)
2. `BAROINI` — ID `68344` (offset jugador: `0x13CB00`)
3. `CORSACOUPE` — ID `67687` (offset jugador: `0x137510`)
4. `VAYENGODDO` — ID `96781` (offset jugador: `0x14E170`)
5. `MAJUZHENI` — ID `66499` (offset jugador: `0x132600`)
6. `DINMO BRATTO` — ID `67704` (offset jugador: `0x13795C`)
7. `ALMELINI` — ID `66503` (offset jugador: `0x1326DC`)
8. `BESNOLA` — ID `100136` (offset jugador: `0x155D30`)
9. `DORAMORE` — ID `72685` (offset jugador: `0x144BE8`)
10. `LON BARRON` — ID `67880` (offset jugador: `0x138D20`)
11. `VERRONI` — ID `67887` (offset jugador: `0x138FB4`)
12. `ZERVBO` — ID `68354` (offset jugador: `0x13CE70`)
13. `PALUNCA` — ID `67860` (offset jugador: `0x1381F4`)
14. `FENORRA` — ID `67676` (offset jugador: `0x137434`)
15. `BENBOLI` — ID `68346` (offset jugador: `0x13CBDC`)
16. `DE LIBRO` — ID `66505` (offset jugador: `0x1327B8`)
17. `TAUGANI` — ID `68339` (offset jugador: `0x13C948`)
18. `MAROGHI` — ID `68352` (offset jugador: `0x13CD94`)
19. `SORUA` — ID `67438` (offset jugador: `0x136598`)
20. `LOGGU` — ID `68343` (offset jugador: `0x13CA24`)
21. `VILENI` — ID `66518` (offset jugador: `0x132894`)
22. `CACCILI` — ID `104005` (offset jugador: `0x15EE6C`)
23. `RICCHINI` — ID `68350` (offset jugador: `0x13CCB8`)

#### Classic Netherlands (equipo 906)

1. `DE HOME` — ID `67434` (offset jugador: `0x1363E0`)
2. `TYUTAU` — ID `66455` (offset jugador: `0x131E44`)
3. `FIL DA BUUNI` — ID `66456` (offset jugador: `0x131F20`)
4. `RAIGINAR` — ID `66458` (offset jugador: `0x131FFC`)
5. `HOFU` — ID `66460` (offset jugador: `0x1321B4`)
6. `WELTAR` — ID `66469` (offset jugador: `0x132448`)
7. `DARIT` — ID `66459` (offset jugador: `0x1320D8`)
8. `BEMKAP` — ID `67428` (offset jugador: `0x136304`)
9. `RON DA BUUNI` — ID `66470` (offset jugador: `0x132524`)
10. `ORHAIMNALZ` — ID `66464` (offset jugador: `0x13236C`)
11. `CREIBAAD` — ID `66462` (offset jugador: `0x132290`)
12. `VON HEIKEMEN` — ID `67914` (offset jugador: `0x13916C`)
13. `ROMAAL KULTAN` — ID `67915` (offset jugador: `0x139248`)
14. `KJUNA` — ID `67927` (offset jugador: `0x139694`)
15. `WALTOOR` — ID `67919` (offset jugador: `0x139400`)
16. `JALTANG` — ID `68601` (offset jugador: `0x13E3EC`)
17. `JORME` — ID `100138` (offset jugador: `0x155E0C`)
18. `RAUKOORES` — ID `67916` (offset jugador: `0x139324`)
19. `NIILSENTZ` — ID `67934` (offset jugador: `0x13984C`)
20. `GULAAS` — ID `67924` (offset jugador: `0x1395B8`)
21. `CWARIM` — ID `67933` (offset jugador: `0x139770`)
22. `VON BOLSEN` — ID `67923` (offset jugador: `0x1394DC`)
23. `VAN OOIDORK` — ID `68068` (offset jugador: `0x13B660`)

#### Classic Argentina (equipo 908)

1. `PULZATO` — ID `67980` (offset jugador: `0x13A97C`)
2. `RUNZAL` — ID `67981` (offset jugador: `0x13AA58`)
3. `SEMINI` — ID `67270` (offset jugador: `0x135620`)
4. `CHIERO` — ID `67689` (offset jugador: `0x1376C8`)
5. `SILJOME` — ID `67271` (offset jugador: `0x1356FC`)
6. `ROGUEIRO` — ID `67691` (offset jugador: `0x1377A4`)
7. `GULY LOMER` — ID `67285` (offset jugador: `0x135C24`)
8. `CAMIRRA` — ID `68434` (offset jugador: `0x13D99C`)
9. `MALGANI` — ID `67989` (offset jugador: `0x13ADC8`)
10. `BOLIBO` — ID `67744` (offset jugador: `0x137A38`)
11. `BAQUISTATA` — ID `67277` (offset jugador: `0x135990`)
12. `FEREM` — ID `68001` (offset jugador: `0x13B3CC`)
13. `PALTEZA` — ID `67991` (offset jugador: `0x13AF80`)
14. `VIGHATZ` — ID `67280` (offset jugador: `0x135B48`)
15. `SOIM` — ID `67279` (offset jugador: `0x135A6C`)
16. `CURALLE` — ID `67984` (offset jugador: `0x13AB34`)
17. `BARENQUA` — ID `67985` (offset jugador: `0x13AC10`)
18. `CALASSI` — ID `67996` (offset jugador: `0x13B138`)
19. `ANLLEROZ` — ID `67995` (offset jugador: `0x13B05C`)
20. `BUJUTAVA` — ID `67988` (offset jugador: `0x13ACEC`)
21. `BAZQUENI` — ID `67990` (offset jugador: `0x13AEA4`)
22. `DIORAZ` — ID `67999` (offset jugador: `0x13B214`)
23. `QUERANT` — ID `68000` (offset jugador: `0x13B2F0`)

#### Classic Brazil (equipo 907)

1. `TARALM` — ID `67862` (offset jugador: `0x1383AC`)
2. `ALDAHILLA` — ID `67168` (offset jugador: `0x134D88`)
3. `RICALRO` — ID `104003` (offset jugador: `0x15ED90`)
4. `JIRJONHO` — ID `76705` (offset jugador: `0x147E9C`)
5. `LEYMAURO` — ID `67688` (offset jugador: `0x1375EC`)
6. `MALO SILA` — ID `67537` (offset jugador: `0x136E30`)
7. `DORTE` — ID `67870` (offset jugador: `0x1387F8`)
8. `RASAN` — ID `67876` (offset jugador: `0x138B68`)
9. `ZILCAO` — ID `101405` (offset jugador: `0x1589E0`)
10. `BENAR` — ID `68775` (offset jugador: `0x13ED60`)
11. `ROZERIO` — ID `67166` (offset jugador: `0x134CAC`)
12. `LEMON` — ID `67958` (offset jugador: `0x139F2C`)
13. `ZALBO` — ID `67159` (offset jugador: `0x13493C`)
14. `CASHOO` — ID `67161` (offset jugador: `0x134A18`)
15. `BREVEL` — ID `106567` (offset jugador: `0x16A2E4`)
16. `COLSEISO` — ID `67173` (offset jugador: `0x134F40`)
17. `SALMAIO` — ID `67172` (offset jugador: `0x134E64`)
18. `ZILRE` — ID `67966` (offset jugador: `0x13A29C`)
19. `ELIMELTO` — ID `68872` (offset jugador: `0x13EE3C`)
20. `PALM` — ID `67975` (offset jugador: `0x13A6E8`)
21. `GANARRIN` — ID `67978` (offset jugador: `0x13A8A0`)
22. `CAMRE` — ID `67968` (offset jugador: `0x13A454`)
23. `MIRACIR` — ID `68602` (offset jugador: `0x13E4C8`)

### 2.2 Identificaciones que deben preservarse

- **Classic Argentina:** `MALGANI` = Diego Maradona, ID `67989`, posición 9 del bloque, offset de registro `0x13ADC8`. Esta equivalencia está corroborada por la lista clásica de PES 2010 y la wiki japonesa de WE Playmaker 2010.
- **Classic Argentina:** `BAZQUENI` no es Maradona; es Jorge Valdano, ID `67990`, posición 21, offset `0x13AEA4`.
- **Classic England:** `SIYANEN` = David Seaman, ID `66344`; `ADION` = Tony Adams, ID `66355`; `SUMERSLADE` = Gareth Southgate, ID `66345`. Las equivalencias de alias se documentan en las guías de nombres clásicos de PES 2010/2011.
- **Classic France:** `BATHEZ` = Fabien Barthez, ID `66410`; `ZIROM` = Zinedine Zidane, ID `66419`.
- **Classic Germany:** `HUBER` = Oliver Kahn, ID `66542`; `MALETZ` = Lothar Matthäus, ID `67867`.
- **Classic Italy:** `LON BARRON` = Roberto Baggio, ID `67880`.
- **Classic Netherlands:** `TYUTAU` = Jaap Stam, ID `66455`; `BEMKAP` = Dennis Bergkamp, ID `67428`.
- **Classic Brazil:** `ROZERIO` = Romário, ID `67166`; `PALM` = Pelé, ID `67975`.

Las asignaciones anteriores son puntos de partida documentados, no autorización para inferir los restantes por posición o por parecido fonético. En especial, las listas de PES 2010, PES 2011 y WE Playmaker 2010 muestran variantes en nombres y composición de planteles.

### 2.3 Fuentes externas para las equivalencias clásicas

- [PES Classic National Team Players — PES Mastery (PES 2010)](https://pesmastery.com/pes-classic-national-team-players/): Inglaterra, Francia, Alemania, Italia, Países Bajos, Argentina y Brasil.
- [PES 2011 Classic Player Names Guide](https://www.scribd.com/document/922213072/Classic-Players-of-PES-2011): variante de los equipos clásicos, útil para alias como `SHELEARN`, `MOLNA`, etc.
- [WE Playmaker 2010 wiki — Classic Teams](https://w.atwiki.jp/wepm2010/pages/50.html): lista japonesa con nombre ficticio y nombre real para Argentina y Brasil.
- [Nombres reales de seleccionados PES2010 — PesSoccerWorld](https://foro.pesoccerworld.com/viewtopic.php?t=90355): lista comunitaria adicional; debe contrastarse por alias exacto.


## 1.4 Cruce adicional con `IDPlayers.ini`: candidatos sin enlace al bloque PS3

Hice un segundo cruce exacto de los nombres escritos en `Fakes.ini` contra las claves de `IDPlayers.ini`. Aparecieron estos resultados textuales adicionales:

| Equipo | Nombre en Fakes.ini | IDPlayers.ini | Validación contra los 23 IDs del bloque |
|---|---|---:|---|
| China | Zhou Hai Bin | 6903 | No aparece en el bloque exportado de China |
| Irán | DONA | 75035 | No aparece en el bloque exportado de Irán |
| Uzbekistán | Denisov | 32888 | No aparece en el bloque exportado de Uzbekistán |
| Bahréin | John | 36958 | Coincidencia demasiado genérica; descartada como identificación |

Estos resultados **no se incorporan como equivalencias de jugador de la selección** porque el ID no está presente en el bloque PS3 correspondiente. Son pistas de búsqueda, no asignaciones. La ausencia puede indicar una diferencia entre la lista nominal de `Fakes.ini`, el catálogo global de IDs y la variante concreta del bloque PS3.

## 3. Selecciones asiáticas del catálogo sin bloque en Fakes.ini

`IDTeams.ini` también contiene:
- Australia — ID 57.
- Japón — ID 52.
- Corea del Sur — ID 53.

No tienen una sección propia en el conjunto de 46 planteles de `Fakes.ini` auditado. No se asignan planteles a partir de otros archivos hasta localizar su bloque específico.

## 4. Errores de interpretación que quedan descartados

1. No asumir que el orden de los nombres en `Fakes.ini` es el orden de los 23 IDs del bloque PS3.
2. No interpretar `number_byte_candidate` como dorsal confirmado.
3. No asignar un nombre real por similitud fonética del alias.
4. No mezclar listas WECN, PES 2010, PES 2011 y WE Playmaker 2010 como si fueran una única versión idéntica.
5. No identificar a Maradona como `BAZQUENI`: la equivalencia correcta es `MALGANI` → Maradona → ID 67989.

## 5. Próximos pasos

1. Buscar coincidencias adicionales de los nombres de `Fakes.ini` contra todos los campos del registro PS3 (nombre latino, nombre de camiseta y nombre de IDPlayers), no solo contra un campo.
2. Para los clásicos, construir una tabla alias → nombre real → ID solo cuando coincidan el alias exacto y la variante del plantel.
3. Para Asia, validar los 13 planteles contra fuentes de la temporada 2009/2010, sin unir por dorsal cuando haya discrepancias.
4. Localizar los bloques de Australia, Japón y Corea del Sur fuera de `Fakes.ini`.
5. Mantener este informe en solo lectura y conservar los offsets para que cada correspondencia pueda verificarse en el BIN.

## 6. Trazabilidad

Este informe se generó cruzando los archivos actuales de la rama principal del repositorio el 2026-12-12. No se modificaron `Fakes.ini`, `IDTeams.ini`, `WE2010_rosters_con_numero.csv`, `Players_AOKI.csv` ni ningún BIN.


---

## 3. Anexo 2026-12-12 — cruce de alias asiáticos con fuentes PES 2010

Se añadió el archivo [CRUCE_IDENTIDADES_ASIA_ALIAS_2010.csv](CRUCE_IDENTIDADES_ASIA_ALIAS_2010.csv). Cruza el alias e ID del bloque PS3 con listas externas de nombres ficticios/reales. **El ID y el alias PS3 siempre proceden de WE2010_rosters_con_numero.csv; el nombre real y su grafía se conservan tal como aparecen en la fuente externa.**

### 3.1 Resultado cuantitativo

El inventario asiático auditado contiene 13 selecciones × 23 puestos = **299 registros**. El nuevo CSV contiene 238 asignaciones documentadas:

| Clasificación | Registros | Criterio |
|---|---:|---|
| alias_exact_2010 | 227 | La fuente externa publica el mismo alias ficticio y su correspondencia. |
| direct_real_name | 6 | El alias del BIN ya es el nombre real; incluye las seis coincidencias exactas documentadas previamente. |
| alias_variant_2010 | 4 | La fuente tiene una pequeña variante ortográfica del alias; se conserva como probable, no exacta. |
| source_uncertain | 1 | La propia fuente marca la identificación con interrogantes. |
| **Total con entrada en el CSV** | **238** | 233 de las entradas son exactas/directas; 5 requieren reserva. |
| **Sin correspondencia incorporada** | **61** | No hay una asignación suficientemente respaldada en estas fuentes. |

Distribución por selección:

| Selección | Asignaciones | Pendientes |
|---|---:|---:|
| Bahrain | 6 | 17 |
| China | 11 | 12 |
| Iran | 17 | 6 |
| Iraq | 19 | 4 |
| Kuwait | 16 | 7 |
| North Korea | 16 | 7 |
| Oman | 19 | 4 |
| Qatar | 22 | 1 |
| Saudi Arabia | 23 | 0 |
| Syria | 23 | 0 |
| Thailand | 22 | 1 |
| UAE | 21 | 2 |
| Uzbekistan | 23 | 0 |
| **Total** | **238** | **61** |

### 3.2 Fuentes externas utilizadas

- [PesIdolo — Nombres reales de selecciones y equipos sin licencia PES 2010](https://pesidolo.foroactivo.com/t25-nombres-reales-de-selecciones-y-equipos-sin-licencia-pes-2010), publicado en diciembre de 2009. Aporta correspondencias de alias para las selecciones asiáticas, aunque deja algunos casos con ???.
- [PeSoccerWorld — nombres de jugadores después de la actualización de Konami](https://foro.pesoccerworld.com/viewtopic.php?t=102204), hilo de junio de 2010. Es especialmente útil para Kuwait, Omán, Arabia Saudita, Siria, Tailandia, UAE y Uzbekistán. También contiene actualizaciones explícitas posteriores dentro del propio hilo.
- [PESPatchs — All Unlicensed National, Classic & Unlockable Players Real Names](https://pespatchs.com/2009/04/all-unlicenced-national-classic-unlockable-players-real-names.html), fuente de PES 2009 usada solo donde el alias coincide y no se encontró una contradicción más reciente.
- [PESPatchs — PES2010 Real Player Names by WECN](https://pespatchs.com/2009/10/pes2010-real-player-names-by-wecn.html), usada para contrastar nombres reales ya licenciados o escritos directamente en el BIN; no se utilizó el dorsal como clave para enlazar registros.

### 3.3 Variantes y reservas que no deben confundirse con coincidencias exactas

Las cuatro variantes incluidas con estado alias_variant_2010 son:

- Saudi Arabia: SIAZOIL ↔ la fuente escribe Siazol.
- UAE: MOHIT QASSIS ↔ la fuente escribe Mohit Qassi.
- UAE: SALE MKHAILO ↔ la fuente escribe Sale Mkahlo.
- UAE: FAISIL KHELIE ↔ la fuente escribe Faisal Khele.

La entrada AHADORAM (UAE) queda en source_uncertain: la fuente propone Amer Abdulrahman, pero lo acompaña con interrogantes. No debe tratarse como confirmación.

Hay dos discrepancias entre listas de distintas actualizaciones que se resolvieron conservando la referencia más específica y posterior del hilo de junio de 2010:

- SALSROI: una lista anterior lo vincula con Nirut Surasiang; el hilo de junio de 2010 agrega explícitamente la actualización SALSROI — Anon Sangsanoi. El CSV conserva esta última y la discrepancia queda documentada.
- SOMARI: una lista PES 2009 lo relaciona con Said Khariri; el hilo de junio de 2010 lo identifica como Saud Ali Khariri. El CSV conserva la forma del hilo posterior.

Los nombres incompletos que publica una fuente (por ejemplo, solo apellido o transliteración abreviada) no se expandieron con datos externos adicionales.

### 3.4 Pendientes por alias PS3

Estos 61 registros permanecen sin identidad asignada en el CSV:

- **Bahrain (17):** JARAN, HURES RAPA, ANIMAN, ARBOMALE, FOR AIKE, SANMEI, MOHMOD JAI, HUKONMER, SALIK IGZA, AFITOG, JONATHANG, ALIKAMALA, MKHAILO FURTO, A. MASTIQI, ALDARABEN, ALDARASIK, A. RUBAIH.
- **China (12):** YAO ZOU, DONG WAN, ZHANG PONG, ROI HANG, JIA KUAN, JIU NIYI, XU JINWEI, ZEMA QING, MON JOUXIN, ZHANG XIRUI, HAU JARNAN, GAM LANG.
- **Iran (6):** KIRICAS, HENBORI, HARANOFI, KHLOSNERI, TAYRGER, BOGODANI.
- **Iraq (4):** MULAKAZAM, AJIN MANDIK, KHAMGHA, DEIT AGMAL.
- **Kuwait (7):** ANHERGHA, AN KEDOU, AN GEOLI, JESMAHN, SIHOL, KHALMAHDO, ARAHMED.
- **North Korea (7):** RI KOUHAN, PAK UNDOK, SO CHUNCHOK, YON YU JIN, RIN KAN HU, PAL SOK CHU, KINU MUIL.
- **Oman (4):** AHMAN, RASLOW, BAMEN ROBERK, M. ROBERK.
- **Qatar (1):** KHAYAN IBIOM.
- **Thailand (1):** SUMINE.
- **UAE (2):** MAYTERE, AWAYBA.

Saudi Arabia, Syria y Uzbekistan no tienen pendientes dentro de este cruce; esto significa que hay una correspondencia para cada alias de esos bloques en las fuentes consultadas, no que las fuentes sean infalibles ni que se haya probado cada identidad dentro del ejecutable.

### 3.5 Límites y correcciones metodológicas

- El CSV no usa number_byte_candidate ni el dorsal de una guía como clave de identidad.
- Las asignaciones con variante o incertidumbre están etiquetadas y no se cuentan como exactas.
- La lista de PES 2010 WECN es una plantilla de nombres reales, no una tabla universal de alias; no se cruzaron sus dorsales contra posiciones del BIN.
- La tabla previa del chat que presentaba Bahrain, China, Iran e Iraq como 23/23 no se incorporó: no tenía respaldo de alias exacto para todos los registros.
- Tampoco se incorporó la cifra anterior de 160/161 para los equipos clásicos. Esa parte necesita una nueva pasada de verificación independiente antes de modificar el inventario clásico.

No se modificó ningún BIN, CSV fuente ni archivo de juego. Este anexo y el CSV son documentación de investigación; las asignaciones no se aplicaron a los registros binarios.

---

## 3.6 Anexo 2026-12-13 — segunda pasada sobre los 61 alias pendientes

Se amplió `CRUCE_IDENTIDADES_ASIA_ALIAS_2010.csv` con **37 filas nuevas**, cruzando cada alias e ID contra el inventario PS3 raíz `WE2010_rosters_con_numero.csv`. El ID se toma de ese inventario; la equivalencia se conserva tal como la publica la fuente. No se usó el byte candidato de dorsal ni el orden del plantel para asignar identidades.

### Resultado actualizado

El CSV pasa de 238 a **275 filas**. La clasificación acumulada queda así:

| Clasificación | Filas | Interpretación |
|---|---:|---|
| `alias_exact_2010` | 254 | Alias explícito en una fuente PES 2010 |
| `direct_real_name` | 6 | Alias PS3 ya escrito como nombre real |
| `alias_variant_2010` | 5 | Variante ortográfica pequeña; probable, no exacta |
| `source_uncertain` | 10 | La fuente incluye interrogantes, alternativas o discrepancias |
| **Total** | **275** | Filas documentadas, no todas confirmaciones |

Los 10 registros `source_uncertain` no deben contarse como identidades confirmadas. Quedan **24 alias sin ninguna fila candidata** y otros 10 con candidato dudoso: **34 casos todavía abiertos** si el criterio es exigir una identidad fiable.

### Distribución por selección

| Selección | Filas en CSV | Alias sin fila |
|---|---:|---:|
| Bahrain | 20 | 3 |
| China | 22 | 1 |
| Iran | 23 | 0 |
| Iraq | 20 | 3 |
| Kuwait | 16 | 7 |
| North Korea | 21 | 2 |
| Oman | 19 | 4 |
| Qatar | 22 | 1 |
| Saudi Arabia | 23 | 0 |
| Syria | 23 | 0 |
| Thailand | 22 | 1 |
| UAE | 21 | 2 |
| Uzbekistan | 23 | 0 |
| **Total** | **275** | **24** |

### Nuevas correspondencias con apoyo explícito de PES 2010

- **Bahrain:** JARAN → Jaffer; HURES RAPA → Hussain Ali Baba; ANIMAN → Adnan; ARBOMALE → Abdullah Omar; FOR AIKE → Fouzi Ayesh; SANMEI → Salmeen; MOHMOD JAI → Mahmood Jalal; HUKONMER → M. Hubail; SALIK IGZA → Salman Isa; A. MASTIQI → Al-Marzooqi; ALDARASIK → Abdullatif; A. RUBAIH → A. Hubail.
- **China:** DONG WAN → Dong Wang; ZHANG PONG → Zhao Peng; ROI HANG → Rong Hao; JIA KUAN → Yang Hao; JIU NIYI → Du Wen Hui; ZEMA QING → Zheng Chen; MON JOUXIN → Wan Houliang; ZHANG XIRUI → Zhao Xu Ri; HAU JARNAN → Huang Bo Ren; GAM LANG → Gao Lin.
- **Iran:** KIRICAS → S.M. Rahmati; HENBORI → Kh. Heydari; HARANOFI → Hajsafi; TAYRGER → Talebloo; BOGODANI → Borhani.

La grafía de las fuentes se mantiene deliberadamente abreviada cuando así aparece (por ejemplo, “Jaffer”, “Adnan” o “Salmeen”); no se expande con nombres completos de otra edición.

### Variantes y casos dudosos incorporados con reserva

- **China — YAO ZOU:** PesIdolo escribe “Yao Zho” → Yang Zhi. Se incorporó como `alias_variant_2010`, no como coincidencia literal.
- **Bahrain — AFITOG:** PesIdolo propone “Ayyad”, mientras una lista posterior marcada “solo PES 2011” asocia Afitog con Abdulla Baba Fatadi. Se conserva como `source_uncertain`.
- **Bahrain — JONATHANG:** PesIdolo solo escribe “John”; la lista posterior PES 2011 lo amplía como Jaycee John. Se conserva como `source_uncertain`.
- **Iran — KHLOSNERI:** PesIdolo (PES 2010) propone Kazemi, mientras Evo-Web (PES 2010) propone Khalatbari. Se registran ambas alternativas, sin elegir una.
- **Iraq — MULAKAZAM:** PesIdolo propone Mutashar con interrogantes.
- **North Korea:** RI KOUHAN → Ri Kwang Chon; SO CHUNCHOK → So Kwang Chol; YON YU JIN → Jong Chol Min / Jon Kwang Ik; RIN KAN HU → Ri Kwang Hyok; PAL SOK CHU → Pak Song Chol. La fuente acompaña estas propuestas con interrogantes; todas permanecen `source_uncertain`.

### Pendientes sin candidato suficiente

- **Bahrain (3):** ALIKAMALA, MKHAILO FURTO, ALDARABEN.
- **China (1):** XU JINWEI.
- **Iraq (3):** AJIN MANDIK, KHAMGHA, DEIT AGMAL.
- **Kuwait (7):** ANHERGHA, AN KEDOU, AN GEOLI, JESMAHN, SIHOL, KHALMAHDO, ARAHMED.
- **North Korea (2):** PAK UNDOK, KINU MUIL.
- **Oman (4):** AHMAN, RASLOW, BAMEN ROBERK, M. ROBERK.
- **Qatar (1):** KHAYAN IBIOM.
- **Thailand (1):** SUMINE.
- **UAE (2):** MAYTERE, AWAYBA.

### Fuentes y control de versiones

- [PesIdolo — Nombres reales de selecciones y equipos sin licencia PES 2010](https://pesidolo.foroactivo.com/t25-nombres-reales-de-selecciones-y-equipos-sin-licencia-pes-2010), especialmente los bloques de Bahréin, China, Irán, Irak, Kuwait y Corea del Norte.
- [Evo-Web — Editing List PES 2010](https://evoweb.uk/threads/editing-list-pes-2010.54897/), intervención del 25 de octubre de 2009 con las equivalencias iraníes; documenta la discrepancia de KHLOSNERI y la lectura HENBORI → Kh. Heydari.
- [SoccerGamers — Selecciones PES 2011](https://soccergmaers.blogspot.com/2015/01/), consultada solo para explicar algunas diferencias posteriores de Bahréin. No se mezclaron esas asignaciones de PES 2011 con el conjunto PES 2010 como si fueran la misma versión.

**Criterio conservado:** una correspondencia posterior de PES 2011/2012 puede servir como pista, pero no sustituye una fuente de PES 2010 ni se usa para cerrar automáticamente un caso. No se modificó ningún BIN, plantilla original ni archivo del juego.

---

## 3.7 Anexo 2026-12-13 — tercera pasada y cobertura total del inventario asiático

Una segunda fuente comunitaria extensa de PES 2010 (hilo de EOL, octubre de 2009) permitió añadir otras 24 filas y mejorar una clasificación anterior. Se volvió a comprobar cada alias contra el registro PS3 raíz antes de escribirlo. El CSV queda con **299 filas para los 299 puestos** de las 13 selecciones auditadas.

### Estado acumulado del CSV

| Clasificación | Filas | Estado |
|---|---:|---|
| `alias_exact_2010` | 273 | Coincidencia explícita del alias en fuente PES 2010 |
| `direct_real_name` | 6 | Nombre real ya presente en el alias PS3 |
| `alias_variant_2010` | 7 | Variante ortográfica pequeña |
| `source_uncertain` | 13 | Alternativa, discrepancia, nombre incompleto o contexto indirecto |
| **Total** | **299** | Cobertura de los 299 puestos |

La cobertura es 299/299 en cuanto a filas documentales, pero **no equivale a 299 identidades confirmadas**. Hay 13 filas `source_uncertain`; las 7 variantes tampoco son coincidencias literales. Las 279 filas exactas/directas son el subconjunto de mayor confianza.

### Correspondencias nuevas incorporadas

- **Bahrain:** ALIKAMALA → Ahmed Khamis (exacta en EOL); MKHAILO FURTO queda como candidato conflictivo (Mohamed Bahzad / M. Hussain); ALDARABEN queda como candidato incompleto (Abdulrahman).
- **China:** XU JINWEI → Shao Jiayi se incorpora solo como candidato dudoso porque la fuente lo lista en la sección PES-Shop 2010, no en la plantilla de la selección.
- **Iraq:** MULAKAZAM → Mutashar pasa de dudoso a exacto según EOL; AJIN MANDIK → Mahdi Karim Ajeel; KHAMGHA → Muayad Khalid; DEIT AGMAL → Abdul-Wahab Abu Al-Hail.
- **Kuwait:** AN KEDOU → Bader Al Mutawa; AN GEOLI → Khaled Al Fadhli; JESMAHN → Waleed Ali Al Jumah; SIHOL → Jarah Al Ataiqi; ARAHMED → Ahmad Ajab. KHALMAHDO se incorpora como variante de la grafía fuente KHALIMADHO → Khalaf Ahmed. ANHERGHA queda dudoso: EOL lo relaciona con Muhamad Jarragh, pero eso duplica JIGLLA → Mohamed Jarragh y otra lista posterior lo relaciona con Saleh Al-Hendi.
- **North Korea:** PAK UNDOK → Pak Nam Chol; KINU MUIL → Kim-Kum Il.
- **Oman:** AHMAN → Issam Al-Sinani; RASLOW → Hassan Rabia; BAMEN ROBERK → Badar Mubarak; M. ROBERK → Mohamed Mubarek.
- **Qatar:** KHAYAN IBIOM → Khalfan Ibrahim.
- **Thailand:** SUMINE se incorpora como variante de SUMNE → Sakda Joemdee.
- **UAE:** MAYTERE → Abdullah Malallah; AWAYBA → Ali Al-Wehaibi.

### Fuentes adicionales

- [EOL — Option file PES 2010](https://www.elotrolado.net/hilo_option-file-pes-2010-liga-adelante-premier-y-liga-bbva_1312034_s600), especialmente las listas de Bahréin, China, Irán, Irak, Kuwait, Corea del Norte, Omán, Qatar, Tailandia y UAE.
- [PesIdolo — PES-Shop 2010](https://pesidolo.foroactivo.com/t25-nombres-reales-de-selecciones-y-equipos-sin-licencia-pes-2010), usado para registrar XU JINWEI → Shao Jiayi únicamente como candidato indirecto, no como asignación confirmada de la selección.
- [Neoseeker — International Players' Clubs](https://forums.neoseeker.com/43345/t1453523-international-players-clubs/), como comprobación adicional para MAYTERE y AWAYBA.
- Las listas de PES 2011 se usaron solo para explicar discrepancias de edición; no se usaron para cerrar automáticamente una identidad de PES 2010.

### Casos que siguen sin resolución fiable

No quedan alias sin fila documental dentro de los 299 puestos. Eso no elimina las reservas: los 13 casos `source_uncertain` siguen abiertos, y las variantes deben conservar su etiqueta. En particular, no convertir las filas dudosas de Bahréin, China, Irán y Kuwait en nombres confirmados sin una fuente más sólida o una comprobación directa contra la base concreta del juego.

No se modificaron BIN, `Fakes.ini`, plantillas ni archivos del juego; solo el CSV de investigación y esta auditoría.
