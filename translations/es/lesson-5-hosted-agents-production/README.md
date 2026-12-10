# Lección 5: Agentes hospedados en producción — Almacenamiento, memoria y gobernanza

En la [Lección 4](../lesson-4-agentdeployment/README.md) implementaste el agente de incorporación
de desarrolladores como un **Hosted Agent de Microsoft Foundry** y le añadiste una interfaz de ChatKit. Esa
lección respondió a la pregunta *"¿cómo pongo un agente en producción?"*. Esta lección responde a las siguientes preguntas
en una empresa: **¿Dónde se almacenan los datos de mi agente? ¿Quién los controla? ¿Cómo cumplo los requisitos normativos,
de red y de gobernanza?**

La idea más importante de esta lección es la diferencia entre un **Hosted Agent** y un
**Capability Host** — dos conceptos que se confunden fácilmente pero resuelven
problemas completamente distintos.

## Objetivos de aprendizaje

Al finalizar esta lección podrás:

- Explicar qué te proporciona un **Hosted Agent** y qué (ejecución administrada por Microsoft) es lo que **no proporciona**.
- Explicar qué es un **Capability Host** y exactamente cuándo lo necesitas.
- Elegir entre la **configuración básica del agente** (almacenamiento administrado por Microsoft) y la **configuración estándar del agente**
  (uso de recursos propios de Azure).
- Entender cómo se conservan **el historial de conversaciones, los archivos cargados y los almacenes de vectores** y cómo
  redirigirlos a tus propios recursos de Azure Cosmos DB, Azure Storage y Azure AI Search.
- Aplicar controles de gobernanza: soberanía de datos, redes privadas y **aprobación de herramientas Hosted MCP**.

---

## Requisitos previos

1. Haber completado la [Lección 4](../lesson-4-agentdeployment/README.md) — tienes un agente hospedado implementado.
2. Un proyecto de **Microsoft Foundry** y una cuenta de Azure con permiso para crear recursos
   (Cosmos DB, Storage, Azure AI Search) y asignar roles en la suscripción/grupo de recursos.
3. **Azure CLI** con la sesión iniciada: `az login` (y `az account set --subscription <id>` si tienes
   más de una suscripción).
4. **Azure Developer CLI** (`azd`) instalada; se utiliza para el flujo de aprovisionamiento de la configuración estándar.
5. **Python 3.12+** con las dependencias del curso instaladas (`pip install -r ../requirements.txt`).
6. Una implementación de modelo vigente y no retirada (por ejemplo `gpt-5.1`). Evita las versiones retiradas de GPT-4o / GPT-4.1.

> Esta lección es principalmente conceptual y se centra en el plano de control. Puedes leerla completa sin
> aprovisionar nada y después realizar los ejercicios prácticos cuando estés listo para configurar
> una configuración estándar.

---

## 1. Hosted Agents: qué administra Foundry por ti

Un **Hosted Agent** es un agente cuyo *entorno de ejecución* está completamente administrado por Microsoft
Foundry Agent Service. Cuando implementas un agente hospedado (como hiciste en la Lección 4), Foundry proporciona:

- **Capacidad de cómputo** — el entorno de ejecución que ejecuta el código y las herramientas de tu agente.
- **Escalado** — las réplicas aumentan o disminuyen según la carga (consulta `agent.yaml` `scale` en la Lección 4).
- **Identidad** — una identidad administrada para que el agente se autentique en Azure sin secretos.
- **Observabilidad** — trazas y telemetría (consulta la sección de observabilidad de la Lección 3).
- **Gestión de sesiones** — hilos/conversaciones, para que los chats de varios turnos «recuerden» los turnos anteriores.

> **Punto clave:** No **necesitas** configurar un Capability Host solo para *ejecutar* un Hosted
> Agent. Un agente hospedado funciona desde el primer momento en infraestructura administrada por Microsoft.

---

## 2. Hosted Agents frente a Capability Hosts

**Los Hosted Agents y los Capability Hosts resuelven problemas diferentes.**

**Los Hosted Agents** proporcionan el entorno de ejecución administrado por Microsoft, incluidos el cómputo, el escalado,
la identidad, la observabilidad y la gestión de sesiones. No **necesitas** Capability Hosts solo para ejecutar
un Hosted Agent.

**Los Capability Hosts** solo son necesarios cuando quieres que Agent Service utilice **recursos propiedad
del cliente** en lugar de almacenamiento administrado por Microsoft. Si te satisfacen el almacenamiento,
la búsqueda vectorial y la persistencia de conversaciones administrados por Microsoft de forma predeterminada, **no se requiere
configurar ningún Capability Host.**

