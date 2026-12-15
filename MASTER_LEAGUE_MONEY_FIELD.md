# Winning Eleven 2010 PS3 — Master League: campo de dinero

## Hallazgo principal

El campo candidato al presupuesto de Master League dentro de `DATA.BIN` está localizado en el offset absoluto **`0x33C714`**.

| Propiedad | Resultado |
|---|---|
| Offset | `0x33C714` |
| Longitud | 4 bytes |
| Tipo | Entero sin signo de 32 bits |
| Orden de bytes | Big-endian |
| Contenedor | `DATA.BIN` dentro del guardado de Master League |

Lectura del valor:

```python
value = int.from_bytes(data[0x33C714:0x33C718], "big", signed=False)
```

## Evidencia por moneda

### Yen (JPY)

En el `DATA.BIN` extraído de `BLJM60224ML01.zip`:

- Bytes en `0x33C714–0x33C717`: `00 1D 5D A8`
- Entero big-endian: `1,924,520`
- Saldo mostrado: `1,924,520,000 ¥`
- Escala observada: **× 1.000**

### Euro (EUR)

Archivo de comparación: [`BLJM60224ML01_EURO.BIN`](https://github.com/Yankeeweb/Winning-Eleven-2010/blob/main/BLJM60224ML01_EURO.BIN).

- Bytes en `0x33C714–0x33C717`: `00 F6 5C B0`
- Entero big-endian: `16,145,584`
- Presupuesto mostrado: `161,455,840 €`
- Escala observada: **× 10**
- CRC32 reportado para esta muestra: `69B4581E`

### Dólar (USD)

La comparación anterior registró la misma escala **× 10** para USD. Se conserva como resultado de la auditoría previa; falta incorporar aquí los bytes y el valor exacto de esa muestra para que la evidencia quede autocontenida.

## Referencias adicionales de equipos

En la comparación indicada por el usuario se registraron estos valores:

| Equipo | Valor comunicado |
|---|---:|
| Liverpool | 147.432 |
| Inter | 126.346 |

Se conservan como referencias de la comparación original. La información disponible al redactar esta nota no identifica los nombres de archivo, la moneda ni los cuatro bytes crudos de cada muestra; por eso no se les atribuye una escala nueva ni se usan para derivar el offset.

## Escalas registradas

| Moneda | Multiplicador | Estado |
|---|---:|---|
| JPY | × 1.000 | Comprobado con muestra y saldo informado |
| USD | × 10 | Resultado de auditoría previa; falta adjuntar bytes de muestra |
| EUR | × 10 | Comprobado con muestra EURO |

## Alcance y cautelas

- El offset es relativo al comienzo de `DATA.BIN`, no al ZIP ni al archivo de guardado exterior.
- El campo ocupa cuatro bytes y se interpreta big-endian.
- No confundir el entero almacenado con el saldo que muestra el juego: la escala depende de la moneda.
- No se debe modificar el valor sin recalcular y validar las comprobaciones de integridad del guardado.
- La presencia de una rutina CRC32 en la herramienta Money ML 2010 no demuestra por sí sola que su checksum sea idéntico al mecanismo de integridad del guardado PS3.
- El máximo matemático de un entero sin signo de 32 bits no demuestra que el juego acepte ese saldo; el límite práctico sigue pendiente de prueba.

## Próximas tareas

1. Añadir los bytes crudos y la moneda de las muestras Liverpool e Inter.
2. Incorporar los bytes de la muestra USD.
3. Documentar el alcance exacto y el algoritmo de checksum de `DATA.BIN`.
4. Implementar un editor que cree una copia de salida, preserve el original y valide el checksum antes y después.
5. Probar la carga del guardado modificado en PS3 con una copia de seguridad.

## Fuentes del repositorio

- [Guardado base `BLJM60224ML01.zip`](https://github.com/Yankeeweb/Winning-Eleven-2010/blob/main/BLJM60224ML01.zip)
- [Muestra EUR `BLJM60224ML01_EURO.BIN`](https://github.com/Yankeeweb/Winning-Eleven-2010/blob/main/BLJM60224ML01_EURO.BIN)
- [Herramienta de referencia Money ML 2010](https://github.com/Yankeeweb/Winning-Eleven-2010/blob/main/Money%20ML%202010%20Tool%20by%20MxSoniC.zip)
