# Auditoría de nombres reales — selecciones nacionales sin licencia (WE2010 PS3)

**Estado:** documentación de investigación; no modifica archivos del juego.  
**Base analizada:** `WE2010_rosters_con_numero.csv` y `PLAYER_INDEX_6743.csv` del repositorio.  
**Alcance de esta entrega:** Bosnia y Herzegovina, Montenegro y Serbia (equivalencias reconstruidas); Eslovaquia y Ucrania (inventario del roster y equivalencias candidatas pendientes de validación).

## 1. Criterio y advertencias

- El identificador de jugador de esta auditoría es el `player_id` del índice PS3, no el número de camiseta.
- `roster_index` expresa la posición del registro dentro de la lista del equipo.
- **No interpretar `number_byte_candidate` como dorsal.** La hipótesis quedó refutada con ejemplos de Bosnia y Serbia: ALAZACCHI tiene candidato 12 pero Hasagić llevaba el 1; NARTORAC tiene candidato 4 pero Nadarević llevaba el 13; SRBONIC tiene candidato 4 pero Subotić llevaba el 20. En Montenegro también hay discrepancias.
- Los dorsales de PES Master son datos de su propia ficha/versión de PES 2010. No se deben copiar automáticamente al BIN PS3.
- Las listas de 2009, las fichas de PES Master y la lista retail de 2010 no siempre describen el mismo corte de plantilla. Una discrepancia puede ser una actualización de plantel, no necesariamente un error de identificación.
- La equivalencia de nombre debe distinguirse de la certeza del dorsal, la posición y la apariencia. No completar datos por intuición.

## 2. Bosnia y Herzegovina

**Team ID en `IDTeams.ini`:** 1170.  
**Fakes.ini team ID:** 2.  
**Fuente de roster:** `WE2010_rosters_con_numero.csv`.

| Nombre PS3 | Player ID | Identidad real | Dorsal en PES Master 2010 |
|---|---:|---|---:|
| ALAZACCHI | 98907 | Kenan Hasagić | 1 |
| JAHIĆ | 39610 | Sanel Jahić | 8 |
| NARTORAC | 98915 | Safet Nadarević | 13 |
| SPAHIĆ | 33374 | Emir Spahić | 4 |
| RADVIC | 100758 | Elvir Rahimić | 6 |
| MUJONAVIC | 105489 | Samir Muratović | 5 |
| IGLANIC | 98869 | Senijad Ibričić | 17 |
| SALINAVIC | 95769 | Sejad Salihović | 15 |
| MIKINORIC | 71171 | Zvjezdan Misimović | 10 |
| DZAMQA | 103174 | Edin Džeko | 11 |
| IVODOVIC | 74711 | Vedad Ibišević | 14 |
| STALOVIC | 105490 | Nemanja Supić | 12 |
| MUTOJVAC | 105491 | Adnan Mravac | 3 |
| PDZOLA | 105277 | Boris Pandža | 21 |
| BENSARONIC | 74360 | Džemal Berberović | 2 |
| DARMOJAC | 98925 | Dario Damjanović | 22 |
| BAGTOVNAC | 72024 | Zlatan Bajramović | 16 |
| VJONAVIC | 105278 | Admir Vladavić | 7 |
| PJANIĆ | 37422 | Miralem Pjanić | 18 |
| STONAC | 106393 | Semir Štilić | 19 |
| MEDUNJANIN | 30034 | Haris Medunjanin | 20 |
| ZENEC | 106375 | Ermin Zec | 23 |
| MUSLIMOVIĆ | 33100 | Zlatan Muslimović | 9 |

### Observaciones

- La lista retail de 2010 y la ficha PES Master permiten reconstruir este plantel con alta confianza.
- Algunos registros ya tienen nombre real en el BIN (por ejemplo, JAHIĆ, SPAHIĆ, PJANIĆ, MEDUNJANIN y MUSLIMOVIĆ).
- `Fakes.ini` contiene una variante/plantel más antiguo para Bosnia; no usarlo como diccionario universal del roster actual.
- La columna de dorsal es una referencia externa de PES Master, no una lectura del byte candidato del CSV.

