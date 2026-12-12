# DeltaX-Insurance
Inteligencia para seguros agrícolas, evaluación de riesgos climáticos, verificación geoespacial de daños y estimación de pérdidas productivas y económicas. Analiza mecanismos de protección financiera para agricultores, familias y comunidades rurales.

## Aplicación

Desde este directorio ejecuta `python3 -m http.server 8150` y abre `http://localhost:8150`. Selecciona el país y carga un CSV UTF-8 con los encabezados `parcela,superficie_ha,rendimiento_base,rendimiento_observado,precio_kg,evidencia`. Los archivos se procesan en el navegador.

La ficha JSON de trazabilidad registra país, referencia y fecha de fuente declaradas, conteos y huellas SHA-256 del archivo de entrada y del CSV exportado. La ficha se genera localmente en HTTPS o localhost. Conserva ambos archivos junto con la ficha para verificar el análisis.

## Análisis avanzado

El escenario ilustrativo calcula pérdida agrícola y un pago sujeto a deducible porcentual de suma asegurada y límite. No sustituye la póliza, la evaluación pericial ni una decisión de cobertura.

Disponible en la interfaz existente con exportación CSV. Pruebas controladas: `node --test tests/advanced-analysis.test.mjs`. Pendiente ejecutar pruebas, verificar la interfaz y validar con fuentes y registros reales. No se declara puesta en producción.

## Referencias institucionales
[Metodología y límites](methodology.md).
