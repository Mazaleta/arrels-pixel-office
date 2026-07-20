# Backlog de arrels-pixel-office

La oficina y el MCP viven en este repositorio porque forman un solo producto desplegable, aunque estarán separados internamente en `apps/office` y `services/orchestrator`.

## Oficina visual

| ID | Tarea | Depende de | Resultado esperado |
|---|---|---|---|
| OFFICE-01 | Crear React, TypeScript y Vite | - | Aplicacion local arrancable |
| OFFICE-02 | Integrar Phaser y escena pixel art | OFFICE-01 | Oficina 2D escalable |
| OFFICE-03 | Crear dos trabajadores, escritorios y maquina de cafe | OFFICE-02 | Escena base animada |
| OFFICE-04 | Implementar boton `Iniciar jornada` | OFFICE-01 | Una accion explicita inicia la consulta |
| OFFICE-05 | Representar estados y tareas asignadas | OFFICE-04, MCP-06 | Cada trabajador muestra una tarea activa |
| OFFICE-06 | Animar desplazamientos segun estado | OFFICE-03, OFFICE-05 | Espera, trabajo, duda, revision y cafe son visibles |
| OFFICE-07 | Crear panel de preguntas y respuestas | MCP-08 | Maria puede completar datos ausentes |
| OFFICE-08 | Mostrar adjuntos e imagenes sin duplicados | MCP-07 | Evidencias de la tarea visibles una sola vez |
| OFFICE-09 | Mostrar, copiar y marcar prompts preparados | MCP-09 | Prompt listo para Claude sin API de Anthropic |
| OFFICE-10 | Configuracion reutilizable por proyecto y trabajadores | OFFICE-05 | La oficina no queda acoplada a Arrels |
| OFFICE-11 | Pruebas de interfaz y accesibilidad | OFFICE-01..10 | Flujo principal verificado |

## MCP y orquestador

| ID | Tarea | Depende de | Resultado esperado |
|---|---|---|---|
| MCP-01 | Crear servicio Python y servidor MCP | - | Servicio local con comando de arranque |
| MCP-02 | Implementar cliente OpenProject API v3 | OP-07 | Conexion autenticada y errores claros |
| MCP-03 | Implementar `iniciar_jornada` sin polling ni webhooks | MCP-02 | Una consulta por pulsacion |
| MCP-04 | Filtrar proyecto, sprint, estado `En curso` y tipos admitidos | MCP-03 | Solo entran tareas procesables |
| MCP-05 | Crear cola SQLite e idempotencia | MCP-04 | Ninguna tarea se procesa dos veces por accidente |
| MCP-06 | Asignar una tarea por trabajador disponible | MCP-05 | Lotes con maximo dos tareas simultaneas |
| MCP-07 | Leer descripcion, comentarios, campos y adjuntos | MCP-02 | Contexto completo y adjuntos deduplicados |
| MCP-08 | Detectar datos ausentes y generar preguntas por tipo | MCP-07 | Solo se pregunta lo imprescindible |
| MCP-09 | Generar prompts deterministas para Claude | MCP-08 | Prompt copiable sin llamar a una IA |
| MCP-10 | Reconsultar una vez al terminar el lote | MCP-05 | Nuevas tareas entran; sin tareas se detiene la jornada |
| MCP-11 | Escribir comentarios y resultados en OpenProject | MCP-02 | Trazabilidad en la tarea |
| MCP-12 | Exponer herramientas MCP para Claude | MCP-01, MCP-09 | Claude puede leer el trabajo preparado |
| MCP-13 | Configurar cliente GitHub con lista blanca | MCP-12 | Repositorio y rama base obligatorios |
| MCP-14 | Crear rama, commits y pull request sin merge automatico | MCP-13 | Cambios siempre revisables |
| MCP-15 | Publicar la URL de la PR en OpenProject | MCP-11, MCP-14 | Tarea enlazada con su codigo |
| MCP-16 | Procesar correcciones desde comentarios | MCP-07, MCP-15 | Iteracion sobre la misma tarea y PR |
| MCP-17 | Pruebas unitarias e integradas con APIs simuladas | MCP-01..16 | Flujo verificable sin credenciales reales |

## Acciones que requeriran a Maria

- [x] Token dedicado de OpenProject generado y guardado en el `.env` local ignorado.
- Autorizar GitHub y decidir la rama base cuando se implemente MCP-13.
- Confirmar antes de cualquier primer push o apertura de pull request real.

## Estado de ejecución

- [x] OFFICE-01 - Aplicación React, TypeScript y Vite creada y verificada localmente.
- [x] OFFICE-02 - Phaser integrado con escena pixel art escalable.
- [x] OFFICE-03 - Luma, Niko, escritorios y cafetera creados con animaciones base.
- [x] OFFICE-04 - Acción explícita `Iniciar jornada` conectada al orquestador local.
- [x] OFFICE-05 - Tareas activas y trabajadores representados en la interfaz.
- [x] OFFICE-06 - Desplazamientos base por estado conectados a eventos de trabajador.
- [x] OFFICE-07 - Panel de preguntas y respuestas implementado.
- [x] OFFICE-08 - Adjuntos e imágenes autenticados y deduplicados en la interfaz.
- [x] OFFICE-09 - Prompt preparado visible, copiable y marcable como preparado.
- [x] OFFICE-10 - Proyecto, sprint, trabajadores y nombre de oficina configurables.
- [x] OFFICE-11 - Flujo principal y accesibilidad cubiertos por pruebas automatizadas.
- [x] MCP-01 - Servicio Python y servidor MCP por `stdio`/HTTP creados.
- [x] MCP-02 - Cliente OpenProject API v3 autenticado y verificado contra la instancia real.
- [x] MCP-03 - `iniciar_jornada` ejecuta una consulta únicamente por pulsación.
- [x] MCP-04 - Filtros de proyecto, sprint, estado y tipos implementados.
- [x] MCP-05 - Cola SQLite idempotente creada.
- [x] MCP-06 - Asignación máxima de una tarea por cada uno de los dos trabajadores.
- [x] MCP-07 - Descripción, comentarios, campos y adjuntos leídos y deduplicados.
- [x] MCP-08 - Preguntas mínimas generadas según el contexto y tipo.
- [x] MCP-09 - Prompts deterministas preparados sin invocar una IA.
- [x] MCP-10 - El cierre del lote dispara exactamente una reconsulta y se detiene sin tareas.
- [x] MCP-11 - Publicación de comentarios y resultados disponible como herramienta.
- [x] MCP-12 - Herramientas MCP para iniciar, preparar y publicar expuestas.
- [x] MCP-13 - Cliente GitHub limitado por repositorio y rama base permitidos.
- [x] MCP-14 - Rama, commit, push y apertura de PR implementados sin merge automático.
- [x] MCP-15 - URL de la PR persistida y publicada en OpenProject.
- [x] MCP-16 - Correcciones preparadas sobre la misma rama y PR.
- [x] MCP-17 - Pruebas unitarias, APIs simuladas y cliente MCP real superados.
