# Lección 7: Orquestación multiagente y agente a agente (A2A)

Por [Lección 6](../lesson-6-toolbox/README.md) puedes crear herramientas gobernadas y agentes alojados.
Pero los sistemas reales rara vez usan **un** agente. A medida que crecen, se componen de **muchos** agentes: algunos son tuyos, otros pertenecen a otros equipos y otros se ejecutan en organizaciones completamente distintas. Esta lección trata de
cómo trabajan los agentes
juntos **ya conociste una forma de diseño multiagente en**.

la
[de la lección 2 `agent-orchestration.py`](../lesson-2-agent-development/README.md): el patrón de **transferencia**
en el que un agente de clasificación dirige las solicitudes a especialistas **dentro de un único proceso**. Esta lección va
un nivel más allá: a **Agente a agente (A2A)**, el protocolo abierto para agentes que se ejecutan como servicios de red independientes
**en red** y se comunican entre sí a través de límites de procesos, equipos y organizaciones.

## Objetivos de aprendizaje

Al final de esta lección podrás:

- Explicar la diferencia entre **orquestación en proceso** (transferencia/flujos de trabajo) y
  **Agente a agente (A2A)** comunicación, y elegir la opción adecuada.
- Describir los componentes básicos de A2A: **tarjeta de agente**, **aptitudes**, **tareas**, y **detección**.
- **Exponer** un agente de Microsoft Agent Framework como servicio A2A con `A2AExecutor`.
- **Consumir** un agente remoto como par de red con `A2AAgent`.
- Aplicar a A2A consideraciones empresariales sobre: **seguridad, identidad, gobernanza, observabilidad y costo**.

---

## Requisitos previos

1. Haber completado [Lección 2](../lesson-2-agent-development/README.md) (desarrollo y orquestación de agentes).
2. Para el **servidor**, un **proyecto de Microsoft Foundry** con una implementación de `gpt-5-codex` , y
   **Azure CLI** autenticado con `az login`. El cliente local no necesita credenciales de Azure.
3. **Python 3.12+** con las dependencias del curso instaladas (`python -m pip install -r requirements.txt`
   desde la raíz del repositorio). El `agent-framework-a2a` **adaptador** está en versión preliminar; el ejemplo usa
   el SDK de A2A para Python 1.x con su complemento `http-server` y Uvicorn para servir HTTP.
4. Establece `FOUNDRY_PROJECT_ENDPOINT` en la raíz `.env`. Si tu implementación de codificación tiene un nombre personalizado, establece
   con ese nombre; el valor predeterminado es `FOUNDRY_CODING_MODEL` . `gpt-5-codex`.

---

## 1. Dos formas de colaboración entre agentes

No hay un único patrón «multiagente». Elige el que se ajuste a tu **límite**:

| Patrón | Dónde se ejecutan los agentes | Cómo se conectan | Usar cuando |
|---------|------------------|------------------|----------|
| **Flujo de transferencia / de trabajo** (Lección 2) | Un proceso, una base de código | Grafo en memoria (`HandoffBuilder`, `WorkflowBuilder`) | Eres dueño de todos los agentes y los implementas juntos. |
| **Agente a agente (A2A)** (esta lección) | Servicios separados, ciclos de vida separados | Protocolo **A2A abierto** por HTTP, detectados mediante **tarjetas de agente** | Los agentes pertenecen a distintos equipos/u organizaciones, se escalan de forma independiente o están escritos con distintos marcos de trabajo. |

La transferencia trata del **enrutamiento dentro de una aplicación**. A2A trata de **componer agentes como
servicios independientes** — el equivalente para agentes de pasar de llamadas a funciones a microservicios.