## 3. Montenegro

**Team ID en `IDTeams.ini`:** 1551.  
**Fakes.ini team ID:** 16.

| Nombre PS3 | Player ID | Identidad real | Dorsal PES Master 2010 |
|---|---:|---|---:|
| POGAROGUIC | 72258 | Vukašin Poleksić | 1 |
| BAŠA | 32455 | Marko Baša | 3 |
| BAROSI | 105567 | Radoslav Batak | 5 |
| PARCOVIC | 105566 | Savo Pavićević | 4 |
| VROBAJIC | 105565 | Vladimir Božović | 14 |
| DRINČIĆ | 39562 | Nikola Drinčić | 18 |
| PINKAVIC | 97656 | Milorad Peković | 15 |
| VUKČEVIĆ | 6959 | Simon Vukčević | 7 |
| BOSROCIC | 69275 | Branko Bošković | 11 |
| JOVETIĆ | 38051 | Stevan Jovetić | 8 |
| VUCINIC | 6737 | Mirko Vučinić | 9 |
| MBORAJIC | 105564 | Mladen Božović | 12 |
| JERSVIC | 105570 | Vlado Jeknić | 2 |
| DZAMBOJIC | 105571 | Miodrag Džudović | 13 |
| TAROSEVIC | 105076 | Jovan Tanasijević | 21 |
| PERAJIC | 105569 | Luka Pejović | 22 |
| ZMATOJIC | 105568 | Elsad Zverotić | 23 |
| DENAJIC | 105573 | Ivan Delić | 16 |
| NORSEVIC | 105099 | Mitar Novaković | 6 |
| KATERABAN | 106283 | Mladen Kašćelan | 20 |
| DARGHANVIC | 105574 | Dejan Damjanović | 17 |
| DEKAZPEIC | 73016 | Andrija Delibašić | 10 |
| W. GOUTZCHERIC | 71373 | Vladimir Gluščević | 19 |

### Discrepancias y correcciones importantes

- **JERSVIC = Vlado Jeknić** para el corte de plantilla 2010 que coincide con el roster investigado. Una lista de 2009 lo asocia a Milan Jovanović; no mezclar versiones. La ficha PES Master indica 26 años, 189 cm y defensa central, características compatibles con Jeknić.
- **W. GOUTZCHERIC = Vladimir Gluščević**, no Fatos Bećiraj. La lista retail de 2010 y las características de la ficha (29 años, 190 cm, delantero centro) apoyan Gluščević.
- **KATERABAN = Mladen Kašćelan**; la ficha individual de PES Master identifica la equivalencia.
- **DEKAZPEIC = Andrija Delibašić**; coincide la lista retail y la ficha de PES Master.
- La ficha PES Master muestra además a Pogaroguic, M. Božović, Baša, Batak, Džudović, Tarosevic, Pavićević, V. Božović, Pejović, Zverotić, Novaković, Peković, Denajic, Drinčić, Kašćelan, S. Vukčević, Bošković, Jovetić, Vučinić, Delibašić, Darghanvic y W. Goutzcheric.

## 4. Serbia

**Team ID en `IDTeams.ini`:** 1550.  
**Fakes.ini team ID:** 25.

