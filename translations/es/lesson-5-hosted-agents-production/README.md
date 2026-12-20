# Lección 5: Agentes hospedados en producción: almacenamiento, memoria y gobernanza

En [Lección 4](../lesson-4-agentdeployment/README.md) implementaste el Agente de incorporación para desarrolladores
como un **agente hospedado de Microsoft Foundry** y le añadiste una interfaz de ChatKit. Esa
lección respondió a *"cómo implementar un agente?"*. Esta lección responde a las preguntas que surgen después
en una empresa: **¿Dónde se almacenan los datos de mi agente? ¿Quién los controla? ¿Cómo cumplo los requisitos de cumplimiento,
redes y gobernanza?**

La idea más importante de esta lección es la diferencia entre un **agente hospedado** y un
**host de capacidades** —dos conceptos que se confunden fácilmente, pero que resuelven problemas completamente distintos
.

## Objetivos de aprendizaje

Al final de esta lección podrás:

- Explicar qué te ofrece un **agente hospedado** con (ejecución administrada por Microsoft) y qué **no**.
- Elegir quién se encarga de la orquestación: un agente de indicaciones, el entorno de Microsoft Copilot **(en versión preliminar)** en
  Foundry o el código de tu agente hospedado.
- Explicar qué es un **host de capacidades** y exactamente cuándo lo necesitas.
- Elegir entre una **configuración básica del agente** (almacenamiento administrado por Microsoft) y una **configuración estándar del agente**
  (recursos de Azure propios).
- Entender cómo se conservan el **historial de conversaciones, las cargas de archivos y los almacenes vectoriales** y cómo
  redirigirlos a Azure Cosmos DB, Azure Storage y Azure AI Search propios.
- Aplicar controles de gobernanza: soberanía de datos, redes privadas y **aprobación de herramientas MCP hospedadas**.

---

## Requisitos previos

1. Haber completado [la Lección 4](../lesson-4-agentdeployment/README.md) : ya tienes implementado un agente hospedado.
2. Un proyecto de **Microsoft Foundry** y una cuenta de Azure con permiso para crear recursos
   (Cosmos DB, Storage y Azure AI Search) y asignar roles en la suscripción/y el grupo de recursos.
3. **La CLI de Azure** autenticada: `az login` (y `az account set --subscription <id>` si tienes
   más de una suscripción).
4. Si sigues el procedimiento opcional de aprovisionamiento, **la CLI de Azure con Bicep** y cuota para
   el modelo, SKU y región elegidos. No es necesario instalar paquetes de Python para esta lección.

> Esta lección es principalmente conceptual y se centra en el plano de control. Puedes leerla de principio a fin sin
> aprovisionar nada y luego realizar los ejercicios prácticos cuando estés listo para configurar una
> configuración estándar.

---

## 1. Agentes hospedados: qué administra Foundry por ti

Un **agente hospedado** es un agente cuyo *entorno de ejecución* está completamente administrado por Microsoft
Foundry Agent Service. Cuando implementas un agente hospedado (como hiciste en la Lección 4), Foundry proporciona:

- **Proceso** : el entorno de ejecución que ejecuta el código y las herramientas de tu agente.
- **Dimensionamiento del proceso** : Foundry administra la asignación del entorno aislado; las `azure.yaml` solicitudes
  de la Lección 4 especifican la CPU y la memoria para cada entorno aislado.
- **Identidad** : una identidad administrada para el agente, para que se autentique en Azure sin secretos.
- **Observabilidad** : seguimiento y telemetría (consulta la sección de observabilidad de la Lección 3).
- **Administración de sesiones** : la plataforma administra las sesiones hospedadas. Aun así, los clientes deben identificar
  la conversación, encadenar las respuestas o enviar el historial necesario para el siguiente turno.

> **Punto clave:** No **es necesario** configurar un host de capacidades simplemente para *ejecutar* un agente
> hospedado. Un agente hospedado funciona de inmediato en la infraestructura administrada por Microsoft.