La orquestación multiagente personalizada y los pares A2A en red que creas aquí encajan en la ruta de
**agente alojado** en Foundry; los agentes de motor personalizado de Microsoft 365 Copilot **de motor personalizado** también admiten
escenarios de agente a agente.
El entorno de ejecución de Microsoft Copilot **(en versión preliminar)** en Foundry puede delegar en subagentes integrados, pero
ese no es el mismo límite que el de los pares A2A en red implementados de forma independiente.
La herramienta [A2A administrada](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
de Foundry es una forma distinta de **invocar** agentes remotos: `a2a` para el protocolo 1.0 está disponible de forma general;
`a2a_preview` para el protocolo 0.3 sigue en versión preliminar. Aquí ejecutas tú mismo el **servidor y el cliente**;
ninguno de los dos se implementa mediante el ejemplo.

```mermaid
flowchart LR
    subgraph INPROC["In-process orchestration (Lesson 2)"]
        T[Triage] --> E[Employee Search]
        T --> L[Learning]
        L --> C[Coding]
    end

    subgraph A2A["Agent-to-Agent (this lesson)"]
        O[Orchestrator Agent] -->|A2A protocol| S1[Coding Assistant<br/>Team A · own URL]
        O -->|A2A protocol| S2[HR Agent<br/>Team B · own URL]
        O -->|A2A protocol| S3[Partner Agent<br/>another org]
        S1 -.publishes.-> AC[(Agent Card)]
    end
```

> **Se componen.** Un orquestador que crees con `HandoffBuilder` puede tener **agentes A2A remotos**
> como participantes: enrutamiento en proceso hacia servicios que pueden ejecutarse en cualquier lugar.

---

## 2. Los componentes básicos de A2A

A2A es un **protocolo abierto** (que no es específico de Microsoft), por lo que Microsoft
Agent Framework, LangGraph, código personalizado u otra plataforma empresarial pueden consumir un agente A2A. Hay cuatro conceptos importantes:

- **Tarjeta de agente** : un pequeño documento JSON, publicado en
  `/.well-known/agent-card.json`, que anuncia el **nombre, la descripción, la URL, la versión,
  las aptitudes y las capacidades del agente**. Así es como un cliente **descubre** lo que puede hacer un agente remoto.
- **Aptitudes** : lo que el agente declara que puede hacer (`id`, `name`, `description`, `tags`,
  `examples`). Los clientes (y los modelos) las usan para decidir si invocarlo.
- **Tareas** : un servicio puede devolver un mensaje directamente o hacer seguimiento de una solicitud como una **tarea** (enviada →
  en curso → completada/fallida). Este servidor hace seguimiento de las tareas en memoria y publica el
  texto transmitido como un **artefacto**: , que es el resultado que el cliente lee de la tarea completada.
- **Detección** : si solo recibe una URL, el cliente obtiene la tarjeta del agente y sabe cómo invocarlo.

---

## 3. Exponer un agente como servicio A2A — `a2a_server.py`

El lado de **creación/y servicio** envuelve el asistente de codificación con `A2AExecutor`. En
[`a2a_server.py`](../../../lesson-7-multi-agent-a2a/a2a_server.py), `create_app(agent, url)` se hacen dos cosas. Primero, la tarjeta del agente
declara `AgentInterface(url=url, protocol_binding="JSONRPC", protocol_version="1.0")`: el cliente
averigua tanto dónde enviar un mensaje como la forma de codificarlo. Segundo, el servidor monta dos rutas:

```python
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.routes import create_agent_card_routes, create_jsonrpc_routes
from a2a.server.tasks import InMemoryTaskStore
from starlette.applications import Starlette

# `agent`, `card`, and `FoundryTextExecutor` come from the server sample.
handler = DefaultRequestHandler(
    agent_executor=FoundryTextExecutor(agent, stream=True),
    task_store=InMemoryTaskStore(),
    agent_card=card,
)
app = Starlette(routes=[*create_agent_card_routes(card), *create_jsonrpc_routes(handler, "/")])
```

Observa que el código del agente permanece **sin cambios** — `A2AExecutor` adapta tu agente existente al protocolo.
El `FoundryTextExecutor` del ejemplo conserva un detalle del flujo de Responses: la instantánea de
texto final **sustituye** los fragmentos transmitidos en lugar de añadir la respuesta una segunda vez.
La tarjeta del agente es lo que lo hace **detectable** para cualquier cliente A2A.

---

## 4. Consumir un agente remoto — `a2a_client.py`

El lado de **consumo** se conecta a un agente remoto **mediante una URL**, , obtiene su tarjeta de agente y lo invoca
igual que a un agente local. Consulta [`a2a_client.py`](../../../lesson-7-multi-agent-a2a/a2a_client.py):

```python
import httpx
from a2a.client import A2ACardResolver
from agent_framework.a2a import A2AAgent

async with httpx.AsyncClient(timeout=60) as http:
    card = await A2ACardResolver(http, url).get_agent_card()
    async with A2AAgent(agent_card=card, http_client=http) as remote_agent:
        result = await remote_agent.run("Write a Python function that reverses a string.")
        print(result.text)
```

Aquí `url` está la URL base del servidor de confianza. Pasar solo `url` a `A2AAgent` construiría
una tarjeta mínima en lugar de obtener la tarjeta publicada.

Ese es el objetivo de A2A: desde el punto de vista de quien lo invoca, un agente remoto se comporta como cualquier otro
`agent_framework` agente, así que puedes incorporarlo a un flujo de trabajo o transferirle una solicitud, aunque se ejecute
en otro proceso, en otra máquina y pertenezca a otro equipo.

### Ejecución integral

Ejecuta estos comandos desde la **raíz del repositorio**, usando el entorno del curso en ambos terminales.

```bash
# Terminal 1 — leave the server running
python lesson-7-multi-agent-a2a/a2a_server.py

# Terminal 2 — discover and call it
python lesson-7-multi-agent-a2a/a2a_client.py "Write a Python function that reverses a string."
```

Verás llegar la respuesta del asistente de codificación mediante el protocolo A2A. Abre
`http://localhost:9000/.well-known/agent-card.json` en un navegador para ver la tarjeta de agente publicada.
Si el puerto 9000 está ocupado, cambia ambos valores `A2A_PORT` y `A2A_SERVER_URL` en `.env`. Mantén `A2A_HOST`
en la interfaz de bucle local: la demostración no tiene **autenticación**. . Detén el servidor con Ctrl+C.

**Sin Azure:** ejecuta `python -m unittest discover -s tests -p test_toolbox_a2a.py`. La prueba de A2A
inicia un servidor en un puerto disponible de la interfaz de bucle local, detecta la tarjeta de agente y envía una solicitud
JSON-RPC real mediante `A2AAgent`. Solo el agente respaldado por el modelo se sustituye por uno determinista.

---

## 5. Consideraciones empresariales

Convertir agentes en servicios de red introduce las mismas consideraciones que cualquier sistema distribuido,
además de algunas específicas de la IA:

- **Identidad y autenticación.** Los campos de la tarjeta de agente `security_schemes` y `security_requirements`
  **describen**, la autenticación, pero no la imponen. Antes de la implementación, aplica la autenticación y
  autoriza la tarea y los ID de contexto de cada invocador. Los clientes pueden adjuntar credenciales mediante un
  `auth_interceptor`; usa HTTPS y URL de agentes de confianza para los pares en red.
- **Gobernanza.** Combina A2A con [Toolbox de la lección 6](../lesson-6-toolbox/README.md): un agente remoto
  puede publicarse como una **herramienta A2A** dentro de una caja de herramientas gobernada para que RBAC, la inyección de credenciales,
  y las políticas de protección se apliquen de forma centralizada.
- **Observabilidad.** Ahora una solicitud cruza límites entre procesos, así que propaga el seguimiento a lo largo de la llamada.
  Habilita [Observabilidad de Foundry / OpenTelemetry](../lesson-3-agent-evals/README.md) en **ambos** el
  orquestador y cada agente remoto para obtener un único seguimiento integral.
- **Control de versiones.** La tarjeta de agente tiene una `version`. Trátala como una API: los cambios aditivos son seguros;
  si se rompe el contrato de una aptitud, se necesita una nueva versión y un período de migración para los consumidores.
- **Confiabilidad.** Los agentes remotos pueden fallar de forma independiente. Establece tiempos de espera (`A2AAgent(timeout=...)`) y
  gestiona los fallos parciales. `InMemoryTaskStore` pierde las tareas al reiniciarse; las réplicas de producción necesitan
  un almacén compartido y persistente, con comprobaciones de propiedad.
- **Costo.** Un agente remoto puede realizar cero, una o varias llamadas a modelos. La distribución puede multiplicar el gasto de
  tokens; es preferible dirigir la solicitud a **un** agente adecuado en lugar de transmitirla a muchos.

Para un agente que deba ejecutarse más tarde según un horario o evento, en vez de invocar a un par de inmediato, consulta
[Lección 10: rutinas](../lesson-10-routines/README.md) (versión preliminar).

---

## Ejercicios prácticos

1. **Añade un segundo servicio.** Copia `a2a_server.py` para exponer el agente **employee-search** en el puerto
   9001, con su propia tarjeta de agente y sus aptitudes. Ejecuta ambos y haz que un cliente invoque a cada uno.
2. **Orquesta pares remotos.** Crea un pequeño `HandoffBuilder` (o un enrutador simple) cuyos participantes
   incluyan dos `A2AAgent`que apunten a tus dos servicios. Dirige una consulta al agente adecuado.
3. **Protégelo.** Añade un `auth_interceptor` al cliente y exige un token bearer en el servidor.
   ¿Qué falla si falta el token? ¿Dónde guardarías el token en producción?
4. **Transferencia frente a A2A.** Escribe dos párrafos breves: ¿cuándo mantendrías la transferencia en proceso de la
   lección 2 y cuándo se justifica la complejidad adicional de A2A? Da un ejemplo concreto de cada caso.

---

## Recursos

- [Agentes A2A autohospedados — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/hosting/self-hosting/a2a/)
- [Capacidades de flujo de trabajo y orquestación multiagente — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/workflows/)
- [Especificación del protocolo A2A](https://a2a-protocol.org/)
- [SDK de A2A para Python (`a2a-sdk`)](https://github.com/a2aproject/a2a-python)
- [Conectarse a un punto de conexión A2A desde Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
- [Información general de Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agentes de indicaciones en Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Usar el entorno de ejecución de Microsoft Copilot con agentes de indicaciones (versión preliminar)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Anuncio del entorno de ejecución de Microsoft Copilot y resiliencia de agentes alojados](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agentes basados en el entorno de ejecución de Microsoft Copilot en Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Comparación de agentes declarativos y de motor personalizado para Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integración de Microsoft Agent Framework con Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Conectarse a agentes A2A remotos con Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/a2a)

---

**Anterior:** [Lección 6 — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Descargo de responsabilidad**:
Este documento ha sido traducido utilizando el servicio de traducción automática [Co-op Translator](https://github.com/Azure/co-op-translator). Aunque nos esforzamos por la precisión, tenga en cuenta que las traducciones automatizadas pueden contener errores o inexactitudes. El documento original en su idioma nativo debe considerarse la fuente autorizada. Para información crítica, se recomienda una traducción profesional humana. No somos responsables de cualquier malentendido o interpretación errónea que surja del uso de esta traducción.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->