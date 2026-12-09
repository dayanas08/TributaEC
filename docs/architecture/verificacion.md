# Verificación de arquitectura — TR-002

## Revisión documental

- [x] Stack y tres capas descritos.
- [x] Diagrama Mermaid de componentes y secuencia REST incluidos.
- [x] Responsabilidades y límites de módulos descritos.
- [x] Puertos SRI, OCR e IA definidos como contratos futuros.
- [x] Decisiones y restricciones documentadas.
- [ ] Validación visual de diagramas por revisor en GitHub.
- [ ] Aprobación de Scrum Master.

## Pruebas previstas (no ejecutadas)

| Caso | Resultado esperado | Fase |
|---|---|---|
| API de salud | Respuesta mínima sin secretos | TR-005 |
| Compilación frontend | Build reproducible | TR-004 |
| Usuario sin sesión | 401 en recurso privado | Autenticación |
| Usuario de otro contribuyente | No obtiene documento ni reporte ajeno | Autorización |
| Documento repetido | Conflicto controlado, sin duplicado | Documentos/TR-006 |
| Fallo guardando detalle | Rollback completo | Documentos/TR-007 |
| Exportación con datos sintéticos | Solo filas autorizadas y valores seguros | Reportes |
| Adaptador futuro indisponible | Error controlado, núcleo sigue operativo | Integraciones futuras |

No hay aplicación ejecutable en TR-002. La revisión estática no sustituye pruebas de ejecución, seguridad ni renderizado Mermaid. No se usan datos reales.

## Dependencias
TR-009 configura seguridad y entorno; TR-004/005 inicializan aplicaciones; TR-006 diseña el modelo; TR-007 crea migraciones; TR-008 carga fixtures; TR-010 documenta instalación. Los contratos y decisiones de esta entrega podrán refinarse mediante PR aprobados.