Si tu organización exige **soberanía de datos, redes privadas, controles de cumplimiento o
almacenamiento en tus propios recursos de Azure Cosmos DB, Azure Storage Account y Azure AI Search**, entonces
debes configurar Capability Hosts para conectar Agent Service a esos recursos.

En una frase:

> Un **Hosted Agent** determina *dónde se ejecuta tu agente*. Un **Capability Host** determina *dónde residen los
> datos de tu agente*.

| Aspecto | Hosted Agent | Capability Host |
|---------|--------------|-----------------|
| Cómputo / escalado / identidad | ✅ Incluido | — |
| Observabilidad / trazas | ✅ Incluido | — |
| Gestión de sesiones de conversaciones e hilos | ✅ Incluido | Redirige *dónde se almacena* |
| Dónde se almacena el historial de conversaciones | Administrado por Microsoft de forma predeterminada | Tu Azure Cosmos DB |
| Dónde se almacenan los archivos cargados | Administrado por Microsoft de forma predeterminada | Tu Azure Storage Account |
| Dónde se almacenan las representaciones vectoriales | Administrado por Microsoft de forma predeterminada | Tu Azure AI Search |
| ¿Necesario para ejecutar un agente? | ✅ Sí (es *el* host del agente) | ❌ No — opcional |
| ¿Necesario para la soberanía de datos / el almacenamiento propio? | ❌ No basta por sí solo | ✅ Sí |

---

## 3. Configuración básica frente a estándar del agente

Foundry describe las dos configuraciones de datos como configuración **básica** y **estándar** del agente.

```mermaid
flowchart TD
    Q{"Do you need data sovereignty,<br/>private networking, or storage<br/>in your own Azure resources?"}
    Q -->|No| BASIC
    Q -->|Yes| STD

    subgraph BASIC["Basic agent setup (default)"]
        A1["Hosted Agent"]
        A1 --> M1["Microsoft-managed<br/>conversation storage"]
        A1 --> M2["Microsoft-managed<br/>file storage"]
        A1 --> M3["Microsoft-managed<br/>vector search"]
    end

    subgraph STD["Standard agent setup (Capability Hosts)"]
        B1["Hosted Agent"]
        B1 --> C1["Your Azure Cosmos DB<br/>(threadStorageConnections)"]
        B1 --> C2["Your Azure Storage Account<br/>(storageConnections)"]
        B1 --> C3["Your Azure AI Search<br/>(vectorStoreConnections)"]
    end
```

### Cuándo mantener la configuración básica (sin Capability Host)

- Desarrollo, prototipado y pruebas.
- Herramientas internas para las que el almacenamiento administrado por Microsoft cumple tu política de tratamiento de datos.
- Quieres obtener un agente funcional lo antes posible y con la mínima infraestructura.

### Cuándo necesitas la configuración estándar (Capability Hosts)

- **Soberanía de datos** — todos los datos del agente deben permanecer en tu suscripción/región de Azure.
- **Control de seguridad** — debes usar tus propias cuentas de almacenamiento, bases de datos y servicios de búsqueda.
- **Cumplimiento normativo** — tienes requisitos normativos u organizativos sobre dónde residen los datos.
- **Redes privadas** — el tráfico debe permanecer dentro de tu red virtual (uso de tu propia red virtual).

> **Recomendación de Microsoft:** usa cuentas *separadas* de Foundry/proyectos para las configuraciones estándar y
> básica. Evita mezclar tipos de configuración dentro de la misma cuenta de Foundry.

---

## 4. Cómo funcionan los Capability Hosts

Un **Capability Host** es un subrecurso que configuras en **dos ámbitos**: la **cuenta**
y el **proyecto de Foundry**. Indica a Agent Service dónde almacenar y procesar los datos del agente:
el historial de conversaciones, los archivos cargados y los almacenes de vectores.

Hay dos reglas especialmente importantes:

1. **La cuenta antes que el proyecto.** No puedes crear un Capability Host de proyecto a menos que ya exista
   un Capability Host a nivel de cuenta.
2. **Sin herencia de configuración.** El Capability Host del **proyecto** es el que Agent Service
   realmente lee para decidir qué recursos de almacenamiento/conversación/vectores utilizar. Las conexiones a nivel de cuenta
   no se usan *automáticamente* en un proyecto: el Capability Host del proyecto debe
   hacer referencia a ellas explícitamente.

