# Урок 8: Размещённые агенты в собственном кластере AKS (Предварительная версия)

В [Уроке 4](../lesson-4-agentdeployment/README.md) вы развернули размещённого агента, и Microsoft
Foundry запустила его за вас. В [Уроке 5](../lesson-5-hosted-agents-production/README.md) вы
узнали, как управлять им. Для многих команд на этом всё и заканчивается.

Некоторым организациям требуется ещё одно условие: **рабочие нагрузки агентов должны выполняться в
границах Kubernetes, которыми они уже управляют,**, используя собственные сети, политики, мониторинг и
планирование ресурсов. Функция Foundry **размещение агента в собственном кластере AKS** также называемая
**использование собственного AKS (BYO AKS)**, предназначена именно для этого случая. Агент выполняется в принадлежащем вам кластере
Службы Azure Kubernetes (AKS) и **Foundry Agent Service остаётся местом, где
вы развёртываете агент, управляете его версиями и вызываете его**.

> **Предварительная версия.** Размещение агента в собственном кластере AKS доступно в **публичной предварительной версии**. Применяются
> [Дополнительные условия использования предварительных версий Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> функциональность может меняться, а собственный пример Microsoft описан как *не* готовый к
> использованию в производственной среде шаблон. Кроме того, для него нужна подписка и регион, включённые для
> предварительной версии. Узлы AKS, развёртывание модели, реестр контейнеров, хранилище и телеметрия — всё это
> **потребляет ресурсы Azure и тарифицируется**.

> **Что проверено в этом репозитории.** Средство предварительной проверки, пример агента,
> манифест и тесты в этом уроке проверяются автономными проверками CI без учётной записи Azure.
> Образ контейнера был собран локально: `/readiness` вернул HTTP 200, проверка работоспособности Docker
> завершилась успешно. Рабочий процесс на GitHub-hosted runner ещё не запускался. Этапы
> подготовки ресурсов, развёртывания и проверки кластера основаны на Microsoft Learn и
> официальном примере, но в рамках этого курса они **не запускались от начала до конца**: для них нужна подписка с доступом к предварительной версии
> и платные узлы AKS. В частности, `gpt-5.1` развёртывание с помощью
> `FoundryChatClient` — выбор этого курса; в официальном примере используется `gpt-oss-120b`. Перед планированием с учётом этой функции проверьте
> [статью о доступности функции](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
> и ознакомьтесь с её текущим статусом.

## Цели обучения

К концу этого урока вы сможете:

- Решать, когда размещать агента в **собственном кластере AKS,** а не на управляемой Foundry платформе размещения.
- Объяснять, **кто за что отвечает:** (Foundry, вы или Azure,) и какие **удостоверения** используются.
- Перечислять ограничения предварительной **версии,** которые необходимо учитывать при проектировании до начала сборки.
- **Проверять кластер AKS** на соответствие задокументированным требованиям с помощью запускаемого средства предварительной проверки.
- Изучать `azure.yaml` для подключения проекта Foundry к кластеру и развёртывания **контейнера**
  размещённого агента.
- Развёртывать, вызывать и отслеживать агента, а также знать, за какими компонентами необходимо следить самостоятельно.

---

## Предварительные требования

1. Пройдите [Урок 4](../lesson-4-agentdeployment/README.md) (чтобы узнать, что такое размещённый агент,)
   и изучите [Урок 5](../lesson-5-hosted-agents-production/README.md).
2. Подписка Azure и регион, **включённые для предварительной версии BYO AKS**. Чтобы Foundry могла создать
   вспомогательные удостоверения и назначения ролей, вашей учётной записи требуется роль **Владелец**, или
   **Участник** и роль **Администратор управления доступом на основе ролей**, в подписке.
   Администратор может заранее подготовить эти ресурсы вручную; см.
   [подготовку ресурсов вручную](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources).
3. Квота для развёртывания `gpt-5.1` Global Standard и пула узлов AKS для агента.
4. Локальные инструменты: Azure CLI, **Azure Developer CLI (`azd`) версии 1.27.1 или новее**, Python 3.13,
   `kubectl` и Azure `kubelogin`.
5. Расширения, используемые предварительной версией:

   ```bash
   az extension add --name aks-preview --upgrade
   az extension add --name application-insights --upgrade
   azd extension install microsoft.foundry --source azd
   ```

Для автономной части этого урока — (средства предварительной проверки и тестов —) достаточно установить
зависимости курса из корневого каталога репозитория (`python -m pip install -r requirements.txt`).

---

## 1. Зачем размещать агентов в собственном кластере AKS?

Речь идёт о выборе того, **где выполняются вычисления.**. Код агента, протокол Responses и
способ вызова агента остаются прежними. Меняется только владелец базовых машин.

| Выбирайте... | Когда |
|---|---|
| **размещение под управлением Foundry** (Уроки 4 и 5) | Вам нужно свести операционную работу к минимуму. Microsoft управляет инфраструктурой размещения. Это вариант по умолчанию с наибольшим набором функций. |
| **Собственный кластер AKS** (этот урок) | Политики требуют, чтобы рабочие нагрузки выполнялись в вашей границе Kubernetes; у вас уже есть практики управления AKS, сетями, мониторингом и ресурсами; либо для вычислительных ресурсов агента нужны сети, удостоверения, хранилище и реестр под управлением клиента. |

Ответственность **разделена**:

| Microsoft управляет | Вы управляете |
|---|---|
| Foundry Agent Service и его API | Кластером AKS, пулами узлов, версиями Kubernetes и образами узлов |
| Развёртыванием и обновлением компонентов Foundry, установленных в вашем кластере | Виртуальными сетями, DNS, маршрутами, брандмауэрами и частными конечными точками |
| Оркестрацией агентов и маршрутизацией вызовов с аутентификацией | Управляемыми удостоверениями, назначениями ролей, хранилищем и Azure Container Registry |
| Работоспособностью службы Foundry | Кодом агента, образами контейнеров, ёмкостью кластера и собственным мониторингом |

> **Главное:** Использование собственного AKS переносит **эксплуатационные обязанности** на вас. Если в вашей команде никто не хочет обновлять образы
> узлов и подбирать размер пулов узлов, используйте размещение под управлением Foundry.

---

## 2. Как это работает

Foundry остаётся **точкой входа в службу**. Агент работает как нагрузка Kubernetes в
выделенном изолированном пуле узлов кластера. Установленные Foundry компоненты (расширение AKS)
преобразуют развёртывания агентов в ресурсы Kubernetes и маршрутизируют к ним запросы.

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

Пять удостоверений разделяют обязанности. Знание их назначений сэкономит часы
отладки:

| Удостоверение | Назначение |
|---|---|
| **Вы (оператор)** | Создаёте конфигурацию размещения и развёртываете агентов. Не используется работающим агентом. |
| **Управляемое удостоверение размещения** | Foundry использует его для установки компонентов Foundry в вашем кластере и управления ими. |
| **Управляемое удостоверение рабочей нагрузки** | Используется рабочими нагрузками агентов для доступа к хранилищу снимков сеансов. |
| **Удостоверение kubelet AKS** | Аутентифицирует узел при получении образа агента из Azure Container Registry. Контейнер агента не загружает собственный образ. |
| **Удостоверение экземпляра агента** | Удостоверение самого развёрнутого агента. Ему необходим доступ к вашей **модели**. |

Сеансы агентов приостанавливаются и возобновляются путём архивации домашнего каталога каждого сеанса в
учётную запись хранилища, **которая принадлежит вам.**. Microsoft управляет её содержимым, которое может быть изменено или удалено
без уведомления. Считайте его состоянием платформы, а не местом для собственных данных.

Полную информацию см. в [статье об архитектуре](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
с описанием сетевых потоков, внутреннего TLS и обработки сертификатов.

---

## 3. Проверьте ограничения перед началом сборки

Многие функции размещённых агентов работают одинаково при обоих вариантах размещения, но не все. Планируйте
с учётом этих различий (статусом на декабрь 2026 года для предварительной версии; всегда проверяйте актуальную
[статью о доступности функции](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)).

**Не поддерживается в предварительной версии:**

- **Развёртывание из исходного кода.** В `azure.yaml` уроке 4 используется `codeConfiguration`. В AKS
  необходимо предоставить **образ контейнера** вместо этого, поэтому в этом уроке есть собственный
  [`Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile).
- Прямая публикация в Microsoft 365 Copilot и Teams.
- Команды вычислений сеанса и открытые порты сеанса.
- Управление с помощью Azure Policy для исходящего трафика, снимки памяти при запуске и частный каталог навыков.
- Среда выполнения **Microsoft Copilot**. предназначена для prompt-агентов (см.
  [Урок 5](../lesson-5-hosted-agents-production/README.md#2-hosted-agent-prompt-agent-or-copilot-harness)),
  поэтому здесь она не применяется.

**Доступно с отличиями:**

- Количество одновременных сеансов зависит от **ёмкости вашего пула узлов,**, а не от фиксированного ограничения платформы.
- Политика исходящего сетевого трафика доступна, кроме заголовков на основе секретов.
- Terraform работает как **автономный** Terraform, но не через `azd`.
- Реестры сторонних производителей (JFrog, Harbor) работают через поставщик учётных данных Kubernetes, который вы
  устанавливаете на узлах.

**Известная проблема:** в регионах Japan West, Poland Central, Switzerland West, UK West и West Central US
трафик от Foundry к вашему кластеру проходит через **общедоступную** сеть даже при использовании настраиваемой виртуальной
сети.

---

## 4. Шаг 1. Проверьте кластер

Кластер, который почти соответствует требованиям, может привести к позднему и медленному сбою. Для предварительной версии требуются определённые параметры, поэтому
сначала проверьте их. В этом уроке есть средство [`aks_preflight.py`](../../../lesson-8-hosted-agents-on-aks/aks_preflight.py), небольшая утилита, которая
читает вывод команды `az aks show` и сообщает о каждом задокументированном требовании как о **ПРОЙДЕНО**, **НЕ ПРОЙДЕНО**
или **ПРЕДУПРЕЖДЕНИЕ**.

| Область | Требование |
|---|---|
| Кластер | AKS **Standard,** (а не Automatic,)Kubernetes **1.31 или новее,**, управляемое удостоверение, (а не субъект-служба) |
| Сеть | **Azure CNI Overlay** или **Azure CNI Pod Subnet**, с включённой **сетевой политикой** — (kubenet и Azure CNI Node Subnet не подходят) |
| Удостоверение | **Издатель OIDC** и **Workload Identity** включены |
| Пул агентов | Выделенный **пользовательский** пул на **Azure Linux** как минимум с одним узлом, образом узла **`KataVmIsolation`**, или новее и меткой `AKSAzureLinux-V3katagen2-202608.14.0` — `agents.ai.azure.com/sandbox-node=true` |
| Состояние | Кластер **и** пул агентов оба имеют состояние `Succeeded` |
| Регион | Кластер находится в **том же регионе,** что и учётная запись Foundry, в той же подписке |

Запустите средство для своего кластера (в режиме только для чтения; оно выполняет только вызовы `az aks show`):

```bash
python lesson-8-hosted-agents-on-aks/aks_preflight.py \
  --resource-group <aks-resource-group> --name <aks-name> --foundry-location <region>
```

Или запустите его на сохранённых выходных данных, вообще без доступа к Azure:

```bash
az aks show --resource-group <aks-resource-group> --name <aks-name> --output json > cluster.json
python lesson-8-hosted-agents-on-aks/aks_preflight.py --cluster-json cluster.json
```

Вот пример кластера с несколькими ошибками (это синтетический пример):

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

Код завершения равен `0` если ошибок нет, `1` если требование не выполнено и `2` если кластер
невозможно прочитать; поэтому средство можно использовать в конвейере. Оно никогда не выводит идентификаторы подписки или ресурсов.

> **Успешное прохождение проверки необходимо, но недостаточно.** Средство не проверяет сетевые настройки и
> правила брандмауэра, разрешения, квоты или доступность предварительной версии.

Нет совместимого кластера? В официальном репозитории примеров
[`Azure-Samples/foundry-hosted-agents-on-your-aks`](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks),
есть `provision_aks` скрипт для его создания (Azure CNI Overlay, OIDC, Workload Identity
и пул песочницы Kata). Сначала выполните его без `-Apply` чтобы сначала проверить план, а затем запустите
предварительную проверку полученного результата.

---

## 5. Шаг 2. Спланируйте сеть и разрешения

Foundry должна иметь доступ к кластеру, а агентам нужен доступ к зависимым ресурсам. Изучите
[правила сети и брандмауэра](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
**до** подготовки ресурсов. Наиболее важны следующие моменты:

- **Входящий трафик.** Foundry обращается к `foundry-router` службе в кластере. При использовании частной
  сети разрешите TCP 443 из делегированной подсети Foundry, (размером `/27` не меньше
  делегированной `Microsoft.App/environments`) внутренней подсети балансировщика нагрузки. Если в вашей учётной записи Foundry
  не используется внедрение в частную виртуальную сеть (или вы находитесь в одном из указанных ниже регионов с известной проблемой,),
  Foundry использует **общедоступный** балансировщик нагрузки: разрешите TCP 443 к его IP-адресу из
  `AzureMachineLearning` тега службы (`AzureCloud` в регионах East US 2 и Sweden Central), а также не
  размещайте перед ним прокси-сервер или межсетевой экран веб-приложений, завершающий TLS.
- **Исходящий трафик.** Разрешите доступ для расширения AKS, Microsoft Container Registry, Microsoft Entra ID,
  вашего реестра, хранилища снимков сеансов, телеметрии и конечных точек Foundry. Не применяйте
  проверку TLS к плоскости управления AKS, Microsoft Container Registry или входу в Entra.
- **Блокировка этих конечных точек может привести к тайм-ауту подготовки ресурсов или обновления расширения,**, поэтому
  зависание `azd provision` часто указывает на проблему с брандмауэром.

---

## 6. Шаг 3. Изучите агента и манифест

Пример намеренно сделан небольшим, чтобы **размещение** было темой урока, а не сам агент.

**[`agent/main.py`](../../../lesson-8-hosted-agents-on-aks/agent/main.py)** — это обычный агент Microsoft Agent Framework, предоставляемый через
`ResponsesHostServer`, точно так же, как в уроке 4. Добавлен только один инструмент —
`describe_runtime`, который сообщает факты о процессе, отвечающем на запросы: (имя узла, версия Python
и наличие переменных службы Kubernetes). Инструкции велят модели сообщать
только то, что возвращает инструмент, поэтому агент никогда не *заявляет* что работает в AKS без подтверждения.

**[`agent/Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile)** собирает образ. Образ агента с размещением должен прослушивать
порт **8088** и отвечать на `/readiness`, как это делает Lesson 4.

**[`azure.yaml`](../../../lesson-8-hosted-agents-on-aks/azure.yaml)** — это место, где появляется BYO AKS. Важны три части:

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

- `agentHosting.clusterResourceId` указывает `azd` к какому кластеру подключить проект Foundry.
  Без него `azd` не создает это подключение. (Если вы создаете ресурс Foundry в
  портале Azure и выбираете **Подключенный кластер AKS**, портал создает подключение, и вы
  удаляете этот блок.)
- `docker` с помощью `remoteBuild: true` развертывает **контейнер**. Здесь нет `codeConfiguration`,
  поскольку развертывание из исходного кода в AKS не поддерживается.
- Развертывание модели выполняется `gpt-5.1`, стандартным для курса способом. В официальном примере Microsoft используется
  `gpt-oss-120b` и для этого заменяются клиентские библиотеки; в этом примере используется тот же
  `FoundryChatClient` что и в остальной части курса.

> **Примечание.** Ресурс Foundry и кластер AKS должны находиться в **одном регионе** и одной
> подписке. Укажите `AZURE_LOCATION` регион кластера.

---

## 7. Шаг 4. Подготовка ресурсов и развертывание

Выполните эти команды из `lesson-8-hosted-agents-on-aks`. Они создают платные ресурсы. Замените
заполнители своими значениями и **никогда не добавляйте их в коммиты**; `azd` сохраняет значения окружения в
игнорируемой Git `.azure/` папке.

**1. Включите предварительную версию в оболочке, где выполняется `azd provision`:**

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_BYO_AKS = "true"
```

```bash
export AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true
```

**2. Создайте окружение и укажите в нем кластер:**

```bash
azd env new <environment-name> --subscription "<subscription-id>" --location "<aks-region>"
azd env set AKS_RESOURCE_ID "<aks-resource-id>"
azd env set AZURE_RESOURCE_GROUP "<foundry-resource-group-name>"
```

**3. Подготовьте ресурсы Foundry (учетную запись, проект, модель и подключение AKS), затем разверните агента:**

```bash
azd provision
azd deploy
azd ai agent show --output json
```

Продолжайте, когда в JSON появится `instance_identity.principal_id`. Это **экземпляр агента
удостоверение** из шага 2.

**4. Предоставьте агенту доступ к модели.** Расширение не назначает эту роль за вас. Используйте
идентификатор **экземпляра агента** субъекта, а не идентификатор размещения или рабочей нагрузки, и задайте область действия —
учетную запись Foundry, в которой размещено развертывание модели:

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
диалог. `azd ai agent doctor` не проверяет вызовы модели, поэтому настоящий тест — это вызов.
Назначения ролей могут распространяться несколько минут; если первый вызов завершится ошибкой
авторизации, подождите и повторите попытку.

---

## 8. Шаг 5. Проверка и эксплуатация

Используйте **только для чтения** команды, чтобы узнать, как Foundry разместила агента. Foundry управляет этими
ресурсами, поэтому просматривайте их, но не изменяйте.

Три инструмента Kubernetes (`az aks get-credentials`, `kubelogin` и `kubectl`) должны использовать
один и тот же **файл kubeconfig**. В этом уроке используется отдельный файл, чтобы команды не могли изменить контексты
других кластеров, а также задается `KUBECONFIG` чтобы каждый инструмент мог его найти. Переменная окружения
действует только в текущей оболочке, поэтому выполните все эти команды в одном сеансе.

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

В списке пространств имен найдите `foundry-system` и пространство имен проекта. Служба
`foundry-router` должна иметь IP-адрес балансировщика нагрузки (а не `<pending>`) и ее pod должен быть
в состоянии `Ready`. Папка `.azure/` игнорируется Git, поэтому kubeconfig никогда не попадет в коммит.

Просмотрите собственные журналы агента через Foundry, используя напечатанный идентификатор сеанса `invoke`:

```bash
azd ai agent monitor --session-id "<session-id>" --type system --tail 100
azd ai agent monitor --session-id "<session-id>" --type console --tail 100
```

В AKS наблюдаемость состоит из двух уровней. Foundry записывает **трассировки вызовов на стороне службы** в
ресурс Application Insights, подключенный к проекту. **Вы** несете ответственность за состояние узлов, Kubernetes, сети, реестра и хранилища, а также любого используемого вами коллектора OpenTelemetry.
и

**Устранение неполадок**

| Симптом | Проверка |
|---|---|
| `azd provision` или установка расширения завершается по тайм-ауту | Правила исходящего трафика для расширения AKS и конечных точек Microsoft Container Registry |
| `azd provision` завершается ошибкой разрешений | Необходима роль Owner или роли Contributor и Role Based Access Control Administrator. В противном случае попросите администратора [подготовить ресурсы вручную](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) |
| Вызов завершается ошибкой авторизации модели | Роль назначена **экземпляру агента** субъекту и ограничена областью действия **учетной записи, где размещена модель**; дождитесь распространения изменений |
| Пока нет `instance_identity.principal_id` IP-адреса | Развертывание еще не завершено. Подождите, затем повторно выполните `azd ai agent show --output json` и `azd ai agent doctor` |
| Foundry не удается подключиться к кластеру | `foundry-router` имеет IP-адрес балансировщика нагрузки, входящее правило соответствует ему, а регион отсутствует в списке известных проблем |
| Параметр AKS не распознается `azd` | Вы задали `AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true` в **этой** оболочке, а ваше `microsoft.foundry` расширение поддерживает BYO AKS (в официальном примере отмечено, что стандартный пакет пока может не включать возможность предварительной версии) |
| `kubectl` отображает неправильный кластер или запрашивает вход | `KUBECONFIG` указывает на файл урока **в этой оболочке**. Выполните `kubectl config current-context`, затем снова выполните `kubelogin convert-kubeconfig -l azurecli` команду |

См. официальное руководство по
[устранению неполадок](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
для более подробной диагностики.

Сведения о проверках для оценки запросов на включение изменений, дымовых тестах и поэтапном продвижении версий агентов см. в
[уроке 13: CI/и CD для агентов](../lesson-13-agent-cicd/README.md).

Сведения о проверках для оценки запросов на включение изменений, дымовых тестах и поэтапном продвижении версий агентов см. в
[уроке 13: CI/и CD для агентов](../lesson-13-agent-cicd/README.md).

---

## 9. Удаление ресурсов

Узлы AKS, реестр, хранилище и развертывание модели продолжают стоить денег, пока вы их не удалите
После завершения следуйте утвержденному в вашей организации процессу, например удалите
группу ресурсов, в которой находятся ресурсы Foundry:

```bash
az group delete --name <foundry-resource-group-name> --yes --no-wait
```

Если вы создали кластер AKS для этого урока, удалите его отдельно и удалите локальный
файл kubeconfig, чтобы не оставлять учетные данные кластера. Не удаляйте ресурсы, которыми вы не владеете.

```powershell
Remove-Item .azure/lesson-kubeconfig -ErrorAction SilentlyContinue
Remove-Item Env:KUBECONFIG -ErrorAction SilentlyContinue
```

```bash
rm -f .azure/lesson-kubeconfig
unset KUBECONFIG
```

---

## Проверка компонентов, работающих автономно

Из корневой папки репозитория выполните:

```bash
python -m unittest -v tests.test_aks_hosting
```

Тесты проверяют каждое предварительное требование (и возможность сбоя при каждом из них), написание свойств как в Azure CLI, так и в
ARM REST, отсутствие идентификаторов ресурсов в отчете, инварианты манифеста
(подключение AKS, развертывание контейнера, отсутствие `codeConfiguration`)и запуск агента с получением ответа
`/readiness` в процессе. CI также проверяет `azd ai agent doctor --local-only` манифест.

---

## Практические задания

1. **Найдите ошибку.** Сохраните вывод команды `az aks show` для тестового кластера и запустите предварительную проверку.
   Устраните ошибки всех проверок или объясните, почему их нельзя исправить в существующем кластере.
2. **Выберите среду размещения.** Для (а —) демонстрации на хакатоне, (б —) банка, политика которого требует размещать все вычислительные ресурсы внутри
   Kubernetes в собственной подписке, и (в —) команды без опыта работы с Kubernetes решите, что выбрать: размещение под управлением Foundry или собственный кластер AKS, и обоснуйте выбор.
   и обоснуйте выбор.
3. **Изучите манифест.** В файле `azure.yaml`найдите строку, которая определяет, где запускается агент. Что
   произойдет с тем же `azure.yaml` если удалить эту строку?
4. **Определите идентификаторы.** Для каждого шага (загрузка образа, снимок сеанса, вызов модели, установка расширения
   Foundry)назовите идентификатор, который его выполняет.
5. **Перенесите агента из урока 4.** Что нужно изменить в `azure.yaml` урока 4, чтобы развернуть
   агента в AKS, и какие возможности урока 4 будут утрачены?

---

## Ресурсы

- [Агент с размещением в собственном кластере AKS (предварительная версия)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
- [Краткое руководство. Развертывание агента с размещением в AKS (предварительная версия)](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [Предварительные требования и требования к AKS (предварительная версия)](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [Архитектура и ресурсы (предварительная версия)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
- [Доступность функций и ограничения (предварительная версия)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [Настройка сети и правил брандмауэра для BYO-AKS (предварительная версия)](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
- [Подготовка ресурсов вручную для агентов с размещением в собственном кластере AKS](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources)
- [Устранение неполадок агентов с размещением в собственном кластере AKS](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
- [Официальный пример: foundry-hosted-agents-on-your-aks](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks)
- [Агенты с размещением в Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Документация по Azure Kubernetes Service](https://learn.microsoft.com/azure/aks/)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Отказ от ответственности**:
Этот документ был переведен с использованием сервиса машинного перевода [Co-op Translator](https://github.com/Azure/co-op-translator). Несмотря на наши усилия по обеспечению точности, имейте в виду, что автоматический перевод может содержать ошибки или неточности. Оригинальный документ на его исходном языке следует считать авторитетным источником. Для получения критически важной информации рекомендуется обратиться к профессиональному человеческому переводу. Мы не несем ответственности за любые недоразумения или неправильные толкования, возникшие в результате использования этого перевода.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->