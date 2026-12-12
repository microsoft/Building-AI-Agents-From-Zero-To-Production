# Lección 6: Microsoft Toolbox — herramientas gobernadas para agentes

Por [Lección 5](../lesson-5-hosted-agents-production/README.md) se ejecuta su agente alojado en
producción con la configuración de almacenamiento y gobernanza que necesita su organización. Pero recuerde el
agente de la Lección 4: todas las herramientas estaban **codificadas de forma rígida** en `main.py` — la URL de Microsoft Learn MCP, el
almacén vectorial de búsqueda de archivos, etc. Eso funciona para un agente. Pero **no** se escala a una
organización con decenas de agentes y equipos.

En esta lección se presenta **Microsoft Toolbox**: la forma en que Foundry permite definir un conjunto seleccionado de
herramientas **una vez**, administrarlas **de forma centralizada**, y ponerlas a disposición de cualquier agente a través de un **único
punto de conexión gobernado**. El [servicio Toolbox está disponible con carácter general](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-july-august-2026/);
las herramientas individuales y las integraciones de cliente pueden tener un estado de lanzamiento distinto.

## Objetivos de aprendizaje

Al final de esta lección, podrá:

- Explicar el problema de la proliferación de herramientas que resuelve Toolbox.
- Describir cómo crear, detectar, consumir y gobernar herramientas de Toolbox.
- **Crear** una versión de Toolbox con el SDK de Foundry.
- **Consumir** un Toolbox desde un agente local de Microsoft Agent Framework mediante un único punto de conexión MCP.
- Usar **el control de versiones** para implementar cambios en las herramientas sin modificar ni volver a implementar el código del agente.
- Aplicar **la gobernanza**: RBAC, la inyección de credenciales y las políticas de protección (RAI) .

---

## Requisitos previos

1. Haber completado [la Lección 4](../lesson-4-agentdeployment/README.md) y, preferiblemente,
   [la Lección 5](../lesson-5-hosted-agents-production/README.md).
2. Un proyecto de **Microsoft Foundry** con permiso para crear y administrar recursos de Toolbox.
3. **La CLI de Azure** autenticada: `az login`. El ejemplo solicita tokens
   `https://ai.azure.com/.default` con su identidad de desarrollador.
4. **Python 3.12+** con las dependencias del curso instaladas (`python -m pip install -r requirements.txt`
   desde la raíz del repositorio).
5. Una implementación de modelo (por ejemplo `gpt-5.1`). En la raíz `.env`, configure `FOUNDRY_PROJECT_ENDPOINT`
   con el punto de conexión de su proyecto y `FOUNDRY_MODEL` con el **nombre de la implementación**.

---

## 1. El problema: la proliferación de herramientas

Un solo agente puede depender de muchas herramientas —API REST, servidores MCP, conectores y flujos—, cada una
con su propio modelo de autenticación y equipo responsable. A medida que se amplía el uso en una organización:

- Los equipos **vuelven a implementar las mismas herramientas** por separado.
- **Las credenciales se duplican** entre agentes y repositorios.
- **La gobernanza se vuelve inconsistente** — cada agente aplica la (política por su cuenta o la) olvida.
- Hay **poca visibilidad** sobre qué herramientas existen o quién las utiliza.

El desarrollo se estanca, no porque los modelos no sean capaces, sino porque **la integración de herramientas se convierte en
el cuello de botella**.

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

Las empresas ya cuentan con la infraestructura: puertas de enlace, almacenes de credenciales, políticas y observabilidad.
Lo que faltaba era una experiencia de desarrollo que la reuniera en algo **reutilizable,
fácil de detectar y gobernado de forma predeterminada**. Eso es Toolbox.

---

## 2. Qué es un Toolbox

Un **Toolbox** es un **recurso administrado de Foundry**. Se define un conjunto seleccionado de herramientas una vez, se administran
de forma centralizada en Foundry y se ponen a disposición a través de **un único punto de conexión compatible con MCP** que cualquier
agente puede consumir. En tiempo de ejecución, la plataforma se encarga de **inyectar credenciales, actualizar tokens y aplicar
las políticas empresariales**.

