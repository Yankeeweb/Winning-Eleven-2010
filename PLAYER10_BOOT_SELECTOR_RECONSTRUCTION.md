# Player10: reconstrucción del selector compuesto Boot (offsets 204–205)

## Alcance y fuentes

Reconstrucción estática de `get_Boot` y `set_Boot` en `Player10_il.txt`, contrastada con los 6.678 registros de `Players_AOKI.csv`.

- IL: SHA `3dedcce6a5aafaef186c8f4ba959974445c8158d`.
- CSV: SHA `fe468987326d971eb4ca185fd08135aaa3a6d4df`.
- Solo lectura. No se modificó ningún BIN ni se probó una escritura en el juego.

## 1. Hallazgo principal

Boot no es un ID almacenado directamente en uno de los dos bytes. El setter reconstruido codifica un selector de 5 bits, con:

- Los 3 bits superiores del selector en los bits 5–7 de byte 204.
- Los 2 bits inferiores de grupo en los bits 0–1 de byte 205.
- Los 5 bits inferiores de byte 204 se conservan.
- Los bits 4–7 de byte 205 se conservan.
- El setter también limpia los bits 2–3 del nibble bajo de byte 205 al normalizar el selector.

Esto describe el comportamiento de la DLL; todavía no identifica el nombre visual de cada bota.

## 2. Getter reconstruido

Definiciones:

```
A = playerData[204]
B = playerData[205]
r = B % 16
```

El getter calcula:

| r | Valor devuelto por IL |
|---:|---:|
| 0 | floor(A / 32) |
| 1 | floor((A + 256) / 32) |
| 2 | floor((A + 512) / 32) |
| 3 | floor((A + 769) / 32) |
| 4–15 | Retorna un local sin asignación dentro del método |

Para r = 0, 1 y 2, la fórmula equivale a:

```
Boot = floor(A / 32) + 8*r
```

Para r = 3, la constante IL es **769**, no 768:

```
Boot = floor((A + 769) / 32)
```

El +1 adicional puede provocar un acarreo si A % 32 = 31. En los 6.678 registros Aoki no existe ningún caso con A % 32 = 31, por lo que no aparece ese efecto en la muestra. No debe corregirse la constante sin evidencia adicional.

Para r = 4–15, el IL salta al retorno de un local que no recibe asignación en el cuerpo del getter. En la muestra, los 565 registros de este grupo producen el resultado observado 0. Se documenta como estado no resuelto/no canónico para el getter, no como un ID de bota identificado.

## 3. Setter reconstruido

Para una entrada válida n entre 0 y 31:

```
grupo = floor(n / 8)
subindice = n % 8
residuo204 = A % 32

A' = residuo204 + 32 * subindice
B' = B - (B % 16) + grupo
```

Equivalente a:
- byte 204 conserva su residuo inferior de 5 bits y reemplaza el componente de 3 bits superior;
- byte 205 conserva el nibble superior y reemplaza el nibble inferior por 0, 1, 2 o 3.

La inspección de los tres switch y la rama por defecto del setter confirma que agrupa las entradas 0–7, 8–15, 16–23 y 24–31. La rama por defecto también cubre los valores previos r = 3–15, normalizando el nibble bajo al grupo solicitado.

**Validación matemática:** se simuló esta transformación sobre los 6.678 registros Aoki, para los 32 valores posibles (213.696 casos). Al volver a aplicar el getter, se recuperó exactamente el valor solicitado en los 213.696 casos. Es una validación del modelo IL contra los datos, no una prueba de escritura en PS3.

## 4. Distribución de los grupos del nibble bajo

En los 6.678 registros:

| r = byte205 % 16 | Registros |
|---:|---:|
| 0 | 2.203 |
| 1 | 1.962 |
| 2 | 1.140 |
| 3 | 808 |
| 4 | 513 |
| 5 | 16 |
| 6 | 3 |
| 7 | 0 |
| 8 | 7 |
| 9 | 9 |
| 10 | 3 |
| 11 | 3 |
| 12 | 4 |
| 13 | 3 |
| 14 | 2 |
| 15 | 2 |
| **Total** | **6.678** |

