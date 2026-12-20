# Lección 4: Implementación de agentes con Microsoft Foundry Hosted Agents + ChatKit

Esta lección muestra cómo implementar en Microsoft Foundry un agente que usa herramientas como agente alojado y crear un frontend basado en ChatKit para interactuar con él.

## Arquitectura

El agente alojado es un **único `DevOnboardingAgent`** (que se ejecuta en `gpt-5.1`) y responde preguntas de incorporación para desarrolladores mediante dos herramientas alojadas: una herramienta de **búsqueda de archivos** en el almacén vectorial del directorio de empleados, y la herramienta **Microsoft Learn MCP** . Un frontend React de ChatKit se comunica con un backend FastAPI, que llama al agente a través de la **API Responses**.

```mermaid
flowchart TD
    U["User's Browser<br/>ChatKit React frontend<br/>localhost:3000"] -->|HTTP / SSE| B["ChatKit Backend<br/>FastAPI + SQLite store<br/>localhost:8001"]
    B -->|Foundry Responses API| A

    subgraph F["Microsoft Foundry (Hosted Agent)"]
        A["DevOnboardingAgent<br/>model: gpt-5.1"]
        A --> T1["File Search tool<br/>employee-directory vector store"]
        A --> T2["Microsoft Learn MCP tool<br/>learn.microsoft.com/api/mcp"]
    end
```

## Requisitos previos

