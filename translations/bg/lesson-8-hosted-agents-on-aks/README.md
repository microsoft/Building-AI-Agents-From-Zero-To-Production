# Урок 8: Хоствани агенти във ваш собствен AKS клъстер (Предварителен преглед)

В [Урок 4](../lesson-4-agentdeployment/README.md) разположихте хостван агент и Microsoft
Foundry го изпълни вместо вас. В [Урок 5](../lesson-5-hosted-agents-production/README.md) вие
научихте как да го управлявате. За много екипи това е правилният момент да спрат.

Някои организации имат още едно изискване: **работните натоварвания на агентите трябва да се изпълняват в рамките на
границата на Kubernetes, която вече управляват**, със собствени мрежи, правила, наблюдение и
планиране на капацитета. Функцията на Foundry **хостван агент във ваш собствен AKS клъстер** наричана още
**използване на собствен AKS (BYO AKS)**, е предназначена за този случай. Агентът ви се изпълнява в клъстер на Azure
Kubernetes Service (AKS) който притежавате, а **Foundry Agent Service остава мястото, където
го разполагате, задавате версията му и го извиквате**.

> **Предварителен преглед.** Хостваният агент във ваш собствен AKS клъстер е в **публичен предварителен преглед**. Прилагат се
> [Допълнителните условия за ползване на предварителните версии на Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> наборът от функции може да се промени, а собственият пример на Microsoft е описан като *не* е
> готов шаблон за продукционна среда. Освен това са нужни абонамент и регион, разрешени за
> предварителния преглед. Възлите на AKS, внедряването на модела, регистърът на контейнерите, съхранението и телеметрията
> **генерират такси за Azure**.

> **Какво е валидирано в това хранилище.** Инструментът за предварителна проверка, примерният агент,
> манифестът и тестовете в този урок се покриват от офлайн проверки на CI, без да е нужен акаунт в Azure.
> Образът на контейнера е създаден локално: `/readiness` върна HTTP 200 и проверката за състоянието на Docker
> премина успешно. Работният поток, хостван в GitHub, все още не е изпълнен. Стъпките за
> осигуряване на ресурси, внедряване и проверка на клъстера следват Microsoft Learn и
> официалния пример, но този курс не е **изпълнил тези стъпки от начало до край**: те изискват абонамент с разрешен предварителен преглед
> и платени възли на AKS. По-конкретно, `gpt-5.1` внедряването с
> `FoundryChatClient` е изборът в този курс; официалният пример използва `gpt-oss-120b`. Проверете
> [статията за наличността на функцията](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
> за актуалния статус, преди да планирате въз основа на дадена функция.

## Цели на обучението

До края на този урок ще можете да:

- Решавате кога да хоствате агент във **ваш собствен AKS клъстер** вместо в управлявания от Foundry хостинг.
- Обяснявате **кой какво управлява** (Foundry, вие и Azure) и кои **идентичности** участват.
- Изброявате ограниченията на предварителния преглед **ограниченията** които влияят на проекта ви, преди да започнете изграждането.
- **Проверявате AKS клъстер** спрямо документираните изисквания с изпълним инструмент за предварителна проверка.
- Разчитате `azure.yaml` който свързва проект на Foundry с клъстер и разполага **контейнер**
  хостван агент.
- Разполагате, извиквате и наблюдавате агента и знаете кои части трябва да наблюдавате сами.

---

## Предварителни изисквания

1. Завършили сте [Урок 4](../lesson-4-agentdeployment/README.md) (знаете какво представлява хостван агент)
   и сте прочели [Урок 5](../lesson-5-hosted-agents-production/README.md).
2. Абонамент за Azure и регион **с разрешен предварителен преглед на BYO AKS**. За да позволите на Foundry да създава
   поддържащите идентичности и назначения на роли, акаунтът ви трябва да има **Собственик**, или
   **Сътрудник** плюс **Администратор на базирания на роли контрол на достъпа**, за абонамента.
   Администратор може предварително да ги осигури; вижте
   [ръчна подготовка на ресурсите](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources).
3. Квота за внедряване от типа `gpt-5.1` Global Standard и за пула от възли на агента в AKS.
4. Локални инструменти: Azure CLI, **Azure Developer CLI (`azd`) 1.27.1 или по-нова версия**, Python 3.13,
   `kubectl` и Azure `kubelogin`.
5. Разширенията, използвани от предварителния преглед:

   ```bash
   az extension add --name aks-preview --upgrade
   az extension add --name application-insights --upgrade
   azd extension install microsoft.foundry --source azd
   ```

За офлайн частите на този урок (инструмента за предварителна проверка и тестовете) са ви нужни само
зависимостите на курса от корена на хранилището (`python -m pip install -r requirements.txt`).

---

## 1. Защо да хоствате агенти във ваш собствен AKS клъстер?

Мислете за това като за избор **къде се намира изчислителният ресурс**. Кодът на агента, протоколът Responses и
начинът, по който извиквате агента, остават същите. Променя се само собственикът на машините отдолу.

| Изберете... | Кога |
|---|---|
| **Хостинг, управляван от Foundry** (Уроци 4 и 5) | Искате минимална оперативна работа. Microsoft управлява хостинг инфраструктурата. Това е опцията по подразбиране и има най-много функции. |
| **Ваш собствен AKS клъстер** (този урок) | Правилата изискват натоварванията да се изпълняват в границите на вашия Kubernetes; вече имате практики за управление на AKS, работа в мрежа, наблюдение и капацитет; или ви трябват мрежа, идентичности, съхранение и регистър, управлявани от клиента, за изчислителните ресурси на агента. |

Отговорността е **споделена**:

| Microsoft управлява | Вие управлявате |
|---|---|
| Foundry Agent Service и неговите API | AKS клъстера, пуловете от възли, версиите на Kubernetes и образите на възлите |
| Разполагането и актуализирането на компонентите на Foundry, инсталирани във вашия клъстер | Виртуалните мрежи, DNS, маршрутите, защитните стени и частните крайни точки |
| Оркестрацията на агентите и маршрутизирането на удостоверени извиквания | Управляваните идентичности, назначенията на роли, съхранението и Azure Container Registry |
| Изправността на услугата Foundry | Кодът на агента, образите на контейнерите, капацитетът на клъстера и собственото ви наблюдение |

> **Важен момент:** BYO AKS прехвърля **операциите** към вас. Ако никой от екипа ви не иска да актуализира образите на възлите
> и да оразмерява пуловете от възли, използвайте хостинг, управляван от Foundry.

---

## 2. Как работи

Foundry остава **входната точка на услугата**. Агентът се изпълнява като натоварване на Kubernetes в
специален, изолиран пул от възли във вашия клъстер. Инсталираните от Foundry компоненти (разширение на AKS)
преобразуват внедряванията на агенти в ресурси на Kubernetes и насочват заявките към тях.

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

Пет идентичности разделят отговорностите. Ако знаете коя каква е, ще си спестите часове
отстраняване на грешки:

| Идентичност | Предназначение |
|---|---|
| **Вие (операторът)** | Създава конфигурацията за хостинг и разполага агенти. Не се използва от работещия агент. |
| **Управлявана идентичност за хостинг** | Foundry я използва, за да инсталира и управлява компонентите на Foundry във вашия клъстер. |
| **Управлявана идентичност за натоварването** | Използва се от натоварванията на агентите за достъп до хранилището за моментни снимки на сесиите. |
| **Идентичност на kubelet на AKS** | Удостоверява възела, когато той изтегля образа на агента ви от Azure Container Registry. Контейнерът на агента не изтегля собствения си образ. |
| **Идентичност на екземпляра на агента** | Идентичността на самия разположен агент. Нужен му е достъп до вашия **модел**. |

Сесиите на агентите се преустановяват и възобновяват, като началната директория на всяка сесия се архивира в
акаунт за съхранение **който притежавате**. Microsoft управлява съдържанието му, което може да се промени или изтрие
без предизвестие. Третирайте го като състояние на платформата, а не като място за ваши собствени данни.

Прочетете пълната [статия за архитектурата](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
за мрежовите потоци, вътрешния TLS и обработката на сертификати.

---

## 3. Проверете ограниченията, преди да започнете изграждането

Много функции на хостваните агенти работят еднакво при двете опции за хостинг, но не всички. Планирайте
с оглед на тези разлики (състояние към предварителния преглед през декември 2026 г.; винаги проверявайте отново
[статията за наличността на функцията](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)).

**Не се поддържа в предварителния преглед:**

- **Разполагане от изходен код.** в урок 4 `azure.yaml` се използва `codeConfiguration`. В AKS вие
  трябва да предоставите **образ на контейнер** вместо това, затова този урок има собствен
  [`Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile).
- Директно публикуване в Microsoft 365 Copilot и Teams.
- Команди за изчисления на сесията и изложени портове на сесията.
- Управление чрез Azure Policy за изходящия трафик, моментни снимки на паметта при стартиране и частния каталог с умения.
- Средата за изпълнение на **Microsoft Copilot**. е предназначена за агенти с подкани (вижте
  [Урок 5](../lesson-5-hosted-agents-production/README.md#2-hosted-agent-prompt-agent-or-copilot-harness)),
  затова тук не е приложима.

**Налично, с разлики:**

- Едновременните сесии зависят от **капацитета на вашия пул от възли**, а не от фиксирано ограничение на платформата.
- Правилата за изходящ мрежов трафик са налични, освен за заглавки, чиито стойности се съхраняват като секрети.
- Terraform работи като **самостоятелен** Terraform, но не чрез `azd`.
- Регистри на трети страни (JFrog, Harbor) работят чрез доставчик на удостоверения за Kubernetes, който вие
  инсталирате на възлите.

**Известен проблем:** в Japan West, Poland Central, Switzerland West, UK West и West Central US,
трафикът от Foundry към вашия клъстер използва **публичната** мрежа, дори при използване на персонализирана виртуална
мрежа.

---

## 4. Стъпка 1: Проверете клъстера си

Клъстер, който е почти подходящ, ще се провали късно и бавно. Предварителният преглед изисква конкретни настройки, затова
проверете ги предварително. Този урок включва [`aks_preflight.py`](../../../lesson-8-hosted-agents-on-aks/aks_preflight.py), малък инструмент, който
чете изхода на `az aks show` и отчита всяко документирано изискване като **УСПЕШНО**, **НЕУСПЕШНО**
или **ПРЕДУПРЕЖДЕНИЕ**.

| Област | Изискване |
|---|---|
| Клъстер | AKS **Standard** (не Automatic), Kubernetes **1.31 или по-нова версия**, управлявана идентичност (а не service principal) |
| Работа в мрежа | **Azure CNI Overlay** или **Azure CNI Pod Subnet**, с **включена мрежова политика** активирана (kubenet и Azure CNI Node Subnet не се поддържат) |
| Идентичност | **Издател OIDC** и **Workload Identity** са включени |
| Пул на агента | Отделен **User** пул с **Azure Linux** с **`KataVmIsolation`**, поне един възел, образ на възел `AKSAzureLinux-V3katagen2-202608.14.0` или по-нова версия и етикетът `agents.ai.azure.com/sandbox-node=true` |
| Състояние | Клъстерът **и** пулът на агента и двата отчитат `Succeeded` |
| Регион | Клъстерът се намира в **същия регион** като акаунта на Foundry, в същия абонамент |

Изпълнете го спрямо клъстера си (само за четене; той извиква само `az aks show`):

```bash
python lesson-8-hosted-agents-on-aks/aks_preflight.py \
  --resource-group <aks-resource-group> --name <aks-name> --foundry-location <region>
```

Или го изпълнете върху запазен изход, без никакъв достъп до Azure:

```bash
az aks show --resource-group <aks-resource-group> --name <aks-name> --output json > cluster.json
python lesson-8-hosted-agents-on-aks/aks_preflight.py --cluster-json cluster.json
```

Ето как изглежда клъстер с няколко грешки (това е синтетичен пример):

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

Кодът за изход е `0` когато няма неуспешни проверки, `1` когато дадено изискване не е изпълнено и `2` когато клъстерът
не може да бъде прочетен, така че можете да го използвате в конвейер. Той никога не извежда идентификатори на абонаменти или ресурси.

> **Успешният резултат е необходим, но не е достатъчен.** Инструментът не проверява мрежовите настройки и
> правилата на защитната стена, разрешенията, квотите или активирането на предварителния преглед.

Нямате съвместим клъстер? В официалното примерно хранилище
[`Azure-Samples/foundry-hosted-agents-on-your-aks`](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks),
се намира `provision_aks` скрипт, който създава такъв (Azure CNI Overlay, OIDC, Workload Identity
и пул с изолирана среда Kata). Изпълнете го веднъж без `-Apply` за да прегледате първо плана, след което изпълнете
предварителната проверка върху резултата.

---

## 5. Стъпка 2: Планирайте работата в мрежа и разрешенията

Foundry трябва да има достъп до клъстера ви, а агентите ви — до зависимостите си. Разгледайте
[правилата за мрежата и защитната стена](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
**преди** да осигурите ресурсите. Най-важните точки обикновено са:

- **Входящ трафик.** Foundry достига до `foundry-router` услугата в клъстера. При частна
  мрежова свързаност разрешете TCP 443 от делегираната подмрежа на Foundry (с `/27` подмрежа със същия или по-голям размер
  делегирана на `Microsoft.App/environments`) вътрешния балансьор на натоварването. Ако вашият акаунт на Foundry
  не използва инжектиране в частна виртуална мрежа (и в известните проблемни региони по-долу),
  Foundry използва **публичен** балансьор на натоварването вместо това: разрешете TCP 443 към неговия IP адрес от
  `AzureMachineLearning` маркера на услугата (`AzureCloud` в East US 2 и Sweden Central)и не
  поставяйте пред него прокси или защитна стена за уеб приложения, която прекратява TLS.
- **Изходящ трафик.** Разрешете разширението на AKS, Microsoft Container Registry, Microsoft Entra ID,
  вашия регистър, хранилището за моментни снимки на сесиите, телеметрията и крайните точки на Foundry. Не прилагайте
  проверка на TLS към контролния слой на AKS, Microsoft Container Registry или влизането в Entra.
- **Блокирането на тези крайни точки може да доведе до изтичане на времето за изчакване при осигуряване на ресурси или актуализиране на разширението**, така че заседнал
  процесът `azd provision` често е проблем със защитната стена.

---

## 6. Стъпка 3: Разгледайте агента и манифеста

Примерът умишлено е малък, така че **хостингът** да е урокът, а не агентът.

**[`agent/main.py`](../../../lesson-8-hosted-agents-on-aks/agent/main.py)** е обикновен агент на Microsoft Agent Framework, обслужван от
`ResponsesHostServer`, точно както в урок 4. Единственото допълнение е един инструмент,
`describe_runtime`, който съобщава факти за процеса, отговарящ на (името на хоста, версията на Python
и наличието на променливи на услугата Kubernetes). Инструкциите карат модела да отчита
само това, което връща инструментът, така че агентът никога не *твърди* че работи в AKS без доказателства.

**[`agent/Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile)** изгражда образа. Образът на хостван агент трябва да слуша
на порт **8088** и да отговаря `/readiness`както прави този от Урок 4.

**[`azure.yaml`](../../../lesson-8-hosted-agents-on-aks/azure.yaml)** е мястото, където се появява BYO AKS. Важни са три части:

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

- `agentHosting.clusterResourceId` посочва `azd` към кой клъстер да свърже проекта Foundry.
  Без него `azd` не създава тази връзка. (Ако създадете ресурса Foundry в
  портала на Azure и изберете **Connected AKS cluster**, порталът осъществява връзката и можете да
  премахнете този блок.)
- `docker` с `remoteBuild: true` разгръща **контейнер**. Няма `codeConfiguration`,
  защото разгръщането от изходен код не се поддържа в AKS.
- Разгръщането на модела е `gpt-5.1`— стандартът на курса. Официалният пример на Microsoft използва
  `gpt-oss-120b` и сменя клиентските библиотеки за него; този пример запазва същото
  `FoundryChatClient` като останалата част от курса.

> **Забележка.** Акаунтът Foundry и клъстерът AKS трябва да са в **един и същ регион** и в един и същ
> абонамент. Задайте `AZURE_LOCATION` като регион на клъстера.

---

## 7. Стъпка 4: Осигуряване и разгръщане

Изпълнете тези команди от `lesson-8-hosted-agents-on-aks`. Те създават ресурси, които се таксуват. Заменете
заместителите със свои стойности и **никога не ги предавайте към системата за контрол на версиите**; `azd` съхранява стойностите на средата в
папка, изключена от Git `.azure/` .

**1. Разрешете предварителната версия в обвивката, в която се изпълнява `azd provision`:**

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_BYO_AKS = "true"
```

```bash
export AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true
```

**2. Създайте среда и насочете я към вашия клъстер:**

```bash
azd env new <environment-name> --subscription "<subscription-id>" --location "<aks-region>"
azd env set AKS_RESOURCE_ID "<aks-resource-id>"
azd env set AZURE_RESOURCE_GROUP "<foundry-resource-group-name>"
```

**3. Осигурете Foundry (акаунт, проект, модел и връзка с AKS), след което разположете агента:**

```bash
azd provision
azd deploy
azd ai agent show --output json
```

Продължете, когато JSON съдържа `instance_identity.principal_id`. Това е **екземплярът на агента
идентичност** от Стъпка 2.

**4. Дайте на агента достъп до модела.** Разширението не назначава тази роля вместо вас. Използвайте
основния обект на **екземпляра на агента** , а не идентичността на хостването или натоварването, и задайте обхват до
акаунта Foundry, в който се намира разгръщането на модела:

```bash
az role assignment create \
  --assignee-object-id "<agent-instance-principal-id>" \
  --assignee-principal-type ServicePrincipal \
  --role "Cognitive Services OpenAI User" \
  --scope "<model-hosting-foundry-account-resource-id>"
```

**5. Проверете готовността и разговаряйте с агента:**

```bash
azd ai agent doctor
azd ai agent invoke --new-session "Remember the test word ORCHID. Reply with a brief acknowledgment."
azd ai agent invoke "What test word did I ask you to remember?"
azd ai agent invoke "Where are you running?"
```

Вторият отговор трябва да включва `ORCHID`, което показва, че сесията Foundry е запазила
разговора. `azd ai agent doctor` не тества извикванията на модела, така че самото извикване е истинската проверка.
Назначаването на роли може да отнеме няколко минути, за да се разпространи; ако първото извикване се провали с
грешка на упълномощаването, изчакайте и опитайте отново.

---

## 8. Стъпка 5: Проверка и експлоатация

Използвайте **команди само за четене** за да видите как Foundry е разположил агента ви. Foundry управлява тези
ресурси, така че само ги преглеждайте, без да ги променяте.

Трите инструмента на Kubernetes (`az aks get-credentials`, `kubelogin` и `kubectl`) трябва да използват
един и същ **файл kubeconfig**. . В този урок се използва отделен файл, така че командите да не могат да променят контекстите на
другите ви клъстери, а се задава `KUBECONFIG` така че всеки инструмент да го намира. Променливата на средата
важи само за текущата обвивка, затова изпълнете всички тези команди в една сесия.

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

В списъка с пространства от имена потърсете `foundry-system` и пространството от имена на проекта. Услугата
`foundry-router` трябва да има IP адрес на балансьор на натоварването (а не `<pending>`) и нейният под трябва да
бъде `Ready`. Папката `.azure/` е изключена от Git, така че kubeconfig никога няма да попадне в комит.

Прегледайте собствените регистрационни файлове на агента чрез Foundry, като използвате идентификатора на сесията, отпечатан от `invoke`:

```bash
azd ai agent monitor --session-id "<session-id>" --type system --tail 100
azd ai agent monitor --session-id "<session-id>" --type console --tail 100
```

В AKS наблюдаемостта има два слоя. Foundry записва **следи за извиквания от страна на услугата** в ресурса
Application Insights, свързан с вашия проект. **Вие** носите отговорност за състоянието на възлите,
Kubernetes, мрежата, регистъра и хранилището, както и за всеки колектор на OpenTelemetry, който използвате.

**Отстраняване на проблеми**

| Симптом | Проверка |
|---|---|
| `azd provision` или инсталирането на разширението изчаква до изтичане на времето | Правила за изходящ трафик за разширението AKS и крайните точки на Microsoft Container Registry |
| `azd provision` се проваля с грешка на разрешенията | Необходими са ви Owner или Contributor заедно с Role Based Access Control Administrator. В противен случай помолете администратор да [подготви ресурсите ръчно](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) |
| Извикването се проваля с грешка за упълномощаване на модела | Ролята е назначена на **основния обект на екземпляра на агента** и обхватът ѝ е зададен до **акаунта, в който се хоства моделът**; изчакайте разпространението |
| Все още няма `instance_identity.principal_id` IP адрес | Разгръщането не е завършило. Изчакайте, след което изпълнете отново `azd ai agent show --output json` и `azd ai agent doctor` |
| Foundry не може да достигне до клъстера | `foundry-router` има IP адрес на балансьор на натоварването, входящото правило съвпада с него и регионът не фигурира в списъка с известни проблеми |
| Настройката на AKS не е разпозната от `azd` | Задайте `AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true` в **тази** обвивка, а вашето `microsoft.foundry` разширение поддържа BYO AKS (официалният пример отбелязва, че стандартният пакет може все още да не включва възможност за предварителен преглед) |
| `kubectl` показва грешния клъстер или иска да влезете | `KUBECONFIG` сочи към файла на урока **в тази обвивка**. Изпълнете `kubectl config current-context`, след което отново изпълнете `kubelogin convert-kubeconfig -l azurecli` отново |

За по-подробна диагностика вижте официалното
[ръководство за отстраняване на проблеми](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
.

За шлюзове за оценяване на заявки за сливане, димни тестове и поетапно промотиране на версии на агенти вижте
[Урок 13: CI/CD за агенти](../lesson-13-agent-cicd/README.md).

За шлюзове за оценяване на заявки за сливане, димни тестове и поетапно промотиране на версии на агенти вижте
[Урок 13: CI/CD за агенти](../lesson-13-agent-cicd/README.md).

---

## 9. Почистване

Възлите AKS, регистърът, хранилището и разгръщането на модела продължават да трупат разходи, докато не ги изтриете
. Когато приключите, следвайте одобрения процес на организацията си, например като изтриете
групата ресурси, в която се намират ресурсите Foundry:

```bash
az group delete --name <foundry-resource-group-name> --yes --no-wait
```

Изтрийте клъстера AKS отделно, ако сте го създали за този урок, и премахнете локалния
kubeconfig, за да не останат идентификационни данни за клъстера. Не изтривайте ресурси, които не притежавате.

```powershell
Remove-Item .azure/lesson-kubeconfig -ErrorAction SilentlyContinue
Remove-Item Env:KUBECONFIG -ErrorAction SilentlyContinue
```

```bash
rm -f .azure/lesson-kubeconfig
unset KUBECONFIG
```

---

## Тествайте частите, които работят офлайн

От корена на хранилището:

```bash
python -m unittest -v tests.test_aks_hosting
```

Тестовете проверяват всички предварителни изисквания (и че всяко от тях може да се провали), както и изписването на свойствата в Azure CLI и
ARM REST, че отчетът никога не отпечатва идентификатори на ресурси, инвариантите на манифеста
(свързване с AKS, разгръщане на контейнер, без `codeConfiguration`), както и че агентът стартира и отговаря
`/readiness` в процеса. CI също изпълнява `azd ai agent doctor --local-only` върху манифеста.

---

## Практически упражнения

1. **Открийте грешката.** Запазете изхода от `az aks show` за тестов клъстер и изпълнете предварителната проверка.
   Поправете всяка неуспешна проверка или обяснете защо не можете да я промените в съществуващ клъстер.
2. **Изберете хостинг.** За (a) демонстрация на хакатон, (b) банка, чиято политика изисква всички изчислителни ресурси да са в
   собствен абонамент за Kubernetes, и (c) екип без опит с Kubernetes, изберете между
   хостинг, управляван от Foundry, и собствен клъстер AKS, и обосновете избора си.
3. **Прочетете манифеста.** В `azure.yaml`, намерете реда, който определя къде се изпълнява агентът. Какво
   се случва със същия `azure.yaml` ако го изтриете?
4. **Проследете идентичностите.** За всяка стъпка (извличане на образ, снимка на сесията, извикване на модела, инсталиране на разширението
   Foundry), посочете идентичността, която я изпълнява.
5. **Преобразувайте агент от Урок 4.** Какво трябва да промените в `azure.yaml` на Урок 4, за да разположите
   агента му в AKS, и кои функции от Урок 4 ще загубите?

---

## Ресурси

- [Хостван агент в собствен клъстер AKS (предварителна версия)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
- [Кратко ръководство: Разполагане на хостван агент в AKS (предварителна версия)](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [Предварителни изисквания и изисквания към AKS (предварителна версия)](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [Архитектура и ресурси (предварителна версия)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
- [Наличност на функциите и ограничения (предварителна версия)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [Конфигуриране на мрежата и правилата на защитната стена за BYO-AKS (предварителна версия)](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
- [Ръчна подготовка на ресурси за хоствани агенти в собствения ви клъстер AKS](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources)
- [Отстраняване на проблеми с хоствани агенти в собствен клъстер AKS](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
- [Официален пример: foundry-hosted-agents-on-your-aks](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks)
- [Хоствани агенти в Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Документация за Azure Kubernetes Service](https://learn.microsoft.com/azure/aks/)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Отказ от отговорност**:
Този документ е преведен с помощта на AI преводачески услуга [Co-op Translator](https://github.com/Azure/co-op-translator). Въпреки че се стремим към точност, моля имайте предвид, че автоматизираните преводи могат да съдържат грешки или неточности. Оригиналният документ на неговия роден език трябва да се счита за авторитетен източник. За критична информация се препоръчва професионален човешки превод. Ние не носим отговорност за каквито и да е недоразумения или неправилни тълкувания, произтичащи от използването на този превод.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->