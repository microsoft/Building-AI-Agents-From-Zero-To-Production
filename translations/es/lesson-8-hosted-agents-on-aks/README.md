# Lección 8: Agentes hospedados en tu propio clúster de AKS (Vista previa)

En [Lección 4](../lesson-4-agentdeployment/README.md) implementaste un agente hospedado y Microsoft
Foundry lo ejecutó por ti. En [Lección 5](../lesson-5-hosted-agents-production/README.md) aprendiste
a gobernarlo. Para muchos equipos, ese es el punto adecuado para detenerse.

Algunas organizaciones tienen un requisito más: **las cargas de trabajo de los agentes deben ejecutarse dentro del
límite de Kubernetes que ya operan**, con sus propias redes, políticas, supervisión y
planificación de capacidad. La función de Foundry **agente hospedado en tu propio clúster de AKS** también llamada
**Trae tu propio AKS (BYO AKS)**, está diseñada para ese caso. Tu agente se ejecuta en un clúster de Azure
Kubernetes Service (AKS) que te pertenece, y **Foundry Agent Service sigue siendo el lugar donde
lo implementas, versionas y lo invocas**.

> **Vista previa.** La función de agente hospedado en tu propio clúster de AKS está en **versión preliminar pública**. Se aplican los
> [Términos de uso complementarios para las versiones preliminares de Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> ; el conjunto de funciones puede cambiar, y el ejemplo de Microsoft se describe como *no* una
> plantilla lista para producción. También requiere una suscripción y una región habilitadas para la
> versión preliminar. Los nodos de AKS, la implementación del modelo, el registro de contenedores, el almacenamiento y la telemetría generan
> **cargos de Azure**.

> **Qué se valida en este repositorio.** La herramienta de comprobación previa, el agente de ejemplo, el
> manifiesto y las pruebas de esta lección se cubren con comprobaciones de CI sin conexión y sin una cuenta de Azure.
> La imagen del contenedor se compiló localmente: `/readiness` devolvió HTTP 200 y la comprobación de estado de Docker
> se superó. El flujo de trabajo hospedado en GitHub aún no se ha ejecutado. Los pasos de
> aprovisionamiento, implementación y verificación del clúster siguen Microsoft Learn y el
> ejemplo oficial, pero este curso **no los ha ejecutado de extremo a extremo**: requieren una
> suscripción habilitada para la versión preliminar y nodos de AKS facturables. En particular, la `gpt-5.1` implementación con
> `FoundryChatClient` es la opción de este curso; el ejemplo oficial usa `gpt-oss-120b`. Consulta el
> [artículo sobre disponibilidad de funciones](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
> para conocer el estado actual antes de planificar en función de una característica.

## Objetivos de aprendizaje

Al terminar esta lección, podrás:

- Decidir cuándo hospedar un agente en **tu propio clúster de AKS** en vez de usar el hospedaje administrado por Foundry.
- Explicar **quién opera cada elemento** (Foundry, tú y Azure) y qué **identidades** participan.
- Enumerar las **limitaciones de la versión preliminar** que afectan tu diseño antes de empezar a construir.
- **Comprobar si un clúster de AKS** cumple los requisitos documentados con una herramienta de comprobación previa ejecutable.
- Leer un `azure.yaml` que conecta un proyecto de Foundry a un clúster e implementa un **contenedor**
  de agente hospedado.
- Implementar, invocar y supervisar el agente, y saber qué partes debes supervisar tú mismo.

---

## Requisitos previos

1. Completaste [Lección 4](../lesson-4-agentdeployment/README.md) (y sabes qué es un agente hospedado)
   y leíste [Lección 5](../lesson-5-hosted-agents-production/README.md).
2. Una suscripción y una región de Azure **habilitadas para la versión preliminar de BYO AKS**. Para permitir que Foundry cree
   sus identidades auxiliares y asignaciones de roles, tu cuenta necesita **Propietario**, o
   **Colaborador** además de **Administrador de control de acceso basado en roles**, en la suscripción.
   Un administrador puede aprovisionarlas previamente; consulta
   [preparar recursos manualmente](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources).
3. Cuota para una implementación de `gpt-5.1` Global Standard y para el grupo de nodos de agentes de AKS.
4. Herramientas locales: Azure CLI, **Azure Developer CLI (`azd`) 1.27.1 o posterior**, Python 3.13,
   `kubectl` y Azure `kubelogin`.
5. Las extensiones que usa la versión preliminar:

   ```bash
   az extension add --name aks-preview --upgrade
   az extension add --name application-insights --upgrade
   azd extension install microsoft.foundry --source azd
   ```

Para las partes sin conexión de esta lección (la herramienta de comprobación previa y las pruebas) solo necesitas las
dependencias del curso desde la raíz del repositorio (`python -m pip install -r requirements.txt`).

---

## 1. ¿Por qué hospedar agentes en tu propio clúster de AKS?

Considéralo como elegir **dónde se ejecuta el cómputo**. El código del agente, el protocolo Responses y
la forma de llamar al agente siguen siendo los mismos. Solo cambia quién es el propietario de las máquinas subyacentes.

| Elige... | Cuándo |
|---|---|
| **Hospedaje administrado por Foundry** (Lecciones 4 y 5) | Quieres reducir al mínimo el trabajo operativo. Microsoft ejecuta la infraestructura de hospedaje. Es la opción predeterminada y ofrece más funciones. |
| **Tu propio clúster de AKS** (esta lección) | La política exige que las cargas de trabajo se ejecuten dentro de tu límite de Kubernetes; ya tienes prácticas de gobernanza, redes, supervisión y capacidad de AKS; o necesitas redes, identidades, almacenamiento y registro administrados por el cliente para el cómputo del agente. |

La responsabilidad es **compartida**:

| Microsoft administra | Tú administras |
|---|---|
| Foundry Agent Service y sus API | El clúster de AKS, los grupos de nodos, las versiones de Kubernetes y las imágenes de los nodos |
| La implementación y actualización de los componentes de Foundry instalados en tu clúster | Redes virtuales, DNS, rutas, firewalls y puntos de conexión privados |
| La orquestación de agentes y el enrutamiento de invocaciones autenticadas | Identidades administradas, asignaciones de roles, almacenamiento y Azure Container Registry |
| El estado del servicio de Foundry | El código del agente, las imágenes de contenedor, la capacidad del clúster y tu propia supervisión |

> **Punto clave:** BYO AKS te transfiere las **operaciones** a ti. Si nadie de tu equipo quiere aplicar revisiones a las imágenes de los
> nodos y dimensionar los grupos de nodos, quédate con el hospedaje administrado por Foundry.

---

## 2. Cómo funciona

Foundry sigue siendo el **punto de entrada al servicio**. El agente se ejecuta como una carga de trabajo de Kubernetes en un
grupo de nodos dedicado y aislado de tu clúster. Los componentes instalados por Foundry (una extensión de AKS)
convierten las implementaciones de agentes en recursos de Kubernetes y les enrutan las solicitudes.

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

| Identidad | Propósito |
|---|---|
| **Tú (el operador)** | Creas la configuración de hospedaje e implementas agentes. No se usa en el agente en ejecución. |
| **Identidad administrada de hospedaje** | Foundry la usa para instalar y administrar los componentes de Foundry en tu clúster. |
| **Identidad administrada de carga de trabajo** | Las cargas de trabajo de los agentes la usan para acceder al almacenamiento de instantáneas de sesión. |
| **Identidad de kubelet de AKS** | Autentica el nodo cuando extrae la imagen del agente de Azure Container Registry. El contenedor del agente no extrae su propia imagen. |
| **Identidad de instancia del agente** | La identidad del agente implementado. Necesita acceso a tu **modelo**. |

Las sesiones de los agentes se suspenden y reanudan archivando el directorio principal de cada sesión en una
cuenta de almacenamiento **que te pertenece**. Microsoft administra su contenido, que puede cambiar o eliminarse
sin previo aviso. Trátalo como estado de la plataforma, no como un lugar para tus propios datos.

Lee el artículo completo sobre [la arquitectura](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
para conocer los flujos de red, TLS interno y la gestión de certificados.

---

## 3. Comprueba los límites antes de empezar a construir

Muchas funciones de agentes hospedados funcionan igual en ambas opciones de hospedaje, pero no todas. Planifica
teniendo en cuenta estas diferencias (estado de la versión preliminar a diciembre de 2026; vuelve a consultar siempre el
[artículo sobre disponibilidad de funciones](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)).

**No disponible en la versión preliminar:**

- **Implementar desde el código fuente.** La función de la Lección 4 `azure.yaml` usa `codeConfiguration`. En AKS,
  debes proporcionar una **imagen de contenedor** en su lugar; por eso esta lección tiene su propio
  [`Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile).
- Publicación directa en Microsoft 365 Copilot y Teams.
- Comandos de cómputo de sesión y puertos de sesión expuestos.
- Gobernanza de Azure Policy para la salida de red, instantáneas de memoria al inicio y el catálogo de aptitudes privado.
- El **arnés de Microsoft Copilot**. es un entorno de ejecución para agentes de indicaciones (consulta
  [Lección 5](../lesson-5-hosted-agents-production/README.md#2-hosted-agent-prompt-agent-or-copilot-harness)),
  así que no se aplica en este caso.

**Disponible, con diferencias:**

- Las sesiones simultáneas dependen de **la capacidad de tu grupo de nodos**, y no de un límite fijo de la plataforma.
- La política de salida de red está disponible, salvo para los encabezados respaldados por secretos.
- Terraform funciona como **Terraform independiente** pero no a través de `azd`.
- Los registros de terceros (JFrog, Harbor) funcionan mediante un proveedor de credenciales de Kubernetes que
  instales en los nodos.

**Problema conocido:** en Japan West, Poland Central, Switzerland West, UK West y West Central US,
el tráfico de Foundry a tu clúster usa la red **pública** incluso con una red
virtual personalizada.

---

## 4. Paso 1: Comprueba tu clúster

Un clúster que casi cumple los requisitos falla tarde y lentamente. La versión preliminar requiere ajustes específicos, así que
compruébalos primero. Esta lección incluye [`aks_preflight.py`](../../../lesson-8-hosted-agents-on-aks/aks_preflight.py), una pequeña herramienta que
lee la salida de `az aks show` e informa sobre cada requisito documentado como **APROBADO**, **NO APROBADO**
o **ADVERTENCIA**.

| Área | Requisito |
|---|---|
| Clúster | AKS **Estándar** (no Automatic), Kubernetes **1.31 o posterior**, identidad administrada (no una entidad de servicio) |
| Redes | **Azure CNI Overlay** o **Azure CNI Pod Subnet**, con **política de red** habilitada (kubenet y Azure CNI Node Subnet no son compatibles) |
| Identidad | **Emisor OIDC** y **Workload Identity** habilitadas |
| Grupo de agentes | Un grupo **de usuario** dedicado en **Azure Linux** con **`KataVmIsolation`**, al menos un nodo, imagen de nodo `AKSAzureLinux-V3katagen2-202608.14.0` o posterior, y la etiqueta `agents.ai.azure.com/sandbox-node=true` |
| Estado | Tanto el clúster **como** el grupo de agentes indican `Succeeded` |
| Región | El clúster está en la **misma región** que la cuenta de Foundry, en la misma suscripción |

Ejecútala en tu clúster (en modo de solo lectura; solo realiza llamadas `az aks show`):

```bash
python lesson-8-hosted-agents-on-aks/aks_preflight.py \
  --resource-group <aks-resource-group> --name <aks-name> --foundry-location <region>
```

O ejecútala con una salida guardada, sin acceso a Azure:

```bash
az aks show --resource-group <aks-resource-group> --name <aks-name> --output json > cluster.json
python lesson-8-hosted-agents-on-aks/aks_preflight.py --cluster-json cluster.json
```

Así se ve un clúster con algunos errores (este es un ejemplo sintético):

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

El código de salida es `0` si no hay errores, `1` si un requisito no se cumple y `2` si no se puede leer
el clúster, para que puedas usarla en una canalización. Nunca imprime identificadores de suscripción ni de recursos.

> **Un resultado satisfactorio es necesario, pero no suficiente.** La herramienta no comprueba las reglas de redes ni del
> firewall, los permisos, la cuota ni la habilitación de la versión preliminar.

¿No tienes un clúster compatible? El repositorio oficial de ejemplo,
[`Azure-Samples/foundry-hosted-agents-on-your-aks`](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks),
incluye un `provision_aks` script que crea uno (Azure CNI Overlay, OIDC, Workload Identity
y un grupo de nodos de espacio aislado Kata). Ejecútalo una vez sin `-Apply` para revisar primero el plan y, después, ejecuta
la comprobación previa en el resultado.

---

## 5. Paso 2: Planifica las redes y los permisos

Foundry debe poder acceder a tu clúster y tus agentes deben poder acceder a sus dependencias. Revisa las
[reglas de red y del firewall](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
**antes de** aprovisionar. Estos son los puntos que suelen ser más importantes:

- **Entrada.** Foundry accede al `foundry-router` servicio del clúster. Con
  redes privadas, permite TCP 443 desde la subred delegada de Foundry (de `/27` o una subred mayor
  delegada a `Microsoft.App/environments`) su equilibrador de carga interno. Si tu cuenta de Foundry
  no usa la inyección de redes virtuales privadas (y está en una de las regiones con problemas conocidos que se indican abajo,),
  Foundry usa un equilibrador de carga **público** en su lugar: permite TCP 443 a su IP desde la
  `AzureMachineLearning` etiqueta de servicio (`AzureCloud` en East US 2 y Sweden Central); no
  coloques un proxy ni un firewall de aplicaciones web que termine TLS delante de él.
- **Salida.** Permite la extensión de AKS, Microsoft Container Registry, Microsoft Entra ID,
  tu registro, el almacenamiento de instantáneas de sesión, la telemetría y los puntos de conexión de Foundry. No apliques
  inspección de TLS al plano de control de AKS, Microsoft Container Registry ni al inicio de sesión de Entra.
- **Bloquear estos puntos de conexión puede hacer que se agoten los tiempos de espera del aprovisionamiento o de las actualizaciones de extensiones**, por lo que una
  implementación `azd provision` atascada suele deberse a un problema de firewall.

---

## 6. Paso 3: Lee el agente y el manifiesto

El ejemplo es deliberadamente pequeño para que el **hospedaje** sea la lección, no el agente.

**[`agent/main.py`](../../../lesson-8-hosted-agents-on-aks/agent/main.py)** es un agente normal de Microsoft Agent Framework servido por
`ResponsesHostServer`, igual que en la Lección 4. La única adición es una herramienta,
`describe_runtime`, que informa sobre datos del proceso que responde, (el nombre del host y la versión de Python
y si hay variables de servicio de Kubernetes). Las instrucciones le dicen al modelo que informe
solo lo que devuelve la herramienta, así que el agente nunca *afirma* que se ejecuta en AKS sin pruebas.

**[`agent/Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile)** crea la imagen. Una imagen de agente alojado debe escuchar
en el puerto **8088** y responder `/readiness`, como hace la de la Lección 4.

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
  Sin esto, `azd` no crea esa conexión. (Si creas el recurso de Foundry en el
  portal de Azure y eliges **Clúster de AKS conectado**, el portal realiza la conexión y tú
  eliminas este bloque.)
- `docker` con `remoteBuild: true` implementa un **contenedor**. No hay `codeConfiguration`,
  porque la implementación desde el código fuente no es compatible con AKS.
- La implementación del modelo es `gpt-5.1`, el estándar del curso. La muestra oficial de Microsoft usa
  `gpt-oss-120b` y cambia las bibliotecas cliente para ello; esta muestra conserva el mismo
  `FoundryChatClient` que el resto del curso.

> **Nota.** La cuenta de Foundry y el clúster de AKS deben estar en la **misma región** y la misma
> suscripción. Establece `AZURE_LOCATION` en la región del clúster.

---

## 7. Paso 4: aprovisionar e implementar

Ejecuta estos comandos desde `lesson-8-hosted-agents-on-aks`. Crean recursos facturables. Sustituye los
marcadores de posición por tus propios valores y **nunca los confirmes en el repositorio**; `azd` almacena los valores del entorno en una
carpeta ignorada por `.azure/` git.

**1. Habilita la versión preliminar en el shell donde se ejecuta `azd provision`:**

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_BYO_AKS = "true"
```

```bash
export AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true
```

**2. Crea un entorno y asígnalo a tu clúster:**

```bash
azd env new <environment-name> --subscription "<subscription-id>" --location "<aks-region>"
azd env set AKS_RESOURCE_ID "<aks-resource-id>"
azd env set AZURE_RESOURCE_GROUP "<foundry-resource-group-name>"
```

**3. Aprovisiona Foundry (la cuenta, el proyecto, el modelo y la conexión de AKS), y luego implementa el agente:**

```bash
azd provision
azd deploy
azd ai agent show --output json
```

Continúa cuando el JSON contenga `instance_identity.principal_id`. Esa es la **instancia del agente
identidad** del paso 2.

**4. Concede al agente acceso al modelo.** La extensión no asigna este rol por ti. Usa
la **instancia del agente** principal, no la identidad de hospedaje o de carga de trabajo, y delimita el ámbito a la
cuenta de Foundry que aloja la implementación del modelo:

```bash
az role assignment create \
  --assignee-object-id "<agent-instance-principal-id>" \
  --assignee-principal-type ServicePrincipal \
  --role "Cognitive Services OpenAI User" \
  --scope "<model-hosting-foundry-account-resource-id>"
```

**5. Comprueba que esté listo y habla con el agente:**

```bash
azd ai agent doctor
azd ai agent invoke --new-session "Remember the test word ORCHID. Reply with a brief acknowledgment."
azd ai agent invoke "What test word did I ask you to remember?"
azd ai agent invoke "Where are you running?"
```

La segunda respuesta debe incluir `ORCHID`, lo que demuestra que la sesión de Foundry conservó la
conversación. `azd ai agent doctor` no prueba las llamadas al modelo, así que la invocación es la prueba real.
Las asignaciones de roles pueden tardar unos minutos en propagarse; si la primera llamada falla con un
error de autorización, espera y vuelve a intentarlo.

---

## 8. Paso 5: verificar y operar

Usa **comandos de solo lectura** para ver cómo Foundry implementó tu agente. Foundry administra estos
recursos, así que puedes inspeccionarlos, pero no modificarlos.

Las tres herramientas de Kubernetes (`az aks get-credentials`, `kubelogin` y `kubectl`) deben usar todas
el **mismo archivo kubeconfig**. Esta lección usa un archivo dedicado para que los comandos no puedan cambiar los contextos de tus
otros clústeres, y establece `KUBECONFIG` para que todas las herramientas puedan encontrarlo. Una variable de entorno
solo dura durante la sesión de shell actual, así que ejecuta todos estos comandos en una sola sesión.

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
`foundry-router` servicio debe tener una IP de equilibrador de carga (no `<pending>`) y su pod debe
estar `Ready`. La `.azure/` carpeta está ignorada por git, así que el archivo kubeconfig nunca terminará en una confirmación.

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
| La invocación falla con un error de autorización del modelo | El rol está asignado al **principal de la** instancia del agente y su ámbito es la **cuenta que aloja el modelo**; espera a que se propague |
| Aún no hay `instance_identity.principal_id` ninguno | La implementación no ha terminado. Espera y vuelve a ejecutar `azd ai agent show --output json` y `azd ai agent doctor` |
| Foundry no puede acceder al clúster | `foundry-router` tiene una IP de equilibrador de carga, la regla de entrada coincide con ella y la región no aparece en la lista de problemas conocidos |
| Foundry no reconoce la configuración de AKS `azd` | Estableciste `AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true` en **ese** shell, y tu `microsoft.foundry` extensión es compatible con BYO AKS (la muestra oficial señala que es posible que el paquete estándar aún no incluya una funcionalidad en versión preliminar) |
| `kubectl` muestra el clúster equivocado o te pide iniciar sesión | `KUBECONFIG` apunta al archivo de la lección **en este shell**. Ejecuta `kubectl config current-context`, luego ejecuta `kubelogin convert-kubeconfig -l azurecli` de nuevo |

Consulta la
[guía oficial de solución de problemas](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
para obtener diagnósticos más detallados.

Para conocer las puertas de evaluación de solicitudes de incorporación de cambios, las pruebas de humo y la promoción escalonada de versiones de agentes, consulta
[Lección 13: CI/CD para agentes](../lesson-13-agent-cicd/README.md).

Para conocer las puertas de evaluación de solicitudes de incorporación de cambios, las pruebas de humo y la promoción escalonada de versiones de agentes, consulta
[Lección 13: CI/CD para agentes](../lesson-13-agent-cicd/README.md).

---

## 9. Limpiar

Los nodos de AKS, el registro, el almacenamiento y la implementación del modelo seguirán generando costos hasta que los elimines
Cuando termines, sigue el proceso aprobado de tu organización; por ejemplo, elimina el
grupo de recursos que contiene los recursos de Foundry:

```bash
az group delete --name <foundry-resource-group-name> --yes --no-wait
```

Elimina el clúster de AKS por separado si lo creaste para esta lección y borra el archivo
kubeconfig local para que no queden credenciales del clúster. No elimines recursos que no sean tuyos.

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

Las pruebas comprueban todos los requisitos previos (y que cada uno pueda fallar), tanto las grafías de propiedades de Azure CLI como las de
ARM REST, que el informe nunca muestre ID de recursos, los invariantes del manifiesto
(conecta AKS, implementa un contenedor, no `codeConfiguration`), y que el agente se inicie y responda
`/readiness` en el proceso. CI también ejecuta `azd ai agent doctor --local-only` en el manifiesto.

---

## Ejercicios prácticos

1. **Detecta el error.** Guarda la salida de `az aks show` para un clúster de prueba y ejecuta la comprobación previa.
   Corrige cada comprobación fallida o explica por qué no puedes cambiarla en un clúster existente.
2. **Elige un entorno de hospedaje.** Para (a) una demostración de hackatón, (b) un banco cuya política exige que toda la capacidad de cómputo esté dentro de
   Kubernetes en su propia suscripción, y (c) un equipo sin experiencia en Kubernetes, decide entre
   el hospedaje administrado por Foundry y tu propio clúster de AKS, y justifica tu decisión.
3. **Lee el manifiesto.** En `azure.yaml`, busca la línea que determina dónde se ejecuta el agente. ¿Qué
   ocurre con el mismo `azure.yaml` si la eliminas?
4. **Identifica las identidades.** Para cada paso (extracción de la imagen, instantánea de sesión, llamada al modelo e instalación de la extensión de
   Foundry), indica qué identidad lo lleva a cabo.
5. **Convierte un agente de la Lección 4.** ¿Qué tienes que cambiar en el `azure.yaml` de la Lección 4 para implementar
   su agente en AKS, y qué funciones de la Lección 4 perderías?

---

## Recursos

- [Agente alojado en tu propio clúster de AKS (versión preliminar)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
- [Inicio rápido: implementar un agente alojado en AKS (versión preliminar)](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [Requisitos previos y requisitos de AKS (versión preliminar)](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [Arquitectura y recursos (versión preliminar)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
- [Disponibilidad de características y limitaciones (versión preliminar)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [Configurar las reglas de red y firewall para BYO-AKS (versión preliminar)](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
- [Preparar manualmente los recursos para agentes alojados en tu clúster de AKS](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources)
- [Solucionar problemas de agentes alojados en tu propio clúster de AKS](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
- [Muestra oficial: foundry-hosted-agents-on-your-aks](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks)
- [Agentes alojados en Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Documentación de Azure Kubernetes Service](https://learn.microsoft.com/azure/aks/)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Descargo de responsabilidad**:
Este documento ha sido traducido utilizando el servicio de traducción automática [Co-op Translator](https://github.com/Azure/co-op-translator). Aunque nos esforzamos por la precisión, tenga en cuenta que las traducciones automatizadas pueden contener errores o inexactitudes. El documento original en su idioma nativo debe considerarse la fuente autorizada. Para información crítica, se recomienda una traducción profesional humana. No somos responsables de cualquier malentendido o interpretación errónea que surja del uso de esta traducción.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->