Como un Toolbox es un recurso administrado, puede agregar, quitar o volver a configurar herramientas **sin
cambiar el código del agente** — el agente siempre se conecta al mismo punto de conexión.

La [descripción general de Toolbox](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/toolbox-overview)
presenta cuatro formas de trabajar con herramientas:

| Pilar | Qué permite |
|--------|-----------------|
| **Crear** | Seleccionar herramientas, configurar sus conexiones y publicar una versión. |
| **Detectar** | Usar la búsqueda de herramientas para encontrar las pertinentes sin enumerar todas las definiciones en cada solicitud al modelo. |
| **Consumir** | Conectar un agente a un único punto de conexión compatible con MCP para detectar y llamar herramientas. |
| **Gobernar** | Administrar el acceso, las políticas y la promoción de versiones de forma centralizada. |

La superficie de consumo es **abierta:**: cualquier entorno de ejecución o cliente compatible con MCP puede usar un Toolbox, como
Microsoft Agent Framework, LangGraph, GitHub Copilot, Claude Code, Microsoft Copilot Studio o
código personalizado.

Los Toolboxes se comparten entre tipos de agentes; no están reservados para los agentes alojados.
Un agente de indicaciones que usa el entorno de Microsoft Copilot **(en versión preliminar)** puede llamar a un Toolbox, pero su propia
identidad de instancia necesita el rol **Foundry User** en el proyecto, independientemente del rol de usuario que tenga.
Asigne ese rol solo después de que exista el agente; consulte los
[requisitos previos de identidad del entorno](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness#prerequisites).

### Tipos de herramientas que puede contener un Toolbox

Búsqueda web · MCP · Azure AI Search · Intérprete de código · Búsqueda de archivos · OpenAPI · **Agente a agente
(A2A)** · Fabric IQ · Búsqueda de herramientas · Work IQ · Automatización del explorador · Referencias a aptitudes (en versión preliminar), además de una
**protección (RAI) aplicada en la capa de Toolbox.** política

> **Consejo:** Use nombres distintivos y descripciones claras para que el modelo pueda distinguir herramientas similares.
> Consulte la [guía de Toolbox](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/toolbox)
> para conocer la compatibilidad por herramienta, región, modelo y cliente.

---

## 3. Crear un Toolbox

Con el paquete del curso `azure-ai-projects` , use `project.toolboxes.create_version` y una clase de herramienta específica de Toolbox. El siguiente ejemplo publica una versión que contiene la búsqueda de documentación de
Microsoft Learn, de solo lectura.
Al ejecutarlo, se escribe en el proyecto de Foundry. **Si ya**. tiene un Toolbox, omita este paso y use su punto de conexión de consumidor.
El servidor MCP público de Learn no necesita credenciales para el servicio posterior. Para un servidor protegido,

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

configure una conexión de Foundry
y haga referencia a ella **; no incluya una clave de API** en el agente. También puede administrar Toolboxes mediante la API REST, `project_connection_id`, o Foundry Toolkit.
4. Consumir un Toolbox desde el agente `azd`Un Toolbox expone un

---

## punto de conexión MCP

Hay dos patrones: **Rol**. Punto de conexión

| Cuándo usarlo | Consumidor de Toolbox | Conectar agentes. Siempre sirve la |
|------|----------|-------------|
| **versión predeterminada** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | Desarrollador de Toolbox **Probar una versión específica antes de promocionarla.**. |
| **Conecte los agentes al punto de conexión de** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | consumidor |

> **Como siempre sirve la versión predeterminada, puede *promocionar nuevas versiones* sin cambiar el código del agente ni volver a implementarlo.** Conecte el agente local
> usa **, proporcionado por el paquete**.

### de versión preliminar.

[`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py) A diferencia de una herramienta MCP alojada e invocada por el servicio de modelo, `FoundryToolbox`este adaptador se ejecuta en el proceso del agente. Autentica
tanto `agent-framework-foundry-hosting` la detección de herramientas como las llamadas a ellas
y convierte las opciones de aprobación por herramienta de Toolbox en solicitudes de aprobación de Agent Framework. **Configure estas variables en la raíz** . Use el punto de conexión HTTPS de confianza de su propio Toolbox:
el adaptador envía un token de portador de Foundry a esa URL.

```python
from agent_framework.foundry import FoundryChatClient, FoundryToolbox

# In the sample, `credential` is your AzureCliCredential and `endpoint` is TOOLBOX_ENDPOINT.
toolbox = FoundryToolbox(credential, url=endpoint)
agent = FoundryChatClient(credential=credential).as_agent(name="ToolboxAgent", tools=[toolbox])
```

Verifique primero `.env`Use un cliente MCP autenticado con el punto de conexión
específico de la versión y

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
FOUNDRY_MODEL=gpt-5.1
```

> **para inspeccionar los nombres de las herramientas. Enumerarlas confirma que se detectan, pero no que se pueda acceder al servicio posterior: pruebe una llamada a una herramienta.** de solo lectura antes de promocionar la versión. **Ejecutar el ejemplo de consumo** Desde la raíz del repositorio:
> `tools/list` Abra la URL local de DevUI que se muestra para el puerto
> Si se le solicita, use el token de DevUI que aparece en

### el terminal; solo sirve para esta sesión local. Para el ejemplo anterior, solicite: «Busca en Microsoft

Learn los requisitos previos para un Toolbox de Foundry». Revise el nombre y los argumentos de la herramienta antes de

```bash
python lesson-6-toolbox/toolbox_agent.py
```

aprobar la búsqueda. Si la detección o la llamada devuelve **8096**. o
, compruebe qué identidad accede al Toolbox y, por separado, qué conexión accede a su servicio posterior.
Para comprobar la configuración del ejemplo
sin Azure, `401` ejecute `403`. Usa un servidor MCP de loopback y un token sintético, no un proyecto de Foundry.
5. Control de versiones: implementar cambios en las herramientas de forma segura

El control de versiones de Toolbox le permite controlar explícitamente cuándo surten efecto los cambios: **Crear**, una nueva versión de Toolbox con el conjunto de herramientas actualizado. `python -m unittest discover -s tests -p test_toolbox_a2a.py`.
Probarla

---

## con el punto de conexión de

desarrollador

1. **específico de la versión.** Promocionarla
2. **a** cuando esté listo. (Todos los agentes que apuntan al punto de conexión de) consumidor
3. **obtienen automáticamente la versión promocionada:** sin `default_version` cambios en el código ni una nueva implementación

La primera versión que cree se promociona automáticamente como predeterminada. **Esto equivale, en el gobierno de herramientas, a una implementación azul** y verde: valida un cambio de forma aislada, **y luego cambia la versión predeterminada para todos los consumidores a la vez.
6. Gobernanza: cómo mejora Toolbox el control**. (Toolbox está)

gobernado de forma predeterminada/Estas son las medidas de gobernanza que debe conocer:
RBAC

---

## Asigne el rol

Foundry User **en el proyecto del Toolbox al**. desarrollador

- **que.** administra las versiones y, en los flujos OAuth, a cada **usuario final** cuya identidad se suplanta. **Los agentes de indicaciones también necesitan esta asignación en su propia identidad de instancia. En el caso de los agentes alojados,** verifique la identidad que realiza la llamada y los requisitos de autenticación de la conexión, en lugar de suponer que
  los permisos de desarrollador se transfieren al entorno de ejecución. **Credenciales centralizadas** Las credenciales de las herramientas se almacenan en las
  conexiones
  de Foundry, no en el código del agente
  ni en los archivos. La plataforma las inyecta y actualiza los tokens en tiempo de ejecución.
- **Protecciones.** Adjunte una política de IA responsable con nombre a una versión de Toolbox mediante **la política RAI**, . Se ejecuta en la
  capa de Toolbox `.env` de forma independiente de cualquier filtro de contenido a nivel de modelo y examina las entradas y salidas de las herramientas.
- **La aprobación MCP (informa de la política por herramienta. El punto de conexión de Toolbox).** no
  `policies.rai_config.rai_policy_name`bloquea **las llamadas**, : el
  entorno de ejecución del agente
- **debe detenerse y esperar.** `tools/list` la decisión del usuario antes de cada llamada. No invalide la política de metadatos del adaptador con una opción general de «no requerir nunca». Consulte **Exigir la aprobación de herramientas**
  Redes privadas `tools/call` Toolbox admite configuraciones de red virtual para las empresas que `require_approval="always"`mantienen el tráfico dentro de su red. **Visibilidad** Como las herramientas se catalogan de forma centralizada, por fin se obtiene un inventario de lo que
  existe y quién lo consume.
  Ejercicios prácticos [Refactorizar la Lección 4](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/use-toolbox-hosted-agent#enforce-tool-approval).
- **El agente de la Lección 4 codifica de forma rígida la herramienta MCP de Microsoft Learn. Esboce cómo.** trasladaría esa herramienta a un
  Toolbox y redirigiría
- **al punto de conexión de consumidor de Toolbox. ¿Qué cambiaría en.** ? ¿Qué dejaría de estar ahí?
  Diseñar una actualización de versión

---

## Debe agregar una herramienta de búsqueda web a un Toolbox en producción usado por cinco

1. **agentes. Describa la secuencia de creación → prueba → promoción y explique por qué no es necesario volver a implementar ninguno de los cinco agentes..** Elegir las identidades de autenticación
   Para un agente alojado que llama a una herramienta MCP basada en OAuth a través de un `agent-tools` Toolbox, enumere qué identidades necesitan el rol `main.py` Foundry User
   y por qué. `main.py`Ubicación de las protecciones
2. **Explique la diferencia entre un filtro de contenido a nivel de modelo y una.** protección de Toolbox, y dé un ejemplo de una situación en la que se necesite específicamente la protección de Toolbox.
   Relacionado: aptitudes
   Un Toolbox comparte
3. **herramientas.** cosas que un agente puede invocar
   . Una **aptitud** comparte
4. **instrucciones.** un paquete versionado de conocimientos que sigue un agente
   La Lección 14

---

## en versión preliminar

compara ambas opciones y muestra cómo crear y versionar una aptitud. **Recursos** (Crear, probar e implementar un Toolbox en Foundry)Catálogo de herramientas — Foundry Agent Service **Microsoft Agent Framework — proveedor de Microsoft Foundry** herramientas **Descripción general de las protecciones** (Introducción a Foundry en VS Code). [Foundry Toolkit](../lesson-14-memory-and-skills/README.md) (Model Context Protocol) Descripción general de Foundry Agent Service

---

## Agentes de indicaciones en Foundry Agent Service

- [Usar el entorno de Microsoft Copilot con agentes de indicaciones](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [en versión preliminar](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Anuncio del entorno de Microsoft Copilot y resiliencia de agentes alojados (Agentes basados en el entorno de Microsoft Copilot en Copilot Studio)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [al punto de conexión de consumidor](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [el agente (el consumidor)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [de Toolbox](https://modelcontextprotocol.io/)
- [y](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [el agente](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [el agente (a la versión específica)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [y](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [del repositorio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Comparar los agentes declarativos y de motor personalizado para Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integración de Microsoft Agent Framework con Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)

---

**Anterior:** [Lección 5 — Agentes alojados en producción](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **Siguiente:** [Lección 7 — Multagente y A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Descargo de responsabilidad**:
Este documento ha sido traducido utilizando el servicio de traducción automática [Co-op Translator](https://github.com/Azure/co-op-translator). Aunque nos esforzamos por la precisión, tenga en cuenta que las traducciones automatizadas pueden contener errores o inexactitudes. El documento original en su idioma nativo debe considerarse la fuente autorizada. Para información crítica, se recomienda una traducción profesional humana. No somos responsables de cualquier malentendido o interpretación errónea que surja del uso de esta traducción.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->