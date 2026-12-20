# Lección 6: Microsoft Toolbox — herramientas gobernadas para agentes

Por [Lección 5](../lesson-5-hosted-agents-production/README.md) tu agente hospedado se ejecuta en
producción con el almacenamiento y la postura de gobernanza que necesita tu organización. Pero recuerda el
agente de la Lección 4: todas las herramientas estaban **codificadas de forma fija** en `main.py` — la URL MCP de Microsoft Learn, el
almacén vectorial de búsqueda de archivos, etc. Eso funciona para un agente. Pero no **se** escala a una
organización con decenas de agentes y equipos.

En esta lección se presenta **Microsoft Toolbox**: la forma en que Foundry permite definir un conjunto seleccionado de
herramientas **una vez**, gestionarlas **de forma centralizada**, y exponerlas a cualquier agente a través de un **único,
punto de conexión gobernado**. El [servicio Toolbox está disponible con carácter general](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-july-august-2026/);
las herramientas individuales y las integraciones de cliente pueden tener un estado de lanzamiento diferente.

## Objetivos de aprendizaje

Al final de esta lección, podrás:

- Explicar el problema de la proliferación de herramientas que resuelve Toolbox.
- Describir cómo crear, descubrir, usar y gobernar herramientas de toolbox.
- **Crear** una versión de toolbox con Foundry SDK.
- **Usar** una toolbox desde un agente local de Microsoft Agent Framework mediante un único punto de conexión MCP.
- Utilizar **el control de versiones** para implementar cambios en las herramientas sin modificar el código del agente ni volver a implementarlo.
- Aplicar **la gobernanza**: RBAC, inyección de credenciales y políticas de protección (RAI) .

---

## Requisitos previos

1. Haber completado [Lección 4](../lesson-4-agentdeployment/README.md) e, idealmente,
   [Lección 5](../lesson-5-hosted-agents-production/README.md).
2. Un proyecto de **Microsoft Foundry** con permiso para crear y administrar recursos de toolbox.
3. **Azure CLI** autenticada: `az login`. El ejemplo solicita tokens para
   `https://ai.azure.com/.default` usando tu identidad de desarrollador.
4. **Python 3.12+** con las dependencias del curso instaladas (`python -m pip install -r requirements.txt`
   desde la raíz del repositorio).
5. Una implementación de modelo (por ejemplo `gpt-5.1`). En la raíz `.env`, establece `FOUNDRY_PROJECT_ENDPOINT`
   en el punto de conexión de tu proyecto y `FOUNDRY_MODEL` en el **nombre de la implementación**.

---

## 1. El problema: proliferación de herramientas

Un solo agente puede depender de muchas herramientas —API REST, servidores MCP, conectores y flujos—, cada una
con su propio modelo de autenticación y equipo responsable. Al escalar en una organización:

- Los equipos **vuelven a implementar las mismas herramientas** de forma independiente.
- **Las credenciales se duplican** entre agentes y repositorios.
- **La gobernanza se vuelve incoherente** —cada agente aplica (o pasa por alto) la política por su cuenta.
- Hay **poca visibilidad** sobre qué herramientas existen o quién las usa.

Los desarrolladores se estancan, no porque los modelos no sean capaces, sino porque **la integración de herramientas se convierte
en el cuello de botella**.

```mermaid
flowchart LR
    subgraph BEFORE["❌ Without Toolbox"]
        A1[Agent A] --> W1[Web API + creds]
        A1 --> M1[MCP server + creds]
        A2[Agent B] --> W2[Web API + creds again]
        A2 --> S1[AI Search + creds]
        A3[Agent C] --> M2[MCP server + creds again]
    end

    subgraph AFTER["✅ With Toolbox"]
        B1[Agent A] --> TB
        B2[Agent B] --> TB
        B3[Agent C] --> TB
        TB["Toolbox<br/>(single MCP endpoint)"] --> T1[Web Search]
        TB --> T2[MCP server]
        TB --> T3[Azure AI Search]
        TB -.governed by default.-> G[(Credentials · Policy · Observability)]
    end
```

Las empresas ya cuentan con la infraestructura: puertas de enlace, bóvedas de credenciales, políticas y observabilidad.
Lo que faltaba era una experiencia de desarrollo que la empaquetara en algo **reutilizable,
fácil de descubrir y gobernado de forma predeterminada**. Eso es Toolbox.

