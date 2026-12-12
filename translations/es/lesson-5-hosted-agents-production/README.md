# Lección 5: Agentes hospedados en producción: almacenamiento, memoria y gobernanza

En [Lección 4](../lesson-4-agentdeployment/README.md) implementaste el agente de incorporación para desarrolladores
como un **Agente hospedado de Microsoft Foundry** y lo pusiste delante de una interfaz de ChatKit. Esa
lección respondió a *"cómo publico un agente?"*. Esta lección responde a las preguntas que surgen a continuación
en una empresa: **¿Dónde se almacenan los datos de mi agente? ¿Quién los controla? ¿Cómo cumplo los requisitos de cumplimiento,
redes y gobernanza?**

El concepto más importante de esta lección es la diferencia entre un **Agente hospedado** y un
**Host de capacidades** —dos conceptos que se confunden fácilmente, pero resuelven problemas completamente diferentes
.

## Objetivos de aprendizaje

Al finalizar esta lección, podrás:

- Explicar qué te ofrece un **Agente hospedado** — (ejecución administrada por Microsoft—) y qué **no**.
- Elegir quién es responsable de la orquestación: un agente de indicaciones, el entorno de Microsoft Copilot **(en versión preliminar)** en
  Foundry o tu código de agente hospedado.
- Explicar qué es un **Host de capacidades** y cuándo lo necesitas exactamente.
- Elegir entre la **configuración básica del agente** (almacenamiento administrado por Microsoft) y la **configuración estándar del agente**
  (recursos de Azure propios).
- Entender cómo se conservan el **historial de conversaciones, las cargas de archivos y los almacenes de vectores** y cómo
  redirigirlos a tu propia instancia de Azure Cosmos DB, Azure Storage y Azure AI Search.
- Aplicar controles de gobernanza: soberanía de datos, redes privadas y **aprobación de herramientas MCP hospedadas**.

---

## Requisitos previos

1. Haber completado [Lección 4](../lesson-4-agentdeployment/README.md) —ya implementaste un agente hospedado.
2. Un proyecto de **Microsoft Foundry** y una cuenta de Azure con permiso para crear recursos
   (Cosmos DB, Storage y Azure AI Search) y asignar roles en la suscripción/o el grupo de recursos.
3. **Azure CLI** autenticada: `az login` (y `az account set --subscription <id>` si tienes
   más de una suscripción).
4. Si sigues el procedimiento de aprovisionamiento opcional, **Azure CLI con Bicep** y cuota para
   el modelo, SKU y región elegidos. No es necesario instalar paquetes de Python para esta lección.

> Esta lección se centra principalmente en conceptos y en el plano de control. Puedes leerla completa sin
> aprovisionar nada y luego hacer los ejercicios prácticos cuando estés listo para configurar una
> configuración estándar.

---

## 1. Agentes hospedados: lo que Foundry administra por ti

Un **Agente hospedado** es un agente cuyo *entorno de ejecución* está completamente administrado por Microsoft
Foundry Agent Service. Cuando implementas un agente hospedado (como hiciste en la Lección 4), Foundry proporciona:

- **Cómputo** : el entorno de ejecución que ejecuta el código y las herramientas de tu agente.
- **Dimensionamiento del cómputo** : Foundry administra la asignación del entorno aislado; las `azure.yaml` solicitudes
  de la Lección 4 especifican la CPU y la memoria de cada entorno aislado.
- **Identidad** : una identidad administrada para el agente, para que se autentique en Azure sin secretos.
- **Observabilidad** : seguimiento y telemetría (consulta la sección de observabilidad de la Lección 3).
- **Administración de sesiones** : la plataforma administra las sesiones hospedadas. Aun así, quienes hacen las llamadas deben identificar
  la conversación, encadenar las respuestas o enviar el historial necesario para el siguiente turno.

> **Punto clave:** No **necesitas** configurar un Host de capacidades simplemente para *ejecutar* un
> Agente hospedado. Un agente hospedado funciona de inmediato en la infraestructura administrada por Microsoft.

