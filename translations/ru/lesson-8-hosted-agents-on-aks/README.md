# Урок 8: размещённые агенты в собственном кластере AKS (Предварительная версия)

В [Уроке 4](../lesson-4-agentdeployment/README.md) вы развернули размещённого агента, а Microsoft
Foundry запустила его за вас. В [Уроке 5](../lesson-5-hosted-agents-production/README.md) вы
узнали, как управлять им. Для многих команд на этом можно остановиться.

Некоторым организациям требуется ещё кое-что: **рабочие нагрузки агентов должны выполняться в пределах
границ Kubernetes, которыми они уже управляют,**, со своими сетями, политиками, мониторингом и
планированием ресурсов. Функция Foundry **размещения агента в собственном кластере AKS** также называемая
**bring your own AKS (BYO AKS)**, предназначена именно для таких случаев. Ваш агент работает в кластере
Azure Kubernetes Service (AKS) которым вы владеете, а **Foundry Agent Service остаётся местом, где
вы развёртываете агента, управляете его версиями и вызываете его**.

> **Предварительная версия.** Размещение агента в собственном кластере AKS находится в **общедоступной предварительной версии**. Действуют
> [Дополнительные условия использования предварительных версий Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> набор возможностей может меняться, а собственный пример Microsoft описан как *не* готовый к
> использованию в рабочей среде шаблон. Кроме того, для него нужна подписка и регион, в которых доступна
> предварительная версия. За узлы AKS, развертывание модели, реестр контейнеров, хранилище и телеметрию
> **взимается плата Azure**.

> **Что проверено в этом репозитории.** Средство предварительной проверки, пример агента,
> манифест и тесты в этом уроке проверяются автономными проверками CI без учётной записи Azure.
> Образ контейнера был собран локально: `/readiness` вернул HTTP 200, а проверка работоспособности Docker
> завершилась успешно. Рабочий процесс на GitHub-hosted runner ещё не запускался. Шаги
> подготовки ресурсов, развёртывания и проверки кластера соответствуют Microsoft Learn и
> официальному примеру, но в рамках этого курса они **не выполнялись от начала до конца**: для них нужна подписка с включённой предварительной версией и
> платные узлы AKS. В частности, `gpt-5.1` развёртывание с помощью
> `FoundryChatClient` — выбор этого курса; в официальном примере используется `gpt-oss-120b`. Перед тем как планировать использование этой функции, проверьте
> [статью о доступности функции](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
> и уточните её текущий статус.

## Цели обучения

К концу этого урока вы сможете:

- Решать, когда следует размещать агента в **собственном кластере AKS,** а не использовать размещение под управлением Foundry.
- Объяснять, **кто за что отвечает** (— Foundry, вы или Azure —) и какие **удостоверения** при этом задействованы.
- Перечислять ограничения **предварительной версии,** которые следует учитывать при проектировании до начала разработки.
- **Проверять кластер AKS** на соответствие документированным требованиям с помощью запускаемого средства предварительной проверки.
- Изучать `azure.yaml` файл, связывающий проект Foundry с кластером и развёртывающий **контейнер**
  размещённого агента.
- Развёртывать, вызывать и отслеживать агента, а также понимать, за какими компонентами нужно следить самостоятельно.

---

## Предварительные требования

1. Пройдите [Урок 4](../lesson-4-agentdeployment/README.md) (и узнайте, что такое размещённый агент,)
   а также изучите [Урок 5](../lesson-5-hosted-agents-production/README.md).
2. Подписка и регион Azure, **в которых доступна предварительная версия BYO AKS**. Чтобы Foundry могла создать
   необходимые удостоверения и назначения ролей, вашей учётной записи нужна роль **Owner**, или
   **Contributor** и роль **Role Based Access Control Administrator**, на уровне подписки.
   Администратор может предварительно создать эти ресурсы вручную; см.
   [подготовка ресурсов вручную](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources).
3. Квота для развертывания `gpt-5.1` Global Standard и пула узлов агента AKS.
4. Локальные инструменты: Azure CLI, **Azure Developer CLI (`azd`) версии 1.27.1 или более поздней**, Python 3.13,
   `kubectl` и Azure `kubelogin`.
5. Расширения, используемые предварительной версией:

   ```bash
   az extension add --name aks-preview --upgrade
   az extension add --name application-insights --upgrade
   azd extension install microsoft.foundry --source azd
   ```

Для автономной части этого урока (средства предварительной проверки и тестов) вам нужны только
зависимости из корневого каталога репозитория (`python -m pip install -r requirements.txt`).

---

## 1. Зачем размещать агентов в собственном кластере AKS?

Представьте, что вы выбираете, **где будут выполняться вычисления**. Код агента, протокол Responses и
способ вызова агента останутся прежними. Меняется только владелец базовой инфраструктуры.

| Выбор… | Когда |
|---|---|
| **размещение под управлением Foundry** (Уроки 4 и 5) | Если вы хотите свести операционную работу к минимуму. Microsoft управляет инфраструктурой размещения. Это вариант по умолчанию с наибольшим набором функций. |
| **Собственный кластер AKS** (этот урок) | Политика требует, чтобы рабочие нагрузки выполнялись в пределах вашей среды Kubernetes; у вас уже есть процессы управления AKS, сетями, мониторингом и ресурсами; либо для вычислительных ресурсов агента необходимы управляемые клиентом сеть, удостоверения, хранилище и реестр. |

Ответственность **разделена**:

| Microsoft управляет | Вы управляете |
|---|---|
| Foundry Agent Service и его API | Кластером AKS, пулами узлов, версиями Kubernetes и образами узлов |
| Развёртыванием и обновлением компонентов Foundry, установленных в вашем кластере | Виртуальными сетями, DNS, маршрутами, брандмауэрами и частными конечными точками |
| Оркестрацией агентов и маршрутизацией вызовов с аутентификацией | Управляемыми удостоверениями, назначениями ролей, хранилищем и Azure Container Registry |
| Работоспособностью службы Foundry | Кодом агента, образами контейнеров, ресурсами кластера и собственным мониторингом |

> **Главное:** BYO AKS передаёт **эксплуатацию** вам. Если никто в вашей команде не хочет обновлять образы
> узлов и изменять размер пулов узлов, используйте размещение под управлением Foundry.

---

## 2. Как это работает

Foundry остаётся **точкой входа в службу**. Агент работает как нагрузка Kubernetes в
выделенном изолированном пуле узлов в вашем кластере. Установленные Foundry компоненты (расширение AKS)
преобразуют развертывания агентов в ресурсы Kubernetes и маршрутизируют к ним запросы.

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

Пять удостоверений разделяют зоны ответственности. Понимание того, какое из них за что отвечает, сэкономит часы
на отладке:

| Удостоверение | Назначение |
|---|---|
| **Вы (оператор)** | Создаёте конфигурацию размещения и развёртываете агентов. Не используется работающим агентом. |
| **Управляемое удостоверение размещения** | Foundry использует его для установки компонентов Foundry в вашем кластере и управления ими. |
| **Управляемое удостоверение рабочей нагрузки** | Используется рабочими нагрузками агентов для доступа к хранилищу снимков сеансов. |
| **Удостоверение kubelet AKS** | Используется для аутентификации узла при получении образа агента из Azure Container Registry. Контейнер агента не получает собственный образ. |
| **Удостоверение экземпляра агента** | Удостоверение самого развёрнутого агента. Ему нужен доступ к вашей **модели**. |

Сеансы агентов приостанавливаются и возобновляются путём архивирования домашнего каталога каждого сеанса в
учётной записи хранилища, **которой владеете вы**. Microsoft управляет её содержимым, которое может быть изменено или удалено
без уведомления. Считайте его состоянием платформы, а не местом для хранения собственных данных.

Полная версия [статьи об архитектуре](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
с описанием сетевых потоков, внутреннего TLS и обработки сертификатов.

---

## 3. Проверьте ограничения до начала разработки

Многие функции размещённых агентов работают одинаково при обоих вариантах размещения, но не все. Планируйте
с учётом этих различий (статус по состоянию на предварительную версию декабря 2026 года; всегда повторно проверяйте
[статью о доступности функции](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)).

**Не поддерживается в предварительной версии:**

- **Развёртывание из исходного кода.** В уроке 4 `azure.yaml` используется `codeConfiguration`. В AKS вы
  должны предоставить **образ контейнера** вместо этого, поэтому в этом уроке есть собственный
  [`Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile).
- Публикация непосредственно в Microsoft 365 Copilot и Teams.
- Команды вычислений сеанса и открытые порты сеанса.
- Управление через Azure Policy для исходящего трафика, снимки памяти при запуске и частный каталог навыков.
- Среда выполнения **Microsoft Copilot**. Это среда выполнения для агентов на основе промптов (см.
  [Урок 5](../lesson-5-hosted-agents-production/README.md#2-hosted-agent-prompt-agent-or-copilot-harness)),
  поэтому здесь она не применяется.

**Доступно, но с отличиями:**

- Количество одновременных сеансов зависит от **ёмкости пула узлов,**, а не от фиксированного ограничения платформы.
- Политика исходящего сетевого трафика доступна, за исключением заголовков, содержащих секреты.
- Terraform работает как **автономный** Terraform, но не через `azd`.
- Сторонние реестры (JFrog, Harbor) работают через поставщик учётных данных Kubernetes, который вы
  устанавливаете на узлах.

**Известная проблема:** В регионах Japan West, Poland Central, Switzerland West, UK West и West Central US
трафик от Foundry к вашему кластеру проходит по **общедоступной** сети, даже при использовании пользовательской виртуальной
сети.

---

## 4. Шаг 1. Проверьте кластер

Кластер, который почти соответствует требованиям, может завершить работу с ошибкой на позднем этапе. Для предварительной версии нужны определённые параметры, поэтому
сначала проверьте их. В этом уроке есть [`aks_preflight.py`](../../../lesson-8-hosted-agents-on-aks/aks_preflight.py), небольшое средство, которое
считывает вывод команды `az aks show` и сообщает статус каждого документированного требования: **PASS**, **FAIL**
или **WARN**.

| Область | Требование |
|---|---|
| Кластер | Уровень AKS **Standard** (не Automatic), Kubernetes **версии 1.31 или более поздней**, управляемое удостоверение (не субъект-служба) |
| Сеть | **Azure CNI Overlay** или **Azure CNI Pod Subnet**, с включённой **сетевой политикой** и (kubenet и Azure CNI Node Subnet не подходят) |
| Удостоверение | **Издатель OIDC** и **Workload Identity** включены |
| Пул агентов | Выделенный **пул User** на **Azure Linux** как минимум с одним узлом, образом узла **`KataVmIsolation`**, или более поздней версии и меткой `AKSAzureLinux-V3katagen2-202608.14.0` Состояние `agents.ai.azure.com/sandbox-node=true` |
| Кластер | и **пул агентов оба сообщают** Регион `Succeeded` |
| Кластер находится в | том же регионе, **что и учётная запись Foundry, в той же подписке** Запустите средство для своего кластера |

оно работает в режиме только для чтения и лишь вызывает (Or запустите его для сохранённых данных без доступа к Azure: `az aks show`):

```bash
python lesson-8-hosted-agents-on-aks/aks_preflight.py \
  --resource-group <aks-resource-group> --name <aks-name> --foundry-location <region>
```

Пример результата для кластера с несколькими ошибками:

```bash
az aks show --resource-group <aks-resource-group> --name <aks-name> --output json > cluster.json
python lesson-8-hosted-agents-on-aks/aks_preflight.py --cluster-json cluster.json
```

это синтетический пример (Код завершения —):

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

если ошибок нет, `0` если требование не выполнено, а `1` если кластер `2` невозможно прочитать; поэтому средство можно использовать в конвейере. Оно никогда не выводит идентификаторы подписки и ресурсов.
Успешная проверка необходима, но недостаточна

> **Средство не проверяет сетевые и.** правила брандмауэра, разрешения, квоты или доступность предварительной версии.
> Нет совместимого кластера? В официальном репозитории примеров

есть
[`Azure-Samples/foundry-hosted-agents-on-your-aks`](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks),
скрипт для его создания `provision_aks` Azure CNI Overlay, OIDC, Workload Identity (и пул изолированной среды Kata
. Сначала запустите его без)чтобы сначала просмотреть план, а затем выполните `-Apply` предварительную проверку полученного кластера.
5. Шаг 2. Спланируйте сеть и разрешения

---

## Foundry должна иметь доступ к кластеру, а ваши агенты — к своим зависимостям. Изучите

правила сети и брандмауэра
[до](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
**подготовки ресурсов. Чаще всего важны следующие моменты:** Входящий трафик

- **Foundry подключается к.** службе в кластере. При использовании частной `foundry-router` сети разрешите TCP 443 из делегированной подсети Foundry —
  подсети с префиксом (или более крупной — `/27` делегированной
  для её внутренней балансировки нагрузки. Если в вашей учётной записи Foundry `Microsoft.App/environments`) не используется внедрение в частную виртуальную сеть
  или она находится в одном из перечисленных ниже регионов с известной проблемой, (Foundry использует),
  общедоступную **балансировку нагрузки: разрешите TCP 443 на её IP-адрес с помощью** тега службы
  `AzureMachineLearning` в регионах East US 2 и Sweden Central (`AzureCloud` , а также не)размещайте перед ней прокси-сервер или брандмауэр веб-приложений, завершающий TLS.
  Исходящий трафик
- **Разрешите доступ для расширения AKS, Microsoft Container Registry, Microsoft Entra ID,.** вашего реестра, хранилища снимков сеансов, телеметрии и конечных точек Foundry. Не применяйте
  проверку TLS к плоскости управления AKS, Microsoft Container Registry или входу в Entra.
  Блокировка доступа к этим конечным точкам может привести к превышению времени ожидания при подготовке ресурсов или обновлении расширения,
- **поэтому**, застрявший
  процесс часто указывает на проблему с брандмауэром. `azd provision` 6. Шаг 3. Изучите агента и манифест

---

## Пример намеренно сделан небольшим, чтобы

размещение **было темой урока, а не сам агент.** — это обычный агент Microsoft Agent Framework, предоставляемый через

**[`agent/main.py`](../../../lesson-8-hosted-agents-on-aks/agent/main.py)** , как и в уроке 4. Единственное дополнение — один инструмент,
`ResponsesHostServer`, который сообщает сведения о процессе, отвечающем на запросы:
`describe_runtime`имя узла, версия Python (и наличие переменных службы Kubernetes
. Инструкции предписывают модели сообщать об этом).
только то, что возвращает инструмент, поэтому агент никогда не *утверждает* что работает в AKS без подтверждений.

**[`agent/Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile)** собирает образ. Образ агента, размещённого у вас, должен прослушивать
порт **8088** и отвечать `/readiness`, как это делает образ из урока 4.

**[`azure.yaml`](../../../lesson-8-hosted-agents-on-aks/azure.yaml)** появляется вариант BYO AKS. Важны три составляющие:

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

- `agentHosting.clusterResourceId` указывает `azd` кластер, к которому нужно подключить проект Foundry.
  Без этого `azd` не создаёт это подключение. (Если вы создаёте ресурс Foundry на
  портале Azure и выбираете **Подключённый кластер AKS**, портал создаёт подключение, и вы
  удаляете этот блок.)
- `docker` с `remoteBuild: true` развёртывает **контейнер**. Здесь нет `codeConfiguration`,
  поскольку развёртывание исходного кода в AKS не поддерживается.
- Развёртывание модели — это `gpt-5.1`, стандарт курса. В официальном примере Microsoft используется
  `gpt-oss-120b` и клиентские библиотеки заменяются на соответствующие ему; в этом примере сохраняется то же
  `FoundryChatClient` что и в остальной части курса.

> **Примечание.** Учётная запись Foundry и кластер AKS должны находиться в **одном регионе** и в одной
> подписке. Укажите в `AZURE_LOCATION` регион кластера.

---

## 7. Шаг 4. Подготовка ресурсов и развёртывание

Выполните эти команды из `lesson-8-hosted-agents-on-aks`. Они создают платные ресурсы. Замените
заполнители собственными значениями и **никогда не добавляйте их в систему контроля версий**; `azd` хранит значения среды в
папке, исключённой из Git. `.azure/` папке.

**1. Включите предварительную версию в оболочке, где выполняется `azd provision`:**

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_BYO_AKS = "true"
```

```bash
export AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true
```

**2. Создайте среду и укажите в ней свой кластер:**

```bash
azd env new <environment-name> --subscription "<subscription-id>" --location "<aks-region>"
azd env set AKS_RESOURCE_ID "<aks-resource-id>"
azd env set AZURE_RESOURCE_GROUP "<foundry-resource-group-name>"
```

**3. Подготовьте ресурсы Foundry (учётную запись, проект, модель и подключение AKS), затем разверните агента:**

```bash
azd provision
azd deploy
azd ai agent show --output json
```

Продолжайте, когда JSON будет содержать `instance_identity.principal_id`. Это **экземпляр агента
удостоверение** из шага 2.

**4. Предоставьте агенту доступ к модели.** Расширение не назначает эту роль за вас. Используйте
субъект-службу **экземпляра агента** а не удостоверение размещения или рабочей нагрузки, и назначьте областью действия
учётную запись Foundry, в которой размещено развёртывание модели:

```bash
az role assignment create \
  --assignee-object-id "<agent-instance-principal-id>" \
  --assignee-principal-type ServicePrincipal \
  --role "Cognitive Services OpenAI User" \
  --scope "<model-hosting-foundry-account-resource-id>"
```

**5. Проверьте готовность и пообщайтесь с агентом:**

```bash
azd ai agent doctor
azd ai agent invoke --new-session "Remember the test word ORCHID. Reply with a brief acknowledgment."
azd ai agent invoke "What test word did I ask you to remember?"
azd ai agent invoke "Where are you running?"
```

Во втором ответе должно быть `ORCHID`, что показывает, что сеанс Foundry сохранил
разговор. `azd ai agent doctor` не проверяет вызовы модели, поэтому вызов и является настоящей проверкой.
Назначение ролей может вступать в силу несколько минут; если первый вызов завершится
ошибкой авторизации, подождите и повторите попытку.

---

## 8. Шаг 5. Проверка и эксплуатация

Используйте **команды только для чтения** чтобы посмотреть, как Foundry разместил агента. Foundry управляет этими
ресурсами, поэтому просматривайте их, но не изменяйте.

Все три инструмента Kubernetes (`az aks get-credentials`, `kubelogin` и `kubectl`) должны использовать
один и тот же **файл kubeconfig**. В этом уроке используется отдельный файл, чтобы команды не могли изменять контексты
других кластеров, а также задаётся `KUBECONFIG` чтобы каждый инструмент мог его найти. Переменная среды
действует только в текущей оболочке, поэтому выполняйте все эти команды в одном сеансе.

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

В списке пространств имён найдите `foundry-system` и пространство имён своего проекта. У
`foundry-router` службы должен быть IP-адрес балансировщика нагрузки (а не `<pending>`) и её модуль должен находиться в состоянии
работает `Ready`. Папка `.azure/` исключена из Git, поэтому kubeconfig никогда не попадёт в коммит.

Читайте собственные журналы агента через Foundry, используя напечатанный идентификатор сеанса `invoke`:

```bash
azd ai agent monitor --session-id "<session-id>" --type system --tail 100
azd ai agent monitor --session-id "<session-id>" --type console --tail 100
```

В AKS наблюдаемость состоит из двух уровней. Foundry записывает **трассировки вызовов на стороне службы** в ресурс
Application Insights, подключённый к вашему проекту. **Вы** отвечаете за состояние узлов,
Kubernetes, сети, реестра и хранилища, а также за любой используемый вами сборщик OpenTelemetry.

**Устранение неполадок**

| Симптом | Проверка |
|---|---|
| `azd provision` или установка расширения завершается по тайм-ауту | Правила исходящего трафика для расширения AKS и конечных точек Microsoft Container Registry |
| `azd provision` завершается ошибкой разрешений | Вам нужна роль «Владелец» либо «Участник» вместе с ролью «Администратор управления доступом на основе ролей». В противном случае попросите администратора [подготовить ресурсы вручную](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) |
| Вызов завершается ошибкой авторизации модели | Роль назначена **субъекту-службе** экземпляра агента и имеет область действия **учётной записи, в которой размещена модель**; Подождите, пока изменения вступят в силу |
| Пока нет `instance_identity.principal_id` значения | Развёртывание ещё не завершено. Подождите, затем снова выполните `azd ai agent show --output json` и `azd ai agent doctor` |
| Foundry не может подключиться к кластеру | `foundry-router` имеет IP-адрес балансировщика нагрузки, входящее правило соответствует ему, а регион отсутствует в списке известных проблем |
| Параметр AKS не распознаётся `azd` | Вы задали `AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true` в **этой** оболочке, а используемое расширение `microsoft.foundry` поддерживает BYO AKS (в официальном примере отмечено, что стандартный пакет может пока не включать функцию предварительной версии) |
| `kubectl` показывает неверный кластер или запрашивает вход | `KUBECONFIG` указывает на файл урока **в этой оболочке**. Выполните `kubectl config current-context`, затем снова выполните `kubelogin convert-kubeconfig -l azurecli` ещё раз |

См. официальное
[руководство по устранению неполадок](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
для более подробной диагностики.

Сведения о контрольных проверках для оценки запросов на слияние, дымовых тестах и поэтапном продвижении версий агента см. в разделе
[Урок 13. CI/и CD для агентов](../lesson-13-agent-cicd/README.md).

Сведения о контрольных проверках для оценки запросов на слияние, дымовых тестах и поэтапном продвижении версий агента см. в разделе
[Урок 13. CI/и CD для агентов](../lesson-13-agent-cicd/README.md).

---

## 9. Очистка

Узлы AKS, реестр, хранилище и развёртывание модели продолжают стоить денег, пока вы их не удалите
их. Закончив работу, следуйте утверждённому в вашей организации процессу, например удалите
группу ресурсов, в которой находятся ресурсы Foundry:

```bash
az group delete --name <foundry-resource-group-name> --yes --no-wait
```

Удалите кластер AKS отдельно, если создавали его для этого урока, и удалите локальный
kubeconfig, чтобы на устройстве не осталось учётных данных кластера. Не удаляйте ресурсы, которые вам не принадлежат.

```powershell
Remove-Item .azure/lesson-kubeconfig -ErrorAction SilentlyContinue
Remove-Item Env:KUBECONFIG -ErrorAction SilentlyContinue
```

```bash
rm -f .azure/lesson-kubeconfig
unset KUBECONFIG
```

---

## Проверка автономных компонентов

Из корневой папки репозитория выполните:

```bash
python -m unittest -v tests.test_aks_hosting
```

Тесты проверяют все предварительные требования (и возможность невыполнения каждого из них), написание свойств Azure CLI и
ARM REST, отсутствие идентификаторов ресурсов в отчёте, инварианты манифеста
(связь с AKS, развёртывание контейнера, отсутствие `codeConfiguration`), а также запуск агента и получение ответа
`/readiness` в том же процессе. CI также запускает `azd ai agent doctor --local-only` для манифеста.

---

## Практические упражнения

1. **Найдите ошибку.** Сохраните вывод команды `az aks show` для тестового кластера и запустите предварительную проверку.
   Исправьте все не пройденные проверки или объясните, почему нельзя изменить настройки существующего кластера.
2. **Выберите способ размещения.** Для (а)) демонстрации на хакатоне, (б)) банка, политика которого требует размещать все вычислительные ресурсы внутри
   собственного кластера Kubernetes в своей подписке, и (в)) команды без опыта работы с Kubernetes решите, что выбрать:
   размещение под управлением Foundry или собственный кластер AKS, и обоснуйте выбор.
3. **Изучите манифест.** В файле `azure.yaml`найдите строку, которая определяет, где выполняется агент. Что
   произойдёт с тем же `azure.yaml` если удалить эту строку?
4. **Сопоставьте удостоверения.** Для каждого этапа (получение образа, создание снимка сеанса, вызов модели и установка
   расширения Foundry)назовите удостоверение, которое выполняет операцию.
5. **Преобразуйте агента из урока 4.** Что нужно изменить в `azure.yaml` урока 4, чтобы развернуть
   его агента в AKS, и какие возможности урока 4 будут утрачены?

---

## Ресурсы

- [Агент, размещённый в собственном кластере AKS (предварительная версия)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
- [Краткое руководство. Развёртывание агента в AKS (предварительная версия)](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [Предварительные требования и требования к AKS (предварительная версия)](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [Архитектура и ресурсы (предварительная версия)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
- [Доступность и ограничения функций (предварительная версия)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [Настройка сети и правил брандмауэра для BYO-AKS (предварительная версия)](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
- [Подготовка ресурсов вручную для агентов, размещённых в собственном кластере AKS](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources)
- [Устранение неполадок с агентами, размещёнными в собственном кластере AKS](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
- [Официальный пример: foundry-hosted-agents-on-your-aks](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks)
- [Агенты, размещённые в службе Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Документация по Azure Kubernetes Service](https://learn.microsoft.com/azure/aks/)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Отказ от ответственности**:
Этот документ был переведен с использованием сервиса машинного перевода [Co-op Translator](https://github.com/Azure/co-op-translator). Несмотря на наши усилия по обеспечению точности, имейте в виду, что автоматический перевод может содержать ошибки или неточности. Оригинальный документ на его исходном языке следует считать авторитетным источником. Для получения критически важной информации рекомендуется обратиться к профессиональному человеческому переводу. Мы не несем ответственности за любые недоразумения или неправильные толкования, возникшие в результате использования этого перевода.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->