- Estados r=0–3: 6.113 registros.
- Estados r=4–15: 565 registros.

## 5. Distribución del valor devuelto por get_Boot

Aplicando literalmente las ramas del getter a la muestra:

| Valor | Registros |
|---:|---:|
| 0 | 2.500 |
| 1 | 85 |
| 6 | 4 |
| 7 | 179 |
| 8 | 1.698 |
| 9 | 84 |
| 14 | 8 |
| 15 | 172 |
| 16 | 1.003 |
| 17 | 27 |
| 22 | 4 |
| 23 | 106 |
| 24 | 716 |
| 25 | 21 |
| 30 | 2 |
| 31 | 69 |
| **Total** | **6.678** |

No aparecen valores 2–5, 10–13, 18–21 ni 26–29 en la muestra. Esto es distribución observada, no evidencia de que esos valores sean inválidos.

## 6. Valores conservados en byte 204

Distribución de `byte204 % 32`:

| Residuo | Registros |
|---:|---:|
| 0 | 4.684 |
| 1 | 26 |
| 8 | 585 |
| 9 | 6 |
| 16 | 787 |
| 17 | 12 |
| 24 | 571 |
| 25 | 7 |

No se observó ningún residuo 31. Por eso la constante 769 del caso r=3 no produce un acarreo en esta base.

## 7. Ejemplos verificables

| Jugador | ID | Bytes 204–205 | r | Getter |
|---|---:|---:|---:|---:|
| ABE | 72 | `00 D1` | 1 | 8 |
| TERADA | 442 | `00 D2` | 2 | 16 |
| A. HASSAN | 1453 | `E8 D3` | 3 | 31 |
| ZUBERBÜHLER | 940 | `00 D4` | 4 | 0 observado |

Los ejemplos muestran que el byte 205 no debe tratarse como un entero simple: el getter toma el nibble bajo, mientras el setter preserva el nibble alto.

## 8. Implicaciones para un editor

1. No escribir el selector como un byte aislado.
2. No sobrescribir byte 204 completo: preservar `A % 32`.
3. No sobrescribir byte 205 completo: preservar `B - (B % 16)`.
4. Restringir la interfaz provisional a valores 0–31.
5. Si el registro original tiene r=4–15, conservarlo si el usuario no cambia Boot; si se cambia, el setter reconstruido lo normaliza a 0–3.
6. No asignar nombres como Nike, Adidas, modelo o color sin una tabla de recursos que confirme la equivalencia.
7. Validar cualquier futura escritura con comparación de los 220 bytes del registro y CRC del archivo completo.

## Estado

- Estructura de lectura 204–205: **reconstruida desde IL**.
- Transformación de escritura para entradas 0–31: **reconstruida desde IL**.
- Round-trip matemático sobre 6.678 × 32 casos: **sin discrepancias**.
- Significado visual de los 32 valores: **no identificado**.
- Estados originales r=4–15: **presentes en 565 registros; significado no resuelto**.
- Validación visual y de escritura en PS3: **pendiente**.

## Fuentes del repositorio

- `Player10_il.txt`
- `Players_AOKI.csv`
- `PLAYER10_APPEARANCE_ACCESSORIES_AUDIT.md`
- `PLAYER10_UNMAPPED_BYTES_AUDIT.md`

## 9. Cruce posterior con Boots.ini

El repositorio contiene `Boots.ini` con 25 etiquetas no vacías, desde `Unliked boot` hasta `Konami Boot DarkNavy`. El selector de la DLL admite 32 valores (0–31), y en los registros Aoki aparecen valores de hasta 31.

El orden de `Boots.ini` permite una tabla candidata 0–24 si la aplicación usa el índice de la lista como valor Boot, pero esa conexión todavía no está probada. Los valores 25–31 no tienen etiqueta en el archivo.

Ver [PLAYER10_BOOT_LABELS_CROSSCHECK.md](PLAYER10_BOOT_LABELS_CROSSCHECK.md). No asignar nombres a los índices hasta encontrar el enlace entre el control de UI, la lista y `set_Boot`.