> **Opción de hospedaje (en versión preliminar).** De forma predeterminada, Foundry también administra el cómputo. Si tu
> organización debe ejecutar las cargas de trabajo del agente dentro de su propio límite de Kubernetes, Foundry puede hospedar
> el mismo agente de contenedor en un **clúster de AKS de tu propiedad**. Eso hace que la operación del clúster quede a tu cargo
> y conlleva diferencias en las características. Consulta la [Lección 8](../lesson-8-hosted-agents-on-aks/README.md).

### Operar un agente hospedado implementado

Desde el **directorio de implementación inicializado** de la Lección 4, inspecciona la versión y su
punto de conexión invocable. `show` indica si la versión está activa; `endpoint show` muestra cómo pueden
acceder a ella los clientes. Ninguno de los dos comandos envía una solicitud al modelo.

```bash
azd ai agent show --output json
azd ai agent endpoint show --output json
azd ai agent sessions create
azd ai agent sessions list
```

Usa el `agent_session_id` devuelto por `create` para `SESSION_ID` lo siguiente (Bash). Esta sesión es un
entorno aislado en una máquina virtual, **no** una transcripción. Normalmente, la primera invocación crea uno;
créalo explícitamente cuando necesites preparar un archivo antes de la primera solicitud.

```bash
SESSION_ID="<agent_session_id>"
azd ai agent sessions show "$SESSION_ID"
azd ai agent files list --session-id "$SESSION_ID"
azd ai agent monitor --session-id "$SESSION_ID" --type system --tail 10
azd ai agent sessions stop "$SESSION_ID"
azd ai agent sessions delete "$SESSION_ID"
```

