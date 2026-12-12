# Lección 8: Agentes hospedados en su propio clúster de AKS (Vista previa)

En [Lección 4](../lesson-4-agentdeployment/README.md) implementó un agente hospedado y Microsoft
Foundry lo ejecutó por usted. En [Lección 5](../lesson-5-hosted-agents-production/README.md) aprendió a gobernarlo. Para muchos equipos, ese es el punto adecuado para detenerse.
Algunos equipos tienen un requisito más:

Algunas organizaciones tienen un requisito más: **las cargas de trabajo de los agentes deben ejecutarse dentro del
límite de Kubernetes que ya operan**, con sus propias redes, políticas, supervisión y
planificación de capacidad. La característica de Foundry **agente hospedado en su propio clúster de AKS** también llamada
**traiga su propio AKS (BYO AKS)**, está diseñada para ese caso. El agente se ejecuta en un clúster de Azure
Kubernetes Service (AKS) que usted posee, y **Foundry Agent Service sigue siendo el lugar donde
lo implementa, administra sus versiones y lo invoca**.

> **Vista previa.** La característica de agente hospedado en su propio clúster de AKS está en **versión preliminar pública**. Se aplican los
> [Términos de uso complementarios de las versiones preliminares de Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> ; el conjunto de características puede cambiar, y el propio ejemplo de Microsoft se describe como *no* una
> plantilla lista para producción. También necesita una suscripción y una región habilitadas para la
> versión preliminar. Los nodos de AKS, la implementación del modelo, el registro de contenedores, el almacenamiento y la telemetría generan
> **cargos de Azure**.

> **Qué se ha validado en este repositorio.** La herramienta de comprobación previa, el agente de ejemplo, el
> manifiesto y las pruebas de esta lección están cubiertos por comprobaciones de CI sin conexión que no requieren una cuenta de Azure.
> La imagen del contenedor se compiló localmente: `/readiness` devolvió HTTP 200 y la comprobación de estado de Docker
> se completó correctamente. El flujo de trabajo hospedado en GitHub aún no se ha ejecutado. Los pasos de
> aprovisionamiento, implementación y verificación del clúster siguen Microsoft Learn y el
> ejemplo oficial, pero este curso **no los ha ejecutado de principio a fin**: requieren una
> suscripción habilitada para la versión preliminar y nodos de AKS facturables. En particular, la `gpt-5.1` implementación con
> `FoundryChatClient` es la opción elegida en este curso; el ejemplo oficial usa `gpt-oss-120b`. Consulte el
> [artículo sobre la disponibilidad de características](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
> para conocer el estado actual antes de planificar en torno a una característica.

## Objetivos de aprendizaje

Al final de esta lección podrá:

- Decidir cuándo hospedar un agente en **su propio clúster de AKS** en lugar de usar el hospedaje administrado por Foundry.
- Explicar **quién opera cada componente** (Foundry, usted y Azure) y qué **identidades** intervienen.
- Enumerar las **limitaciones de la versión preliminar** que afectan al diseño antes de empezar a construir.
- **Comprobar un clúster de AKS** con respecto a los requisitos documentados mediante una herramienta de comprobación previa ejecutable.
- Leer un `azure.yaml` que conecta un proyecto de Foundry a un clúster e implementa un **contenedor**
  con el agente hospedado.
- Implementar, invocar y supervisar el agente, y saber qué componentes debe supervisar usted mismo.

---

## Requisitos previos

1. Completó [Lección 4](../lesson-4-agentdeployment/README.md) (y sabe qué es un agente hospedado)
   y leyó [Lección 5](../lesson-5-hosted-agents-production/README.md).
2. Una suscripción y una región de Azure **habilitadas para la versión preliminar de BYO AKS**. Para permitir que Foundry cree
   sus identidades de soporte y asignaciones de roles, su cuenta necesita el rol **Propietario**, o
   **Colaborador** además de **Administrador de control de acceso basado en roles**, en la suscripción.
   Un administrador puede aprovisionarlos previamente; consulte
   [preparar recursos manualmente](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources).
3. Cuota para una `gpt-5.1` implementación Global Standard y para el grupo de nodos del agente de AKS.
4. Herramientas locales: Azure CLI, **Azure Developer CLI (`azd`) 1.27.1 o posterior**, Python 3.13,
   `kubectl` y Azure `kubelogin`.
5. Las extensiones que usa la versión preliminar:

   ```bash
   az extension add --name aks-preview --upgrade
   az extension add --name application-insights --upgrade
   azd extension install microsoft.foundry --source azd
   ```

Para las partes de esta lección que funcionan sin conexión (la herramienta de comprobación previa y las pruebas) solo necesita las
dependencias del curso desde la raíz del repositorio (`python -m pip install -r requirements.txt`).

---

## 1. ¿Por qué hospedar agentes en su propio clúster de AKS?

Piense en ello como elegir **dónde se ejecuta el cómputo**. El código del agente, el protocolo Responses y
la forma de invocarlo no cambian. Solo cambia quién es responsable de las máquinas subyacentes.

| Elija... | Cuándo |
|---|---|
| **Hospedaje administrado por Foundry** (Lecciones 4 y 5) | Quiere reducir al mínimo el trabajo operativo. Microsoft ejecuta la infraestructura de hospedaje. Esta es la opción predeterminada y ofrece más características. |
| **Su propio clúster de AKS** (esta lección) | La política exige que las cargas de trabajo se ejecuten dentro de su límite de Kubernetes; ya cuenta con prácticas de gobernanza de AKS, redes, supervisión y capacidad; o necesita que el cliente administre las redes, las identidades, el almacenamiento y el registro del cómputo del agente. |

La responsabilidad es **compartida**:

| Microsoft administra | Usted administra |
|---|---|
| Foundry Agent Service y sus API | El clúster de AKS, los grupos de nodos, las versiones de Kubernetes y las imágenes de los nodos |
| La implementación y actualización de los componentes de Foundry instalados en su clúster | Las redes virtuales, el DNS, las rutas, los firewalls y los puntos de conexión privados |
| La orquestación de agentes y el enrutamiento autenticado de invocaciones | Las identidades administradas, las asignaciones de roles, el almacenamiento y Azure Container Registry |
| El estado del servicio de Foundry | El código del agente, las imágenes de contenedor, la capacidad del clúster y su propia supervisión |

> **Punto clave:** BYO AKS transfiere las **operaciones** a usted. Si nadie en su equipo quiere aplicar revisiones a las
> imágenes de los nodos ni ajustar el tamaño de los grupos de nodos, siga usando el hospedaje administrado por Foundry.

---

## 2. Cómo funciona

Foundry sigue siendo el **punto de entrada del servicio**. El agente se ejecuta como una carga de trabajo de Kubernetes en un
grupo de nodos dedicado y aislado del clúster. Los componentes instalados por Foundry (una extensión de AKS)
traducen las implementaciones de agentes a recursos de Kubernetes y enrutan las solicitudes a ellos.

```mermaid
flowchart LR
    Client[Your app or azd] -->|invoke| FAS[Foundry Agent Service]
    subgraph YOURS["Your Azure subscription"]
        subgraph AKS["Your AKS cluster"]
            Router[foundry-router]
            Pool["Agent node pool<br/>(Kata sandbox)"]
        end
        ACR[(Container Registry)]
        Store[(Session snapshot storage)]
        Model[(Model deployment)]
    end
    FAS -->|authenticated request| Router --> Pool
    Pool -->|workload identity| Model
    Pool --> Store
    ACR -->|kubelet pulls image| Pool
```

Cinco identidades mantienen separadas las responsabilidades. Saber cuál es cuál ahorra horas de
depuración:

| Identidad | Función |
|---|---|
| **Usted (el operador)** | Crea la configuración de hospedaje e implementa agentes. No se usa para el agente en ejecución. |
| **Identidad administrada de hospedaje** | Foundry la usa para instalar y administrar los componentes de Foundry en el clúster. |
| **Identidad administrada de carga de trabajo** | Las cargas de trabajo de los agentes la usan para acceder al almacenamiento de instantáneas de sesión. |
| **Identidad de kubelet de AKS** | Autentica el nodo cuando este extrae la imagen del agente de Azure Container Registry. El contenedor del agente no extrae su propia imagen. |
| **Identidad de instancia del agente** | La identidad del agente implementado. Necesita acceso a su **modelo**. |

Las sesiones de los agentes se suspenden y reanudan archivando el directorio principal de cada sesión en una
cuenta de almacenamiento **de su propiedad**. Microsoft administra su contenido, que puede cambiarse o eliminarse
sin previo aviso. Trátelo como estado de la plataforma, no como un lugar para sus propios datos.

Lea el artículo completo sobre [la arquitectura](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
para conocer los flujos de red, TLS interno y la administración de certificados.

---

## 3. Compruebe los límites antes de construir

Muchas características de los agentes hospedados funcionan igual con ambas opciones de hospedaje, pero no todas. Planifique
teniendo en cuenta estas diferencias (estado de la versión preliminar a diciembre de 2026; vuelva a consultar siempre el
[artículo sobre la disponibilidad de características](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)).

**No se admite en la versión preliminar:**

- **Implementación desde el código fuente.** usa `azure.yaml` de la lección 4 `codeConfiguration`. En AKS,
  debe proporcionar una **imagen de contenedor** en su lugar; por eso esta lección tiene su propia
  [`Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile).
- Publicación directa en Microsoft 365 Copilot y Teams.
- Comandos de cómputo de sesión y puertos de sesión expuestos.
- Gobernanza de Azure Policy para el tráfico de salida, instantáneas de memoria al inicio y el catálogo de aptitudes privadas.
- El **entorno de ejecución de Microsoft Copilot**. es un entorno de ejecución para agentes de indicaciones (consulte
  [Lección 5](../lesson-5-hosted-agents-production/README.md#2-hosted-agent-prompt-agent-or-copilot-harness)),
  por lo que no corresponde aquí.

**Disponible, con diferencias:**

- Las sesiones simultáneas dependen de la **capacidad de su grupo de nodos**, y no de un límite fijo de la plataforma.
- La política de tráfico de salida de red está disponible, excepto para encabezados respaldados por secretos.
- Terraform funciona como **Terraform independiente** pero no mediante `azd`.
- Los registros de terceros (JFrog, Harbor) funcionan mediante un proveedor de credenciales de Kubernetes que usted
  instala en los nodos.

**Problema conocido:** En las regiones Japan West, Poland Central, Switzerland West, UK West y West Central US,
el tráfico de Foundry a su clúster usa la red **pública** incluso con una red virtual personalizada
.

---

## 4. Paso 1: Compruebe su clúster

Un clúster que casi cumple los requisitos puede fallar tarde y lentamente. La versión preliminar requiere configuraciones específicas, así que
compruébelas primero. Esta lección incluye [`aks_preflight.py`](../../../lesson-8-hosted-agents-on-aks/aks_preflight.py), una pequeña herramienta que
lee la salida de `az aks show` e informa cada requisito documentado como **APROBADO**, **ERROR**
o **ADVERTENCIA**.

| Área | Requisito |
|---|---|
| Clúster | AKS **Estándar** (no Automático), Kubernetes **1.31 o posterior**, identidad administrada (no una entidad de servicio) |
| Redes | **Azure CNI Overlay** o **Azure CNI Pod Subnet**, con **política de red** habilitada (kubenet y Azure CNI Node Subnet no son válidos) |
| Identidad | **Emisor OIDC** y **Workload Identity** habilitadas |
| Grupo de agentes | Un grupo **de usuario** dedicado en **Azure Linux** con **`KataVmIsolation`**, al menos un nodo, una imagen de nodo `AKSAzureLinux-V3katagen2-202608.14.0` o posterior y la etiqueta `agents.ai.azure.com/sandbox-node=true` |
| Estado | Tanto el clúster **como** el grupo de agentes indican `Succeeded` |
| Región | El clúster está en la **misma región** que la cuenta de Foundry, en la misma suscripción |

Ejecútela en el clúster (es de solo lectura; solo llama a `az aks show`):

```bash
python lesson-8-hosted-agents-on-aks/aks_preflight.py \
  --resource-group <aks-resource-group> --name <aks-name> --foundry-location <region>
```

O ejecútela con una salida guardada, sin ningún acceso a Azure:

```bash
az aks show --resource-group <aks-resource-group> --name <aks-name> --output json > cluster.json
python lesson-8-hosted-agents-on-aks/aks_preflight.py --cluster-json cluster.json
```

Este es el aspecto de un clúster con algunos errores (es un ejemplo sintético):

```text
AKS preflight for cluster 'aks-demo'
[PASS] Kubernetes version: 1.36.3 meets the 1.31 minimum
[PASS] AKS Standard: SKU Base is supported
[FAIL] Network plugin: kubenet isn't supported; use Azure CNI Overlay or Azure CNI Pod Subnet (kubenet and Azure CNI Node Subnet fail)
[FAIL] Network policy: Network policy is not enabled on the cluster
[PASS] Cluster identity: Managed identity (SystemAssigned)
[FAIL] OIDC issuer: Enable the OIDC issuer (--enable-oidc-issuer)
[PASS] Workload Identity: Enabled
[PASS] Cluster provisioning: Succeeded
[PASS] Agent pool 'sandbox': mode: User mode
[PASS] Agent pool 'sandbox': OS: Azure Linux
[PASS] Agent pool 'sandbox': Kata isolation: workloadRuntime KataVmIsolation
[PASS] Agent pool 'sandbox': nodes: 1 node(s)
[FAIL] Agent pool 'sandbox': node image: AKSAzureLinux-V3katagen2-202607.30.1 is older than AKSAzureLinux-V3katagen2-202608.14.0; upgrade the node image
[PASS] Agent pool 'sandbox': provisioning: Succeeded
[PASS] Region match: Cluster and Foundry account are both in westus2
11 passed, 4 failed, 0 warning(s)
```

El código de salida es `0` si no hay errores, `1` si falla un requisito y `2` si no se puede leer el clúster
, así que puede usarla en una canalización. Nunca muestra identificadores de suscripción ni de recursos.

> **Un resultado satisfactorio es necesario, pero no suficiente.** La herramienta no comprueba las reglas de red ni las del
> firewall, los permisos, la cuota ni la habilitación de la versión preliminar.

¿No tiene un clúster compatible? El repositorio oficial de ejemplos,
[`Azure-Samples/foundry-hosted-agents-on-your-aks`](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks),
incluye un `provision_aks` script que crea uno (Azure CNI Overlay, OIDC, Workload Identity
y un grupo de nodos aislado con Kata). Ejecútelo una vez sin `-Apply` para revisar primero el plan y, después, ejecute
la comprobación previa en el resultado.

---

## 5. Paso 2: Planifique las redes y los permisos

Foundry debe poder acceder al clúster y los agentes deben poder acceder a sus dependencias. Revise las
[reglas de red y del firewall](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
**antes** de aprovisionar. Estos son los aspectos que suelen ser más importantes:

- **Entrada.** Foundry accede al `foundry-router` servicio en el clúster. Con redes
  privadas, permita TCP 443 desde la subred delegada de Foundry (con `/27` una subred de ese tamaño o mayor
  delegada a `Microsoft.App/environments`) su equilibrador de carga interno. Si su cuenta de Foundry
  no usa la inserción de redes virtuales privadas (y en las regiones con problemas conocidos que se indican más abajo),
  Foundry usa un equilibrador de carga **público** en su lugar: permita TCP 443 a su dirección IP desde la
  `AzureMachineLearning` etiqueta de servicio (`AzureCloud` en East US 2 y Sweden Central); y no
  coloque delante un proxy o firewall de aplicaciones web que termine TLS.
- **Salida.** Permita la extensión de AKS, Microsoft Container Registry, Microsoft Entra ID,
  su registro, el almacenamiento de instantáneas de sesión, la telemetría y sus puntos de conexión de Foundry. No aplique
  inspección TLS al plano de control de AKS, Microsoft Container Registry ni al inicio de sesión de Entra.
- **El bloqueo de estos puntos de conexión puede hacer que se agote el tiempo de espera del aprovisionamiento o de las actualizaciones de extensiones**, por lo que un
  atascado `azd provision` suele indicar un problema con el firewall.

---

## 6. Paso 3: Lea el agente y el manifiesto

El ejemplo es deliberadamente pequeño para que el **hospedaje** sea el tema de la lección, no el agente.

**[`agent/main.py`](../../../lesson-8-hosted-agents-on-aks/agent/main.py)** es un agente normal de Microsoft Agent Framework servido por
`ResponsesHostServer`, exactamente como en la lección 4. La única adición es una herramienta,
`describe_runtime`, que informa datos sobre el proceso que responde: (nombre del host, versión de Python
y si están presentes las variables de servicio de Kubernetes). Las instrucciones indican al modelo que informe
solo lo que devuelve la herramienta, así que el agente nunca *afirma* que se ejecuta en AKS sin pruebas.

**[`agent/Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile)** crea la imagen. Una imagen de agente alojado debe escuchar
en el puerto **8088** y responder `/readiness`, como en la lección 4.

**[`azure.yaml`](../../../lesson-8-hosted-agents-on-aks/azure.yaml)** es donde aparece BYO AKS. Importan tres partes:

```yaml
services:
  ai-project:
    host: azure.ai.project
    agentHosting:
      clusterResourceId: ${AKS_RESOURCE_ID}   # connects the Foundry project to your cluster
    deployments:
      - name: gpt-5.1                         # azd creates the model deployment
        ...
  aks-agent:
    host: azure.ai.agent
    kind: hosted
    project: agent
    docker:
      path: Dockerfile
      remoteBuild: true                       # build the image in ACR, not on your machine
```

- `agentHosting.clusterResourceId` indica `azd` a qué clúster conectar el proyecto de Foundry.
  Sin ella, `azd` no crea esa conexión. (Si creas el recurso de Foundry en el
  portal de Azure y eliges **Clúster de AKS conectado**, el portal crea la conexión y tú
  eliminas este bloque.)
- `docker` con `remoteBuild: true` implementa un **contenedor**. No hay `codeConfiguration`,
  porque la implementación desde el código fuente no es compatible con AKS.
- La implementación del modelo es `gpt-5.1`, el estándar del curso. El ejemplo oficial de Microsoft usa
  `gpt-oss-120b` y cambia las bibliotecas cliente para ello; este ejemplo mantiene el mismo
  `FoundryChatClient` que el resto del curso.

> **Nota.** La cuenta de Foundry y el clúster de AKS deben estar en la **misma región** y la misma
> suscripción. Establece `AZURE_LOCATION` en la región del clúster.

---

## 7. Paso 4: Aprovisionar e implementar

Ejecuta estos comandos desde `lesson-8-hosted-agents-on-aks`. Crean recursos facturables. Sustituye los
marcadores de posición por tus propios valores y **no los confirmes nunca en el repositorio**; `azd` almacena los valores del entorno en una
carpeta ignorada por git `.azure/` .

**1. Habilita la versión preliminar en el shell donde se ejecuta `azd provision`:**

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_BYO_AKS = "true"
```

```bash
export AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true
```

**2. Crea un entorno y conéctalo a tu clúster:**

```bash
azd env new <environment-name> --subscription "<subscription-id>" --location "<aks-region>"
azd env set AKS_RESOURCE_ID "<aks-resource-id>"
azd env set AZURE_RESOURCE_GROUP "<foundry-resource-group-name>"
```

**3. Aprovisiona Foundry (cuenta, proyecto, modelo y conexión a AKS), y luego implementa el agente:**

```bash
azd provision
azd deploy
azd ai agent show --output json
```

Continúa cuando el JSON contenga `instance_identity.principal_id`. Esa es la **instancia del agente
identidad** del paso 2.

**4. Concede al agente acceso al modelo.** La extensión no te asigna este rol. Usa
la **instancia del agente** como principal, no la identidad de alojamiento ni la de carga de trabajo, y limita el ámbito a la
cuenta de Foundry que aloja la implementación del modelo:

```bash
az role assignment create \
  --assignee-object-id "<agent-instance-principal-id>" \
  --assignee-principal-type ServicePrincipal \
  --role "Cognitive Services OpenAI User" \
  --scope "<model-hosting-foundry-account-resource-id>"
```

**5. Comprueba que esté listo e interactúa con el agente:**

```bash
azd ai agent doctor
azd ai agent invoke --new-session "Remember the test word ORCHID. Reply with a brief acknowledgment."
azd ai agent invoke "What test word did I ask you to remember?"
azd ai agent invoke "Where are you running?"
```

La segunda respuesta debe incluir `ORCHID`, lo que indica que la sesión de Foundry conservó la
conversación. `azd ai agent doctor` no prueba las llamadas al modelo, así que la invocación es la prueba real.
Las asignaciones de roles pueden tardar unos minutos en propagarse; si la primera llamada falla con un
error de autorización, espera e inténtalo de nuevo.

---

## 8. Paso 5: Verificar y operar

Usa **comandos de solo lectura** para ver cómo Foundry ha implementado tu agente. Foundry administra estos
recursos, así que revísalos, pero no los modifiques.

Las tres herramientas de Kubernetes (`az aks get-credentials`, `kubelogin` y `kubectl`) deben usar
el **mismo archivo kubeconfig**. Esta lección usa un archivo dedicado para que los comandos no puedan modificar los contextos de
otros clústeres, y establece `KUBECONFIG` para que todas las herramientas lo encuentren. Una variable de entorno
solo dura durante la sesión de shell actual, así que ejecuta todos estos comandos en una misma sesión.

```powershell
New-Item -ItemType Directory -Path .azure -Force | Out-Null
$env:KUBECONFIG = Join-Path $PWD.Path '.azure/lesson-kubeconfig'
az aks get-credentials --subscription "<subscription-id>" --resource-group "<aks-resource-group>" --name "<aks-name>" --file $env:KUBECONFIG
kubelogin convert-kubeconfig -l azurecli
kubectl get namespaces
kubectl -n foundry-system get svc foundry-router
kubectl -n foundry-system get pods -l app.kubernetes.io/component=router
```

```bash
mkdir -p .azure
export KUBECONFIG="$PWD/.azure/lesson-kubeconfig"
az aks get-credentials --subscription "<subscription-id>" --resource-group "<aks-resource-group>" --name "<aks-name>" --file "$KUBECONFIG"
kubelogin convert-kubeconfig -l azurecli
kubectl get namespaces
kubectl -n foundry-system get svc foundry-router
kubectl -n foundry-system get pods -l app.kubernetes.io/component=router
```

En la lista de espacios de nombres, busca `foundry-system` y el espacio de nombres de tu proyecto. El
`foundry-router` servicio debe tener una IP de balanceador de carga (no `<pending>`) y su pod debe
estar `Ready`. La `.azure/` carpeta está ignorada por git, así que el archivo kubeconfig nunca acaba en una confirmación.

Lee los registros del propio agente a través de Foundry, usando el ID de sesión que muestra `invoke`:

```bash
azd ai agent monitor --session-id "<session-id>" --type system --tail 100
azd ai agent monitor --session-id "<session-id>" --type console --tail 100
```

En AKS, la observabilidad tiene dos capas. Foundry registra **trazas de invocación del lado del servicio** en el recurso de
Application Insights conectado a tu proyecto. **Tú** eres responsable del estado de los nodos,
Kubernetes, la red, el registro y el almacenamiento, así como de cualquier recopilador de OpenTelemetry que ejecutes.

**Solución de problemas**

| Síntoma | Comprobación |
|---|---|
| `azd provision` o la instalación de la extensión agota el tiempo de espera | Reglas de salida para la extensión de AKS y los puntos de conexión de Microsoft Container Registry |
| `azd provision` falla con un error de permisos | Necesitas Owner o Contributor más Role Based Access Control Administrator. De lo contrario, pide a un administrador que [prepare los recursos manualmente](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) |
| La invocación falla con un error de autorización del modelo | El rol está asignado al **principal de la** instancia del agente y tiene como ámbito la **cuenta que aloja el modelo**; espera a que se propague |
| Aún no hay `instance_identity.principal_id` ninguno | La implementación no ha terminado. Espera y vuelve a ejecutar `azd ai agent show --output json` y `azd ai agent doctor` |
| Foundry no puede acceder al clúster | `foundry-router` tiene una IP de balanceador de carga, la regla de entrada coincide con ella y la región no está en la lista de problemas conocidos |
| El ajuste de AKS no se reconoce en `azd` | Estableciste `AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true` en **ese** shell, y tu `microsoft.foundry` extensión admite BYO AKS (el ejemplo oficial indica que es posible que el paquete estándar aún no incluya una capacidad en versión preliminar) |
| `kubectl` muestra el clúster incorrecto o te pide que inicies sesión | `KUBECONFIG` apunta al archivo de la lección **en este shell**. Ejecuta `kubectl config current-context`, luego ejecuta `kubelogin convert-kubeconfig -l azurecli` de nuevo |

Consulta la
[guía oficial de solución de problemas](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
para obtener diagnósticos más detallados.

Para ver puertas de evaluación de solicitudes de incorporación de cambios, pruebas de humo y promoción por etapas de versiones de agentes, consulta
[Lección 13: CI/CD para agentes](../lesson-13-agent-cicd/README.md).

Para ver puertas de evaluación de solicitudes de incorporación de cambios, pruebas de humo y promoción por etapas de versiones de agentes, consulta
[Lección 13: CI/CD para agentes](../lesson-13-agent-cicd/README.md).

---

## 9. Limpieza

Los nodos de AKS, el registro, el almacenamiento y la implementación del modelo siguen generando costos hasta que los elimines.
Cuando termines, sigue el proceso aprobado de tu organización, por ejemplo, eliminando el
grupo de recursos que contiene los recursos de Foundry:

```bash
az group delete --name <foundry-resource-group-name> --yes --no-wait
```

Elimina el clúster de AKS por separado si lo creaste para esta lección y quita el archivo
kubeconfig local para que no queden credenciales de clúster. No elimines recursos que no sean tuyos.

```powershell
Remove-Item .azure/lesson-kubeconfig -ErrorAction SilentlyContinue
Remove-Item Env:KUBECONFIG -ErrorAction SilentlyContinue
```

```bash
rm -f .azure/lesson-kubeconfig
unset KUBECONFIG
```

---

## Probar las partes sin conexión

Desde la raíz del repositorio:

```bash
python -m unittest -v tests.test_aks_hosting
```

Las pruebas comprueban todos los requisitos previos (y que cada uno pueda fallar), tanto las grafías de las propiedades de Azure CLI y
ARM REST, que el informe nunca muestre ID de recursos, los invariantes del manifiesto
(conecta AKS, implementa un contenedor, sin `codeConfiguration`), y que el agente se inicie y responda
`/readiness` en el mismo proceso. CI también ejecuta `azd ai agent doctor --local-only` en el manifiesto.

---

## Ejercicios prácticos

1. **Detecta el error.** Guarda la salida de `az aks show` para un clúster de prueba y ejecuta la comprobación previa.
   Corrige cada comprobación fallida o explica por qué no puedes cambiarla en un clúster existente.
2. **Elige un entorno de alojamiento.** Para (a) una demostración en un hackatón, (b) un banco cuya política exige que todo el cómputo se ejecute dentro de
   su propio Kubernetes de suscripción, y (c) un equipo sin experiencia en Kubernetes, decide entre
   el alojamiento administrado por Foundry y tu propio clúster de AKS, y justifica tu decisión.
3. **Lee el manifiesto.** En `azure.yaml`, busca la línea que determina dónde se ejecuta el agente. ¿Qué
   ocurre con el mismo `azure.yaml` si lo eliminas?
4. **Identifica las identidades.** Para cada paso (extracción de la imagen, instantánea de la sesión, llamada al modelo, instalación de la extensión de
   Foundry), indica qué identidad lo realiza.
5. **Convierte un agente de la lección 4.** ¿Qué debes cambiar en el `azure.yaml` de la lección 4 para implementar
   su agente en AKS y qué características de la lección 4 perderías?

---

## Recursos

- [Agente alojado en tu propio clúster de AKS (versión preliminar)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
- [Inicio rápido: Implementar un agente alojado en AKS (versión preliminar)](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [Requisitos previos y requisitos de AKS (versión preliminar)](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [Arquitectura y recursos (versión preliminar)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
- [Disponibilidad y limitaciones de las características (versión preliminar)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [Configurar las reglas de red y firewall para BYO-AKS (versión preliminar)](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
- [Preparar manualmente los recursos para agentes alojados en tu clúster de AKS](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources)
- [Solucionar problemas de agentes alojados en tu propio clúster de AKS](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
- [Ejemplo oficial: foundry-hosted-agents-on-your-aks](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks)
- [Agentes alojados en Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Documentación de Azure Kubernetes Service](https://learn.microsoft.com/azure/aks/)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Descargo de responsabilidad**:
Este documento ha sido traducido utilizando el servicio de traducción automática [Co-op Translator](https://github.com/Azure/co-op-translator). Aunque nos esforzamos por la precisión, tenga en cuenta que las traducciones automatizadas pueden contener errores o inexactitudes. El documento original en su idioma nativo debe considerarse la fuente autorizada. Para información crítica, se recomienda una traducción profesional humana. No somos responsables de cualquier malentendido o interpretación errónea que surja del uso de esta traducción.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->