---

## 2. Qué es una Toolbox

Una **Toolbox** es un **recurso administrado de Foundry**. Defines un conjunto seleccionado de herramientas una vez y las administras
de forma centralizada en Foundry, y las expones a través de **un único punto de conexión compatible con MCP** que cualquier
agente puede usar. En tiempo de ejecución, la plataforma gestiona **la inyección de credenciales, la actualización de tokens y
la aplicación de las políticas empresariales**.

Como una toolbox es un recurso administrado, puedes agregar, quitar o reconfigurar herramientas **sin
cambiar el código del agente** —el agente siempre se conecta al mismo punto de conexión.

La [descripción general de Toolbox](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/toolbox-overview)
describe cuatro formas de trabajar con herramientas:

| Pilar | Qué permite |
|--------|-----------------|
| **Crear** | Seleccionar herramientas, configurar sus conexiones y publicar una versión. |
| **Descubrir** | Usar la búsqueda de herramientas para encontrar las pertinentes sin enumerar cada definición en cada solicitud al modelo. |
| **Usar** | Conectar un agente a un único punto de conexión compatible con MCP para descubrir y llamar herramientas. |
| **Gobernar** | Administrar el acceso, las políticas y la promoción de versiones de forma centralizada. |

La superficie de consumo es **abierta**: cualquier entorno de ejecución o cliente compatible con MCP puede usar una toolbox:
Microsoft Agent Framework, LangGraph, GitHub Copilot, Claude Code, Microsoft Copilot Studio o
código personalizado.

