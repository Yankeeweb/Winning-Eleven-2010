# Roadmap priorizado — Winning Eleven 2010 PS3

**Corte:** 2026-12-15  
**Documento complementario de:** [Auditoría integral](../AUDITORIA_INTEGRAL_2026-12-15.md)

## Bloqueos que realmente detienen el avance

| Prioridad | Línea | Bloqueo | Evidencia que lo destraba |
|---|---|---|---|
| P1 | Puente Option File | Falta validar GUI de principio a fin | Copia Aoki abierta, seleccionada, guardada y reexportada |
| P2 | Integración PS3 | No hay prueba in-game del EDIT modificado | Copia de save/EDIT cargada en consola y verificada |
| P3 | Edad | Fórmula PS3 solo reforzada estadísticamente | Pareja diferencial de mismo ID o prueba controlada |
| P4 | Nacionalidad | Vista >>3 no equivale a contrato del motor | Diferencial de país o prueba in-game |
| P5 | Apariencia | low5, barba y bytes 206–211 opacos | Cambios controlados y comparación de 220 bytes |
| P6 | Atributos | Estadísticas/altura/peso no convertibles con seguridad | Diferenciales por campo y prueba in-game |
| P7 | C# | Mapper no es importador completo | Compilación, test con registro real y adaptador de origen |
| P8 | Master League | Herramienta no reintegra/re-signa el save | Prueba con DATA.BIN reinsertado en copia del save |

## Secuencia recomendada

### A. Puente Option File
1. Descargar la rama `audit/integral-2026-12-15`.
2. Generar `aoki_para_editor.bin` desde la muestra Aoki y plantilla PC.
3. Abrir en PRO EVO Editing Studio 2010.
4. Verificar listado y selección de Abe (ID 72) y Messi (ID 7511).
5. Cambiar solo un nombre, guardar con nombre nuevo.
6. Ejecutar exportación inversa sobre copia.
7. Comparar el BIN original y salida: permitir solo +4..+111, +164..+167 y CRC.

### B. Validación PS3
1. Hacer copia de seguridad del EDIT/save.
2. Probar primero traducción de un nombre.
3. Luego probar un único HairSlot/FaceSlot conservando low5.
4. No probar todavía estadísticas, edad, nacionalidad, altura, peso ni bytes opacos.

### C. Campos Player10
- Edad/nacionalidad: vista actual del puente es temporal y no exportable; no activar escritura.
- Estadísticas/altura/peso: conservar crudos.
- Apariencia: no tocar +163/+215, +206..+211 ni low5 hasta aislar el efecto.
- SkinColor: no usar el setter PC por su escritura +208.

### D. Master League
1. Extraer DATA.BIN de una copia del save.
2. Abrirlo con `tools/WE2010_PS3_Money_Editor.py`.
3. Seleccionar explícitamente la moneda correcta.
4. Modificar un importe moderado y guardar como archivo nuevo.
5. Reintegrar DATA.BIN usando el flujo habitual de gestión de saves.
6. Verificar carga y saldo en PS3.
7. Probar límites altos solo después de confirmar el caso básico.

## Criterios de cierre

Una tarea no se considera terminada por compilar o pasar pruebas sintéticas. Debe especificar cuál de estos niveles alcanzó:
- estática / IL;
- comparación binaria;
- prueba automatizada con muestras;
- prueba GUI Windows;
- prueba dentro del juego PS3.

Cada resultado debe adjuntar hash de entrada/salida, ID, offset, bytes antes/después, campo modificado y verificación de CRC.
