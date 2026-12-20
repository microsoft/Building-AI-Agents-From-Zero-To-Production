# Урок 8: Хоствани агенти във ваш собствен AKS клъстер (Предварителен преглед)

В [Урок 4](../lesson-4-agentdeployment/README.md) разположихте хостван агент и Microsoft
Foundry го изпълни вместо вас. В [Урок 5](../lesson-5-hosted-agents-production/README.md) научихте
как да го управлявате. За много екипи това е правилният момент да спрат.

Някои организации имат още едно изискване: **работните натоварвания на агентите трябва да се изпълняват в рамките на
границите на Kubernetes, които вече управляват**, със собствените си мрежи, правила, наблюдение и
планиране на капацитета. Функцията на Foundry **хостван агент във ваш собствен AKS клъстер** наричана още
**използвайте собствен AKS клъстер (BYO AKS)**, е предназначена за такива случаи. Агентът ви се изпълнява в клъстер на Azure
Kubernetes Service (AKS) който притежавате, а **Foundry Agent Service остава мястото, където
го разполагате, версионирате и извиквате**.

> **Предварителен преглед.** Хостваният агент във ваш собствен AKS клъстер е в **публичен предварителен преглед**. Прилагат се
> [Допълнителните условия за ползване на предварителните версии на Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> наборът от функции може да се променя, а собственият пример на Microsoft е описан като *не* готов
> за продукционна употреба шаблон. Освен това е необходим абонамент и регион, разрешени за
> предварителния преглед. Възлите на AKS, внедряването на модела, регистърът на контейнерите, хранилището и телеметрията водят до
> **такси за Azure**.

> **Какво е валидирано в това хранилище.** Инструментът за предварителна проверка, примерният агент,
> манифестът и тестовете в този урок са обхванати от офлайн проверки в CI, без акаунт в Azure.
> Изображението на контейнера беше създадено локално: `/readiness` върна HTTP 200 и проверката на изправността на Docker
> премина успешно. Работният поток, хостван в GitHub, още не е изпълняван. Стъпките за
> предоставяне на ресурси, разполагане и проверка на клъстера следват Microsoft Learn и
> официалния пример, но този курс **не ги е изпълнявал от начало до край**: те изискват абонамент с активиран предварителен преглед и
> платени възли на AKS. По-специално, `gpt-5.1` разполагането с
> `FoundryChatClient` е изборът в този курс; официалният пример използва `gpt-oss-120b`. Проверете
> [статията за наличността на функцията](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
> за актуалния статус, преди да планирате с оглед на тази функция.

## Цели на обучението

До края на този урок ще можете да:

- Решите кога да хоствате агент във **ваш собствен AKS клъстер** вместо в хоствана среда, управлявана от Foundry.
- Обясните **кой какво управлява** (Foundry, вие и Azure) и кои **идентичности** участват.
- Изброите ограниченията на предварителния преглед **на функцията** които влияят на дизайна ви, преди да започнете изграждането.
- **Проверите AKS клъстер** спрямо документираните изисквания с изпълним инструмент за предварителна проверка.
- Прочетете `azure.yaml` който свързва проект на Foundry с клъстер и разполага **контейнеризиран**
  хостван агент.
- Разположите, извикате и наблюдавате агента и да знаете кои части трябва да наблюдавате сами.

---

## Предварителни изисквания

1. Завършили сте [Урок 4](../lesson-4-agentdeployment/README.md) (и знаете какво представлява хостван агент)
   и сте прочели [Урок 5](../lesson-5-hosted-agents-production/README.md).
2. Абонамент за Azure и регион **с активиран предварителен преглед на BYO AKS**. За да може Foundry да създава
   поддържащите го идентичности и присвоявания на роли, акаунтът ви трябва да има **Owner**, или
   **Contributor** плюс **Role Based Access Control Administrator**, за абонамента.
   Администратор може предварително да осигури тези ресурси; вижте
   [подготовка на ресурсите ръчно](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources).
3. Квота за внедряване от типа `gpt-5.1` Global Standard и за пула от възли на агента в AKS.
4. Локални инструменти: Azure CLI, **Azure Developer CLI (`azd`) 1.27.1 или по-нова версия**, Python 3.13,
   `kubectl` и Azure `kubelogin`.
5. Разширенията, използвани от предварителния преглед:

   ```bash
   az extension add --name aks-preview --upgrade
   az extension add --name application-insights --upgrade
   azd extension install microsoft.foundry --source azd
   ```

За офлайн частите на този урок (инструментът за предварителна проверка и тестовете) са ви нужни само
зависимостите на курса от основната директория на хранилището (`python -m pip install -r requirements.txt`).

---

## 1. Защо да хоствате агенти във ваш собствен AKS клъстер?

Мислете за това като за избор на **мястото, където се изпълняват изчисленията**. Кодът на агента, протоколът Responses и
начинът, по който извиквате агента, остават същите. Променя се само собственикът на машините отдолу.

| Изберете... | Кога |
|---|---|
| **хостване, управлявано от Foundry** (Уроци 4 и 5) | Искате възможно най-малко оперативна работа. Microsoft изпълнява хостващата инфраструктура. Това е вариантът по подразбиране и предлага най-много функции. |
| **Ваш собствен AKS клъстер** (този урок) | Правилата изискват работните натоварвания да се изпълняват в рамките на вашите граници на Kubernetes; вече имате практики за управление на AKS, мрежи, наблюдение и капацитет; или се нуждаете от мрежи, идентичности, хранилище и регистър, управлявани от клиента, за изчислителните ресурси на агента. |

Отговорността е **споделена**:

| Microsoft управлява | Вие управлявате |
|---|---|
| Foundry Agent Service и неговите API | AKS клъстера, пуловете от възли, версиите на Kubernetes и образите на възлите |
| Разполагането и актуализирането на компонентите на Foundry, инсталирани във вашия клъстер | Виртуалните мрежи, DNS, маршрутите, защитните стени и частните крайни точки |
| Оркестрирането на агентите и маршрутизирането на удостоверените извиквания | Управляваните идентичности, присвояванията на роли, хранилището и Azure Container Registry |
| Изправността на услугата Foundry | Кода на агента, образите на контейнерите, капацитета на клъстера и собственото ви наблюдение |

> **Важно:** BYO AKS прехвърля **оперативните дейности** към вас. Ако никой от екипа ви не иска да актуализира образите
> на възлите и да оразмерява пуловете от възли, останете с хостването, управлявано от Foundry.

---

## 2. Как работи

Foundry остава **входната точка на услугата**. Агентът се изпълнява като работно натоварване на Kubernetes в
отделен, изолиран пул от възли във вашия клъстер. Инсталираните от Foundry компоненти (разширение на AKS)
преобразуват разполаганията на агенти в ресурси на Kubernetes и маршрутизират заявките към тях.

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

Пет идентичности разделят отговорностите. Ако знаете коя за какво служи, ще спестите часове
отстраняване на грешки:

| Идентичност | Предназначение |
|---|---|
| **Вие (операторът)** | Създавате конфигурацията за хостване и разполагате агентите. Не се използва от работещия агент. |
| **Управлявана идентичност за хостване** | Foundry я използва за инсталиране и управление на компонентите на Foundry във вашия клъстер. |
| **Управлявана идентичност на работното натоварване** | Използва се от работните натоварвания на агента за достъп до хранилището за моментни снимки на сесиите. |
| **Идентичност на kubelet в AKS** | Удостоверява възела, когато той изтегля образа на агента ви от Azure Container Registry. Контейнерът на агента не изтегля собствения си образ. |
| **Идентичност на екземпляра на агента** | Идентичността на самия разположен агент. Тя се нуждае от достъп до вашия **модел**. |

Сесиите на агентите се суспендират и възобновяват чрез архивиране на началната директория на всяка сесия в
акаунт за съхранение **който притежавате**. Microsoft управлява съдържанието му, което може да бъде променено или изтрито
без предизвестие. Считайте го за състояние на платформата, а не за място за собствени данни.

Прочетете цялата [статия за архитектурата](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
за мрежовите потоци, вътрешния TLS и обработката на сертификати.

---

## 3. Проверете ограниченията, преди да започнете изграждането

Много функции на хостваните агенти работят по един и същ начин и при двата варианта на хостване, но не всички. Планирайте
съобразно тези различия (статус към предварителния преглед от декември 2026 г.; винаги проверявайте отново
[статията за наличността на функцията](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)).

**Не се поддържа в предварителния преглед:**

- **Разполагане от изходен код.** В урок 4 `azure.yaml` се използва `codeConfiguration`. В AKS
  трябва да предоставите **образ на контейнер** вместо това — затова в този урок има собствен
  [`Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile).
- Директно публикуване в Microsoft 365 Copilot и Teams.
- Команди за изчислителните ресурси на сесията и изложени портове на сесията.
- Управление чрез Azure Policy за изходящ трафик, моментни снимки на паметта при стартиране и частният каталог на уменията.
- Средата за изпълнение **Microsoft Copilot**. Това е среда за изпълнение на агенти с подкани (вижте
  [Урок 5](../lesson-5-hosted-agents-production/README.md#2-hosted-agent-prompt-agent-or-copilot-harness)),
  така че тук не е приложима.

**Налично, с различия:**

- Едновременните сесии зависят от **капацитета на пула ви от възли**, а не от фиксирано ограничение на платформата.
- Правилата за изходящ мрежов трафик са налични, с изключение на заглавките, базирани на тайни.
- Terraform работи като **самостоятелен** Terraform, но не и чрез `azd`.
- Регистри на трети страни (JFrog, Harbor) работят чрез доставчик на идентификационни данни за Kubernetes, който
  инсталирате на възлите.

**Известен проблем:** в Japan West, Poland Central, Switzerland West, UK West и West Central US
трафикът от Foundry към клъстера ви използва **публичната** мрежа дори при използване на персонализирана виртуална
мрежа.

---

## 4. Стъпка 1: Проверете клъстера си

Клъстер, който е почти подходящ, ще се провали късно и бавно. Предварителният преглед изисква конкретни настройки, затова
първо ги проверете. В този урок е включен [`aks_preflight.py`](../../../lesson-8-hosted-agents-on-aks/aks_preflight.py)— малък инструмент, който
чете изхода на `az aks show` и отчита всяко документирано изискване като **УСПЕХ**, **НЕУСПЕХ**
или **ПРЕДУПРЕЖДЕНИЕ**.

| Област | Изискване |
|---|---|
| Клъстер | AKS **Standard** (а не Automatic), Kubernetes **1.31 или по-нова версия**, управлявана идентичност (а не принципал на услугата) |
| Мрежи | **Azure CNI Overlay** или **Azure CNI Pod Subnet**, с активирани **правила за мрежата** kubenet и Azure CNI Node Subnet не отговарят на изискванията (kubenet и Azure CNI Node Subnet не отговарят на изискванията) |
| Идентичност | **издател на OIDC** и **Workload Identity** са активирани |
| Пул на агента | Отделен **User** пул на **Azure Linux** с **`KataVmIsolation`**, поне един възел, образ на възел `AKSAzureLinux-V3katagen2-202608.14.0` или по-нова версия и етикетът `agents.ai.azure.com/sandbox-node=true` |
| Състояние | Клъстерът **и** пулът на агента и двата съобщават `Succeeded` |
| Регион | Клъстерът е в **същия регион** като акаунта на Foundry, в същия абонамент |

Изпълнете го спрямо клъстера си (в режим само за четене; той прави само извиквания `az aks show`):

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

Кодът за изход е `0` когато няма грешки, `1` когато дадено изискване не е изпълнено и `2` когато клъстерът
не може да бъде прочетен, така че можете да го използвате в конвейер. Никога не отпечатва идентификатори на абонаменти или ресурси.

> **Успешният резултат е необходим, но не и достатъчен.** Инструментът не проверява мрежата и
> правилата на защитната стена, разрешенията, квотата или активирането на предварителния преглед.

Нямате съвместим клъстер? Официалното примерно хранилище
[`Azure-Samples/foundry-hosted-agents-on-your-aks`](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks),
включва `provision_aks` скрипт, който създава такъв (Azure CNI Overlay, OIDC, Workload Identity
и пул със среда за изолиране Kata). Изпълнете го веднъж без `-Apply` за да прегледате първо плана, а след това изпълнете
предварителната проверка върху резултата.

---

## 5. Стъпка 2: Планирайте мрежите и разрешенията

Foundry трябва да има достъп до клъстера ви, а агентите — до зависимостите си. Прегледайте
[правилата за мрежата и защитната стена](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
**преди** да осигурите ресурсите. Най-често важните моменти са:

- **Входящ трафик.** Foundry достига до `foundry-router` услугата в клъстера. При частна
  мрежа разрешете TCP 443 от делегираната подмрежа на Foundry (с `/27` или по-голяма подмрежа
  делегирана към `Microsoft.App/environments`) нейния вътрешен балансьор на натоварването. Ако вашият акаунт в Foundry
  не използва инжектиране в частна виртуална мрежа (и в известните по-долу региони с проблем),
  Foundry използва вместо това **публичен** балансьор на натоварването: разрешете TCP 443 към неговия IP адрес от
  `AzureMachineLearning` етикета на услугата (`AzureCloud` в East US 2 и Sweden Central)и не
  поставяйте пред него прокси сървър или защитна стена за уеб приложения, която прекратява TLS.
- **Изходящ трафик.** Разрешете разширението на AKS, Microsoft Container Registry, Microsoft Entra ID,
  вашия регистър, хранилището за моментни снимки на сесиите, телеметрията и крайните точки на Foundry. Не прилагайте
  TLS инспекция към контролната равнина на AKS, Microsoft Container Registry или влизането в Entra.
- **Блокирането на тези крайни точки може да доведе до изтичане на времето за изчакване при предоставяне на ресурси или актуализации на разширенията**, така че
  заседналото `azd provision` често означава проблем със защитната стена.

---

## 6. Стъпка 3: Прегледайте агента и манифеста

Примерът умишлено е малък, така че **хостването** да е темата на урока, а не агентът.

**[`agent/main.py`](../../../lesson-8-hosted-agents-on-aks/agent/main.py)** е обикновен агент на Microsoft Agent Framework, предоставян чрез
`ResponsesHostServer`, точно както в урок 4. Единственото допълнение е един инструмент,
`describe_runtime`, който съобщава факти за процеса, отговарящ на (името на хоста, версията на Python
и дали са налични променливи на услугата на Kubernetes). Инструкциите казват на модела да съобщава
само това, което връща инструментът, така че агентът никога не *твърди* че работи в AKS без доказателства.

**[`agent/Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile)** изгражда образа. Образът на хостван агент трябва да слуша
на порт **8088** и да отговаря `/readiness`, както прави този от урок 4.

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

- `agentHosting.clusterResourceId` указва `azd` към кой клъстер да се свърже проектът Foundry.
  Без него `azd` не създава тази връзка. (Ако създадете ресурса Foundry в
  портала на Azure и изберете **Свързан клъстер AKS**, порталът създава връзката и вие
  премахвате този блок.)
- `docker` с `remoteBuild: true` разгръща **контейнер**. Няма `codeConfiguration`,
  защото разгръщането от изходния код не се поддържа в AKS.
- Разгръщането на модела е `gpt-5.1`, стандартът на курса. Официалният пример на Microsoft използва
  `gpt-oss-120b` и за него сменя клиентските библиотеки; този пример запазва същия
  `FoundryChatClient` като в останалата част на курса.

> **Забележка.** Акаунтът Foundry и клъстерът AKS трябва да са в **един и същ регион** и същия
> абонамент. Задайте `AZURE_LOCATION` на региона на клъстера.

---

## 7. Стъпка 4: Осигуряване и разгръщане

Изпълнете тези команди от `lesson-8-hosted-agents-on-aks`. Те създават ресурси, за които се таксува. Заменете
заместващите стойности със свои и **никога не ги добавяйте към комит**; `azd` съхранява стойностите на средата в
папка, която се игнорира от git. `.azure/` папка.

**1. Разрешете предварителната версия в обвивката, в която се изпълнява `azd provision`:**

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_BYO_AKS = "true"
```

```bash
export AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true
```

**2. Създайте среда и я насочете към клъстера си:**

```bash
azd env new <environment-name> --subscription "<subscription-id>" --location "<aks-region>"
azd env set AKS_RESOURCE_ID "<aks-resource-id>"
azd env set AZURE_RESOURCE_GROUP "<foundry-resource-group-name>"
```

**3. Осигурете ресурсите на Foundry (акаунт, проект, модел и връзка с AKS)и след това разположете агента:**

```bash
azd provision
azd deploy
azd ai agent show --output json
```

Продължете, когато JSON съдържа `instance_identity.principal_id`. Това е **екземплярът на агента
идентичност** от стъпка 2.

**4. Дайте на агента достъп до модела.** Разширението не задава тази роля вместо вас. Използвайте
основния обект на **екземпляра на агента** , а не идентичността на хоста или натоварването, и задайте обхват до
акаунта Foundry, в който се хоства разгръщането на модела:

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
разговора. `azd ai agent doctor` не тества извикванията на модела, затова извикването е истинският тест.
Разпространяването на назначенията на роли може да отнеме няколко минути; ако първото извикване е неуспешно с
грешка при упълномощаването, изчакайте и опитайте отново.

---

## 8. Стъпка 5: Проверка и работа

Използвайте **команди само за четене** за да видите как Foundry е разположил агента ви. Foundry управлява тези
ресурси, така че ги преглеждайте, но не ги променяйте.

Трите инструмента на Kubernetes (`az aks get-credentials`, `kubelogin` и `kubectl`) трябва да използват
един и същ **файл kubeconfig**. . В този урок се използва специален файл, така че командите да не могат да променят
контекстите на другите ви клъстери, а се задава `KUBECONFIG` така че всеки инструмент да може да го намери. Променлива на средата
действа само за текущата обвивка, затова изпълнете всички тези команди в една сесия.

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

В списъка с пространства от имена потърсете `foundry-system` и пространството от имена на проекта си. Услугата
`foundry-router` трябва да има IP адрес на балансьор на натоварването (а не `<pending>`) и нейният pod трябва да
е `Ready`. Папката `.azure/` се игнорира от git, така че kubeconfig никога няма да попадне в комит.

Прочетете собствените регистрационни файлове на агента през Foundry, като използвате идентификатора на сесията, който извежда `invoke`:

```bash
azd ai agent monitor --session-id "<session-id>" --type system --tail 100
azd ai agent monitor --session-id "<session-id>" --type console --tail 100
```

В AKS наблюдаемостта има два слоя. Foundry записва **трасировки на извикванията от страната на услугата** в ресурса
Application Insights, свързан с проекта ви. **Вие** отговаряте за състоянието на възлите,
Kubernetes, мрежата, регистъра и хранилището, както и за всеки колектор на OpenTelemetry, който изпълнявате.

**Отстраняване на неизправности**

| Симптом | Проверка |
|---|---|
| `azd provision` или инсталирането на разширението изтича | Изходящите правила за разширението AKS и крайните точки на Microsoft Container Registry |
| `azd provision` е неуспешно с грешка за разрешения | Нужни са ви Owner или Contributor плюс Role Based Access Control Administrator. В противен случай помолете администратор да [подготви ресурсите ръчно](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) |
| Извикването е неуспешно поради грешка при упълномощаването за модела | Ролята е зададена на **основния обект на екземпляра на агента** и обхватът ѝ е зададен на **акаунта, в който се хоства моделът**; изчакайте разпространяването |
| Все още няма `instance_identity.principal_id` IP адрес | Разгръщането не е завършено. Изчакайте, след което изпълнете отново `azd ai agent show --output json` и `azd ai agent doctor` |
| Foundry не може да достигне клъстера | `foundry-router` има IP адрес на балансьор на натоварването, входящото правило съвпада с него и регионът не е в списъка с известни проблеми |
| Настройката на AKS не се разпознава от `azd` | Задайте `AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true` в **тази** обвивка, а вашето `microsoft.foundry` разширение поддържа BYO AKS (в официалния пример се отбелязва, че стандартният пакет може все още да не включва възможност в предварителна версия) |
| `kubectl` показва грешния клъстер или ви подканва да влезете | `KUBECONFIG` насочва към файла на урока **в тази обвивка**. Изпълнете `kubectl config current-context`, след което изпълнете `kubelogin convert-kubeconfig -l azurecli` отново |

За по-задълбочена диагностика вижте
[ръководството за отстраняване на неизправности](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
.

За контролни етапи за оценяване на заявките за сливане, тестове за проверка на основната функционалност и поетапно популяризиране на версиите на агентите вижте
[Урок 13: CI/и CD за агенти](../lesson-13-agent-cicd/README.md).

За контролни етапи за оценяване на заявките за сливане, тестове за проверка на основната функционалност и поетапно популяризиране на версиите на агентите вижте
[Урок 13: CI/и CD за агенти](../lesson-13-agent-cicd/README.md).

---

## 9. Почистване

Възлите на AKS, регистърът, хранилището и разгръщането на модела продължават да трупат разходи, докато не ги изтриете
тях. Когато приключите, следвайте одобрения от организацията ви процес, например като изтриете
групата ресурси, в която се намират ресурсите на Foundry:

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

## Тестване на частите без връзка с интернет

От корена на хранилището:

```bash
python -m unittest -v tests.test_aks_hosting
```

Тестовете проверяват всяко предварително условие (и че всяко от тях може да бъде изпълнено неуспешно), както и изписването на свойствата в Azure CLI и
ARM REST, че отчетът никога не извежда идентификатори на ресурси, инвариантите на манифеста
(свързва AKS, разгръща контейнер, няма `codeConfiguration`)и че агентът се стартира и отговаря
`/readiness` в рамките на процеса. CI изпълнява и `azd ai agent doctor --local-only` върху манифеста.

---

## Практически упражнения

1. **Открийте грешката.** Запазете изхода от `az aks show` за тестов клъстер и изпълнете предварителната проверка.
   Коригирайте всяка неуспешна проверка или обяснете защо не можете да я промените в съществуващ клъстер.
2. **Изберете хостинг вариант.** За (а) демонстрация на хакатон, (б) банка, чиято политика изисква всички изчислителни ресурси да са в
   собствения ѝ абонамент за Kubernetes, и (в) екип без експертен опит с Kubernetes, решете между
   хостинг, управляван от Foundry, и собствен клъстер AKS, и обосновете избора си.
3. **Прочетете манифеста.** В `azure.yaml`, намерете реда, който определя къде се изпълнява агентът. Какво
   се случва със същия `azure.yaml` ако го изтриете?
4. **Проследете идентичностите.** За всяка стъпка (извличане на образ, моментна снимка на сесията, извикване на модела, инсталиране на разширението
   Foundry)посочете идентичността, която я изпълнява.
5. **Преобразувайте агент от урок 4.** Какво трябва да промените в `azure.yaml` на урок 4, за да разположите
   агента му в AKS и кои функции от урок 4 ще загубите?

---

## Ресурси

- [Хостван агент в собствен клъстер AKS (предварителна версия)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
- [Кратко ръководство: Разполагане на хостван агент в AKS (предварителна версия)](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [Предварителни условия и изисквания за AKS (предварителна версия)](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [Архитектура и ресурси (предварителна версия)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
- [Наличност на функции и ограничения (предварителна версия)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [Конфигуриране на мрежовите правила и правилата на защитната стена за BYO-AKS (предварителна версия)](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
- [Ръчна подготовка на ресурси за хоствани агенти в собствен клъстер AKS](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources)
- [Отстраняване на неизправности при хоствани агенти в собствен клъстер AKS](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
- [Официален пример: foundry-hosted-agents-on-your-aks](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks)
- [Хоствани агенти в Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Документация за Azure Kubernetes Service](https://learn.microsoft.com/azure/aks/)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Отказ от отговорност**:
Този документ е преведен с помощта на AI преводачески услуга [Co-op Translator](https://github.com/Azure/co-op-translator). Въпреки че се стремим към точност, моля имайте предвид, че автоматизираните преводи могат да съдържат грешки или неточности. Оригиналният документ на неговия роден език трябва да се счита за авторитетен източник. За критична информация се препоръчва професионален човешки превод. Ние не носим отговорност за каквито и да е недоразумения или неправилни тълкувания, произтичащи от използването на този превод.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->