| Nombre PS3 | Player ID | Identidad real | Nota de dorsal |
|---|---:|---|---|
| STOJKOVIĆ | 34435 | Vladimir Stojković | Nombre real en BIN |
| VIDIĆ | 5029 | Nemanja Vidić | Nombre real en BIN |
| SRBONIC | 105265 | Neven Subotić | PES Master #20 |
| IVANOVIĆ | 36396 | Branislav Ivanović | Nombre real en BIN |
| KOLAROV | 36764 | Aleksandar Kolarov | Nombre real en BIN |
| DEJAN STANKOVIĆ | 1255 | Dejan Stanković | Nombre real en BIN |
| MILIJAŠ | 36384 | Nenad Milijaš | Nombre real en BIN |
| KRUNACCHI | 100759 | Miloš Krasić | PES Master #17 |
| JOVANOVIĆ | 9589 | Milan Jovanović | Nombre real en BIN |
| ZIGIĆ | 8043 | Nikola Žigić | Nombre real en BIN |
| PANTELIC | 7118 | Marko Pantelić | Nombre real en BIN |
| DERJANOVIC | 73580 | Vladimir Dišljenković | Correspondencia de listas 2009; variante de roster |
| ILASEVIC | 105546 | Bojan Isailović | PES Master #12; listas 2009 muestran otro dorsal |
| RUSLANA | 103382 | Antonio Rukavina | PES Master #2 |
| DRAGUTINOVIĆ | 3938 | Ivica Dragutinović | Nombre real en BIN |
| LUKOVIĆ | 34773 | Aleksandar Luković | Nombre real en BIN |
| OBRADOVIĆ | 40009 | Ivan Obradović | Nombre real en BIN |
| KAMCA | 103383 | Gojko Kačar | PES Master #4 |
| NINKOVIĆ | 9429 | Miloš Ninković | Nombre real en BIN |
| KURTAJIC | 101012 | Zdravko Kuzmanović | PES Master #22 |
| Z. TOŠIĆ | 37849 | Zoran Tošić | Nombre real en BIN |
| JANKOVIĆ | 35088 | Boško Janković | Nombre real en BIN |
| LAZOVIĆ | 5617 | Danko Lazović | Nombre real en BIN |

### Observaciones

- `SRBONIC` corresponde a Neven Subotić; la ficha PES Master da #20, 20 años y 193 cm, compatible con el jugador y con la lista WECN.
- `KRUNACCHI` corresponde a Miloš Krasić; PES Master da #17, 24 años y 185 cm.
- `DERJANOVIC` corresponde a Vladimir Dišljenković en la variante documentada en listas de 2009. Una lista retail de 2010 posterior utiliza `DJANAC` para Anđelko Đuričić: es una diferencia de versión.
- `ILASEVIC` corresponde a Bojan Isailović. El dorsal difiere entre fuentes/versiones; conservar el dorsal como pendiente de fijación para el BIN PS3.
- La plantilla PES Master consultada no coincide exactamente con la plantilla PS3: incluye jugadores como Brkić y Petrović, mientras que el CSV PS3 contiene Dišljenković, Isailović, Obradović, Janković y Lazović. No forzar una equivalencia uno-a-uno entre ambas listas.

## 5. Eslovaquia y Ucrania: inventario confirmado, equivalencias aún por validar

La extracción de `WE2010_rosters_con_numero.csv` confirma los siguientes nombres e IDs PS3. La tabla siguiente es un inventario binario, no una afirmación de que todas las equivalencias propuestas en conversaciones anteriores estén ya verificadas. Se debe completar la identidad, fuente, dorsal y confianza jugador por jugador antes de usarla para una modificación.

### Eslovaquia — Team ID 20; Fakes.ini team ID 26

| Nombre PS3 | Player ID |
|---|---:|
| MARCH | 105268 |
| ŠKRTEL | 32828 |
| ĎURICA | 32827 |
| PETRALEK | 105266 |
| MALOV CECF | 74879 |
| KORDAS | 99420 |
| KARMAN | 66675 |
| WEISS | 40284 |
| HAMSIK | 33799 |
| SILANOK | 103388 |
| JONDELEK | 105267 |
| KARMORA | 105547 |
| SAGHENE | 106493 |
| PEROKOS | 70087 |
| ZAGAULIV | 71246 |
| SKEIBA | 103391 |
| SAPARA | 35355 |
| KOMPONEK | 106494 |
| STOCH | 38782 |
| STREMAN | 101749 |
| HOLOŠKO | 32830 |
| VITTEK | 6793 |
| JAGAUQ | 96762 |

### Ucrania — Team ID 30; Fakes.ini team ID 32

