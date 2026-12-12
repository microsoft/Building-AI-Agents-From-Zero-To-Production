# Урок 8: Розміщення агентів у власному кластері AKS (Попередній перегляд)

У [Уроці 4](../lesson-4-agentdeployment/README.md) ви розгорнули розміщеного агента, і Microsoft
Foundry запускала його за вас. В [Уроці 5](../lesson-5-hosted-agents-production/README.md) ви
дізналися, як керувати ним. Для багатьох команд цього достатньо.

Деякі організації мають ще одну вимогу: **робочі навантаження агентів мають виконуватися в межах
середовища Kubernetes, яким вони вже керують,**, із власною мережею, політиками, моніторингом і
плануванням ресурсів. Функція Foundry **розміщення агента у власному кластері AKS** також відома як
**використання власного AKS (BYO AKS)**, створена саме для цього. Ваш агент працює в кластері
Azure Kubernetes Service (AKS) , що належить вам, а **Foundry Agent Service залишається місцем, де
ви розгортаєте агента, керуєте його версіями та викликаєте його**.

> **Попередній перегляд.** Розміщення агента у власному кластері AKS доступне в **загальнодоступній попередній версії**. Застосовуються
> [додаткові умови використання Microsoft Azure Previews](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> , набір функцій може змінюватися, а власний приклад Microsoft описано як *не* готовий до
> промислового використання шаблон. Для нього також потрібні підписка й регіон, де ввімкнено
> попередню версію. Вузли AKS, розгортання моделі, реєстр контейнерів, сховище й телеметрія — усе це
> **платні ресурси Azure**.

> **Що перевірено в цьому репозиторії.** Інструмент попередньої перевірки, приклад агента,
> маніфест і тести в цьому уроці проходять офлайн-перевірки CI без облікового запису Azure.
> Образ контейнера створено локально: `/readiness` повернув HTTP 200, а перевірка працездатності Docker
> пройшла успішно. Робочий процес на GitHub-hosted runner ще не запускався. Кроки
> підготовки ресурсів, розгортання та перевірки кластера відповідають Microsoft Learn і
> офіційному прикладу, але в цьому курсі їх **не виконували наскрізно**: для них потрібні підписка з увімкненою попередньою версією
> і платні вузли AKS. Зокрема, `gpt-5.1` розгортання за допомогою
> `FoundryChatClient` — вибір цього курсу; в офіційному прикладі використовується `gpt-oss-120b`. Перш ніж планувати використання функції, перевірте
> [статтю про доступність функції](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
> і дізнайтеся її поточний стан.

## Навчальні цілі

Після завершення цього уроку ви зможете:

- Вирішувати, коли розміщувати агента у **власному кластері AKS** , а не на платформі, якою керує Foundry.
- Пояснювати, **хто за що відповідає** (— Foundry, ви та Azure —) і які **ідентичності** залучені.
- Перелічувати обмеження попередньої **версії** , які впливають на проєктування, ще до початку розробки.
- **Перевіряти кластер AKS** на відповідність документованим вимогам за допомогою виконуваного інструмента попередньої перевірки.
- Читати `azure.yaml` , який підключає проєкт Foundry до кластера та розгортає **контейнерного**
  агента.
- Розгортати, викликати й відстежувати агента, а також знати, за якими компонентами потрібно стежити самостійно.

---

## Передумови

1. Пройдено [Урок 4](../lesson-4-agentdeployment/README.md) (ви знаєте, що таке розміщений агент,)
   і прочитали [Урок 5](../lesson-5-hosted-agents-production/README.md).
2. Підписка й регіон Azure, **де ввімкнено попередню версію BYO AKS**. Щоб дозволити Foundry створити
   допоміжні ідентичності та призначення ролей, обліковому запису потрібна роль **Owner**, або
   **Contributor** разом із роллю **Role Based Access Control Administrator**, для підписки.
   Адміністратор може заздалегідь підготувати ці ресурси; див. розділ
   [підготовка ресурсів вручну](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources).
3. Квота для розгортання `gpt-5.1` Global Standard і для пулу вузлів агента AKS.
4. Локальні інструменти: Azure CLI, **Azure Developer CLI (`azd`) 1.27.1 або новішої версії**, Python 3.13,
   `kubectl` а також Azure `kubelogin`.
5. Розширення, які використовує попередня версія:

   ```bash
   az extension add --name aks-preview --upgrade
   az extension add --name application-insights --upgrade
   azd extension install microsoft.foundry --source azd
   ```

Для офлайн-частин цього уроку — (інструмента попередньої перевірки й тестів —) потрібні лише
залежності з кореневої папки репозиторію (`python -m pip install -r requirements.txt`).

---

## 1. Навіщо розміщувати агентів у власному кластері AKS?

Уявіть, що ви обираєте, **де виконуються обчислення**. Код агента, протокол Responses і
спосіб виклику агента залишаються незмінними. Змінюється лише те, кому належать базові машини.

| Виберіть... | Коли |
|---|---|
| **Розміщення під керуванням Foundry** (Уроки 4 і 5) | Якщо вам потрібні мінімальні операційні зусилля. Microsoft керує інфраструктурою розміщення. Це стандартний варіант із найбільшим набором функцій. |
| **Ваш власний кластер AKS** (цей урок) | Якщо політика вимагає виконання робочих навантажень у межах вашого середовища Kubernetes; ви вже маєте практики керування AKS, мережами, моніторингом і ресурсами; або для обчислювальних ресурсів агента потрібні мережа, ідентичності, сховище й реєстр під керуванням клієнта. |

Відповідальність **розподілена**:

| Microsoft керує | Ви керуєте |
|---|---|
| Foundry Agent Service та його API | Кластером AKS, пулами вузлів, версіями Kubernetes та образами вузлів |
| Розгортанням і оновленням компонентів Foundry, установлених у вашому кластері | Віртуальними мережами, DNS, маршрутами, брандмауерами й приватними кінцевими точками |
| Оркестрацією агентів і маршрутизацією автентифікованих викликів | Керованими ідентичностями, призначеннями ролей, сховищем і Azure Container Registry |
| Станом служби Foundry | Кодом агента, образами контейнерів, ресурсами кластера та власним моніторингом |

> **Головне:** BYO AKS передає **керування** вам. Якщо у вашій команді ніхто не хоче оновлювати образи
> вузлів і налаштовувати розмір пулів вузлів, залишайтеся на розміщенні під керуванням Foundry.

---

## 2. Як це працює

Foundry залишається **точкою входу до служби**. Агент працює як робоче навантаження Kubernetes у
виділеному ізольованому пулі вузлів у вашому кластері. Установлені Foundry компоненти (розширення AKS)
перетворюють розгортання агентів на ресурси Kubernetes і маршрутизують до них запити.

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

П’ять ідентичностей забезпечують розподіл обов’язків. Розуміння їхніх ролей заощадить години
налагодження:

| Ідентичність | Призначення |
|---|---|
| **Ви (оператор)** | Створює конфігурацію розміщення та розгортає агентів. Не використовується запущеним агентом. |
| **Керована ідентичність розміщення** | Foundry використовує її для встановлення компонентів Foundry у вашому кластері та керування ними. |
| **Керована ідентичність робочого навантаження** | Використовується робочими навантаженнями агентів для доступу до сховища знімків сеансів. |
| **Ідентичність kubelet AKS** | Автентифікує вузол, коли той завантажує образ агента з Azure Container Registry. Контейнер агента не завантажує власний образ. |
| **Ідентичність екземпляра агента** | Ідентичність самого розгорнутого агента. Їй потрібен доступ до вашої **моделі**. |

Сеанси агента призупиняються та відновлюються шляхом архівування домашнього каталогу кожного сеансу в
обліковий запис сховища, **який вам належить**. Microsoft керує його вмістом, який може змінюватися або видалятися
без попередження. Вважайте його станом платформи, а не місцем для власних даних.

Прочитайте повну [статтю про архітектуру](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
з описом мережевих потоків, внутрішнього TLS та обробки сертифікатів.

---

## 3. Перевірте обмеження, перш ніж почати

Багато функцій розміщених агентів працюють однаково в обох варіантах розміщення, але не всі. Плануйте
з урахуванням цих відмінностей (статусом на грудень 2026 року для попередньої версії; завжди повторно перевіряйте
[статтю про доступність функції](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)).

**Не підтримується в попередній версії:**

- **Розгортання з вихідного коду.** Уроці 4 `azure.yaml` використовується `codeConfiguration`. В AKS потрібно
  самостійно надати **образ контейнера** — саме тому в цьому уроці є власний
  [`Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile).
- Безпосередня публікація в Microsoft 365 Copilot і Teams.
- Команди обчислення сеансів і відкриті порти сеансів.
- Керування за допомогою Azure Policy для вихідного трафіку, знімків пам’яті під час запуску та приватного каталогу навичок.
- Середовище виконання **Microsoft Copilot**. призначене для агентів на основі запитів (див.
  [Урок 5](../lesson-5-hosted-agents-production/README.md#2-hosted-agent-prompt-agent-or-copilot-harness)),
  тому тут воно не застосовується.

**Доступно з відмінностями:**

- Кількість одночасних сеансів залежить від **ресурсів вашого пулу вузлів,**, а не від фіксованого обмеження платформи.
- Політика вихідного мережевого трафіку доступна, за винятком заголовків, що містять секрети.
- Terraform підтримується як **автономний** Terraform, але не через `azd`.
- Сторонні реєстри (JFrog, Harbor) працюють через постачальник облікових даних Kubernetes, якого ви
  встановлюєте на вузлах.

**Відома проблема:** у регіонах Japan West, Poland Central, Switzerland West, UK West і West Central US
трафік від Foundry до вашого кластера проходить через **загальнодоступну** мережу, навіть із настроюваною віртуальною
мережею.

---

## 4. Крок 1: Перевірте кластер

Кластер, який майже відповідає вимогам, спричинить збій на пізньому етапі, і його буде важко діагностувати. Для попередньої версії потрібні конкретні параметри, тож
спершу перевірте їх. У цьому уроці є [`aks_preflight.py`](../../../lesson-8-hosted-agents-on-aks/aks_preflight.py), невеликий інструмент, який
зчитує результат команди `az aks show` і повідомляє про кожну документовану вимогу як **PASS**, **FAIL**
або **WARN**.

| Область | Вимога |
|---|---|
| Кластер | AKS **Standard,** (не Automatic), Kubernetes **1.31 або новішої версії,**, керована ідентичність, (не принципал-служба) |
| Мережа | **Azure CNI Overlay** або **Azure CNI Pod Subnet**, із **увімкненою мережевою політикою** ; (kubenet і Azure CNI Node Subnet не підходять) |
| Ідентичність | **видавець OIDC** і **Workload Identity** увімкнено |
| Пул агентів | Виділений **User** пул на **Azure Linux** щонайменше з одним вузлом; образ вузла **`KataVmIsolation`**, або новішої версії та мітка `AKSAzureLinux-V3katagen2-202608.14.0` або новіша версія; мітка `agents.ai.azure.com/sandbox-node=true` |
| Стан | Кластер і **пул агентів обидва мають стан** «Готово» `Succeeded` |
| Регіон | Кластер розташований у **тому самому регіоні,** що й обліковий запис Foundry, у тій самій підписці |

Запустіть його для свого кластера (режим лише для читання: він лише викликає `az aks show`):

```bash
python lesson-8-hosted-agents-on-aks/aks_preflight.py \
  --resource-group <aks-resource-group> --name <aks-name> --foundry-location <region>
```

Або запустіть його для збереженого результату — доступ до Azure не потрібен:

```bash
az aks show --resource-group <aks-resource-group> --name <aks-name> --output json > cluster.json
python lesson-8-hosted-agents-on-aks/aks_preflight.py --cluster-json cluster.json
```

Ось як виглядає кластер із кількома помилками (це синтетичний приклад):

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

Код завершення — `0` якщо помилок немає, `1` якщо вимога не виконана, а `2` якщо кластер
неможливо прочитати; тож інструмент можна використовувати в конвеєрі. Він ніколи не виводить ідентифікатори підписки чи ресурсів.

> **Успішна перевірка необхідна, але недостатня.** Інструмент не перевіряє мережеві параметри й
> правила брандмауера, дозволи, квоти чи ввімкнення попередньої версії.

Немає сумісного кластера? В офіційному репозиторії прикладів
[`Azure-Samples/foundry-hosted-agents-on-your-aks`](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks),
є `provision_aks` скрипт для його створення (Azure CNI Overlay, OIDC, Workload Identity
і пул із пісочницею Kata). Спершу запустіть його без `-Apply` , щоб переглянути план, а потім запустіть
інструмент попередньої перевірки для отриманого результату.

---

## 5. Крок 2: Сплануйте мережу й дозволи

Foundry має отримувати доступ до вашого кластера, а агентам потрібен доступ до залежностей. Перевірте
[правила мережі й брандмауера](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
**перед** підготовкою ресурсів. Найважливіші моменти:

- **Вхідний трафік.** Foundry підключається до `foundry-router` служби в кластері. За приватної
  мережі дозвольте TCP 443 із делегованої підмережі Foundry (з `/27` підмережею /28 або більшою
  делегованою `Microsoft.App/environments`) для внутрішнього балансувальника навантаження. Якщо ваш
  обліковий запис Foundry не використовує приватне підключення до віртуальної мережі (або розташований в одному з регіонів із відомою проблемою нижче,),
  Foundry використовує **загальнодоступний** балансувальник навантаження: дозвольте TCP 443 до його IP-адреси з
  `AzureMachineLearning` тегом служби (`AzureCloud` у регіонах East US 2 і Sweden Central), а також не
  розміщуйте перед ним проксі-сервер або брандмауер вебзастосунків, який завершує TLS.
- **Вихідний трафік.** Дозвольте доступ до розширення AKS, Microsoft Container Registry, Microsoft Entra ID,
  вашого реєстру, сховища знімків сеансів, телеметрії та кінцевих точок Foundry. Не застосовуйте
  перевірку TLS до площини керування AKS, Microsoft Container Registry або входу в Entra.
- **Блокування цих кінцевих точок може призвести до перевищення часу очікування під час підготовки ресурсів або оновлення розширення;**, тому
  зависання `azd provision` часто спричинене проблемою з брандмауером.

---

## 6. Крок 3: Ознайомтеся з агентом і маніфестом

Приклад навмисно зроблено невеликим, щоб **розміщення** було темою уроку, а не агент.

**[`agent/main.py`](../../../lesson-8-hosted-agents-on-aks/agent/main.py)** — це звичайний агент Microsoft Agent Framework, який обслуговується через
`ResponsesHostServer`, так само, як в Уроці 4. Єдина додаткова функція — один інструмент,
`describe_runtime`, який повідомляє факти про процес, що відповідає на запит: (ім’я хоста, версію Python
і наявність змінних середовища служби Kubernetes). Інструкції вказують моделі повідомити
лише те, що повертає інструмент, тож агент ніколи не *стверджує* що працює в AKS без доказів.

**[`agent/Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile)** збирає образ. Образ агента з розміщенням має прослуховувати
порті **8088** і відповідати `/readiness`, як це робить образ із уроку 4.

**[`azure.yaml`](../../../lesson-8-hosted-agents-on-aks/azure.yaml)** з’являється варіант BYO AKS. Важливі три частини:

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

- `agentHosting.clusterResourceId` вказує `azd` до якого кластера під’єднати проєкт Foundry.
  Без нього `azd` не створює це підключення. (Якщо створити ресурс Foundry на
  порталі Azure і вибрати **Підключений кластер AKS**, портал створить підключення, а ви
  видалите цей блок.)
- `docker` за допомогою `remoteBuild: true` розгортає **контейнер**. Немає `codeConfiguration`,
  оскільки розгортання з вихідного коду в AKS не підтримується.
- Розгортання моделі — це `gpt-5.1`, стандарт курсу. В офіційному прикладі Microsoft використовується
  `gpt-oss-120b` і клієнтські бібліотеки замінюються на відповідні для нього; у цьому прикладі лишається той самий
  `FoundryChatClient` , що й в решті курсу.

> **Примітка.** Обліковий запис Foundry і кластер AKS мають бути в **одному регіоні** та в одній
> підписці. Установіть `AZURE_LOCATION` на регіон кластера.

---

## 7. Крок 4: Підготовка до роботи та розгортання

Виконайте ці команди з `lesson-8-hosted-agents-on-aks`. Вони створюють ресурси, за які стягується плата. Замініть
заповнювачі власними значеннями та **ніколи не додавайте їх до системи контролю версій**; `azd` зберігає значення середовища в
папці, яку Git ігнорує `.azure/` .

**1. Увімкніть попередню версію в оболонці, де запускається `azd provision`:**

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_BYO_AKS = "true"
```

```bash
export AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true
```

**2. Створіть середовище та вкажіть у ньому свій кластер:**

```bash
azd env new <environment-name> --subscription "<subscription-id>" --location "<aks-region>"
azd env set AKS_RESOURCE_ID "<aks-resource-id>"
azd env set AZURE_RESOURCE_GROUP "<foundry-resource-group-name>"
```

**3. Підготуйте Foundry (обліковий запис, проєкт, модель і підключення AKS), а потім розгорніть агента:**

```bash
azd provision
azd deploy
azd ai agent show --output json
```

Продовжуйте, коли JSON міститиме `instance_identity.principal_id`. Це **екземпляр агента
ідентичності** з кроку 2.

**4. Надайте агенту доступ до моделі.** Розширення не призначає цю роль автоматично. Використайте
для **екземпляра агента** суб’єкт безпеки, а не ідентичність розміщення чи робочого навантаження, і задайте область дії —
обліковий запис Foundry, у якому розміщено розгортання моделі:

```bash
az role assignment create \
  --assignee-object-id "<agent-instance-principal-id>" \
  --assignee-principal-type ServicePrincipal \
  --role "Cognitive Services OpenAI User" \
  --scope "<model-hosting-foundry-account-resource-id>"
```

**5. Перевірте готовність і поспілкуйтеся з агентом:**

```bash
azd ai agent doctor
azd ai agent invoke --new-session "Remember the test word ORCHID. Reply with a brief acknowledgment."
azd ai agent invoke "What test word did I ask you to remember?"
azd ai agent invoke "Where are you running?"
```

Друга відповідь має містити `ORCHID`, що свідчить про те, що сеанс Foundry зберіг
розмову. `azd ai agent doctor` не перевіряє виклики моделі, тож реальна перевірка — це виклик.
Призначення ролей може поширюватися кілька хвилин; якщо перший виклик завершиться
помилкою авторизації, зачекайте й повторіть спробу.

---

## 8. Крок 5: Перевірка та експлуатація

Використовуйте **команди лише для читання** щоб побачити, як Foundry розмістив агента. Цими
ресурсами керує Foundry, тож переглядайте їх, але не змінюйте.

Усі три інструменти Kubernetes (`az aks get-credentials`, `kubelogin` і `kubectl`) мають використовувати
той **самий файл kubeconfig**. . У цьому уроці використовується окремий файл, щоб команди не могли змінити контексти
інших кластерів, а параметр `KUBECONFIG` забезпечує доступ до нього для кожного інструмента. Змінна середовища
діє лише в поточній оболонці, тож виконайте всі ці команди в одному сеансі.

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

У списку просторів імен знайдіть `foundry-system` і простір імен свого проєкту. Служба
`foundry-router` має отримати IP-адресу балансувальника навантаження (а не `<pending>`) і її модуль має бути
у стані `Ready`. Папка `.azure/` ігнорується Git, тож файл kubeconfig ніколи не потрапить до коміту.

Перегляньте власні журнали агента через Foundry, використавши ідентифікатор сеансу, виведений `invoke`:

```bash
azd ai agent monitor --session-id "<session-id>" --type system --tail 100
azd ai agent monitor --session-id "<session-id>" --type console --tail 100
```

В AKS є два рівні спостережуваності. Foundry записує **трасування викликів на стороні служби** до ресурсу
Application Insights, підключеного до вашого проєкту. **Ви** відповідаєте за стан вузлів,
Kubernetes, мережі, реєстру й сховища, а також за будь-який колектор OpenTelemetry, який ви запускаєте.

**Усунення неполадок**

| Симптом | Що перевірити |
|---|---|
| `azd provision` або встановлення розширення завершується тайм-аутом | Правила вихідного трафіку для розширення AKS і кінцевих точок Microsoft Container Registry |
| `azd provision` завершується помилкою дозволу | Потрібна роль Owner або Contributor разом із Role Based Access Control Administrator. Інакше попросіть адміністратора [підготувати ресурси вручну](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) |
| Виклик завершується помилкою авторизації моделі | Роль призначена **суб’єкту безпеки** екземпляра агента й має область дії **облікового запису, у якому розміщено модель**; Зачекайте, поки зміни набудуть чинності |
| Ще немає `instance_identity.principal_id` IP-адреси | Розгортання ще не завершилося. Зачекайте, а потім повторно виконайте `azd ai agent show --output json` і `azd ai agent doctor` |
| Foundry не може підключитися до кластера | `foundry-router` має IP-адресу балансувальника навантаження, правило вхідного трафіку відповідає цій адресі, а регіону немає у списку відомих проблем |
| Параметр AKS не розпізнається `azd` | Ви встановили `AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true` у **цій** оболонці, і ваше розширення `microsoft.foundry` підтримує BYO AKS (в офіційному прикладі зазначено, що стандартний набір, можливо, ще не містить можливості попередньої версії) |
| `kubectl` показує неправильний кластер або просить увійти | `KUBECONFIG` указує на файл уроку **у цій оболонці**. Виконайте `kubectl config current-context`, а потім знову виконайте `kubelogin convert-kubeconfig -l azurecli` ще раз |

Докладнішу діагностику див. в офіційному
[посібнику з усунення неполадок](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
.

Щоб дізнатися про перевірки для оцінювання запитів на злиття, швидкі тести й поетапне просування версій агентів, див.
[Урок 13: CI/і CD для агентів](../lesson-13-agent-cicd/README.md).

Щоб дізнатися про перевірки для оцінювання запитів на злиття, швидкі тести й поетапне просування версій агентів, див.
[Урок 13: CI/і CD для агентів](../lesson-13-agent-cicd/README.md).

---

## 9. Очищення ресурсів

Вузли AKS, реєстр, сховище й розгортання моделі продовжуватимуть коштувати грошей, доки ви їх не видалите
. Завершивши роботу, дотримуйтеся затвердженої у вашій організації процедури, наприклад видаліть
групу ресурсів, у якій розміщено ресурси Foundry:

```bash
az group delete --name <foundry-resource-group-name> --yes --no-wait
```

Якщо ви створили кластер AKS для цього уроку, видаліть його окремо й вилучіть локальний
файл kubeconfig, щоб не залишилося облікових даних кластера. Не видаляйте ресурси, які вам не належать.

```powershell
Remove-Item .azure/lesson-kubeconfig -ErrorAction SilentlyContinue
Remove-Item Env:KUBECONFIG -ErrorAction SilentlyContinue
```

```bash
rm -f .azure/lesson-kubeconfig
unset KUBECONFIG
```

---

## Тестування автономних частин

З кореневої папки репозиторію:

```bash
python -m unittest -v tests.test_aks_hosting
```

Тести перевіряють кожну вимогу попередньої перевірки (та можливість відмови для кожної з них), написання властивостей Azure CLI й
ARM REST, відсутність ідентифікаторів ресурсів у звіті, інваріанти маніфесту
(підключення до AKS, розгортання контейнера, відсутність `codeConfiguration`)та запуск і відповіді агента
`/readiness` у межах процесу. CI також запускає `azd ai agent doctor --local-only` для маніфесту.

---

## Практичні вправи

1. **Знайдіть помилку.** Збережіть вивід `az aks show` для тестового кластера й запустіть попередню перевірку.
   Виправте кожну невдалу перевірку або поясніть, чому не можете змінити відповідний параметр на наявному кластері.
2. **Виберіть середовище розміщення.** Для (а) демонстрації на хакатоні, (б) банку, політика якого вимагає, щоб усі обчислення виконувалися в
   Kubernetes власної підписки, і (в) команди без досвіду роботи з Kubernetes вирішіть, що вибрати: розміщення під керуванням Foundry чи власний кластер AKS, і обґрунтуйте вибір.
   та обґрунтуйте його.
3. **Прочитайте маніфест.** У файлі `azure.yaml`знайдіть рядок, який визначає, де працюватиме агент. Що
   станеться з тим самим `azure.yaml` якщо його видалити?
4. **Визначте ідентичності.** Для кожного кроку (отримання образу, знімок сеансу, виклик моделі, встановлення розширення
   Foundry)назвіть ідентичність, яка його виконує.
5. **Перетворіть агента з уроку 4.** Що потрібно змінити в `azure.yaml` з уроку 4, щоб розгорнути
   агента в AKS, і які можливості з уроку 4 буде втрачено?

---

## Ресурси

- [Агент із розміщенням у власному кластері AKS (попередня версія)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
- [Короткий посібник: розгортання агента з розміщенням у AKS (попередня версія)](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [Попередні вимоги та вимоги до AKS (попередня версія)](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [Архітектура та ресурси (попередня версія)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
- [Доступність функцій та обмеження (попередня версія)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [Налаштування мережі та правил брандмауера для BYO-AKS (попередня версія)](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
- [Підготовка ресурсів вручну для агентів із розміщенням у власному кластері AKS](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources)
- [Усунення неполадок агентів із розміщенням у власному кластері AKS](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
- [Офіційний приклад: foundry-hosted-agents-on-your-aks](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks)
- [Агенти з розміщенням у Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Документація Azure Kubernetes Service](https://learn.microsoft.com/azure/aks/)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Відмова від відповідальності**:
Цей документ було перекладено за допомогою сервісу штучного інтелекту для перекладу [Co-op Translator](https://github.com/Azure/co-op-translator). Хоча ми прагнемо до точності, будь ласка, майте на увазі, що автоматичні переклади можуть містити помилки або неточності. Оригінальний документ рідною мовою слід вважати авторитетним джерелом. Для критично важливої інформації рекомендується професійний людський переклад. Ми не несемо відповідальності за будь-які непорозуміння або неправильні тлумачення, що виникли внаслідок використання цього перекладу.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->