> **Opción de hospedaje (en versión preliminar).** De forma predeterminada, Foundry también administra el proceso. Si tu
> organización debe ejecutar cargas de trabajo de agentes dentro de su propio límite de Kubernetes, Foundry puede hospedar
> el mismo agente en contenedor en un **clúster de AKS de tu propiedad**. Esto hace que la operación del clúster pase a ser responsabilidad tuya
> y tiene diferencias en las funcionalidades. Consulta [la Lección 8](../lesson-8-hosted-agents-on-aks/README.md).

### Operar un agente hospedado implementado

Desde el **directorio de implementación inicializado** de la Lección 4, inspecciona la versión y su
punto de conexión invocable. `show` indica si la versión está activa; `endpoint show` indica cómo pueden
acceder a ella los clientes. Ningún comando envía una solicitud al modelo.

```bash
azd ai agent show --output json
azd ai agent endpoint show --output json
azd ai agent sessions create
azd ai agent sessions list
```

Usa el valor `agent_session_id` devuelto por `create` para `SESSION_ID` lo siguiente (Bash). Esta sesión es
un entorno aislado, aislado por VM, **no** una transcripción. Normalmente, la primera invocación crea uno;
créalo explícitamente cuando necesites preparar un archivo antes de la primera solicitud.

```bash
SESSION_ID="<agent_session_id>"
azd ai agent sessions show "$SESSION_ID"
azd ai agent files list --session-id "$SESSION_ID"
azd ai agent monitor --session-id "$SESSION_ID" --type system --tail 10
azd ai agent sessions stop "$SESSION_ID"
azd ai agent sessions delete "$SESSION_ID"
```

