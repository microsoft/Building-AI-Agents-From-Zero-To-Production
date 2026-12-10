# Registro de cambios

Todos los cambios notables de **Construcción de agentes de IA desde cero hasta producción** están documentados aquí.

El formato se basa en [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Este curso es un plan de estudios vivo, no un paquete de software con versiones, por lo que las entradas se agrupan
por la fecha en que se incorporó un conjunto de cambios, en lugar de por un número de versión semántica.

## 13 de julio de 2026

### Añadido
- **Higiene del repositorio para compartirlo públicamente** — reforzada `.gitignore` con una sección específica de
  Python / cuadernos / secretos / sistemas operativos (variantes de archivos de entorno, `.pytest_cache/`, `.mypy_cache/`,
  `.ruff_cache/`, `.ipynb_checkpoints/`, `*.egg-info/`), manteniendo cada `*.env.example`
  elemento bajo seguimiento. Se añadió este `CHANGELOG.md`, una `AGENTS.md` guía para colaboradores/del agente y archivos de habilidades del curso
  .

### Cambiado
- Se preparó el repositorio para compartirlo públicamente: se eliminaron identificadores personales y de entornos activos
  (nombres de cuentas, proyectos, grupos de recursos e identidades) de los documentos publicados, y se trasladó el informe interno de análisis de brechas de
  modernización/fuera del repositorio (su resumen para los alumnos está en este
  registro de cambios).

## [2026 Foundry modernisation]

Una actualización completa de los aspectos técnicos, la terminología y el plan de estudios, alineando el curso con la
**Microsoft Foundry 2026** plataforma. Consulta `MIGRATION-GUIDE.md` para conocer los detalles de la migración a nivel de código.

### Añadido
- **Lección 5: agentes alojados en producción** (`lesson-5-hosted-agents-production/`): agentes alojados frente a
  hosts de capacidades, Cosmos DB propio / almacenamiento / AI Search, memoria y persistencia de hilos,
  flujos de aprobación de MCP alojado y una lista de verificación de gobernanza.
- **Lección 6: conjunto de herramientas de Microsoft** (`lesson-6-toolbox/`): definir herramientas una sola vez y gobernarlas
  de forma centralizada, además de un ejemplo ejecutable de consumo (`toolbox_agent.py`) que accede a un conjunto de herramientas a través de un
  único punto de conexión MCP.
- **Lección 7: varios agentes y A2A** (`lesson-7-multi-agent-a2a/`): exponer un agente mediante el estándar abierto
  Agent-to-Agent (A2A) protocolo (`a2a_server.py`) y consumir un agente remoto como par
  (`a2a_client.py`). Validado en vivo de extremo a extremo.
- **Agente de recomendación de tareas** (`lesson-2-agent-development/task-recommendation-agent.py`):
  implementa el escenario 2 de la lección 1 usando el servidor MCP remoto de GitHub como herramienta.
- **Script de configuración del almacén vectorial** (`setup_vector_store.py`): crea y rellena el almacén vectorial
  del que depende el agente de búsqueda de empleados (citado anteriormente, pero ausente).
- **Prueba de humo de CI y control estático** (`.github/workflows/smoke-test-hosted-agent.yml`): un `static` trabajo ejecuta
  `py_compile` y markdown-link-check en cada PR/y push; un `smoke` trabajo ejecuta la acción AI Smoke Test
  contra un agente alojado implementado (OIDC, `workflow_dispatch`).
- **Requisitos previos e instrucciones de configuración** añadidos a cada lección y al README raíz
  (Python 3.12+, `az login`, recomendaciones sobre modelos, costos y limpieza).
- **Nuevo documento destacado**: `MIGRATION-GUIDE.md`.

### Cambiado
- **Cambio de marca**: *Azure AI Foundry* → **Microsoft Foundry** en todo el curso.
- **Migración del SDK** a la interfaz actual de Microsoft Agent Framework: ahora los ejemplos usan
  `agent-framework` `1.2.0` con `FoundryChatClient` y la **API de Responses**, en sustitución de los
  anteriores `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` patrones.
- **Dependencias fijadas**: `requirements.txt` ahora fija `agent-framework`, `agent-framework-foundry`
  y paquetes relacionados en lugar de instalar versiones preliminares sin fijar, lo que hace reproducibles los ejemplos.
- **Variables de entorno** armonizadas en `deploy.py`, `agent.yaml`, `main.py` y los
  `.env.example` archivos.
- Los diagramas de arquitectura del README y el/catálogo de escenarios de agentes se reescribieron para que coincidan con el código publicado.

### Corregido
- Se corrigió el enlace roto en el README raíz a la Lección 4 (`lesson-4-agentdeployment`).
- Se escribió el README de la Lección 3, que antes estaba vacío (evaluaciones y observabilidad).
- Se reemplazó el patrón obsoleto `asyncio.get_event_loop().run_until_complete` en el agente de
  recomendaciones de aprendizaje.

### Obsoleto / Eliminado
- Se eliminó todo uso de los modelos retirados **GPT-4o / GPT-4.1** . Ahora los ejemplos de chat y evaluación usan
  **gpt-5.1**; y los ejemplos de programación usan **gpt-5-codex**.
- Se documentó que **GitHub Models** dejará de estar disponible el (30 de julio de 2026); el curso ofrece todos los modelos
  mediante Microsoft Foundry y no depende de GitHub Models.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Descargo de responsabilidad**:
Este documento ha sido traducido utilizando el servicio de traducción automática [Co-op Translator](https://github.com/Azure/co-op-translator). Aunque nos esforzamos por la precisión, tenga en cuenta que las traducciones automatizadas pueden contener errores o inexactitudes. El documento original en su idioma nativo debe considerarse la fuente autorizada. Para información crítica, se recomienda una traducción profesional humana. No somos responsables de cualquier malentendido o interpretación errónea que surja del uso de esta traducción.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->