### Conexiones que necesita una configuración estándar

Los Capability Hosts hacen referencia a **conexiones** (creadas en tu cuenta de Foundry/proyecto) que apuntan a
tus recursos de Azure:

| Propiedad del Capability Host | Almacena | Tu recurso de Azure |
|--------------------------|--------|---------------------|
| `threadStorageConnections` | Definiciones de agentes e historial de conversaciones | Azure Cosmos DB |
| `storageConnections` | Archivos cargados / almacenamiento de blobs | Azure Storage Account |
| `vectorStoreConnections` | Representaciones vectoriales para recuperación/búsqueda | Azure AI Search |
| `aiServicesConnections` *(opcional)* | Tus propias implementaciones de modelos | Azure OpenAI |

Cada conexión debe tener definidos `authType`, `category`, `target` (la **URL del punto de conexión**, del servicio, no el
ID del recurso), y `metadata.ResourceId` (el ID completo del recurso de Azure) o Agent Service
no podrá resolver el recurso en tiempo de ejecución.

### Configuración de los Capability Hosts (plano de control)

Actualmente, los Capability Hosts se administran mediante la **API REST de Azure Resource Manager** (todavía no existe
un SDK para administrar Capability Hosts). Primero crea el Capability Host de la **cuenta** :

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": { "capabilityHostKind": "Agents" }
}
```

Después crea el Capability Host del **proyecto** que haga referencia a tus conexiones:

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/projects/{project}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": {
    "capabilityHostKind": "Agents",
    "threadStorageConnections": ["my-cosmosdb-connection"],
    "vectorStoreConnections":  ["my-ai-search-connection"],
    "storageConnections":      ["my-storage-connection"]
  }
}
```

> **Restricciones que debes recordar:**
> - **Un Capability Host por ámbito.** Un segundo host en el mismo ámbito devuelve `409 Conflict`.
> - **Sin actualizaciones.** Para cambiar la configuración debes **eliminar y volver a crear** el Capability Host.
> - **La eliminación es destructiva.** Eliminar un Capability Host impide que los agentes accedan a los archivos,
>   las conversaciones y los almacenes de vectores a los que apuntaba.

### Comprueba que funciona

Después de configurar, ejecuta una conversación de prueba y confirma que:

- Las conversaciones aparecen en **tu Azure Cosmos DB**.
- Los archivos cargados aparecen en **tu cuenta de Azure Storage**.
- Los datos vectoriales aparecen en **tu índice de Azure AI Search**.

---

## 5. Gestión de la memoria y el contexto

La «gestión de sesiones» (una función de Hosted Agent) y «dónde se almacenan los hilos» (un aspecto del
Capability Host) se combinan para dar a tu agente **memoria**:

- Un **hilo** (conversación) contiene los turnos ordenados de un chat. La Responses API vincula las llamadas
  mediante `previous_response_id` (lo viste en las pruebas de verificación de la Lección 4).
- En la **configuración básica**, el estado del hilo/conversación reside en almacenamiento administrado por Microsoft.
- En la **configuración estándar**, ese mismo estado se conserva en **tu Azure Cosmos DB** mediante
  `threadStorageConnections` — lo que te proporciona un historial de conversaciones duradero, consultable y bajo tu control.

Esta es la diferencia entre un agente que «recuerda dentro de una sesión» y un sistema empresarial
en el que cada conversación se conserva dentro de tu propio perímetro de cumplimiento normativo.

---

## 6. Lista de comprobación de gobernanza y seguridad

Usa esta lista al pasar un agente hospedado de prototipo a producción:

- [ ] **Decide entre la configuración básica y la estándar** mediante las preguntas de la sección 3; documenta la decisión.
- [ ] **Soberanía de datos:** si es necesaria, configura Capability Hosts para que el historial de conversaciones
      (Cosmos DB), los archivos (Storage)y los vectores (AI Search) permanezcan en tu suscripción/región.
- [ ] **Redes privadas:** para la configuración estándar, restringe el tráfico mediante el uso de tu propia red
      virtual para que los datos no puedan salir de ella (ayuda a prevenir la exfiltración de datos).
- [ ] **RBAC:** concede el mínimo privilegio. Crear Capability Hosts requiere **Contributor** en la
      cuenta de Foundry; asignar acceso a tus recursos de Azure requiere **User Access Administrator**
      u **Owner**.
- [ ] **Gobernanza de herramientas Hosted MCP:** revisa cada servidor MCP al que pueda llamar tu agente y establece un
      **modo de aprobación** (consulta la sección 7). Nunca expongas una herramienta externa no revisada a un agente de producción.