Las toolboxes se comparten entre tipos de agentes; no están reservadas a agentes hospedados.
Un agente de indicaciones que usa el arnés Microsoft Copilot **((versión preliminar))** puede llamar a una toolbox, pero su propia
identidad de instancia necesita el rol **Foundry User** en el proyecto, por separado de tu rol de usuario.
Asigna ese rol solo después de que exista el agente; consulta los
[requisitos previos de identidad del arnés](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness#prerequisites).

### Tipos de herramientas que puede contener una toolbox

Búsqueda web · MCP · Azure AI Search · Code Interpreter · File Search · OpenAPI · **Agente a agente
(A2A)** · Fabric IQ · Tool Search · Work IQ · Automatización del navegador · Referencias de aptitudes (versión preliminar), además de una
**barrera de protección (RAI) política** aplicada en la capa de toolbox.

> **Consejo:** Usa nombres distintivos y descripciones claras para que el modelo pueda diferenciar herramientas similares.
> Consulta la [guía de toolbox](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/toolbox)
> para ver la compatibilidad por herramienta, región, modelo y cliente.

---

## 3. Crear una toolbox

Con el `azure-ai-projects` paquete del curso, usa `project.toolboxes.create_version` y una
clase de herramienta específica para toolbox. El siguiente ejemplo publica una versión que contiene la búsqueda de documentación de
Microsoft Learn, de solo lectura. **Al ejecutarlo, se escribe en el proyecto de Foundry**. Si ya
tienes una toolbox, omite este paso y usa su punto de conexión de consumidor.

```python
import os

from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import MCPToolboxTool
from azure.identity import AzureCliCredential
from dotenv import load_dotenv

load_dotenv()
with AzureCliCredential() as credential, AIProjectClient(
    endpoint=os.environ["FOUNDRY_PROJECT_ENDPOINT"], credential=credential
) as project:
    version = project.toolboxes.create_version(
        name="agent-tools",
        tools=[
            MCPToolboxTool(
                server_label="learn",
                server_url="https://learn.microsoft.com/api/mcp",
                allowed_tools=["microsoft_docs_search"],
                require_approval="always",
            )
        ],
    )
    print(version.name, version.version)
```

El servidor MCP público de Learn no necesita credenciales para el servicio posterior. Para un servidor protegido,
configura una conexión de Foundry **y haz referencia a ella mediante** ; no incluyas una clave de API `project_connection_id`en el agente. También puedes administrar toolboxes con la API REST,
, o Foundry Toolkit. `azd`.

---

## 4. Usar una toolbox desde el agente

Una toolbox expone un **punto de conexión MCP**. Hay dos patrones:

| Rol | Punto de conexión | Cuándo usarlo |
|------|----------|-------------|
| **Consumidor de toolbox** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | Conectar agentes. Siempre sirve la **versión predeterminada**. |
| **Desarrollador de toolbox** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | Probar una versión específica antes de promoverla. |

> **Conecta agentes al punto de conexión de *consumidor* ..** Como siempre sirve la versión predeterminada, puedes
> promover nuevas versiones **sin cambiar el código del agente ni volver a implementarlo**.

### Conectar el agente local

[`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py) usa `FoundryToolbox`, proporcionado por el paquete de
versión preliminar `agent-framework-foundry-hosting` . A diferencia de una herramienta MCP hospedada que invoca el servicio del modelo,
este adaptador se ejecuta en el proceso del agente. Autentica **tanto** el descubrimiento de herramientas como las llamadas a ellas
y asigna la configuración de aprobación por herramienta de toolbox a las solicitudes de aprobación de Agent Framework.

```python
from agent_framework.foundry import FoundryChatClient, FoundryToolbox

# In the sample, `credential` is your AzureCliCredential and `endpoint` is TOOLBOX_ENDPOINT.
toolbox = FoundryToolbox(credential, url=endpoint)
agent = FoundryChatClient(credential=credential).as_agent(name="ToolboxAgent", tools=[toolbox])
```

Establece estas variables en la raíz del `.env`. Usa el punto de conexión HTTPS de confianza de tu propia toolbox:
el adaptador envía un token de portador de Foundry a esa URL.

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
FOUNDRY_MODEL=gpt-5.1
```

> **Verifica primero.** Usa un cliente MCP autenticado con el **punto de conexión específico de la versión** y
> `tools/list` para inspeccionar los nombres de las herramientas. La enumeración demuestra el descubrimiento, no el acceso al servicio posterior: prueba una
> llamada a una herramienta de solo lectura antes de promover la versión.

### Ejecuta el ejemplo de consumo

Desde la raíz del repositorio:

```bash
python lesson-6-toolbox/toolbox_agent.py
```

Abre la URL de DevUI local que se muestra para el puerto **8096**. Si se te solicita, usa el token de DevUI que aparece en
tu terminal; es solo para esta sesión local. Para el ejemplo anterior, pide «Busca en Microsoft
Learn los requisitos previos de una toolbox de Foundry». Revisa el nombre y los argumentos de la herramienta antes de
aprobar la búsqueda. Si el descubrimiento o la llamada devuelve `401` o `403`, comprueba qué identidad
accede a la toolbox y, por separado, qué conexión accede a su servicio posterior.

Para comprobar el cableado del ejemplo **sin Azure**, ejecuta `python -m unittest discover -s tests -p test_toolbox_a2a.py`.
Usa un servidor MCP de loopback y un token sintético, no un proyecto de Foundry.

---

## 5. Control de versiones: implementar cambios en herramientas de forma segura

El control de versiones de Toolbox te permite controlar explícitamente cuándo surten efecto los cambios:

1. **Crea** una nueva versión de toolbox con el conjunto actualizado de herramientas.
2. **Pruébala** con el punto de conexión específico de la versión (de desarrollador) .
3. **Promuévela** a `default_version` cuando esté lista.

Todos los agentes que apunten al punto de conexión de **consumidor** incorporan automáticamente la versión promovida: **sin
cambios en el código ni nueva implementación**. (La primera versión que creas se promueve automáticamente a la predeterminada.)

Es el equivalente en la gobernanza de herramientas a una implementación azul/y verde: validas un cambio de forma aislada,
y luego cambias la versión predeterminada para todos los consumidores a la vez.

---

## 6. Gobernanza: cómo Toolbox mejora el control

Toolbox está **gobernada de forma predeterminada**. Controles de gobernanza que debes conocer:

- **RBAC.** Asigna el rol **Foundry User** en el proyecto de la toolbox al **desarrollador** que
  administra las versiones y, en los flujos OAuth, a cada **usuario final** cuya identidad se suplanta.
  Los agentes de indicaciones también necesitan la asignación en su propia identidad de instancia. Para agentes hospedados,
  verifica la identidad que realiza la llamada y los requisitos de autenticación de la conexión, en lugar de suponer que
  tus permisos de desarrollador se transfieren al entorno de ejecución.
- **Credenciales centralizadas.** Las credenciales de las herramientas se almacenan en las **conexiones**, de Foundry, no en el código del agente
  ni en `.env` archivos. La plataforma las inyecta y actualiza los tokens en tiempo de ejecución.
- **Barreras de protección (Política RAI).** Asocia una política de IA responsable con nombre a una versión de toolbox mediante
  `policies.rai_config.rai_policy_name`. Se ejecuta en la **capa de toolbox**, independientemente de cualquier
  filtro de contenido a nivel de modelo, y examina las entradas y salidas de las herramientas.
- **La aprobación de MCP.** `tools/list` informa sobre la política por herramienta. El punto de conexión de toolbox **no**
  bloquea `tools/call` las llamadas `require_approval="always"`por sí mismo: el **entorno de ejecución del agente** debe detenerse y esperar
  la decisión del usuario antes de cada llamada. No reemplaces la política de metadatos del adaptador por una regla
  general de «no exigir nunca». Consulta [Exigir la aprobación de herramientas](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/use-toolbox-hosted-agent#enforce-tool-approval).
- **Redes privadas.** Toolbox admite configuraciones de red virtual para empresas que
  mantienen el tráfico dentro de su red.
- **Visibilidad.** Como las herramientas se catalogan de forma centralizada, por fin dispones de un inventario de lo que
  existe y quién lo consume.

---

## Ejercicios prácticos

1. **Refactoriza la Lección 4.** El agente de la Lección 4 codifica de forma fija la herramienta MCP de Microsoft Learn. Esboza cómo
   trasladarías esa herramienta a una `agent-tools` toolbox y redirigirías `main.py` al punto de conexión de consumidor de toolbox. ¿Qué cambia en
   ? ¿Qué deja de estar ahí? `main.py`.
2. **Diseña una actualización de versión.** Tienes que agregar una herramienta de Búsqueda web a una toolbox activa usada por cinco
   agentes. Describe la secuencia crear → probar → promover y explica por qué ninguno de los cinco agentes
   necesita volver a implementarse.
3. **Elige las identidades de autenticación.** Para un agente hospedado que llama a una herramienta MCP basada en OAuth a través de una
   toolbox, enumera qué identidades necesitan el rol **Foundry User** y por qué.
4. **Ubicación de la barrera de protección.** Explica la diferencia entre un filtro de contenido a nivel de modelo y una
   barrera de protección de toolbox, y da un ejemplo de una situación en la que se necesita específicamente la barrera de protección de toolbox.

---

## Relacionado: aptitudes

Una toolbox comparte **herramientas** (cosas que un agente puede invocar). Una **aptitud** comparte **instrucciones** (un paquete versionado de conocimientos que sigue un agente). [Lección 14](../lesson-14-memory-and-skills/README.md) (versión preliminar) compara ambos y muestra cómo crear y versionar una aptitud.

---

## Recursos

- [Crear, probar e implementar una toolbox en Foundry](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [Catálogo de herramientas — Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Microsoft Agent Framework — proveedor de Microsoft Foundry (herramientas)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [Información general sobre barreras de protección](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [Introducción a Foundry en VS Code (Foundry Toolkit)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Información general de Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agentes de indicaciones en Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Usar el arnés Microsoft Copilot con agentes de indicaciones (versión preliminar)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Anuncio del arnés Microsoft Copilot y resiliencia de agentes hospedados](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agentes basados en el arnés Microsoft Copilot en Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Comparar agentes declarativos y de motor personalizado para Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integración de Microsoft Agent Framework con Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)

---

**Anterior:** [Lección 5 — Agentes alojados en producción](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **Siguiente:** [Lección 7 — Multiagente y A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Descargo de responsabilidad**:
Este documento ha sido traducido utilizando el servicio de traducción automática [Co-op Translator](https://github.com/Azure/co-op-translator). Aunque nos esforzamos por la precisión, tenga en cuenta que las traducciones automatizadas pueden contener errores o inexactitudes. El documento original en su idioma nativo debe considerarse la fuente autorizada. Para información crítica, se recomienda una traducción profesional humana. No somos responsables de cualquier malentendido o interpretación errónea que surja del uso de esta traducción.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->