1. **Proyecto de Microsoft Foundry** en una región compatible con agentes alojados y las herramientas que se utilizan
   (El curso usa North Central US como ejemplo; comprueba la [disponibilidad actual](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** autenticado (`az login`)
3. **Azure Developer CLI** (`azd`) con la extensión de Microsoft Foundry, para la implementación recomendada
4. **Python 3.13** para el entorno de ejecución alojado (ChatKit también es compatible con Python 3.12)y **Node.js 22.12+** para Vite
5. Una `gpt-5.1` implementación y un almacén vectorial del directorio de empleados **en el mismo proyecto**. Usa el [script de configuración del almacén vectorial del curso](../../../setup_vector_store.py) si es necesario.
6. El rol **Foundry Project Manager** para implementar, y el acceso adecuado al modelo y las herramientas para la identidad del agente. Consulta [permisos de agentes alojados](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## Inicio rápido

> **¿Por qué un agente alojado?** Un agente de indicaciones permite que Foundry ejecute una configuración de modelo, instrucciones
> y herramientas compatibles; un agente alojado ejecuta tu propio código y framework.
> Este curso mantiene el control de la orquestación, las dependencias y las futuras
> transferencias a cargo de Microsoft Agent Framework, mientras Foundry administra el alojamiento.
> La implementación siguiente empieza con un único agente de incorporación que usa herramientas, no con el flujo de trabajo completo de varios agentes
> de las lecciones 2 y 3.
> Vuelve a consultar [Cómo elegir un tipo de agente en la lección 1](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> antes de elegir un entorno de ejecución para tu propio escenario.

### 1. Configurar las variables de entorno

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### 2. Implementar el agente alojado

**Opción A: Implementar el código fuente con `azd` (recomendado; no se requiere Docker ni un registro).** Empieza en
`lesson-4-agentdeployment`. El manifiesto utiliza el proyecto y el modelo existentes; no aprovisiones
un proyecto nuevo solo para ejecutar este ejemplo. Con `azd` 1.40.2 y la `azure.ai.agents` 1.3.1
extensión, un scaffold de Python no interactivo usa de forma predeterminada la implementación de código. Aquí, la plantilla
ya la selecciona: `codeConfiguration` especifica Python 3.13 y `main.py`. `azd deploy` carga
el código fuente para una compilación remota; no **lo** compila con el Dockerfile contiguo. El archivo
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) excluye del envío el entorno virtual, los `.env` archivos
y otros artefactos locales. Las implementaciones y las invocaciones pueden generar cargos.

```bash
azd ext install microsoft.foundry
azd auth login
azd ai agent init --template ./hosted-agent/azure.yaml --src ./onboarding-deploy \
  --agent-name "<your-unique-agent-name>" --project-id "<existing-foundry-project-ARM-ID>" \
  --model-deployment "<existing-gpt-5.1-deployment-name>" --no-prompt
cd onboarding-deploy
azd env set MODEL_DEPLOYMENT "<existing-gpt-5.1-deployment-name>"
azd env set VECTOR_STORE_ID "<employee-directory-vector-store-id>"
azd deploy --no-prompt
azd ai agent show --output json
azd ai agent doctor
```

Usa un directorio de destino nuevo para `init`; ejecuta los comandos posteriores y realiza los cambios del agente en esa `azd` copia inicializada. Usa el
del proyecto **ID del recurso** para `--project-id`, no su punto de conexión de API HTTPS.
La implementación lee el `azd` entorno, **no** la lección `.env`. Foundry inyecta `FOUNDRY_PROJECT_ENDPOINT`;
el manifiesto proporciona los valores del modelo y del almacén vectorial. Espera a que tu versión indique
**activa**, y luego establece `HOSTED_AGENT_NAME` en la lección `.env` el **nombre del agente implementado**
de `show`. Reutilizar el nombre del agente de otra persona crearía una versión de su agente.
Para inspeccionar el punto de conexión, los archivos de sesión y los registros, consulta [Operar un agente alojado
implementado](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
Consulta [el alojamiento con Agent Framework](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**Opción B: Registrar tu propio contenedor Linux.** Usa un registro existente. Necesitas acceso de inserción
y la identidad administrada del proyecto de Foundry necesita **AcrPull** (o **Container Registry Repository
Reader** en un registro con ABAC habilitado). Consulta [requisitos y permisos del contenedor](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
Establece `IMAGE_URI` en la lección `.env` el servidor de inicio de sesión del registro, el repositorio y una etiqueta única.
Desde `lesson-4-agentdeployment`:

```bash
cd hosted-agent
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
az acr login --name <your-acr>
python deploy.py --build  # build linux/amd64, push and register; use --deploy if already pushed
python deploy.py --status <returned-version>
```

Foundry aprovisiona automáticamente cada versión registrada. La plantilla opcional [Bicep del registro](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
solo crea un ACR y un grupo de recursos; no configura Foundry ni asigna roles del registro.

### 3. Iniciar el backend de ChatKit

En una **nueva terminal en la raíz del repositorio**:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

El servidor carga `../.env`. Visita `http://127.0.0.1:8001/health` para comprobar que está listo localmente
sin llamar a Foundry. Cuando envías un mensaje, usa tu identidad de desarrollador y la versión predeterminada del agente indicado.
ChatKit mantiene su propio historial local en SQLite y envía los mensajes recientes
con cada turno.

### 4. Iniciar el frontend de ChatKit

En otra **nueva terminal en la raíz del repositorio**:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

Abre `http://localhost:3000`. Vite redirige las solicitudes de `/chatkit` a `127.0.0.1:8001`; si cambias el puerto del
backend, establece `BACKEND_URL` al iniciar Vite. Ambos servidores son **demostraciones locales para un solo usuario**.
El backend acepta `/chatkit` solicitudes solo desde el origen exacto del navegador
`http://localhost:3000` con un tipo de contenido `application/json` . Se rechazan las solicitudes sin Origin, con
`null`un Origin distinto o con un valor diferente, incluidas las llamadas a la API desde la línea de comandos sin origen.
Estas comprobaciones de solicitudes del navegador no son autenticación.
No expongas el proxy ni el backend a otros usuarios. En producción se necesita autenticación, un contexto de almacén específico para cada usuario, una
ruta del mismo origen `/chatkit` y un valor `VITE_CHATKIT_API_DOMAIN_KEY`
público registrado en el momento de compilar el frontend. El navegador también necesita acceso a la CDN de OpenAI ChatKit.

### 5. Probar la aplicación

Abre `http://localhost:3000` en el navegador y prueba estas consultas:

**Búsqueda de empleados:**
- «Acabo de incorporarme! ¿Alguien ha trabajado en Microsoft?»
- «¿Quién tiene experiencia con Azure Functions?»

**Recursos de aprendizaje:**
- «Crea una ruta de aprendizaje para Kubernetes»
- «¿Qué certificaciones debería obtener para arquitectura en la nube?»

**Ayuda con programación:**
- «Ayúdame a escribir código Python para conectarme a CosmosDB»
- «Muéstrame cómo crear una Azure Function»

**Preguntas que abarcan dos herramientas:**
- «Voy a empezar como ingeniero de nube. ¿Con quién debería conectar y qué debería aprender?»

## Estructura del proyecto

```
lesson-4-agentdeployment/
├── .env.example                 # Environment variables template
├── README.md                    # This file
├── hosted-agent/               # Microsoft Foundry hosted agent
│   ├── main.py                 # Single tool-using onboarding agent
│   ├── requirements.txt        # Python dependencies
│   ├── Dockerfile              # Container definition
│   ├── deploy.py               # Optional SDK container registration
│   └── azure.yaml              # azd source deployment and runtime environment
└── chatkit-server/             # ChatKit server application
    ├── app.py                  # FastAPI backend
    ├── store.py                # SQLite persistence layer
    ├── requirements.txt        # Python dependencies
    └── frontend/               # React frontend
        ├── package.json
        ├── vite.config.ts
        ├── tsconfig.json
        ├── index.html
        └── src/
            ├── main.tsx
            ├── App.tsx
            ├── App.css
            └── index.css
```

## El agente y sus herramientas

El agente alojado es un **agente único** (`DevOnboardingAgent`, definido en `hosted-agent/main.py`) que abarca tres ámbitos de incorporación. En lugar de orquestar subagentes independientes, expone cada capacidad como una herramienta (o se basa directamente en el modelo):

| Capacidad | Cómo se gestiona | Herramienta |
|-----------|------------------|------|
| **Búsqueda y conexiones de empleados** | Búsqueda de archivos alojada en Foundry sobre el almacén vectorial del directorio de empleados | `client.get_file_search_tool(vector_store_ids=[...])` |
| **Aprendizaje y formación** | Servidor Microsoft Learn MCP (herramienta MCP alojada) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| **Asistencia de programación** | Gestionada directamente por el `gpt-5.1` modelo — sin herramienta externa | — |

El agente se crea con `Agent(client=client, ...)` y se sirve en el puerto 8088 con
`ResponsesHostServer(agent).run()`. El adaptador del host gestiona el historial de Responses; el cliente interno del modelo
tampoco guarda un historial duplicado.

> **Nota de diseño.** Las versiones anteriores de esta lección usaban un `HandoffBuilder` flujo de trabajo de varios agentes (Clasificación → especialistas). El agente publicado es un único agente que usa herramientas, más sencillo de implementar y comprender para las preguntas y respuestas de incorporación. Para ver un ejemplo de orquestación y transferencias entre varios agentes, consulta las lecciones 2 y 3.

## Prueba rápida del agente alojado (Verificación de CI)

Que la implementación de un agente alojado se complete «correctamente» solo demuestra que el plano de control aceptó la
definición; no **demuestra** que el agente realmente responda. Una dependencia ausente,
un enrutamiento incorrecto del modelo o una conexión vencida pueden dejar un agente aparentemente correcto pero silencioso.

Esta lección incluye una **prueba rápida** ligera que funciona como verificación rápida y económica posterior a la implementación. Usa la
acción de GitHub [AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
para enviar solicitudes POST con indicaciones al punto de conexión de Foundry **Responses** del agente
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
y comprobar el texto devuelto. Detecta en segundos implementaciones defectuosas, regresiones de autenticación,
desviaciones en las indicaciones del sistema y problemas con los hilos.

> Las pruebas rápidas **no son** un reemplazo de las evaluaciones completas de la
> [lección 3](../lesson-3-agent-evals/README.md) ; son un complemento. Las pruebas rápidas responden a la pregunta:
> ¿ *"se puede acceder al agente, responde y sigue las expectativas básicas de las indicaciones?"*;
> ? Las evaluaciones responden a la pregunta: *"¿qué calidad tiene la respuesta?"*. ? Ejecuta esta verificación económica en cada implementación.

### Qué se prueba

El catálogo se encuentra en [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
y prueba los tres ámbitos del agente, además de la adhesión a las indicaciones y los hilos de varios turnos:

| Prueba | Qué verifica |
|------|------------------|
| `reachability` | El agente responde con texto no vacío y pertinente |
| `employee-search` | El ámbito de búsqueda de archivos devuelve una respuesta correcta `200` (basada en datos) |
| `learning-path` | El ámbito de aprendizaje repite el tema y genera una respuesta con formato de ruta |
| `coding-assistance` | El ámbito de programación devuelve una respuesta con código Python |
| `prompt-adherence-offtopic` | La respuesta evita términos específicos de recetas de pasteles; esto es un indicador indirecto, no una evaluación de calidad |
| `threading-turn-1/2` | El estado de la conversación se conserva entre turnos mediante `previous_response_id` |

### Ejecutarla en CI

El flujo de trabajo de [validación del curso de Foundry](../../../.github/workflows/smoke-test-hosted-agent.yml)
comprueba el comportamiento de Python, las compilaciones del frontend, el empaquetado de la implementación y la documentación, sin necesidad de una cuenta de Azure. Consulta
la sección [Validar los ejemplos](../README.md#validate-the-samples) para ver los comandos locales.
La prueba rápida conectada a Azure es independiente: en Actions, elige **Validación del curso de Foundry → Ejecutar
flujo de trabajo** en `main`, selecciona `hosted` y apunta a un agente existente. Envía indicaciones facturables;
no implementa recursos.

Configura estas **variables** y **secretos** del repositorio para el trabajo de prueba rápida:

| Tipo | Nombre | Valor |
|------|------|-------|
| Variable | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| Variable | `HOSTED_AGENT_NAME` | Nombre del agente implementado (p. ej., `dev-onboarding` — debe coincidir con tu implementación) |
| Secreto | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | Identidad federada de OIDC para `azure/login` |

La identidad del ejecutor necesita el rol **Foundry User** en el ámbito del proyecto de **Foundry** para las operaciones Responses y de conversación de este
ejemplo. Anteriormente, este rol se llamaba **Azure AI User**;
; el ID del rol no cambia. Usa el ID del rol durante la transición del cambio de nombre:

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### Ejecutarla localmente

Puedes ejecutar el mismo catálogo antes de insertar los cambios. Obtén un token del plano de datos con ámbito para
`https://ai.azure.com/` y apunta el ejecutor a tu implementación:

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

Códigos de salida: `0` todos aprobados, `1` falló una aserción, `2` error del ejecutor (catálogo incorrecto / token).

## Qué se valida

Comprobado el 10 de diciembre de 2026 con un proyecto de Microsoft Foundry temporal y una `gpt-5.1` implementación.

| Paso | Resultado |
|------|--------|
| `setup_vector_store.py` espera a que se complete la indexación y, luego, el agente responde preguntas sobre el directorio de empleados | Ejecución en vivo |
| Ejecución local del agente alojado: respuesta fundamentada en el directorio y respuesta de programación | Ejecución en vivo |
| Implementación del código fuente de la opción A, `show`, `doctor`dos invocaciones en una sesión que recuerdan el primer turno | Ejecución en vivo con una compilación anterior de la `azure.ai.agents` extensión (beta.22) y de nuevo con `azd` 1.40.2 y `azure.ai.agents` 1.3.1 |
| Casos de prueba rápida en `hosted-agent/tests/smoke-tests.json` contra del agente implementado | La primera ejecución aprobó 6 de 7 porque el agente respondió a una solicitud fuera de tema. Se reforzaron las instrucciones de alcance en `main.py` y la repetición aprobó entonces 7 de 7 en ambas cadenas de herramientas |
| ChatKit contra el agente implementado: respuesta transmitida en streaming, reproducción de la conversación tras un reinicio | Ejecución en vivo solo con la compilación anterior de la extensión. Se compiló el frontend, pero no se probó mediante un navegador |
| `azd ai agent delete --force` | Ejecución en vivo; se eliminaron el agente y sus versiones |
| Pruebas sin conexión (`hosted-agent` 2, `chatkit-server` 4), compilación del contenedor y `/readiness` sonda | Las pruebas y la compilación del contenedor se ejecutan correctamente en local; `/readiness` devuelve HTTP 200 y la comprobación de estado de Docker se ejecuta correctamente. Están configuradas como comprobaciones de CI para solicitudes de incorporación de cambios; el flujo de trabajo reescrito aún no se ha ejecutado en GitHub |

**No ejecutado:** Opción B (`deploy.py` enviar la imagen a tu propio registro y registrarla), el
trabajo manual de prueba de humo de GitHub Actions y la compilación del contenedor de CI alojada en GitHub.

## Solución de problemas

### El agente no responde
- Verifica que el agente alojado esté implementado y en ejecución en Microsoft Foundry
- Comprueba que `HOSTED_AGENT_NAME` coincida con tu implementación y que una versión de lanzamiento esté **activa**

### Errores del almacén vectorial
- Asegúrate de que `VECTOR_STORE_ID` esté configurado correctamente
- Verifica que el almacén vectorial contenga los datos de los empleados

### Errores de autenticación
- Ejecuta `az login` para actualizar las credenciales
- Asegúrate de tener acceso al proyecto de Microsoft Foundry

## Recursos

- [Agentes alojados de Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Ejemplos de OpenAI ChatKit autoalojado](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [Acción de GitHub para pruebas de humo de IA](https://github.com/marketplace/actions/ai-smoke-test)
- [Prueba de humo de agentes de Microsoft Foundry con GitHub Actions (artículo)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [Descripción general de Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agentes de indicaciones en Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Usar el entorno de ejecución de Microsoft Copilot con agentes de indicaciones (versión preliminar)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Anuncio del entorno de ejecución de Microsoft Copilot y resiliencia de los agentes alojados](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agentes basados en el entorno de ejecución de Microsoft Copilot en Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Comparar agentes declarativos y de motor personalizado para Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integración de Microsoft Agent Framework con Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Control de acceso basado en roles en Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## Próximos pasos

Para un **agente de prueba dedicado**, ejecuta `azd ai agent show --output json` en la copia inicializada
y confirma el nombre antes de ejecutar `azd ai agent delete --force`. Esto elimina **todas las versiones**
y finaliza las sesiones del agente. Elimina las conversaciones de prueba, el almacén del directorio de empleados
vectorial **y el archivo de origen cargado por separado** solo si los creaste para este ejercicio.
Elimina las imágenes que hayas creado. Elimina un grupo de recursos de laboratorio dedicado
solo después de confirmar que no contiene proyectos, modelos ni datos compartidos. Detén los
servidores locales y elimina `chatkit-server/chatkit_onboarding.db` si ya no necesitas su transcripción.

Tu agente se ejecuta en una infraestructura administrada por Microsoft. Para llevarlo a producción empresarial —
controlando dónde se almacenan sus datos (soberanía de los datos, redes privadas, uso de tu propio Azure
Cosmos DB / Storage / AI Search) y gobernanza de sus herramientas—, continúa con
**[Lección 5: Agentes alojados en producción](../lesson-5-hosted-agents-production/README.md)**, que
explica la diferencia crucial entre **Agentes alojados** y **Hosts de capacidades**.

Una vez implementado el agente, también puedes [ejecutarlo según un horario con rutinas](../lesson-10-routines/README.md)
(versión preliminar) y [supervisarlo en producción](../lesson-12-production-monitoring/README.md).
Para controlar los cambios con pruebas de humo y evaluaciones y, luego, promover una versión probada, consulta
[Lección 13: CI/CD para agentes](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Descargo de responsabilidad**:
Este documento ha sido traducido utilizando el servicio de traducción automática [Co-op Translator](https://github.com/Azure/co-op-translator). Aunque nos esforzamos por la precisión, tenga en cuenta que las traducciones automatizadas pueden contener errores o inexactitudes. El documento original en su idioma nativo debe considerarse la fuente autorizada. Para información crítica, se recomienda una traducción profesional humana. No somos responsables de cualquier malentendido o interpretación errónea que surja del uso de esta traducción.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->