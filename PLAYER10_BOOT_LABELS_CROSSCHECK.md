# Player10: cruce entre selector Boot y Boots.ini

## Alcance

Se comparó el selector de 5 bits reconstruido en `PLAYER10_BOOT_SELECTOR_RECONSTRUCTION.md` con el archivo `Boots.ini` presente en el repositorio.

## Evidencia directa

- `Boots.ini` contiene **25 entradas no vacías**.
- El selector reconstruido por `get_Boot` / `set_Boot` admite valores de **0 a 31**.
- En los 6.678 registros Aoki aparecen valores decodificados de hasta 31.
- Por lo tanto, el archivo de nombres no proporciona una etiqueta para cada valor posible del selector.

## Contenido de Boots.ini

La lista contiene, en orden:

| Índice candidato | Etiqueta |
|---:|---|
| 0 | Unliked boot |
| 1 | Adidas PREDATOR ® White |
| 2 | Adidas PREDATOR ® RedBlack |
| 3 | Adidas F50 TUNiT Blue |
| 4 | Adidas adiPURE Black |
| 5 | Nike CTR360 Black Red |
| 6 | Nike Superfly Cyan DarkNavy |
| 7 | Nike Laser II Silver Red |
| 8 | Nike Tiempo White Blue |
| 9 | Puma V1.08 silver Blue |
| 10 | Puma v-kon White Blue |
| 11 | Umbro Speciali |
| 12 | Konami Boot Black |
| 13 | Konami Boot White |
| 14 | Konami Boot Blue |
| 15 | Konami Boot Red |
| 16 | Konami Boot Green |
| 17 | Konami Boot Gold |
| 18 | Konami Boot Gray |
| 19 | Konami Boot Red Gray |
| 20 | Konami Boot Beige |
| 21 | Konami Boot Cyan |
| 22 | Konami Boot Black Gray |
| 23 | Konami Boot Yellow Gray |
| 24 | Konami Boot DarkNavy |

## Interpretación y límites

El orden permite proponer una tabla candidata de índices 0–24 **si** la aplicación carga el archivo como una lista secuencial y pasa su índice directamente a la propiedad Boot. Esa relación todavía no está demostrada por el IL de `PES2010Lib.Player10` ni por una llamada de UI que enlace la lista con `set_Boot`.

Los valores 25–31 no tienen etiqueta en este archivo. No se debe inventar el nombre de esos modelos ni asumir que son inválidos: están presentes en el dominio de 5 bits del selector y algunos aparecen en los registros Aoki.

## Próxima verificación necesaria

1. Inspeccionar el ejecutable y sus recursos para localizar el lector de `Boots.ini`.
2. Encontrar el control de UI que muestra la lista y el punto donde envía el índice al setter Boot.
3. Verificar si el selector comienza en 0 o 1 y si la entrada `Unliked boot` corresponde al valor 0.
4. Localizar los recursos visuales de los valores 25–31 o determinar si son estados heredados/de otra variante.

**Estado:** lista de 25 nombres confirmada; correspondencia índice→modelo todavía provisional; valores 25–31 sin etiqueta en `Boots.ini`.
