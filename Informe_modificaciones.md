# Informe de modificaciones (Etapa 1 y primera parte de la 2)

## Hecho
1. Auditoría de PES2010Lib.dll (IL de `Player10`) y del editor original (solo binarios; no hay código fuente).
2. Módulo nuevo `we2010ps3` (no modifica el editor original): validación de variante, lectura, edición segura, CLI.
3. 19 pruebas automatizadas, todas correctas (15 sobre archivos sintéticos, 3 sobre el BIN real copiado a un directorio temporal, 1 de utilidades).

## Resultados sobre DATA_166Duplicado.BIN
- 6.743 jugadores; CRC y tamaño correctos; tabla termina en 0x16A3C0 con ID 0.
- Edición de prueba (nombre latino + HairSlot de ABE): único cambio en NombreLatino, HairSlot y CRC; los 6.742 jugadores restantes y la cola del archivo idénticos byte a byte.

## Limitaciones
- Solo se editan nombres, HairSlot y FaceSlot. ID, estadísticas y el resto no se escriben.
- El módulo reemplaza el acceso a datos de `Player10`; la interfaz gráfica (WinForms) del editor original no se ha tocado porque no hay código fuente: la integración requiere decidir entre parchear el binario o construir una interfaz nueva sobre este módulo.
- La longitud de 16 bytes del nombre de camiseta es una inferencia de los datos (CallName empieza en 112; máximo observado 15 bytes).