`stop` libera el proceso en ejecución y conserva los archivos de una sesión normal; `delete` elimina
la sesión y sus archivos de forma permanente. Ninguna de estas opciones sustituye la eliminación de una conversación de Responses.
Foundry escala **por sesión,**, no por réplica: la asignación de CPU y RAM de la Lección 4 se factura
por cada entorno aislado activo, incluido el tiempo inactivo hasta su suspensión. Comprueba la [disponibilidad regional de los agentes hospedados
y los precios](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#limits-pricing-and-availability)
antes de elegir una región de implementación. No se necesitan opciones de vista previa para este ejercicio.
Para invocar el agente automáticamente según un temporizador o un evento, consulta [Lección 10: rutinas](../lesson-10-routines/README.md) (en versión preliminar).
Para las comprobaciones de evaluación de solicitudes de incorporación de cambios, pruebas de humo, implementaciones por etapas y promoción, consulta
[Lección 13: CI/y CD para agentes](../lesson-13-agent-cicd/README.md).

---

## 2. ¿Agente hospedado, agente de indicaciones o entorno de Copilot?

En [la Lección 1](../lesson-1-agent-design/README.md#choosing-an-agent-type), elegiste un tipo de agente
antes de elegir los detalles de implementación. Un **agente hospedado** se refiere a *dónde se ejecuta el agente*, pero
la elección del tipo y del entorno de ejecución también determina **quién se encarga de la orquestación**. Que Foundry lo hospede
no significa que Foundry defina el flujo de control de tu código.

| Opción en Foundry | ¿Quién se encarga de la orquestación? | Qué debes mantener | Elígelo cuando |
|---|---|---|---|
| **Agente de indicaciones** | Foundry coordina el modelo configurado y las herramientas compatibles | Una definición versionada: modelo, instrucciones y herramientas | La configuración cubre la tarea |
| **Agente de indicaciones con el entorno de Microsoft Copilot (en versión preliminar)** | Microsoft opera el ciclo administrado, las herramientas, las aptitudes, el espacio de trabajo aislado y la delegación integrada a subagentes | La definición del agente de indicaciones y las herramientas y aptitudes revisadas | Necesitas trabajo con herramientas, aptitudes, archivos o comandos en varios pasos, sin operar el entorno de ejecución |
| **Agente hospedado** | Eres responsable del marco de trabajo y del flujo de control de la aplicación; Foundry administra el hospedaje | Código, contenedor, dependencias, middleware y comportamiento de recuperación | Necesitas estado personalizado, ramificaciones, aprobaciones humanas, traspasos u orquestación multiagente |

El entorno es una **opción de ejecución para un agente de indicaciones**, y no otro tipo de agente. Los agentes de indicaciones,
con o sin el entorno, se invocan mediante la API de Responses. Elige un agente hospedado si
necesitas cambiar el marco de trabajo, las dependencias o el modelo de proceso, en lugar de configurar el
ciclo administrado. La resiliencia de larga duración para agentes hospedados pasó a estar disponible de forma general el
**28 de octubre de 2026**; tu aplicación sigue necesitando puntos de control y protección contra acciones duplicadas.
No se habilita simplemente por conservar una conversación.

> **Punto clave:** El entorno de Microsoft Copilot en Foundry está **(en versión preliminar)**. Selecciónalo únicamente al
> crear el agente; no se admite cambiar un agente existente. No se admite el uso de modelos propios, y Microsoft no recomienda este entorno de ejecución en versión preliminar para cargas de trabajo de producción.
> No se admite el uso de modelos propios, y Microsoft no recomienda este entorno de ejecución en versión preliminar para cargas de trabajo de producción.

Mantén separada la decisión sobre los datos. **Los hosts de capacidades** siguen determinando dónde residen los datos compatibles de Agent Service,
independientemente del tipo de agente que elijas; no seleccionan el motor de orquestación.
El espacio de trabajo de conversaciones del entorno no sustituye al almacenamiento persistente de resultados, y un
host de capacidades no es un interruptor para redirigir todos los archivos del entorno aislado ni los datos de herramientas externas.
Revisa el límite de almacenamiento y aprobación de cada servicio conectado.

Copilot Studio también ofrece el entorno de Microsoft Copilot junto con su entorno estándar.
La creación mediante lenguaje natural, **(en versión preliminar,)**, las aptitudes, los hooks, Code Interpreter nativo y la memoria,
**(en versión preliminar,)** tienen sus propios requisitos de soporte y facturación basada en el uso mediante Copilot Credits.
La actualización de Studio, **(en versión preliminar,)** crea un nuevo agente con entorno a partir de un agente estándar, en lugar de
cambiar el agente existente en el mismo lugar.
No traslades las limitaciones de la versión preliminar ni las suposiciones de facturación de Foundry a otra plataforma.

---

## 3. Agentes hospedados y hosts de capacidades

**Los agentes hospedados y los hosts de capacidades resuelven problemas distintos.**

**Los agentes hospedados** proporcionan el entorno de ejecución administrado por Microsoft, incluido el proceso, el escalado,
la identidad, la observabilidad y la administración de sesiones. No **necesitas** hosts de capacidades simplemente para ejecutar
un agente hospedado.

**Los hosts de capacidades** solo son necesarios cuando quieres que Agent Service use **recursos
de tu propiedad** en lugar del almacenamiento administrado por Microsoft. Si te satisface el almacenamiento predeterminado administrado por Microsoft, la búsqueda vectorial y la persistencia de conversaciones,
no se requiere **ninguna configuración de host de capacidades
..**

Si tu organización exige **soberanía de datos, controles de cumplimiento o almacenamiento en tus propios recursos de
Azure Cosmos DB, Azure Storage y Azure AI Search**, ,
configura hosts de capacidades para conectar Agent Service con esos recursos.
Elige las redes por separado: se admiten redes privadas con la configuración básica o estándar,
sujeto a los [requisitos de red](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options).

En una frase:

> Un **agente hospedado** se refiere a *dónde se ejecuta el agente*. . Un **host de capacidades** se refiere a *dónde residen los datos de
> tu agente*.

| Aspecto | Agente hospedado | Host de capacidades |
|---------|--------------|-----------------|
| Proceso / escalado / identidad | ✅ Proporcionados | — |
| Observabilidad / seguimiento | ✅ Proporcionada | — |
| Administración de sesiones de conversación y de hilos | ✅ Proporcionada | Redirige *la ubicación de almacenamiento* |
| Dónde se almacena el historial de conversaciones | Administrado por Microsoft de forma predeterminada | Tu Azure Cosmos DB |
| Dónde se almacenan los archivos cargados | Administrado por Microsoft de forma predeterminada | Tu cuenta de Azure Storage |
| Dónde se almacenan las incrustaciones vectoriales | Administrado por Microsoft de forma predeterminada | Tu Azure AI Search |
| ¿Es necesario para ejecutar un agente? | Solo si eliges el tipo de agente hospedado | ❌ No: es opcional |
| ¿Es necesario para la soberanía de datos? / ¿Almacenamiento propio? | ❌ No basta por sí solo | ✅ Sí |

---

## 4. Configuración básica y estándar del agente

Foundry describe las dos configuraciones de datos como **configuración** básica **y** estándar del agente.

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

### Cuándo mantener la configuración básica (sin host de capacidades)

- Desarrollo, creación de prototipos y pruebas.
- Herramientas internas para las que el almacenamiento administrado por Microsoft cumple con tu política de gestión de datos.
- Quieres la forma más rápida de tener un agente funcional con la menor infraestructura posible.

### Cuándo necesitas la configuración estándar (Hosts de capacidades)

- **Soberanía de datos** : los datos compatibles de Agent Service deben permanecer en tu suscripción de Azure y en la/región correspondiente.
- **Control de seguridad** : debes usar tus propias cuentas de almacenamiento, bases de datos y servicios de búsqueda.
- **Cumplimiento** : tienes requisitos normativos u organizativos sobre dónde residen los datos.

Las redes privadas por sí solas no requieren la configuración estándar. Tanto la configuración básica como la estándar admiten
redes virtuales propias; la configuración estándar, además, coloca los datos compatibles del agente en tus recursos.

> **Recomendación de Microsoft:** usa *cuentas y* proyectos de Foundry independientes para la configuración estándar y la/configuración básica. Las definiciones de agentes, los archivos, las conversaciones y los almacenes vectoriales existentes
> no se **migran
> al cambiar el almacenamiento. No experimentes con el proyecto funcional de la Lección 4.** al cambiar el almacenamiento. No experimentes con el proyecto funcional de la Lección 4.

---

## 5. Cómo funcionan los hosts de capacidades

Un **host de capacidades** es un subrecurso que se configura en **dos ámbitos:**: la cuenta de **Foundry**
y el proyecto de **Foundry.**. Indica a Agent Service dónde almacenar y procesar los datos del agente:
el historial de conversaciones, las cargas de archivos y los almacenes vectoriales.

Hay dos reglas que son especialmente importantes:

1. **Cuenta antes que proyecto.** No puedes crear un host de capacidades de proyecto si antes no existe un
   host de capacidades a nivel de cuenta.
2. **La configuración no se hereda.** Agent Service lee realmente el host de capacidades del **proyecto** para decidir qué recursos de almacenamiento,
   conversaciones/y vectores/utilizar. Las conexiones a nivel de cuenta
   no se *usan* automáticamente en un proyecto: el host de capacidades del proyecto debe
   hacer referencia a ellas explícitamente.

### Conexiones necesarias para una configuración estándar

Los hosts de capacidades hacen referencia a **conexiones** (creadas en el ámbito de la cuenta o del proyecto de Foundry/del proyecto) que apuntan a
tus recursos de Azure:

| Propiedad del host de capacidades | Almacena | Tu recurso de Azure |
|--------------------------|--------|---------------------|
| `threadStorageConnections` | Definiciones de agentes e historial de conversaciones | Azure Cosmos DB |
| `storageConnections` | Cargas de archivos / almacenamiento de blobs | Cuenta de Azure Storage |
| `vectorStoreConnections` | Incrustaciones vectoriales para recuperación/búsqueda | Azure AI Search |
| `aiServicesConnections` *(opcional)* | Tus propias implementaciones de modelos | Azure OpenAI |

Cada conexión debe tener `authType`, `category`, `target` (la URL del punto de conexión del servicio, **no el**, ID del recurso,
y debe incluir)el ID completo del recurso de Azure `metadata.ResourceId` (; de lo contrario, Agent Service) no podrá resolver el recurso en tiempo de ejecución.
no podrá resolver el recurso en tiempo de ejecución.

### Configuración de los hosts de capacidades (del plano de control)

Para un entorno de prueba nuevo, usa la [plantilla Bicep de configuración estándar de Microsoft](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup).
. Aprovisiona o conecta los servicios de almacenamiento, configura las conexiones y las asignaciones de roles,
y crea los hosts de capacidades en el orden necesario. Lee los parámetros de la plantilla **antes de**
implementarla: elige la `gpt-5.1` versión y la capacidad del modelo compatibles con tu región en lugar de
aceptar un modelo predeterminado, y revisa los recursos de telemetría opcionales. Esto puede generar cargos
aunque nadie invoque el agente. Usa la [configuración de red privada](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
en lugar de la plantilla de red pública cuando sea necesario.

Las siguientes **Azure Resource Manager** solicitudes ilustran solo los dos recursos de host de capacidades
; no **no** crean los servicios de respaldo, los permisos ni las conexiones. Primero
crea el **host de capacidades de la cuenta** y espera a que se aprovisione correctamente:

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": { "capabilityHostKind": "Agents" }
}
```

Luego crea el host de capacidades del **proyecto** que hace referencia a tus conexiones:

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
> - **Un host de capacidades por ámbito.** Un segundo en el mismo ámbito devuelve `409 Conflict`.
> - **No se pueden actualizar.** Para cambiar la configuración, debes **eliminar y volver a crear** el host de capacidades.
> - **La eliminación es destructiva.** Al eliminar un host de capacidades, se quita el acceso de los agentes a los archivos, las
>   conversaciones y los almacenes vectoriales a los que apuntaba.

### Verifica que funcione

Después de la configuración, ejecuta una conversación de prueba y confirma que:

- Las conversaciones aparecen en **tu Azure Cosmos DB**.
- Los archivos cargados aparecen en **tu cuenta de Azure Storage**.
- Los datos vectoriales aparecen en **tu índice de Azure AI Search**.

---

## 6. Administración de la memoria y el contexto

La «administración de sesiones» (es una característica de Hosted Agent) y la cuestión de «dónde se almacenan los hilos» (de un host de capacidades
se) combinan para proporcionar a tu agente **memoria**:

- Una **conversación** de Foundry contiene elementos de chat ordenados. Como alternativa, la API de Responses puede
  encadenar llamadas mediante `previous_response_id`, como en las pruebas rápidas de la lección 4. Esto no es lo
  mismo que almacenar un estado de proceso arbitrario ni recordar todos los chats anteriores.
- En la configuración **básica**, del hilo, el/estado de la conversación se almacena en almacenamiento administrado por Microsoft.
- En la configuración **estándar**, ese mismo estado se conserva en **tu Azure Cosmos DB** mediante
  `threadStorageConnections` — lo que proporciona un historial de conversaciones duradero, consultable y soberano.

El hilo de **ChatKit** de la lección 4 es un registro separado en la base de datos SQLite del backend. Sus
elementos recientes se reproducen en la siguiente solicitud. Un host de capacidades no **traslada** esa
base de datos, los seguimientos, el tráfico de MCP ni los datos de herramientas externas a Cosmos DB. Ten en cuenta esas copias
por separado al diseñar las políticas de retención, acceso y eliminación.

**Memoria a largo plazo (en versión preliminar).** Una conversación recuerda un chat. Para recordar los datos de un usuario
en conversaciones distintas, usa un almacén de memoria de Foundry, que se trata en
[la lección 14](../lesson-14-memory-and-skills/README.md).

---

## 7. Lista de comprobación de gobernanza y seguridad

Usa esta lista de comprobación al pasar un agente hospedado del prototipo a producción:

- [ ] **Documenta el tipo de agente y la opción de runtime;** no pongas en producción runtimes en versión preliminar, como el
      entorno de Microsoft Copilot **(en versión preliminar)** en Foundry.
- [ ] **Decide entre la configuración básica y la estándar** usando las preguntas de §4; documenta la decisión.
- [ ] **Soberanía de datos:** si es necesaria, configura los hosts de capacidades para que el historial de conversaciones
      ((Cosmos DB),)los archivos ((Storage))y los vectores ((AI Search)) permanezcan en tu suscripción,/en tu región.
- [ ] **Redes privadas:** elige una configuración de red virtual propia compatible para la configuración básica o
      estándar, y revisa las dependencias salientes en lugar de dar por sentado que todo el tráfico de herramientas permanece
      dentro de tu red.
- [ ] **RBAC:** concede los privilegios mínimos. Para crear hosts de capacidades se necesita el rol **Contributor** en la
      cuenta de Foundry; para asignar acceso a tus recursos de Azure se necesita el rol **User Access Administrator**
      o **Owner**.
- [ ] **Gobernanza de herramientas MCP hospedadas:** revisa todos los servidores MCP a los que puede llamar tu agente y establece un
      **modo de aprobación** (consulta §8). Nunca expongas una herramienta externa sin revisar a un agente de producción.
- [ ] **Observabilidad:** confirma que el seguimiento/y la telemetría estén habilitados ((lección 3)) para que puedas auditar las llamadas a herramientas.
- [ ] **Costos:** Los recursos propios ((Cosmos DB, AI Search, Storage)) se facturan a *tu* suscripción;
      dimensiona y supervisa estos recursos. La configuración básica incluye el almacenamiento en el servicio administrado.

---

## 8. Herramientas MCP hospedadas y flujos de trabajo de aprobación

El agente de incorporación para desarrolladores de la lección 4 ya usa una **herramienta MCP hospedada** —el
[servidor MCP de Microsoft Learn](https://learn.microsoft.com/en-us/training/support/mcp) —, agregado con:

```python
client.get_mcp_tool(
    name="microsoft_learn",
    url="https://learn.microsoft.com/api/mcp",
    approval_mode="never_require",
)
```

El **Model Context Protocol ((MCP))** es un estándar abierto que permite a un agente descubrir herramientas y llamarlas
mediante una interfaz uniforme. **Las herramientas MCP hospedadas** permiten que Foundry llame a un servidor MCP en nombre del
agente. En producción importan dos mecanismos de gobernanza:

- **`approval_mode`** — controla si quien llama, que es una persona,/debe aprobar cada invocación de herramienta.
  - `never_require` es práctico para un servidor de confianza y de solo lectura como Microsoft Learn.
  - En el caso de servidores que pueden **escribir** o acceder a sistemas confidenciales, exige aprobación para que la llamada se
    revise antes de ejecutarse. Este es tu **flujo de trabajo de aprobación**.
- **Lista de servidores permitidos** — conecta solo servidores MCP que hayas revisado y en los que confíes. Trata una dirección
  URL de MCP como cualquier otra dependencia de producción.

> **Ejercicio de diseño:** cambia la política sobre el papel a `always_require`. ¿Dónde mostrarías
> el nombre y los argumentos de la herramienta, autenticarías al revisor y enviarías su aprobación o rechazo
> de vuelta al agente? El adaptador ChatKit de solo texto de la lección 4 no **implementa** ese proceso de ida y vuelta;
> cambiar solo la marca no crea una interfaz de confirmación.

---

## Qué se ha validado

Verificado el 10 de diciembre de 2026 con `azd` 1.40.2 y `azure.ai.agents` 1.3.1 en un proyecto desechable de
Microsoft Foundry, usando el agente de la lección 4.

- **Ejecutado en directo:** `azd ai agent endpoint show`, `files list`, `monitor`, `sessions stop`, `sessions delete` y `delete --force`.
- **Ejecuta en directo mediante el SDK, no la CLI,:** para crear, enumerar y mostrar una sesión. La latencia de inicio de sesión en el
  equipo de prueba hizo que las llamadas equivalentes a `azd ai agent sessions create`, `list` y `show` fallaran de forma intermitente, así que
  los comandos exactos de [Operar un agente hospedado implementado](#operate-a-deployed-hosted-agent) no se han
  verificado en directo para esos tres subcomandos ((aunque sí aparecen en la ayuda de la CLI)).
- **No ejecutado:** una configuración estándar con hosts de capacidades ((secciones 3 a 5),)almacenamiento propio y la
  lista de comprobación de gobernanza. Considera esas secciones como pautas de diseño y comprueba cada comando en la página de
  Learn enlazada antes de ejecutarlo en tu entorno.

---

## Ejercicios prácticos

1. **Clasifica una situación.** Para cada uno de estos casos, decide si corresponde a una configuración *básica* o *estándar* y justifica tu decisión:
   (a) una demostración de hackatón; (b) un asistente de incorporación sanitaria que maneja información de identificación personal; (c) un bot interno de
   preguntas frecuentes; (d) un agente bancario que debe mantener todos los datos en la región.
2. **Asigna el almacenamiento.** Para el agente de la lección 4, indica qué propiedad del host de capacidades almacenaría
   su (a) historial de chat; (b) archivos de empleados cargados; (c) incrustaciones vectoriales.
3. **Diseña un flujo de trabajo de aprobación.** Añade al agente una herramienta MCP hipotética para «crear un ticket de Jira».
   ¿Qué `approval_mode` usarías y por qué?
4. **Compensación de costos.** Escribe dos o tres frases sobre las implicaciones en los costos de pasar de una configuración básica
   a una estándar para un agente con mucho tráfico.
5. **Clasifica una situación: agente de indicaciones, agente de indicaciones + entorno de Copilot o agente hospedado.**
   Elige para (a) un bot de preguntas frecuentes que usa herramientas de búsqueda compatibles; (b) un experimento exclusivo de la versión preliminar que investiga
   archivos con aptitudes y comandos de shell; y (c) un flujo de trabajo de incorporación en producción con middleware
   personalizado, aprobaciones y derivaciones a especialistas. Explica quién se encarga de la orquestación y por qué el
   entorno de Microsoft Copilot **(en versión preliminar)** en Foundry no es una opción para producción.

---

## Recursos

- [Plantilla de Bicep de configuración estándar y requisitos previos](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup)
- [Hosts de capacidades — Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/capability-hosts)
- [Configuración de agente estándar (preparación empresarial integrada)](https://learn.microsoft.com/azure/foundry/agents/concepts/standard-agent-setup)
- [Usa tus propios recursos](https://learn.microsoft.com/azure/foundry/agents/how-to/use-your-own-resources)
- [Configura el entorno de tu agente (configuración básica frente a estándar)](https://learn.microsoft.com/azure/foundry/agents/environment-setup)
- [Configura redes privadas para Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
- [Agrega una conexión a tu proyecto](https://learn.microsoft.com/azure/foundry/how-to/connections-add)
- [Servidor MCP de Microsoft Learn](https://learn.microsoft.com/training/support/mcp)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Información general de Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agentes de indicaciones en Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Usa el entorno de Microsoft Copilot con agentes de indicaciones (en versión preliminar)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Anuncio del entorno de Microsoft Copilot y resiliencia de los agentes hospedados](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agentes con tecnología del entorno de Microsoft Copilot en Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Compara los agentes declarativos y los de motor personalizado para Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integración de Microsoft Agent Framework con Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Resiliencia para agentes hospedados de larga duración](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)
- [Opciones de red para Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options)
- [Agente hospedado en tu propio clúster de AKS (en versión preliminar)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks) — consulta [la lección 8](../lesson-8-hosted-agents-on-aks/README.md)
- [Entornos en Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview)
- [Actualiza al entorno de Microsoft Copilot en Copilot Studio (en versión preliminar)](https://learn.microsoft.com/en-us/microsoft-copilot-studio/upgrade-to-microsoft-copilot-from-standard-harness)

---

**Limpieza:** Si aprovisionaste un laboratorio dedicado, revisa sus recursos y elimina el grupo de recursos del
laboratorio al terminar. Eliminar solo el agente no detiene la facturación de sus recursos BYO de
búsqueda, base de datos, almacenamiento o supervisión. No elimines los recursos compartidos.

**Anterior:** [Lección 4 — Implementación de agentes](../lesson-4-agentdeployment/README.md) &nbsp;·&nbsp; **Siguiente:** [Lección 6 — Caja de herramientas de Microsoft](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Descargo de responsabilidad**:
Este documento ha sido traducido utilizando el servicio de traducción automática [Co-op Translator](https://github.com/Azure/co-op-translator). Aunque nos esforzamos por la precisión, tenga en cuenta que las traducciones automatizadas pueden contener errores o inexactitudes. El documento original en su idioma nativo debe considerarse la fuente autorizada. Para información crítica, se recomienda una traducción profesional humana. No somos responsables de cualquier malentendido o interpretación errónea que surja del uso de esta traducción.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->