- [ ] **Observabilidad:** confirma que las trazas/la telemetría estén activadas (Lección 3) para poder auditar las llamadas a herramientas.
- [ ] **Costo:** los recursos propios (Cosmos DB, AI Search, Storage) se facturan a *tu* suscripción;
      dimensiónalos y supervísalos. La configuración básica incluye el almacenamiento en el servicio administrado.

---

## 7. Herramientas Hosted MCP y flujos de aprobación

El agente de incorporación de desarrolladores de la Lección 4 ya utiliza una **herramienta Hosted MCP** — el
[servidor MCP de Microsoft Learn](https://learn.microsoft.com/api/mcp) — añadida mediante:

```python
client.get_mcp_tool(
    name="Microsoft Learn MCP",
    url="https://learn.microsoft.com/api/mcp",
    approval_mode="never_require",
)
```

El **Model Context Protocol (MCP)** es un estándar abierto que permite a un agente descubrir y llamar
herramientas externas mediante una interfaz uniforme. Las **herramientas Hosted MCP** permiten a Foundry llamar a un servidor MCP en nombre del
agente. En producción importan dos mecanismos de gobernanza:

- **`approval_mode`** — controla si una persona/el autor de la llamada debe aprobar cada invocación de una herramienta.
  - `never_require` resulta conveniente para un servidor confiable y de solo lectura como Microsoft Learn.
  - Para servidores que puedan **escribir** o acceder a sistemas sensibles, exige aprobación para que cada llamada se
    revise antes de ejecutarse. Este es tu **flujo de aprobación**.
- **Lista de servidores permitidos** — conecta solo servidores MCP que hayas revisado y en los que confíes. Trata una
  URL de MCP como cualquier otra dependencia de producción.

> **Pruébalo:** cambia el `approval_mode` del agente de la Lección 4 para exigir aprobación, vuelve a implementarlo y
> observa cómo las llamadas a herramientas ahora esperan confirmación antes de ejecutarse.

---

## Ejercicios prácticos

1. **Clasifica un escenario.** Para cada caso, decide si corresponde una configuración *básica* o *estándar* y justifica tu elección:
   (a) una demostración para un hackatón, (b) un asistente de incorporación sanitaria que maneja datos personales, (c) un bot interno
   de preguntas frecuentes, (d) un agente bancario que debe mantener todos los datos dentro de la región.
2. **Identifica el almacenamiento.** Para el agente de la Lección 4, indica qué propiedad del Capability Host almacenaría
   su (a) historial de chat, (b) archivos cargados de empleados, (c) representaciones vectoriales.
3. **Diseña un flujo de aprobación.** Añade al agente una hipotética herramienta MCP para «crear un ticket de Jira».
   ¿Qué `approval_mode` usarías y por qué?
4. **Compensación de costos.** Escribe dos o tres frases sobre las implicaciones de costo de pasar de la configuración básica
   a la estándar para un agente con mucho tráfico.

---

## Recursos

- [Capability Hosts — Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/capability-hosts)
- [Configuración estándar del agente (preparación empresarial integrada)](https://learn.microsoft.com/azure/foundry/agents/concepts/standard-agent-setup)
- [Usa tus propios recursos](https://learn.microsoft.com/azure/foundry/agents/how-to/use-your-own-resources)
- [Configurar el entorno de tu agente (básico frente a estándar)](https://learn.microsoft.com/azure/foundry/agents/environment-setup)
- [Configurar redes privadas para Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
- [Agregar una conexión a tu proyecto](https://learn.microsoft.com/azure/foundry/how-to/connections-add)
- [Servidor MCP de Microsoft Learn](https://learn.microsoft.com/training/support/mcp)
- [Protocolo de contexto de modelo](https://modelcontextprotocol.io/)

---

**Anterior:** [Lección 4 — Implementación de agentes](../lesson-4-agentdeployment/README.md) &nbsp;·&nbsp; **Siguiente:** [Lección 6 — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Descargo de responsabilidad**:
Este documento ha sido traducido utilizando el servicio de traducción automática [Co-op Translator](https://github.com/Azure/co-op-translator). Aunque nos esforzamos por la precisión, tenga en cuenta que las traducciones automatizadas pueden contener errores o inexactitudes. El documento original en su idioma nativo debe considerarse la fuente autorizada. Para información crítica, se recomienda una traducción profesional humana. No somos responsables de cualquier malentendido o interpretación errónea que surja del uso de esta traducción.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->