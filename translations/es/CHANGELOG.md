# Registro de cambios

Todos los cambios importantes de **Building AI Agents from Zero to Production** se documentan aquí.

El formato se basa en [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Este curso es un programa de estudios vivo, no un paquete de software versionado, por lo que las entradas se agrupan
por la fecha en que se incorporó un conjunto de cambios, y no por un número de versión semántica.

## 11 de diciembre de 2026

- Se actualizó la imagen base pública del contenedor de desarrollo a
  `mcr.microsoft.com/devcontainers/python:3-3.12-bookworm`, manteniendo el
  entorno de ejecución Python 3.12 del curso y la fijación explícita de la versión principal de la imagen.
- Se añadió cobertura de CI que compila el contenedor de desarrollo completo, ejecuta su comando de configuración,
  comprueba las dependencias y ejecuta el conjunto de pruebas de la raíz como el usuario sin privilegios `vscode` .
  Una prueba de contrato sin conexión evita que las actualizaciones de imagen cambien Python
  sin actualizar la matriz de CI del curso.

## 10 de diciembre de 2026

- Se añadió [Lección 8: agentes hospedados en su propio clúster de AKS](./lesson-8-hosted-agents-on-aks/README.md)
  para la **versión preliminar** opción de usar AKS propio. Explica cuándo elegirla, el modelo operativo compartido
  y las identidades, las limitaciones de la versión preliminar (incluida la ausencia de implementación de código fuente, por lo que se requiere una
  imagen de contenedor), las redes y los permisos, y un recorrido por la implementación, la invocación y la supervisión
  . Incluye un agente de ejemplo basado en contenedores con un `azure.yaml` que utiliza
  `agentHosting`, y una `aks_preflight.py` herramienta que comprueba un clúster de AKS con respecto a los requisitos documentados. Se incluyen una
  habilidad y pruebas sin conexión. El `aks-hosted-agents` agente de ejemplo y su imagen de contenedor se ejecutaron en una
  implementación activa fuera de AKS. `gpt-5.1` El aprovisionamiento del clúster, la implementación en AKS y la supervisión siguen Microsoft Learn y el
  ejemplo oficial, y no se han ejecutado de extremo a extremo, ya que requieren una suscripción con la versión preliminar habilitada y
  nodos Kata facturables.
  Se añadió un laboratorio de agente de solicitudes guardadas y un arnés de Microsoft Copilot
- Los alumnos pueden comparar una definición de solicitud con versiones, un arnés de versión preliminar con un espacio de trabajo de archivos por conversación, y el entorno de ejecución de Python hospedado existente. El ejemplo del arnés habilita la lectura y [escritura](./lesson-2-agent-development/saved-agents/README.md).
  de archivos sin habilitar comandos de shell, obtención de contenido web ni subagentes.
  Se actualizaron los ejemplos ejecutables para usar componentes del SDK compatibles y fijados. Se corrigieron el registro de DevUI,/la indexación de almacenes vectoriales, las entradas de evaluación, la implementación hospedada, la reproducción de conversaciones de ChatKit,
  la detección autenticada de Toolbox y el manejo de solicitudes y respuestas de A2A.
- Se amplió
  CI del curso
  más allá de la compilación de bytes y los/enlaces de documentos modificados, con pruebas de contrato en tiempo de ejecución, comprobaciones del frontend, compilaciones de contenedores que inician los agentes hospedados de la Lección 4 y de AKS de la Lección 8, comprobaciones de definiciones de azd y todo el contenido Markdown mantenido.
- Las solicitudes de incorporación de cambios y las ejecuciones semanales no necesitan credenciales de Azure. Una prueba manual de humo independiente puede [apuntar a una implementación existente hospedada, de solicitudes predeterminadas o de arnés administrado. Los flujos de trabajo de GitHub Actions](./README.md#validate-the-samples) se analizan con actionlint, incluidas las plantillas de implementación y evaluación de la Lección 13.
  La primera ejecución en GitHub encontró dos defectos que las ejecuciones locales no podían detectar: lychee 0.24 volvió a empaquetar
  su archivo, por lo que el comprobador de enlaces pasó a
  2.9.0, y las sondas del contenedor
  ahora reintentan cualquier error de conexión, porque Docker en Linux restablece la conexión a un puerto publicado
  hasta que el servidor dentro del contenedor empieza a escuchar.
  Se amplió Dependabot más allá de GitHub Actions para incluir los siete conjuntos de requisitos de Python fijados, el frontend de ChatKit
  y las imágenes base de contenedor. Las actualizaciones se agrupan en solicitudes de incorporación de cambios semanales, tras un `lychee-action` periodo de espera de siete días, para que el flujo de validación del curso las pruebe antes de que se fusionen.
  Se actualizó la cadena de herramientas validada a
  azd 1.40.2
- y a la
  extensión de Foundry agents 1.3.1
  que se utilizaba anteriormente. Las solicitudes de incorporación de cambios prueban esas versiones fijadas. La ejecución semanal también prueba
- la versión más reciente de azd y **, que es la ruta de instalación que enseñan las lecciones, para que una nueva versión upstream aparezca allí antes de llegar a los alumnos. El** paquete no incluye la extensión Beta evaluations **, utilizada por**
  (ni la extensión Beta dataset `1.0.0-beta.22`), utilizada por
  ; las lecciones que las necesitan las instalan explícitamente. `azd ext install microsoft.foundry`Una ejecución de instalación limpia mostró que los comandos de conjuntos de datos de la limpieza de la Lección 9 no superaban la
  comprobación de documentación hasta que se fijaba esa extensión.
  `microsoft.foundry` Se añadieron pruebas de contrato del repositorio sin conexión. Ejecutar la
  (`azure.ai.evaluations`comprobación de CI `azd ai eval`) con un manifiesto deliberadamente defectuoso mostró que
  (`azure.ai.dataset`no `azd ai dataset`)verifica que exista un punto de entrada para la implementación de código, por lo que las pruebas comprueban la carpeta del proyecto,
  el punto de entrada, Dockerfile y las variables documentadas de cada definición de azd. También fallan si un conjunto de pruebas no está
  conectado a CI, y examinan el código fuente en busca de modelos retirados, clientes heredados e identificadores o secretos activos.
- Se confirmó que cada regla falla ante una infracción introducida deliberadamente, sin imprimir el valor coincidente. (`tests/test_repository_contracts.py`)Se añadió una comprobación de documentación,
  , que resuelve `azd ai agent doctor --local-only` los comandos de los ejemplos
  Markdown y los bloques de GitHub Actions con respecto a la
  versión de la CLI instalada, y falla
  si encuentra un subcomando o una opción desconocidos. Se ejecuta en CI con las versiones de la extensión fijadas en
  , y semanalmente con la versión más reciente, para detectar el cambio de nombre de una opción
- antes de que el alumno la encuentre. La ejecución local final, en una configuración limpia de azd que solo contenía las extensiones `.github/scripts/check_azd_docs.py`fijadas, comprobó 337 comandos `azd` distintos de 64
  sin ningún comando obsoleto. Una prueba anterior con un `run:` documento `--help`que contenía seis errores introducidos deliberadamente informó de los seis.
  Se documentó el ciclo de vida de los modelos y se añadió una protección semanal. Microsoft Learn indica que
  `.github/azd-extensions.txt`se retirará
  el 17 de marzo de 2027 y que
  se retirará (el 13 de julio de 2027, así que el README raíz y) ahora lo indican y
  explican cómo migrar a un modelo más reciente.
- lee el calendario de `gpt-5-codex` retirada
  de Learn, encuentra todos los modelos mencionados en las fuentes y avisa 180 días antes de la retirada, y `gpt-5.1` falla 60 días antes. Se ejecuta según el calendario semanal, no en las solicitudes de incorporación de cambios. Los modelos del curso `AGENTS.md` no se han modificado y siguen necesitando una decisión antes de esas fechas.
  Se ejecutaron las Lecciones 1–7 en un proyecto activo de Microsoft Foundry `.github/scripts/check_model_lifecycle.py` y se corrigieron los problemas encontrados.
  El cliente de la Lección 7 ahora lee la tarjeta de agente de A2A antes de llamar al servidor, y el servidor ya no
  repite la respuesta final. La primera prueba de humo activa del agente hospedado de la Lección 4 respondió a una solicitud
  fuera de tema, por lo que sus instrucciones de alcance son más estrictas y ahora se supera todo el conjunto de pruebas de humo. No se ejecutó
- un ejemplo de la Lección 2 que requiere un token personal de GitHub, ni tampoco en vivo los pasos de la Lección 5 para el almacenamiento (`gpt-5.1`) propio y el host de capacidades.
  Se añadió
  Lección 9: optimizador de agentes
  en versión preliminar
  , con un ciclo de optimización basado en evaluaciones y revisión de candidatos. El candidato ganador en las pruebas activas mejoró la puntuación medida
  pero se sobreajustó al pequeño conjunto de datos, así que la lección requiere una evaluación con datos reservados antes de usarlo.
- Se añadió [Lección 10: rutinas](./lesson-9-agent-optimizer/README.md) (en versión preliminar), con ejecuciones programadas y
  de agentes activadas por eventos, historial de ejecuciones, administración del ciclo de vida y limpieza. Se probaron en vivo las rutinas puntuales y las
  de cron de cinco minutos; las rutas activadas por eventos están documentadas, pero no verificadas.
- Se añadió [Lección 11: agentes de voz](./lesson-10-routines/README.md) (, que abarca la ruta de voz administrada con disponibilidad general)y los límites de la versión preliminar en torno a tiempo real, telefonía y funciones relacionadas. Se probaron en vivo los clientes de texto escrito y WAV;
  un cliente limpio
  y la entrada de micrófono siguen sin verificarse.
- Se añadió [Lección 12: supervisión de producción](./lesson-11-voice-agents/README.md), que abarca
  los seguimientos de Application Insights, KQL y la evaluación continua. Las consultas finales filtradas de ejecuciones, volumen y
  errores se volvieron a ejecutar en vivo y cuentan una vez los intervalos del agente del lado del servidor. `azd deploy` Se añadió
- Lección 13: CI [y CD para agentes](./lesson-12-production-monitoring/README.md), con plantillas de GitHub Actions
  para comprobaciones de solicitudes de incorporación de cambios sin conexión, pruebas de humo en preproducción, puertas de evaluación, promoción y reversión.
  Los comandos se volvieron a ejecutar con un proyecto temporal; no se ejecutó ni una ejecución hospedada en GitHub ni
- se ejecutó. [Se añadió/Lección 14: memoria y habilidades](./lesson-13-agent-cicd/README.md)en versión preliminar
  , que abarca
  la memoria entre conversaciones, el aislamiento de usuarios, la eliminación de memoria y las habilidades reutilizables con versiones. Los
  `azd pipeline config` flujos de trabajo del SDK se probaron en vivo;
- las operaciones de CLI siguen sin verificarse. [2 de diciembre de 2026](./lesson-14-memory-and-skills/README.md) (Se añadió)La elección de un tipo de agente
  en la Lección 1: agentes de solicitudes de Foundry, agentes de solicitudes basados en voz y agentes hospedados;
  llamadas directas a la API de Responses; agentes declarativos y de motor personalizado de Microsoft 365 Copilot; y `azd ai skill` el arnés de Microsoft Copilot como opción de entorno de ejecución, no como otro tipo de agente.

## Conexiones breves en las Lecciones 4–7 que explican por qué el agente Developer Onboarding utiliza un agente hospedado,

### cómo los toolboxes abarcan distintos tipos de agentes y en qué se diferencian los subagentes integrados de los pares A2A en red.
- **Una comparación de producción, un elemento de lista de comprobación para la gobernanza del entorno de ejecución y un ejercicio de clasificación de escenarios** en la Lección 5, además de enlaces a fuentes actuales en todas las lecciones.
  Se modificó
  Se validó la actualización con la documentación de Microsoft del
- 2 de diciembre de 2026
  El arnés de Microsoft
- Copilot en Foundry sigue en
  versión preliminar

### y solo se puede seleccionar durante la creación; no admite
- modelos propios y no se recomienda para producción. **Se distinguió la versión preliminar de actualización de Copilot Studio,**. que crea un nuevo agente de arnés a partir de un
  agente estándar, de la opción de entorno de ejecución de Foundry, que solo está disponible durante la creación. **(Se corrigieron las directrices heredadas:)**, Azure AI User → Foundry User
  gratuito
- el seguimiento siempre activo → **(telemetría configurada explícitamente con posibles cargos, migración en curso → el ejemplo ya)**, migrado y afirmaciones sobre Code Interpreter → el ejemplo de programación incluido, solo con modelos.
  Se separaron las redes privadas de la opción básica de
- almacenamiento estándar: las redes virtuales propias **admiten ambas opciones. Se mantuvo la distinción entre Hosted Agent y Capability Host.**, Se marcaron los fragmentos anteriores del SDK de Toolbox como históricos o ilustrativos y se enlazaron las directrices de administración/actuales sin cambiar los ejemplos de código ni las dependencias fijadas. Se aclaró que la guía de migración
  registra las firmas del SDK de julio, no las versiones actuales de las dependencias.
  Se sustituyó el marcador de posición sobre futuras opciones de hospedaje del README raíz por la descripción general de tipos de agentes y
- se cambió a pasado la información sobre la retirada de GitHub Models./Se repararon los enlaces a recursos de ChatKit y A2A que se habían movido, se enlazó la documentación de Learn MCP en lugar de su
  punto de conexión programático y se eliminó de la Lección 4 una entrada inexistente del plan de implementación.
- Obsoleto
  Se eliminaron
  los flujos de trabajo declarativos de Foundry
- en versión preliminar
  retirados el 1 de diciembre de 2026
- Utilice la orquestación
  basada en código con Microsoft Agent Framework en un agente hospedado. Esto no supone la retirada de los flujos de trabajo de Agent

### Framework. Consulte las / directrices de migración del servicio
- **sigue siendo una referencia del SDK de julio de 2026, no una guía de cambios del servicio. (13 de julio de 2026) Se añadió.** Higiene del repositorio para compartirlo públicamente
  : se reforzó
  con una sección específica sobre [Python](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide).
  `MIGRATION-GUIDE.md` cuadernos

## secretos

### sistema operativo
- **variantes de archivos env,** , manteniendo el seguimiento de todos los `.gitignore` archivos. Se añadió este
  , una guía de / contribución / para agentes y archivos de habilidades del curso / . (Se modificó `.pytest_cache/`, `.mypy_cache/`,
  `.ruff_cache/`, `.ipynb_checkpoints/`, `*.egg-info/`)Se preparó el repositorio para compartirlo públicamente: se eliminaron los identificadores personales y de entornos activos `*.env.example`
  nombres de cuenta, proyecto, grupo de recursos e identidad `CHANGELOG.md`de la documentación publicada, y se trasladó el informe interno de análisis de carencias de `AGENTS.md` modernización/fuera del repositorio;
  su resumen para los alumnos está en este

### registro de cambios
- Una actualización técnica, terminológica y curricular completa que alinea el curso con la
  (plataforma Microsoft Foundry 2026) . Consulte
  para conocer los detalles de la migración a nivel de código./Se añadió (Lección 5: agentes hospedados en producción
  : Hosted Agents frente a).

## [2026 Foundry modernisation]

Capability Hosts, Cosmos DB propio
**Storage** AI Search, memoria y persistencia de subprocesos, `MIGRATION-GUIDE.md` flujos de trabajo de aprobación de MCP hospedado y una lista de comprobación de gobernanza.

### Lección 6: Microsoft Toolbox
- **: definir las herramientas una sola vez y gobernarlas** (`lesson-5-hosted-agents-production/`)de forma centralizada, además de un ejemplo ejecutable de consumo
  que accede a un toolbox a través de un / único punto de conexión MCP. / Lección 7: varios agentes y A2A
  : exponer un agente mediante el protocolo abierto
- **Agent-to-Agent** (`lesson-6-toolbox/`)A2A
  y consumir un agente remoto como par (`toolbox_agent.py`) . Validado en vivo de extremo a extremo.
  n/a
- **n/a** (`lesson-7-multi-agent-a2a/`)n/a
  n/a (n/a) n/a (`a2a_server.py`) n/a
  (`a2a_client.py`)n/a
- **Agente de recomendación de tareas** (`lesson-2-agent-development/task-recommendation-agent.py`):
  implementa el escenario 2 de la lección 1 usando el servidor MCP remoto de GitHub como herramienta.
- **Script de configuración del almacén vectorial** (`setup_vector_store.py`): crea y llena el almacén vectorial
  del que depende el agente de búsqueda de empleados (mencionado anteriormente, pero ausente).
- **Prueba de humo de CI + control estático** (`.github/workflows/smoke-test-hosted-agent.yml`): un `static` trabajo se ejecuta
  `py_compile` y markdown-link-check en cada PR/push; un `smoke` trabajo ejecuta la acción AI Smoke Test
  contra un agente alojado e implementado (OIDC, `workflow_dispatch`).
- **Requisitos previos y guía de configuración** añadidos a cada lección y al README raíz
  (Python 3.12+, `az login`, orientación sobre modelos, costos y limpieza).
- **Nuevo documento principal**: `MIGRATION-GUIDE.md`.

### Cambios
- **Cambio de marca**: *Azure AI Foundry* → **Microsoft Foundry** en todo el curso.
- **Migración del SDK** a la superficie actual de Microsoft Agent Framework; ahora los ejemplos usan
  `agent-framework` `1.2.0` con `FoundryChatClient` y la **Responses API**, en sustitución de los
  anteriores `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` patrones.
- **Dependencias fijadas**: `requirements.txt` ahora fija `agent-framework`, `agent-framework-foundry`
  y paquetes relacionados en lugar de instalar versiones preliminares sin fijar, lo que hace que los ejemplos sean reproducibles.
- **Variables de entorno** alineadas en `deploy.py`, `agent.yaml`, `main.py` y los
  `.env.example` archivos.
- Diagramas de arquitectura del README y el agente/catálogo de escenarios reescrito para que coincida con el código publicado.

### Corregido
- Se corrigió el enlace roto del README raíz a la lección 4 (`lesson-4-agentdeployment`).
- Se redactó el README de la lección 3, que antes estaba vacío (evaluaciones + observabilidad).
- Se reemplazó el obsoleto `asyncio.get_event_loop().run_until_complete` patrón en el
  agente de recomendación de aprendizaje.

### Obsoleto / Eliminado
- Se eliminó todo uso del ya retirado **GPT-4o / GPT-4.1** modelos. Los ejemplos de chat y evaluación ahora usan
  **gpt-5.1**; los ejemplos de programación usan **gpt-5-codex**.
- Se documentó que **GitHub Models** se retirará el (30 de julio de 2026); el curso ofrece todos los modelos
  a través de Microsoft Foundry y no depende de GitHub Models.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Descargo de responsabilidad**:
Este documento ha sido traducido utilizando el servicio de traducción automática [Co-op Translator](https://github.com/Azure/co-op-translator). Aunque nos esforzamos por la precisión, tenga en cuenta que las traducciones automatizadas pueden contener errores o inexactitudes. El documento original en su idioma nativo debe considerarse la fuente autorizada. Para información crítica, se recomienda una traducción profesional humana. No somos responsables de cualquier malentendido o interpretación errónea que surja del uso de esta traducción.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->