`stop` libera el cómputo en ejecución y conserva los archivos de una sesión normal; `delete` elimina
la sesión y sus archivos de forma permanente. Ninguno de los dos sustituye la eliminación de una conversación de Responses.
Foundry escala **por sesión**, y no por réplica: la asignación de CPU y RAM de la Lección 4 se factura
por cada entorno aislado activo, incluido el tiempo inactivo hasta su suspensión. Comprueba la [disponibilidad regional de los agentes hospedados
y los precios](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#limits-pricing-and-availability)
antes de elegir una región de implementación. No se necesitan opciones de versión preliminar para este ejercicio.
Para invocar el agente automáticamente según un temporizador o evento, consulta [Lección 10: rutinas](../lesson-10-routines/README.md) (en versión preliminar).
Para las barreras de evaluación de solicitudes de incorporación de cambios, las pruebas de humo y la implementación y promoción por etapas, consulta
[Lección 13: CI/y CD para agentes](../lesson-13-agent-cicd/README.md).

---

## 2. ¿Agente hospedado, agente de indicaciones o entorno de Copilot?

En la [Lección 1](../lesson-1-agent-design/README.md#choosing-an-agent-type), elegiste un tipo de agente
antes de elegir los detalles de implementación. Un **Agente hospedado** se refiere a *dónde se ejecuta tu agente*, pero
la elección del tipo y del entorno de ejecución también determina **quién es responsable de la orquestación**. El hospedaje en Foundry
no significa que tu código defina su flujo de control.

| Opción en Foundry | ¿Quién es responsable de la orquestación? | Qué mantienes | Elígelo cuando |
|---|---|---|---|
| **Agente de indicaciones** | Foundry coordina el modelo configurado y las herramientas compatibles | Una definición versionada: modelo, instrucciones y herramientas | La configuración cubre la tarea |
| **Agente de indicaciones con el entorno de Microsoft Copilot (en versión preliminar)** | Microsoft opera el ciclo administrado, las herramientas, las aptitudes, el espacio de trabajo aislado y la delegación integrada a subagentes | La definición del agente de indicaciones y las herramientas y aptitudes revisadas | Necesitas trabajo de varios pasos con herramientas, aptitudes, archivos o comandos, sin operar el entorno de ejecución |
| **Agente hospedado** | Tú eres responsable del marco y del flujo de control de la aplicación; Foundry administra el hospedaje | Código, contenedor, dependencias, middleware y comportamiento de recuperación | Necesitas estado personalizado, ramificaciones, aprobaciones humanas, transferencias o coordinación de varios agentes |

El entorno es una **opción de ejecución para un agente de indicaciones**, no otro tipo de agente. Los agentes de indicaciones
con o sin el entorno se invocan mediante la API Responses. Elige un agente hospedado si
necesitas cambiar el marco, las dependencias o el modelo de procesos, en lugar de configurar el
ciclo administrado. La resiliencia de larga duración para agentes hospedados estuvo disponible con carácter general el
**28 de octubre de 2026**; tu aplicación aún necesita puntos de control y protección contra acciones duplicadas.
No se habilita simplemente por conservar una conversación.

> **Punto clave:** El entorno de Microsoft Copilot en Foundry está en **(versión preliminar)**. Selecciónalo solo al
> crear el agente; no se admite cambiar uno existente. No se admite usar tu propio modelo y Microsoft no recomienda este entorno de ejecución en versión preliminar para cargas de trabajo de producción.
> No se admite usar tu propio modelo y Microsoft no recomienda este entorno de ejecución en versión preliminar para cargas de trabajo de producción.

Mantén separada la decisión sobre los datos. **Los hosts de capacidades** siguen determinando dónde se almacenan los datos compatibles de Agent Service,
independientemente del tipo de agente que elijas; no seleccionan el motor de orquestación.
El espacio de trabajo de conversaciones del entorno no reemplaza el almacenamiento persistente de resultados, y un
Host de capacidades no es un interruptor para redirigir los archivos del entorno aislado ni los datos de herramientas externas.
Revisa el límite de almacenamiento y aprobación de cada servicio conectado.

Copilot Studio también ofrece el entorno de Microsoft Copilot junto con su entorno estándar.
Su creación en lenguaje natural **(en versión preliminar)**, de aptitudes, hooks, Code Interpreter nativo y memoria
**(en versión preliminar)** tienen su propia compatibilidad y facturación de Copilot Credits basada en el uso.
La actualización de Studio **(en versión preliminar)** crea un nuevo agente con entorno a partir de un agente estándar, en vez de
cambiar el agente existente en el mismo lugar.
No transfieras las limitaciones de la versión preliminar ni los supuestos de facturación de Foundry a otra plataforma.

---

## 3. Agentes hospedados frente a hosts de capacidades

**Los agentes hospedados y los hosts de capacidades resuelven problemas distintos.**

**Los agentes hospedados** proporcionan el entorno de ejecución administrado por Microsoft, incluidos el cómputo, el escalado,
la identidad, la observabilidad y la administración de sesiones. No necesitas **hosts de capacidades** simplemente para ejecutar
un agente hospedado.

**Los hosts de capacidades** solo son necesarios cuando quieres que Agent Service use **recursos propiedad del
cliente** en lugar del almacenamiento administrado por Microsoft. Si te satisface el almacenamiento,
la búsqueda vectorial y la persistencia de conversaciones administrados por Microsoft de forma predeterminada, **no se requiere configurar un
Host de capacidades.**

Si tu organización exige **soberanía de datos, controles de cumplimiento o almacenamiento en tus propios recursos de
Azure Cosmos DB, Azure Storage Account y Azure AI Search**, entonces
configura hosts de capacidades para conectar Agent Service a esos recursos.
Elige la red por separado: las redes privadas son compatibles con la configuración básica o estándar,
sujeto a los [requisitos de redes](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options).

En una frase:

> Un **Agente hospedado** se refiere a *dónde se ejecuta tu agente*. . Un **Host de capacidades** se refiere a *dónde se almacenan los datos de tu
> agente*.

| Aspecto | Agente hospedado | Host de capacidades |
|---------|--------------|-----------------|
| Cómputo / escalado / identidad | ✅ Proporcionado | — |
| Observabilidad / seguimiento | ✅ Proporcionada | — |
| Administración de sesiones de conversación e hilo | ✅ Proporcionada | Redirige *dónde se almacena* |
| Dónde se almacena el historial de conversaciones | Administrado por Microsoft de forma predeterminada | Tu Azure Cosmos DB |
| Dónde se almacenan los archivos cargados | Administrado por Microsoft de forma predeterminada | Tu Azure Storage Account |
| Dónde se almacenan las incrustaciones vectoriales | Administrado por Microsoft de forma predeterminada | Tu Azure AI Search |
| ¿Es necesario para ejecutar un agente? | Solo si eliges el tipo de agente hospedado | ❌ No: es opcional |
| ¿Es necesario para la soberanía de datos? / ¿Usar tu propio almacenamiento? | ❌ No es suficiente por sí solo | ✅ Sí |

---

## 4. Configuración básica frente a estándar del agente

Foundry describe las dos configuraciones de datos como **básica** y **estándar** del agente.

```mermaid
flowchart TD
    Q{"Do you need supported agent data<br/>stored in your own Azure resources?"}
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

### Cuándo mantener la configuración básica (sin Host de capacidades)

- Desarrollo, creación de prototipos y pruebas.
- Herramientas internas donde el almacenamiento administrado por Microsoft cumple con tu política de manejo de datos.
- Quieres la vía más rápida para tener un agente funcional y usar la menor cantidad de infraestructura.

### Cuándo necesitas la configuración estándar (Hosts de capacidades)

- **Soberanía de datos** : los datos compatibles de Agent Service deben permanecer en tu suscripción de Azure y en la/región correspondiente.
- **Control de seguridad** : debes usar tus propias cuentas de almacenamiento, bases de datos y servicios de búsqueda.
- **Cumplimiento** : tienes requisitos normativos u organizativos sobre dónde se almacenan los datos.

Las redes privadas por sí solas no requieren una configuración estándar. Tanto la configuración básica como la estándar admiten
redes virtuales propias; además, la configuración estándar coloca los datos compatibles del agente en tus recursos.

> **Recomendación de Microsoft:** usa *cuentas de Foundry* y proyectos/separados para la configuración estándar y la
> básica. Las definiciones de agente, los archivos, las conversaciones y los almacenes de vectores existentes **no se
> migran** al cambiar el almacenamiento. No experimentes en el proyecto de la Lección 4 que tienes en funcionamiento.

---

## 5. Cómo funcionan los hosts de capacidades

Un **Host de capacidades** es un subrecurso que configuras en **dos ámbitos:**: la **cuenta**
de Foundry y el **proyecto**. . Indica a Agent Service dónde almacenar y procesar los datos del agente:
el historial de conversaciones, las cargas de archivos y los almacenes de vectores.

Hay dos reglas importantes:

1. **Cuenta antes que proyecto.** No puedes crear un host de capacidades de proyecto si antes no existe un
   host de capacidades a nivel de cuenta.
2. **La configuración no se hereda.** El host de capacidades del **proyecto** es lo que Agent Service
   lee realmente para determinar qué recursos de almacenamiento de/conversaciones/y vectores utilizar. Las conexiones a nivel de cuenta
   no se *usan* automáticamente en un proyecto: el host de capacidades del proyecto debe
   hacer referencia explícita a ellas.

### Conexiones necesarias para una configuración estándar

Los hosts de capacidades hacen referencia a **conexiones** (creadas en tu proyecto o cuenta de Foundry/o proyecto) que apuntan a
tus recursos de Azure:

| Propiedad del host de capacidades | Almacena | Tu recurso de Azure |
|--------------------------|--------|---------------------|
| `threadStorageConnections` | Definiciones de agente e historial de conversaciones | Azure Cosmos DB |
| `storageConnections` | Archivos cargados / almacenamiento de blobs | Azure Storage Account |
| `vectorStoreConnections` | Incrustaciones vectoriales para recuperación/búsqueda | Azure AI Search |
| `aiServicesConnections` *(opcional)* | Tus propias implementaciones de modelos | Azure OpenAI |

Cada conexión debe tener `authType`, `category`, `target` (el servicio **URL del punto de conexión**, y no el
ID del recurso), además de `metadata.ResourceId` (el ID completo del recurso de Azure) indicado; de lo contrario, Agent Service
no podrá resolver el recurso durante la ejecución.

### Configuración de los hosts de capacidades (en el plano de control)

Para un entorno de pruebas nuevo, usa la [plantilla Bicep de configuración estándar de Microsoft](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup).
. Aprovisiona o conecta los servicios de almacenamiento, configura las conexiones y asignaciones de roles,
y crea los hosts de capacidades en el orden requerido. Lee los parámetros de la plantilla **antes de**
implementar: elige la `gpt-5.1` versión del modelo y la capacidad admitidas para tu región, en lugar de
aceptar un modelo predeterminado, y revisa los recursos opcionales de telemetría. Esto puede generar cargos
incluso si nadie invoca el agente. Usa la [configuración de red privada](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
en lugar de la plantilla de red pública cuando sea necesario.

Las siguientes solicitudes de **Azure Resource Manager** ilustran únicamente los dos hosts de capacidad
recursos; estos **no** crean los servicios de respaldo, los permisos ni las conexiones. Primero
crea el host de capacidad de **cuenta** y espera a que se aprovisione correctamente:

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": { "capabilityHostKind": "Agents" }
}
```

Luego crea el host de capacidad de **proyecto** que hace referencia a tus conexiones:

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

> **Restricciones que debes tener en cuenta:**
> - **Un host de capacidad por ámbito.** Un segundo host en el mismo ámbito devuelve un error. `409 Conflict`.
> - **Sin actualizaciones.** Para cambiar la configuración, debes **eliminar y volver a crear** el host de capacidad.
> - **La eliminación es destructiva.** Al eliminar un host de capacidad, los agentes pierden el acceso a los archivos,
>   las conversaciones y los almacenes vectoriales a los que apuntaba.

### Verifica que funcione

Después de la configuración, ejecuta una conversación de prueba y confirma que:

- Las conversaciones aparezcan en **tu Azure Cosmos DB**.
- Los archivos cargados aparezcan en **tu cuenta de Azure Storage**.
- Los datos vectoriales aparezcan en **tu índice de Azure AI Search**.

---

## 6. Administración de la memoria y el contexto

La «administración de sesiones» (una característica de Hosted Agent) y la preocupación por «dónde se almacenan los hilos» (de un Capability Host
se combinan) para proporcionarle a tu agente **memoria**:

- Una **conversación** de Foundry contiene elementos de chat ordenados. Como alternativa, la API Responses puede
  encadenar llamadas mediante `previous_response_id`, como en las pruebas rápidas de la lección 4. Esto no es lo
  mismo que almacenar un estado de proceso arbitrario ni recordar todos los chats anteriores.
- Con la **configuración básica**, el estado de la conversación del/hilo se almacena en la infraestructura administrada por Microsoft.
- Con la **configuración estándar**, ese mismo estado se conserva en **tu Azure Cosmos DB** mediante
  `threadStorageConnections` —lo que proporciona un historial de conversaciones duradero, consultable y soberano.

El **hilo de ChatKit** de la lección 4 es un registro independiente en la base de datos SQLite del backend. Sus
elementos recientes se reproducen en la siguiente solicitud. Un Capability Host no **traslada** esa
base de datos, los rastros, el tráfico de MCP ni los datos de herramientas externas a Cosmos DB. Ten en cuenta esas copias
por separado al diseñar las políticas de retención, acceso y eliminación.

**Memoria a largo plazo (en versión preliminar).** Una conversación recuerda un chat. Para recordar datos de un usuario
entre distintas conversaciones, usa un almacén de memoria de Foundry, que se trata en la
[lección 14](../lesson-14-memory-and-skills/README.md).

---

## 7. Lista de comprobación de gobernanza y seguridad

Usa esta lista de comprobación al pasar un agente hospedado del prototipo a producción:

- [ ] **Documenta el tipo de agente y la elección del entorno de ejecución;** no pongas en producción entornos de ejecución en versión preliminar, como el
      entorno de Microsoft Copilot **(en versión preliminar)** de Foundry.
- [ ] **Decide entre la configuración básica y la estándar** usando las preguntas de §4; documenta la decisión.
- [ ] **Soberanía de los datos:** si es necesaria, configura los Capability Hosts para que el historial de conversaciones
      (de Cosmos DB), los archivos de (Storage)y los vectores de (AI Search) permanezcan en la región/de tu suscripción.
- [ ] **Red privada:** elige una configuración de red virtual propia compatible para la configuración básica o
      estándar, y revisa las dependencias de salida en lugar de suponer que todo el tráfico de herramientas permanece
      dentro de tu red.
- [ ] **RBAC:** concede los privilegios mínimos. Para crear hosts de capacidad se necesita el rol **Contributor** en la
      cuenta de Foundry; para asignar acceso a tus recursos de Azure se necesita el rol **User Access Administrator**
      o **Owner**.
- [ ] **Gobernanza de herramientas MCP hospedadas:** revisa cada servidor MCP al que pueda llamar tu agente y establece un
      **modo de aprobación** (consulta §8). Nunca expongas una herramienta externa sin revisar a un agente de producción.
- [ ] **Observabilidad:** confirma que el rastreo/y la telemetría estén activados (en la lección 3) para que puedas auditar las llamadas a herramientas.
- [ ] **Costo:** Los recursos propios ((Cosmos DB, AI Search y Storage)) se facturan a *tu* suscripción;
      dimensiona y supervisa esos recursos. La configuración básica incluye el almacenamiento en el servicio administrado.

---

## 8. Herramientas MCP hospedadas y flujos de aprobación

El agente de incorporación para desarrolladores de la lección 4 ya usa una **herramienta MCP hospedada** —el
[servidor MCP de Microsoft Learn](https://learn.microsoft.com/en-us/training/support/mcp) —, que se agregó con:

```python
client.get_mcp_tool(
    name="microsoft_learn",
    url="https://learn.microsoft.com/api/mcp",
    approval_mode="never_require",
)
```

El **Model Context Protocol (MCP)** es un estándar abierto que permite a un agente descubrir y llamar
herramientas externas mediante una interfaz uniforme. **Las herramientas MCP hospedadas** permiten que Foundry llame a un servidor MCP en nombre del
agente. En producción, hay dos mecanismos de gobernanza importantes:

- **`approval_mode`** — controla si una persona que realiza la/llamada debe aprobar cada invocación de una herramienta.
  - `never_require` Es práctico para un servidor de confianza y de solo lectura, como Microsoft Learn.
  - En el caso de servidores que pueden **escribir** o acceder a sistemas confidenciales, exige aprobación para que la llamada se
    revise antes de ejecutarse. Este es tu **flujo de aprobación**.
- **Lista de permitidos de servidores** — conecta solo servidores MCP que hayas revisado y en los que confíes. Trata una
  URL de MCP como cualquier otra dependencia de producción.

> **Ejercicio de diseño:** cambia la política sobre el papel a `always_require`. ¿Dónde mostrarías
> el nombre de la herramienta y sus argumentos, autenticarías a quien revisa y enviarías su aprobación o rechazo
> de vuelta al agente? El adaptador de ChatKit de solo texto de la lección 4 no **implementa** ese ciclo de ida y vuelta;
> cambiar solo la marca no crea una interfaz de confirmación.

---

## Qué se ha validado

Verificado el 10 de diciembre de 2026 con `azd` 1.40.2 y `azure.ai.agents` 1.3.1 en un proyecto de
Microsoft Foundry de prueba, usando el agente de la lección 4.

- **Ejecución en vivo:** `azd ai agent endpoint show`, `files list`, `monitor`, `sessions stop`, `sessions delete` y `delete --force`.
- **Ejecución en vivo mediante el SDK, no la CLI:** para crear, enumerar y mostrar una sesión. La latencia de inicio de sesión en el
  equipo de prueba hizo que las llamadas equivalentes a `azd ai agent sessions create`, `list` y `show` fallaran de forma intermitente, por lo que
  los comandos exactos de [Operar un agente hospedado implementado](#operate-a-deployed-hosted-agent) no se han
  verificado en vivo para esos tres subcomandos (aunque sí aparecen en la ayuda de la CLI).
- **No ejecutado:** una configuración estándar con Capability Hosts ((secciones 3 a 5)), almacenamiento propio y la
  lista de comprobación de gobernanza. Considera esas secciones como orientación de diseño y comprueba cada comando en la página de Learn enlazada
  antes de ejecutarlo en tu entorno.

---

## Ejercicios prácticos

1. **Clasifica un escenario.** Para cada uno de estos casos, decide entre la configuración *básica* o la *estándar* y justifica tu elección:
   (a) una demostración en un hackatón, (b) un asistente de incorporación sanitaria que maneja información de identificación personal (PII), (c) un bot interno de
   preguntas frecuentes, (d) un agente bancario que debe mantener todos los datos dentro de la región.
2. **Mapea el almacenamiento.** Para el agente de la lección 4, enumera qué propiedad del host de capacidad almacenaría
   su (a) historial de chat, (b) archivos de empleados cargados, (c) incrustaciones vectoriales.
3. **Diseña un flujo de aprobación.** Añade al agente una herramienta MCP hipotética para «crear un ticket de Jira».
   ¿Qué `approval_mode` usarías y por qué?
4. **Compensación de costos.** Escribe dos o tres frases sobre las implicaciones de costo de pasar de la configuración básica
   a la estándar para un agente con mucho tráfico.
5. **Clasifica un escenario: agente de indicaciones, agente de indicaciones + entorno de Copilot o agente hospedado.**
   Elige para (a) una sección de preguntas frecuentes que use herramientas de búsqueda compatibles, (b) un experimento solo en versión preliminar que investigue
   archivos con aptitudes y comandos de shell, y (c) un flujo de incorporación de producción con
   middleware personalizado, aprobaciones y derivaciones a especialistas. Explica quién controla la orquestación y por qué el
   entorno de Microsoft Copilot **(en versión preliminar)** de Foundry no es una opción para producción.

---

## Recursos

- [Plantilla de Bicep para la configuración estándar y requisitos previos](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup)
- [Hosts de capacidad — Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/capability-hosts)
- [Configuración estándar de agentes (preparación empresarial integrada)](https://learn.microsoft.com/azure/foundry/agents/concepts/standard-agent-setup)
- [Usar tus propios recursos](https://learn.microsoft.com/azure/foundry/agents/how-to/use-your-own-resources)
- [Configura tu entorno de agente (configuración básica o estándar)](https://learn.microsoft.com/azure/foundry/agents/environment-setup)
- [Configurar redes privadas para Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
- [Agregar una conexión al proyecto](https://learn.microsoft.com/azure/foundry/how-to/connections-add)
- [Servidor MCP de Microsoft Learn](https://learn.microsoft.com/training/support/mcp)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Información general sobre Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agentes de indicaciones en Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Usar el entorno de Microsoft Copilot con agentes de indicaciones (en versión preliminar)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Anuncio del entorno de Microsoft Copilot y resiliencia de los agentes hospedados](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agentes con tecnología del entorno de Microsoft Copilot en Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Comparar agentes declarativos y de motor personalizado para Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integración de Microsoft Agent Framework con Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Resiliencia para agentes hospedados de larga duración](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)
- [Opciones de red para Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options)
- [Agente hospedado en tu propio clúster de AKS (en versión preliminar)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks) ; consulta la [lección 8](../lesson-8-hosted-agents-on-aks/README.md)
- [Entornos en Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview)
- [Actualizar al entorno de Microsoft Copilot en Copilot Studio (en versión preliminar)](https://learn.microsoft.com/en-us/microsoft-copilot-studio/upgrade-to-microsoft-copilot-from-standard-harness)

---

**Limpieza:** Si aprovisionaste un laboratorio dedicado, revisa sus recursos y elimina el grupo de recursos del
laboratorio al terminar. Eliminar solo el agente no detiene la facturación de los recursos propios de
búsqueda, base de datos, almacenamiento o supervisión. No elimines los recursos compartidos.

**Anterior:** [Lección 4 — Implementación de agentes](../lesson-4-agentdeployment/README.md) &nbsp;·&nbsp; **Siguiente:** [Lección 6 — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Descargo de responsabilidad**:
Este documento ha sido traducido utilizando el servicio de traducción automática [Co-op Translator](https://github.com/Azure/co-op-translator). Aunque nos esforzamos por la precisión, tenga en cuenta que las traducciones automatizadas pueden contener errores o inexactitudes. El documento original en su idioma nativo debe considerarse la fuente autorizada. Para información crítica, se recomienda una traducción profesional humana. No somos responsables de cualquier malentendido o interpretación errónea que surja del uso de esta traducción.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->