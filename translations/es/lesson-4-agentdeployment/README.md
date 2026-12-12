# Lección 4: Implementación de agentes con Microsoft Foundry Hosted Agents + ChatKit

En esta lección se muestra cómo implementar en Microsoft Foundry un agente que usa herramientas como agente alojado y crear un frontend basado en ChatKit para interactuar con él.

## Arquitectura

El agente alojado es un **único agente `DevOnboardingAgent`** (que se ejecuta en `gpt-5.1`) y responde preguntas de incorporación para desarrolladores mediante dos herramientas alojadas: una herramienta de **File Search** sobre el almacén vectorial del directorio de empleados y la herramienta **Microsoft Learn MCP** Un frontend de React con ChatKit se comunica con un backend de FastAPI, que llama al agente mediante la **Responses API**.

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

1. **Proyecto de Microsoft Foundry** en una región que admita agentes alojados y las herramientas que uses
   (El ejemplo del curso usa North Central US; consulta la [disponibilidad actual](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** con autenticación (`az login`)
3. **Azure Developer CLI** (`azd`) con la extensión de Microsoft Foundry, para la implementación recomendada
4. **Python 3.13** para el entorno de ejecución alojado (ChatKit también es compatible con Python 3.12), y **Node.js 22.12+** para Vite
5. Una `gpt-5.1` implementación y un almacén vectorial del directorio de empleados **en el mismo proyecto**. Usa el [script de configuración del almacén vectorial del curso](../../../setup_vector_store.py) si es necesario.
6. El **rol Foundry Project Manager** para implementar, y el acceso adecuado al modelo y a las herramientas para la identidad del agente. Consulta [permisos del agente alojado](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## Inicio rápido

> **¿Por qué un agente alojado??** Un agente de indicaciones permite que Foundry ejecute una configuración de modelo, instrucciones
> y herramientas compatibles; un agente alojado ejecuta tu propio código y marco de trabajo.
> Este curso mantiene el control de la orquestación, las dependencias y las futuras
> transferencias de Microsoft Agent Framework, mientras Foundry administra el alojamiento.
> La implementación siguiente comienza con un único agente de incorporación que usa herramientas, no con el flujo de trabajo
> multiagente completo de las lecciones 2 y 3.
> Revisa [Elección de un tipo de agente en la lección 1](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> antes de elegir un entorno de ejecución para tu propio escenario.

### 1. Configurar las variables de entorno

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### 2. Implementar el agente alojado

**Opción A: Implementar el código fuente con `azd` (recomendado; no se requiere Docker ni un registro).** Empieza en
`lesson-4-agentdeployment`. El manifiesto usa el proyecto y el modelo existentes; no aprovisiones
un proyecto nuevo solo para ejecutar este ejemplo. Con `azd` 1.40.2 y la `azure.ai.agents` 1.3.1
extensión, el scaffold de Python no interactivo usa de forma predeterminada la implementación de código. Aquí la plantilla
ya la selecciona: `codeConfiguration` especifica Python 3.13 y `main.py`. `azd deploy` carga
el código fuente para una compilación remota; no **compila** el Dockerfile adyacente. El servicio
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) excluye el entorno virtual, los `.env` archivos
y otros artefactos locales de la carga. Las implementaciones y las invocaciones pueden generar cargos.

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

Usa un directorio de destino nuevo para `init`; ejecuta los `azd` comandos posteriores y modifica el agente en esa
copia inicializada. Usa el **ID de recurso** del proyecto para `--project-id`, no su punto de conexión de API HTTPS.
La implementación lee el `azd` entorno, **no** la lección `.env`. Foundry inyecta `FOUNDRY_PROJECT_ENDPOINT`;
los valores del modelo y del almacén vectorial especificados en el manifiesto. Espera a que tu versión indique
**activa**, y luego establece `HOSTED_AGENT_NAME` en la lección `.env` el **nombre del agente implementado**
de `show`. Reutilizar el nombre de agente de otra persona crearía una versión de su agente.
Para inspeccionar el punto de conexión, los archivos de sesión y los registros, consulta [Operar un agente alojado implementado
agente](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
Consulta [Alojamiento con Agent Framework](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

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

Foundry aprovisiona automáticamente cada versión registrada. La plantilla Bicep opcional de [registro](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
solo crea un ACR y un grupo de recursos; no configura Foundry ni asigna roles del registro.

### 3. Iniciar el backend de ChatKit

En una **terminal nueva en la raíz del repositorio**:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

El servidor carga `../.env`. Visita `http://127.0.0.1:8001/health` para comprobar que está listo localmente
sin llamar a Foundry. Usa tu identidad de desarrollador y la versión predeterminada del agente nombrado
cuando envías un mensaje. ChatKit mantiene su propia transcripción local de SQLite y envía los mensajes recientes
en cada turno.

### 4. Iniciar el frontend de ChatKit

En otra **terminal nueva en la raíz del repositorio**:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

Abre `http://localhost:3000`. Vite redirige las solicitudes de `/chatkit` a `127.0.0.1:8001`; si cambias el puerto del
backend, establece `BACKEND_URL` al iniciar Vite. Ambos servidores son **demostraciones locales para un solo usuario**.
No expongas el proxy ni el backend a otros usuarios. En producción se necesita autenticación, un contexto de almacén
específico para cada usuario, una ruta `/chatkit` del mismo origen y un `VITE_CHATKIT_API_DOMAIN_KEY`
público registrado en el momento de compilar el frontend. El navegador también necesita acceso a la CDN de OpenAI ChatKit.

### 5. Probar la aplicación

Abre `http://localhost:3000` en tu navegador y prueba estas consultas:

**Búsqueda de empleados:**
- «Acabo de llegar! ¿Alguien ha trabajado en Microsoft?»
- «¿Quién tiene experiencia con Azure Functions?»

**Recursos de aprendizaje:**
- «Crea una ruta de aprendizaje para Kubernetes»
- «¿Qué certificaciones debería obtener para arquitectura en la nube?»

**Ayuda con programación:**
- «Ayúdame a escribir código Python para conectarme a CosmosDB»
- «Muéstrame cómo crear una Azure Function»

**Preguntas que abarcan dos herramientas:**
- «Empiezo como ingeniero de nube. ¿Con quién debería conectar y qué debería aprender?»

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

El agente alojado es un **agente único** (`DevOnboardingAgent`, definido en `hosted-agent/main.py`) que abarca tres dominios de incorporación. En lugar de orquestar subagentes independientes, expone cada capacidad como herramienta (o recurre directamente al modelo):

| Capacidad | Cómo se gestiona | Herramienta |
|-----------|------------------|------|
| **Búsqueda y contactos de empleados** | File Search alojado en Foundry sobre el almacén vectorial del directorio de empleados | `client.get_file_search_tool(vector_store_ids=[...])` |
| **Aprendizaje y formación** | Servidor Microsoft Learn MCP (herramienta MCP alojada) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| **Ayuda con programación** | Gestionada directamente por el `gpt-5.1` modelo, sin herramientas externas | — |

El agente se crea con `Agent(client=client, ...)` y se sirve en el puerto 8088 con
`ResponsesHostServer(agent).run()`. El adaptador del host gestiona el historial de Responses; el cliente del modelo interno
tampoco almacena una transcripción duplicada.

> **Nota de diseño.** Las primeras versiones de esta lección usaban un `HandoffBuilder` flujo de trabajo multiagente (Triage → especialistas). El agente publicado es un único agente que usa herramientas, más sencillo de implementar y comprender para preguntas y respuestas de incorporación. Para ver un ejemplo de orquestación y transferencias multiagente, consulta las lecciones 2 y 3.

## Prueba básica del agente alojado (Control de CI)

Implementar un agente alojado «correctamente» solo demuestra que el plano de control aceptó la
definición; no **demuestra** que el agente realmente responda. Una dependencia que falta,
un enrutamiento de modelo incorrecto o una conexión caducada pueden dejar un agente aparentemente correcto pero sin respuesta.

Esta lección incluye una **prueba básica** ligera que sirve como control rápido y económico después de la implementación
. Utiliza la acción de GitHub [AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
para enviar solicitudes POST con indicaciones al punto de conexión de Foundry **Responses** del agente
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
y validar el texto devuelto. Detecta en segundos implementaciones defectuosas, regresiones de autenticación,
desviaciones de la indicación del sistema y problemas de hilos.

> Las pruebas básicas **no son** un reemplazo de las evaluaciones completas de la
> [lección 3](../lesson-3-agent-evals/README.md) ; son un complemento. Las pruebas básicas
> responden a *"si se puede acceder al agente, si responde y si sigue las expectativas básicas de las indicaciones?"*;
> ; las evaluaciones responden a *"qué tan buena es la respuesta?"*. . Ejecuta el control económico en cada implementación.

### Qué se prueba

El catálogo está en [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
y ejercita los tres dominios del agente, además del cumplimiento de las indicaciones y los turnos múltiples:

| Prueba | Qué verifica |
|------|------------------|
| `reachability` | El agente responde con texto pertinente y no vacío |
| `employee-search` | El dominio de búsqueda de archivos devuelve una `200` (respuesta correcta y dependiente de los datos) |
| `learning-path` | El dominio de aprendizaje repite el tema y genera una respuesta en forma de ruta |
| `coding-assistance` | El dominio de programación devuelve una respuesta de Python con formato de código |
| `prompt-adherence-offtopic` | La respuesta evita términos específicos de recetas de pasteles; esto es un indicador indirecto, no una evaluación de calidad |
| `threading-turn-1/2` | El estado de la conversación se conserva entre turnos mediante `previous_response_id` |

### Ejecutarlo en CI

El [flujo de trabajo de validación del curso de Foundry](../../../.github/workflows/smoke-test-hosted-agent.yml)
comprueba el comportamiento de Python, las compilaciones del frontend, el empaquetado de la implementación y la documentación sin una cuenta de Azure. Consulta
Consulta [Validar los ejemplos](../README.md#validate-the-samples) para ver los comandos locales.
La prueba básica conectada a Azure es independiente: en Actions, elige **Validación del curso de Foundry → Ejecutar
flujo de trabajo** en `main`, selecciona `hosted` y apunta a un agente existente. Envía indicaciones facturables;
no implementa recursos.

Configura estas **variables** y **secretos** del repositorio para el trabajo de prueba básica:

| Tipo | Nombre | Valor |
|------|------|-------|
| Variable | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| Variable | `HOSTED_AGENT_NAME` | Nombre del agente implementado (p. ej., `dev-onboarding` — debe coincidir con tu implementación) |
| Secreto | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | Identidad federada de OIDC para `azure/login` |

La identidad del ejecutor necesita el rol **Foundry User** en el ámbito del proyecto de **Foundry** para las operaciones Responses y de conversación de este
ejemplo. Este rol antes se llamaba **Azure AI User**;
su ID de rol no ha cambiado. Usa el ID de rol durante el proceso de cambio de nombre:

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### Ejecutarlo localmente

Puedes ejecutar el mismo catálogo antes de subir los cambios. Obtén un token del plano de datos con ámbito para
`https://ai.azure.com/` y apunta el ejecutor a tu implementación:

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

Códigos de salida: `0` todo aprobado, `1` falló una aserción, `2` error del ejecutor (catálogo incorrecto / token).

## Qué se ha validado

Comprobado el 10 de diciembre de 2026 con un proyecto desechable de Microsoft Foundry y una implementación de `gpt-5.1` .

| Paso | Resultado |
|------|--------|
| `setup_vector_store.py` espera a que se complete la indexación y luego el agente responde preguntas sobre el directorio de empleados | Ejecución en vivo |
| Ejecución local del agente alojado: respuesta fundamentada en el directorio y respuesta de programación | Ejecución en vivo |
| Implementación de código fuente de la opción A, `show`, `doctor`, dos invocaciones en una sesión que recuperan el primer turno | Ejecución en vivo con una compilación anterior de la extensión `azure.ai.agents` extensión (beta.22) y de nuevo con `azd` 1.40.2 y `azure.ai.agents` 1.3.1 |
| Casos de prueba básica en `hosted-agent/tests/smoke-tests.json` contra el agente implementado | La primera ejecución aprobó 6 de 7 porque el agente respondió a una solicitud fuera de tema. Se ajustaron las instrucciones de alcance en `main.py` y la repetición aprobó entonces 7 de 7 en ambas cadenas de herramientas |
| Backend de ChatKit contra el agente implementado: respuesta transmitida en flujo y reproducción de la conversación tras reiniciar | Ejecución en vivo solo con la compilación anterior de la extensión. Se compiló el frontend, pero no se probó mediante un navegador |
| `azd ai agent delete --force` | Ejecución en vivo; se eliminaron el agente y sus versiones |
| Pruebas sin conexión (`hosted-agent` 2, `chatkit-server` 4), compilación del contenedor y `/readiness` sonda | Las pruebas y la compilación del contenedor se completan localmente; `/readiness` devuelve HTTP 200 y se supera la comprobación de estado de Docker. Están configuradas como comprobaciones de CI para solicitudes de incorporación de cambios; el flujo de trabajo reescrito aún no se ha ejecutado en GitHub |

**No ejecutado:** Opción B (`deploy.py` subir a tu propio registro y registrar la imagen), el
trabajo manual de prueba de humo de GitHub Actions y la compilación del contenedor de CI alojada en GitHub.

## Solución de problemas

### El agente no responde
- Comprueba que el agente alojado esté implementado y en ejecución en Microsoft Foundry
- Comprueba que `HOSTED_AGENT_NAME` coincida con tu implementación y que haya una versión **activa**

### Errores del almacén vectorial
- Asegúrate de que `VECTOR_STORE_ID` esté configurado correctamente
- Comprueba que el almacén vectorial contenga los datos de los empleados

### Errores de autenticación
- Ejecuta `az login` para actualizar las credenciales
- Asegúrate de tener acceso al proyecto de Microsoft Foundry

## Recursos

- [Agentes alojados de Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Ejemplos autohospedados de OpenAI ChatKit](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [Acción de GitHub AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
- [Prueba de humo de agentes de Microsoft Foundry con GitHub Actions (artículo del blog)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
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

Para un **agente de pruebas dedicado**, ejecuta `azd ai agent show --output json` en la copia inicializada
y confirma el nombre antes de ejecutar `azd ai agent delete --force`. Esto elimina **todas las versiones**
y termina las sesiones del agente. Elimina las conversaciones de prueba y el
almacén vectorial **del directorio de empleados y su archivo de origen cargado por separado** solo si los creaste para este ejercicio.
Elimina las imágenes que hayas creado. Elimina un grupo de recursos del laboratorio dedicado
solo después de confirmar que no contiene proyectos, modelos ni datos compartidos. Detén los
servidores locales y elimina `chatkit-server/chatkit_onboarding.db` si ya no necesitas su transcripción.

Tu agente se ejecuta en una infraestructura administrada por Microsoft. Para llevarlo a producción empresarial —
controlando dónde se almacenan sus datos (soberanía de datos, redes privadas y tu propio Azure
Cosmos DB / Storage / AI Search) y gobernanza de sus herramientas—, continúa con
**[Lección 5: Agentes alojados en producción](../lesson-5-hosted-agents-production/README.md)**, que
explica la diferencia crucial entre **Hosted Agents** y **Capability Hosts**.

Una vez implementado el agente, también puedes [ejecutarlo según una programación con rutinas](../lesson-10-routines/README.md)
(versión preliminar) y [supervisarlo en producción](../lesson-12-production-monitoring/README.md).
Para controlar los cambios con pruebas de humo y evaluaciones y, luego, promover una versión probada, consulta
[Lección 13: CI/CD para agentes](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Descargo de responsabilidad**:
Este documento ha sido traducido utilizando el servicio de traducción automática [Co-op Translator](https://github.com/Azure/co-op-translator). Aunque nos esforzamos por la precisión, tenga en cuenta que las traducciones automatizadas pueden contener errores o inexactitudes. El documento original en su idioma nativo debe considerarse la fuente autorizada. Para información crítica, se recomienda una traducción profesional humana. No somos responsables de cualquier malentendido o interpretación errónea que surja del uso de esta traducción.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->