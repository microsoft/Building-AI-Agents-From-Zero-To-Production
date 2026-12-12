# Registro de cambios

Todos los cambios importantes de **Building AI Agents from Zero to Production** se documentan aquí.

El formato se basa en [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Este curso es un plan de estudios en evolución, no un paquete de software con versiones, por lo que las entradas se agrupan
por la fecha en que se incorporó un conjunto de cambios, no por un número de versión semántico.

## 10 de diciembre de 2026

- Añadido [Lección 8: agentes hospedados en su propio clúster de AKS](./lesson-8-hosted-agents-on-aks/README.md)
  para la **versión preliminar** opción de traer su propio AKS. Abarca cuándo elegirla, el modelo operativo y las identidades compartidos,
  las limitaciones de la versión preliminar (incluida la ausencia de implementación de código fuente, por lo que se requiere una
  imagen de contenedor), redes y permisos, y un tutorial de implementación, invocación y supervisión.
  Incluye un agente de ejemplo basado en contenedores con un `azure.yaml` que utiliza
  `agentHosting`, y una `aks_preflight.py` herramienta que comprueba un clúster de AKS con respecto a los
  requisitos documentados. Se incluyen una nueva `aks-hosted-agents` aptitud y pruebas sin conexión. El
  agente de ejemplo y su imagen de contenedor se ejecutaron en una `gpt-5.1` implementación activa fuera de AKS.
  El aprovisionamiento del clúster, la implementación en AKS y la supervisión siguen Microsoft Learn y el ejemplo oficial,
  y no se han ejecutado de principio a fin, porque requieren una suscripción con acceso a la versión preliminar y
  nodos Kata facturables.
- Se añadió un [laboratorio sobre un agente de indicaciones guardadas y un entorno de pruebas de Microsoft Copilot](./lesson-2-agent-development/saved-agents/README.md).
  Los alumnos pueden comparar una definición de indicaciones con control de versiones, un entorno de pruebas en versión preliminar con un espacio de trabajo de archivos por conversación
  y el entorno de ejecución de Python hospedado existente. El ejemplo del entorno de pruebas permite leer y/escribir
  archivos sin habilitar comandos de shell, obtención de datos web ni subagentes.
- Se actualizaron los ejemplos ejecutables para usar componentes del SDK compatibles y fijados en versiones concretas. Se corrigieron el registro de DevUI,
  la indexación del almacén vectorial, las entradas de evaluación, la implementación hospedada, la reproducción de conversaciones de ChatKit,
  la detección autenticada de Toolbox y el manejo de solicitudes y/respuestas de A2A.
- Se amplió [la integración continua del curso](./README.md#validate-the-samples) más allá de la compilación de bytes y los enlaces de documentos modificados, para incluir pruebas de contratos en tiempo de ejecución, comprobaciones del frontend, compilaciones de contenedores que inician los agentes hospedados de la lección 4
  y de AKS de la lección 8, comprobaciones de definiciones de azd y todo el contenido Markdown mantenido.
  Las solicitudes de incorporación de cambios y las ejecuciones semanales no requieren credenciales de Azure. Una prueba manual independiente puede
  dirigirse a una implementación existente de agente hospedado, de indicaciones predeterminadas o de entorno de pruebas administrado. Los flujos de trabajo de GitHub Actions
  se validan con actionlint, incluidas las plantillas de implementación y evaluación de la lección 13.
  La primera ejecución hospedada en GitHub encontró dos defectos que las ejecuciones locales no detectaron: lychee 0.24 volvió a empaquetar
  su archivo, así que el comprobador de enlaces se cambió a
  2.9.0, y las comprobaciones de contenedores `lychee-action` ahora reintentan cualquier error de conexión, porque Docker en Linux restablece la conexión a un puerto publicado
  hasta que el servidor dentro del contenedor empieza a escuchar.
  Se amplió Dependabot más allá de GitHub Actions a los siete conjuntos de requisitos de Python fijados en versiones concretas, el frontend de ChatKit
- y las imágenes base de contenedores. Las actualizaciones se agrupan en solicitudes de incorporación de cambios semanales, tras un
  periodo de espera de siete días, para que el flujo de validación del curso las pruebe antes de combinarlas.
  La cadena de herramientas validada se actualizó a
- azd 1.40.2 **y a la extensión Foundry agents** 1.3.1 **anteriormente**
  (. Las solicitudes de incorporación de cambios prueban esas versiones fijadas. La ejecución semanal también prueba `1.0.0-beta.22`)la versión más reciente de azd y
  , que es la vía de instalación que enseñan las lecciones, `azd ext install microsoft.foundry`para que una nueva versión anterior aparezca allí antes de llegar a los alumnos. El
  paquete no incluye la extensión Beta evaluations
  `microsoft.foundry` , utilizada por
  (`azure.ai.evaluations`ni la extensión Beta dataset `azd ai eval`) , utilizada por
  (`azure.ai.dataset`; las lecciones que las necesitan las instalan explícitamente. `azd ai dataset`)Una instalación limpia mostró que los comandos de conjunto de datos de la limpieza de la lección 9 no superaban la
  comprobación de documentación hasta que se fijó esa extensión en una versión concreta.
  Se añadieron pruebas de contrato sin conexión para el repositorio
- . Al ejecutar la comprobación de CI (`tests/test_repository_contracts.py`)con un manifiesto deliberadamente defectuoso se observó que
  no `azd ai agent doctor --local-only` verifica que exista un punto de entrada de implementación de código, así que las pruebas comprueban la carpeta del proyecto, el punto de entrada, el Dockerfile y las variables documentadas de cada definición de azd.
  También fallan cuando un conjunto de pruebas no está conectado a CI y buscan en el código modelos retirados, clientes heredados e identificadores activos o secretos.
  Se confirmó que cada regla falla ante una infracción sembrada sin imprimir el valor coincidente.
  Se añadió una comprobación de documentación,
  , que resuelve los
- comandos en ejemplos Markdown y bloques de GitHub Actions `.github/scripts/check_azd_docs.py`con respecto a la `azd` del CLI instalado y falla
  si hay un subcomando o indicador desconocido. Se ejecuta en CI con las versiones de extensión fijadas en `run:` , y semanalmente con la versión más reciente, para detectar el cambio de nombre de un indicador `--help`antes de que un alumno se tope con él. La última ejecución local, en una configuración limpia de azd que solo contenía las
  extensiones fijadas, comprobó 337 comandos
  `.github/azd-extensions.txt`de 64 distintos
  sin comandos obsoletos. Una prueba anterior con un
  documento que contenía seis errores sembrados informó de los seis. (Se documentó el ciclo de vida de los modelos y se añadió una protección semanal. Microsoft Learn indica que) se retirará
  el 17 de marzo de 2027 y que
- se retirará `gpt-5-codex` el 13 de julio de 2027; por eso, el README raíz y
  ahora lo indican y `gpt-5.1` explican cómo migrar a un modelo más reciente. `AGENTS.md` El control
  lee el calendario de `.github/scripts/check_model_lifecycle.py` retiradas de Learn, detecta todos los modelos mencionados en el código fuente y avisa 180 días antes de una retirada, y
  falla 60 días antes. Se ejecuta según el calendario semanal, no en las solicitudes de incorporación de cambios. Los modelos del curso
  no han cambiado y aún requieren una decisión antes de esas fechas.
  Se ejecutaron las lecciones 1–7 en un proyecto activo de Microsoft Foundry
- y se corrigieron los problemas detectados. (`gpt-5.1`) El cliente de la lección 7 ahora lee la tarjeta de agente de A2A antes de llamar al servidor, y el servidor ya no
  repite la respuesta final. La primera prueba activa del agente hospedado de la lección 4 respondió a una
  solicitud fuera de tema, así que se endurecieron las instrucciones de alcance y ahora pasa todo el conjunto de pruebas. Un
  ejemplo de la lección 2 que requiere un token personal de GitHub no se ejecutó, y los pasos de almacenamiento propio y hospedaje de capacidades de la lección 5 no se probaron en directo.
  Se añadió
  Lección 9: Agent Optimizer
- versión preliminar [, con un ciclo de optimización basado en evaluaciones y revisión de candidatos. El ganador en directo mejoró la puntuación medida,](./lesson-9-agent-optimizer/README.md) (pero se ajustó en exceso al pequeño conjunto de datos, así que la lección exige una evaluación con datos reservados antes de usarlo.)Se añadió
  Lección 10: Rutinas
  versión preliminar
- , con ejecuciones de agentes programadas y [activadas por eventos, historial de ejecuciones, administración del ciclo de vida y limpieza. Las rutinas únicas y de cron cada cinco minutos](./lesson-10-routines/README.md) (se probaron en directo; las rutas activadas por eventos siguen documentadas, pero no verificadas.)Se añadió
  Lección 11: Agentes de voz
  , que abarca la ruta de voz administrada con disponibilidad general y los límites de la versión preliminar en torno a tiempo real, telefonía y funciones relacionadas. Los clientes de texto escrito y WAV
- se probaron en directo; la conexión [y la entrada de micrófono siguen sin verificarse.](./lesson-11-voice-agents/README.md)Se añadió
  Lección 12: Supervisión de producción
  , que abarca `azd deploy` trazas de Application Insights, KQL y evaluación continua. Las consultas finales filtradas de ejecuciones, volumen y errores se volvieron a ejecutar en directo y cuentan una sola vez los tramos de agente del lado del servidor.
- Se añadió [Lección 13: CI](./lesson-12-production-monitoring/README.md)CD para agentes
  , con plantillas de GitHub Actions
  para comprobaciones de solicitudes de incorporación de cambios sin conexión, pruebas de humo en entorno de ensayo, puertas de evaluación, promoción y reversión.
- Los comandos se volvieron a ejecutar en un proyecto desechable; no se ejecutó ni una ejecución hospedada en GitHub ni [una implementación./Se añadió](./lesson-13-agent-cicd/README.md)Lección 14: Memoria y aptitudes
  versión preliminar
  , que abarca
  `azd pipeline config` memoria entre conversaciones, aislamiento de usuarios, eliminación de memoria y aptitudes reutilizables con control de versiones. Los flujos de trabajo del SDK se probaron en directo;
- las operaciones del CLI siguen sin verificarse. [2 de diciembre de 2026](./lesson-14-memory-and-skills/README.md) (Añadido)Cómo elegir un tipo de agente
  en la lección 1: agentes de indicaciones de Foundry, agentes de indicaciones basados en voz y agentes hospedados;
  llamadas directas a Responses API; agentes declarativos y de motor personalizado de Microsoft 365 Copilot; y `azd ai skill` el entorno de pruebas de Microsoft Copilot como opción de entorno de ejecución, no como otro tipo de agente.

## Conexiones breves en las lecciones 4–7 que explican por qué el Developer Onboarding Agent usa un agente

### hospedado, cómo Toolbox abarca varios tipos de agentes y en qué se diferencian los subagentes integrados de los pares A2A conectados en red.
- **Una comparación de producción, un elemento de lista de comprobación de gobernanza del entorno de ejecución y un ejercicio de clasificación de escenarios** en la lección 5, además de enlaces a fuentes actuales en cada lección.
  Modificado
  Se validó la actualización con la documentación de Microsoft del
- 2 de diciembre de 2026
  El entorno de pruebas de Microsoft
- Copilot en Foundry sigue en
  versión preliminar

### con selección solo al crear, sin compatibilidad con modelos propios y sin recomendación para producción.
- Se distinguió la actualización de Copilot Studio, **en versión preliminar,**. que crea un nuevo agente de entorno de pruebas a partir de un agente
  estándar, de la opción de entorno de ejecución de Foundry, disponible solo durante la creación. **(Se corrigieron indicaciones heredadas:)**, Azure AI User → Foundry User
  gratuito
- el seguimiento siempre activo → **(telemetría configurada explícitamente con posibles cargos, migración en curso → el ejemplo ya)**, migrado y afirmaciones sobre Code Interpreter → el ejemplo de codificación solo con modelos que se distribuye.
  Se separaron las redes privadas de la opción básica de almacenamiento
- estándar: BYO virtual networking **es compatible con ambas. Se mantuvo la distinción entre Hosted Agent y Capability Host.**, Se marcaron extractos anteriores del SDK de Toolbox como históricos o ilustrativos y se enlazó la documentación actual de administración/sin cambiar los ejemplos de código ni las dependencias fijadas. Se aclaró que la guía de migración
  registra las firmas del SDK de julio, no las versiones actuales de las dependencias.
  Se sustituyó el marcador de posición sobre futuras opciones de hospedaje del README raíz por la descripción general de tipos de agentes y
- se cambió a pasado la indicación sobre la retirada de GitHub Models./Se repararon los enlaces a recursos de ChatKit y A2A que habían cambiado de ubicación, se enlazó la documentación MCP de Learn en vez de su
  punto de conexión programático y se eliminó de la lección 4 una entrada inexistente del plan de implementación.
- Obsoleto
  Eliminado
  Flujos de trabajo declarativos de Foundry
- versión preliminar
  se retiró el 1 de diciembre de 2026
- Usa la orquestación basada en código
  con Microsoft Agent Framework en un agente hospedado. Esto no retira los flujos de trabajo de Agent

### Framework. Consulta la / guía de migración del servicio
- **sigue siendo una referencia del SDK de julio de 2026, no una guía de cambios del servicio. (13 de julio de 2026) Añadido.** Higiene del repositorio para compartirlo públicamente
  : se reforzó
  con secciones específicas para [Python](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide).
  `MIGRATION-GUIDE.md` cuadernos

## secretos

### y sistemas operativos
- **variantes de archivos de entorno, mientras se mantiene cada** archivo bajo seguimiento. Se añadió este `.gitignore` , una guía para
  colaboradores / y archivos de aptitudes del curso. / Modificado / Se preparó el repositorio para compartirlo públicamente: se eliminaron identificadores personales y de entornos activos ((cuentas, proyectos, grupos de recursos e identidades) `.pytest_cache/`, `.mypy_cache/`,
  `.ruff_cache/`, `.ipynb_checkpoints/`, `*.egg-info/`)de los documentos publicados, y se trasladó el informe interno de análisis de brechas de `*.env.example`
  modernización `CHANGELOG.md`fuera del repositorio; `AGENTS.md` su resumen para los alumnos está en este/registro de cambios
  Una actualización técnica, terminológica y curricular completa que alinea el curso con la plataforma

### Microsoft Foundry 2026
- . Consulta
  (para ver los detalles de la migración a nivel de código.) Añadido
  Lección 5: Agentes hospedados de producción/: agentes hospedados frente a (Capability Hosts, Cosmos DB propio
  Storage).

## [2026 Foundry modernisation]

AI Search, memoria y persistencia de conversaciones,
**flujos de aprobación de Hosted MCP y una lista de comprobación de gobernanza.** Lección 6: Microsoft Toolbox `MIGRATION-GUIDE.md` : definir herramientas una sola vez y gobernarlas

### de forma centralizada, además de un ejemplo ejecutable de consumo
- **que se conecta a una toolbox mediante un** (`lesson-5-hosted-agents-production/`)único punto de conexión MCP.
  Lección 7: Multiagente y A2A / : exponer un agente mediante el protocolo abierto / Agent-to-Agent
  A2A
- **y consumir un agente remoto como par** (`lesson-6-toolbox/`). Validado en directo de principio a fin.
  El agente de recomendación de tareas (`toolbox_agent.py`) implementa el escenario 2 de la lección 1 usando el servidor MCP remoto de GitHub como herramienta.
  Script de configuración del almacén vectorial
- **: crea y carga el almacén vectorial** (`lesson-7-multi-agent-a2a/`)del que depende el agente de búsqueda de empleados,
  al que se hacía referencia anteriormente, pero que faltaba. ((preliminar)) — (`a2a_server.py`) ;
  (`a2a_client.py`);
- **;** (`lesson-2-agent-development/task-recommendation-agent.py`):
  ;
- **;** (`setup_vector_store.py`);
  ; (al que se hacía referencia anteriormente, pero que faltaba.).
- **Prueba de humo de CI + comprobación estática** (`.github/workflows/smoke-test-hosted-agent.yml`): un `static` trabajo se ejecuta
  `py_compile` y markdown-link-check en cada PR/push; un `smoke` trabajo ejecuta la prueba de humo de IA
  acción contra un agente alojado e implementado (OIDC, `workflow_dispatch`).
- **Requisitos previos y guía de configuración** añadidos a cada lección y al README raíz
  (Python 3.12+, `az login`, orientación sobre modelos, costos y limpieza).
- **Nuevo documento insignia**: `MIGRATION-GUIDE.md`.

### Cambios
- **Cambio de marca**: *Azure AI Foundry* → **Microsoft Foundry** en todo el curso.
- **Migración del SDK** a la superficie actual de Microsoft Agent Framework: ahora los ejemplos usan
  `agent-framework` `1.2.0` con `FoundryChatClient` y la **Responses API**, en sustitución de los
  anteriores `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` patrones.
- **Dependencias fijadas**: `requirements.txt` ahora fija `agent-framework`, `agent-framework-foundry`
  y los paquetes relacionados en lugar de instalar versiones preliminares sin fijar, lo que hace que los ejemplos sean reproducibles.
- **Variables de entorno** alineadas en `deploy.py`, `agent.yaml`, `main.py` y los
  `.env.example` archivos.
- Los diagramas de arquitectura del README y el/catálogo de escenarios del agente se reescribieron para que coincidan con el código publicado.

### Corregido
- Se corrigió el enlace roto del README raíz a la Lección 4 (`lesson-4-agentdeployment`).
- Se escribió el README de la Lección 3, que antes estaba vacío (evaluaciones + observabilidad).
- Se reemplazó el patrón obsoleto `asyncio.get_event_loop().run_until_complete` en el agente de
  recomendación de aprendizaje.

### Obsoleto / Eliminado
- Se eliminó todo uso de los modelos retirados **GPT-4o / GPT-4.1** . Los ejemplos de chat y evaluación ahora usan
  **gpt-5.1**; los ejemplos de programación usan **gpt-5-codex**.
- Se documentó que **GitHub Models** se retirará el (30 de julio de 2026); el curso ofrece todos los modelos
  a través de Microsoft Foundry y no depende de GitHub Models.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Descargo de responsabilidad**:
Este documento ha sido traducido utilizando el servicio de traducción automática [Co-op Translator](https://github.com/Azure/co-op-translator). Aunque nos esforzamos por la precisión, tenga en cuenta que las traducciones automatizadas pueden contener errores o inexactitudes. El documento original en su idioma nativo debe considerarse la fuente autorizada. Para información crítica, se recomienda una traducción profesional humana. No somos responsables de cualquier malentendido o interpretación errónea que surja del uso de esta traducción.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->