| Nombre PS3 | Player ID |
|---|---:|
| PYATOV | 34431 |
| KUCHER | 35498 |
| CHYGRYNSKIY | 31059 |
| KOBIN | 40197 |
| RAKYTSKYI | 40838 |
| TYLASETZK | 68235 |
| MYKHALYK | 33769 |
| NAROKHCHENKO | 75084 |
| IARMOLENKO | 38261 |
| SHEVCHENKO | 1365 |
| MILEVSKYI | 4962 |
| BOGUSH | 38675 |
| RUTOLOV | 75081 |
| KHACHERIDI | 40602 |
| SHEVCHUK | 5036 |
| MADZYUEMIK | 101779 |
| GAI | 5774 |
| GUSIEV | 5742 |
| ROMANIN | 70152 |
| AMLE | 72413 |
| BODOKIN | 70153 |
| HORAMAK | 105283 |
| SEKLASOV | 101856 |

### Nota de control

En la respuesta preliminar anterior se propusieron equivalencias para estos dos equipos. No se elevan aquí a equivalencias confirmadas porque falta adjuntar una comprobación individual trazable para cada registro y resolver las diferencias entre roster PS3 y fichas externas. Se conservan los IDs y nombres tal como salen del CSV, que sí son datos reproducibles.

## 6. Fuentes externas de contraste

Las fuentes siguientes se usaron como referencias de investigación. Son fuentes de versiones y fechas distintas; la fuente citada no implica que todos sus datos describan exactamente el BIN PS3.

- PES Master — Bosnia y Herzegovina, PES 2010: https://www.pesmaster.com/bosnia-and-herzegovina/pes-2010/team/1170/
- PES Master — Serbia, PES 2010: https://www.pesmaster.com/serbia/pes-2010/team/1550/
- PES Master — Montenegro, PES 2010: https://www.pesmaster.com/montenegro/pes-2010/team/1551/
- PesIdolo — lista histórica de nombres reales de selecciones/equipos sin licencia PES 2010 (publicada en 2009): https://pesidolo.foroactivo.com/t25-nombres-reales-de-selecciones-y-equipos-sin-licencia-pes-2010
- WECN — nombres reales de jugadores PES 2010 (2009): https://pespatchs.com/2009/10/pes2010-real-player-names-by-wecn.html
- Lista retail de selecciones sin licencia PES 2011 (octubre de 2010; útil para detectar cambios posteriores respecto de 2009): https://www.fichier-pdf.fr/2010/10/02/pes2011-unlicensed-20squad-lists/
- FIFA Index — Bosnia FIFA 10: https://www.fifaindex.com/team/ Bosnia (consultar la ficha por nombre; base auxiliar, no roster PS3).
- FIFA Index — Serbia FIFA 10: https://www.fifaindex.com/team/ Serbia (consultar la ficha por nombre; base auxiliar, no roster PS3).
- FIFA Index — Montenegro FIFA 10: https://www.fifaindex.com/team/ Montenegro (consultar la ficha por nombre; base auxiliar, no roster PS3).

## 7. Siguientes tareas de investigación

1. Completar las equivalencias de Eslovaquia y Ucrania con fuentes individuales y documentar cualquier variante.
2. Continuar con Gales y Angola; ambos están presentes en el CSV y contienen registros ficticios.
3. Ampliar a las demás selecciones sin licencia usando el mismo formato.
4. Crear un CSV normalizado con `team_id`, `player_id`, nombre PS3, identidad real, dorsal (con fuente/versión), posición, edad, altura, confianza y observaciones.
5. Investigar el significado binario de `number_byte_candidate` sin asignarle semántica de dorsal hasta demostrarlo.

## 8. Reproducibilidad

Los IDs y nombres PS3 de las tablas de roster se obtienen de `WE2010_rosters_con_numero.csv`. Las equivalencias son el resultado de cotejar listas históricas y fichas externas. Antes de editar un jugador, comprobar siempre el `player_id` y el registro de 220 bytes correspondiente en el BIN de destino.
