# Conciliación: 6.678 frente a 6.743 registros

Archivo analizado: `DATA_166Duplicado.BIN`, 5.632.584 bytes.
- SHA-1:   `0d5965efd4d6387e3d2dee6ecb09f7f9b5d212db`
- SHA-256: `6e85a6cf799e851dee8c8b6b3ad5648e6731c9afeac3279eaf278f44f68999e6`

## Hechos medidos (reproducibles con `python -m we2010ps3 info`)
- La tabla tiene **6.743** registros válidos, IDs estrictamente crecientes 72 … 106567, y termina con un ID 0 en `0x16A3C0`.
- El registro número 6.679 (índice 6678) empieza exactamente en `0x166BE4`, y **es un jugador completo y válido**: ID 106138, «KHAMLENKO».
- Los 65 registros posteriores (IDs 106138–106567) son distintos entre sí y de los 6.678 anteriores (ninguno duplicado byte a byte), con nombres UTF-8 válidos y datos no nulos.
- El registro 6.678 (índice 6677) tiene ID 105893. Entre 105893 y 106138 hay un salto de 245 en los IDs.

## Interpretación
`0x166BE4` no es el final de la tabla en este archivo: es el final de los primeros 6.678 registros. Ambas cifras pueden ser ciertas a la vez si la comparación con Aoki cubrió solo esos 6.678 primeros registros y el BIN continúa con 65 jugadores más.

## Lo que falta para cerrarlo
- Comparar con Players_AOKI.csv (o la base Aoki original) los **65 registros 106138–106567**: si no están en Aoki, el BIN no es la base Aoki pura.
- Confirmar que el SHA-1 anterior documentado coincide con el de arriba.
- No se corrige ninguna cifra por suposición: el módulo detecta la cantidad por contenido (ID 0 final), no por una constante.
