# Урок 8: Розміщення агентів у власному кластері AKS (Попередня версія)

У [Уроці 4](../lesson-4-agentdeployment/README.md) ви розгорнули розміщеного агента, і Microsoft
Foundry запустила його для вас. В [Уроці 5](../lesson-5-hosted-agents-production/README.md) ви
дізналися, як керувати ним. Для багатьох команд цього достатньо.

Деякі організації мають ще одну вимогу: **робочі навантаження агентів мають виконуватися в межах
Kubernetes, яким вони вже керують**, із власними мережами, політиками, моніторингом і
плануванням потужностей. Функція Foundry **розміщення агента у власному кластері AKS** також відома як
**використання власного AKS (BYO AKS)**, створена саме для цього випадку. Ваш агент працює в кластері
Azure Kubernetes Service (AKS) яким ви володієте, а **Foundry Agent Service залишається місцем, де
ви розгортаєте агента, керуєте його версіями та викликаєте його**.

> **Попередня версія.** Функція розміщення агента у власному кластері AKS доступна в **загальнодоступній попередній версії**. Застосовуються
> [Додаткові умови використання попередніх версій Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> функціональність може змінюватися, а власний приклад Microsoft описано як *не* є
> готовим до використання у виробництві шаблоном. Для нього також потрібні підписка й регіон, у яких доступна
> попередня версія. Вузли AKS, розгортання моделі, реєстр контейнерів, сховище й телеметрія — усе це
> **потребує оплати в Azure**.

> **Що перевірено в цьому репозиторії.** Інструмент попередньої перевірки, приклад агента,
> маніфест і тести в цьому уроці перевіряються офлайн засобами CI без облікового запису Azure.
> повертав HTTP 200, а перевірка працездатності Docker `/readiness` пройшла успішно. Робочий процес на GitHub-hosted ще не запускався. Кроки
> підготовки ресурсів, розгортання та перевірки кластера відповідають Microsoft Learn і
> офіційному прикладу, але в цьому курсі їх
> не виконували від початку до кінця **для цього потрібна підписка з доступом до попередньої версії**: і вузли AKS, за які стягується плата. Зокрема,
> розгортання з `gpt-5.1` — це вибір, зроблений у цьому курсі; в офіційному прикладі використовується
> `FoundryChatClient` . Перш ніж розраховувати на цю функцію, перевірте `gpt-oss-120b`поточний стан у статті
> [про доступність функцій](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
> .

## Цілі навчання

Після завершення цього уроку ви зможете:

- Вирішувати, коли розміщувати агента у **власному кластері AKS** замість використання керованого Foundry розміщення.
- Пояснювати, **хто за що відповідає** (— Foundry, ви та Azure —) і які **ідентичності** задіяні.
- Перелічувати обмеження **попередньої версії** які впливають на проєктування, перш ніж почати розробку.
- **Перевіряти кластер AKS** на відповідність задокументованим вимогам за допомогою виконуваного інструмента попередньої перевірки.
- Читати `azure.yaml` що з’єднує проєкт Foundry із кластером і розгортає **контейнер**
  із розміщеним агентом.
- Розгортати, викликати й моніторити агента, а також знати, за якими компонентами потрібно стежити самостійно.

---

## Попередні вимоги

1. Пройдіть [Урок 4](../lesson-4-agentdeployment/README.md) (щоб дізнатися, що таке розміщений агент,)
   і прочитайте [Урок 5](../lesson-5-hosted-agents-production/README.md).
2. Підписка Azure і регіон, **у яких доступна попередня версія BYO AKS**. Щоб дозволити Foundry створювати
   допоміжні ідентичності та призначення ролей, ваш обліковий запис має мати роль **Owner**, або
   **Contributor** а також роль **Role Based Access Control Administrator**, на рівні підписки.
   Адміністратор може заздалегідь підготувати ці ресурси вручну; див. розділ
   [підготовка ресурсів вручну](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources).
3. Квота для розгортання `gpt-5.1` Global Standard і пулу вузлів агента AKS.
4. Локальні інструменти: Azure CLI, **Azure Developer CLI (`azd`) версії 1.27.1 або новішої,**, Python 3.13,
   `kubectl` та Azure `kubelogin`.
5. Розширення, які використовує попередня версія:

   ```bash
   az extension add --name aks-preview --upgrade
   az extension add --name application-insights --upgrade
   azd extension install microsoft.foundry --source azd
   ```

Для офлайн-частин цього уроку — (інструмента попередньої перевірки та тестів —) потрібні лише залежності курсу
з кореневого каталогу репозиторію (`python -m pip install -r requirements.txt`).

---

## 1. Навіщо розміщувати агентів у власному кластері AKS?

Сприймайте це як вибір **місця виконання обчислень**. Код агента, протокол Responses і
спосіб виклику агента залишаються незмінними. Змінюється лише те, кому належать базові машини.

| Вибрати... | Коли |
|---|---|
| **Кероване Foundry розміщення** (Уроки 4 і 5) | Ви хочете звести операційну роботу до мінімуму. Microsoft керує інфраструктурою розміщення. Це варіант за замовчуванням із найбільшим набором функцій. |
| **Власний кластер AKS** (цей урок) | Політика вимагає запускати робочі навантаження в межах вашої Kubernetes-інфраструктури; ви вже використовуєте AKS і маєте практики керування, налаштування мережі, моніторингу та планування потужностей; або вам потрібні керовані клієнтом мережа, ідентичності, сховище й реєстр для обчислень агента. |

Відповідальність **розподілена**:

| Microsoft керує | Ви керуєте |
|---|---|
| Foundry Agent Service і його API | Кластером AKS, пулами вузлів, версіями Kubernetes та образами вузлів |
| Розгортанням і оновленням компонентів Foundry, установлених у вашому кластері | Віртуальними мережами, DNS, маршрутами, брандмауерами та приватними кінцевими точками |
| Оркестрацією агентів і маршрутизацією автентифікованих викликів | Керованими ідентичностями, призначеннями ролей, сховищем і Azure Container Registry |
| Справністю служби Foundry | Кодом агентів, образами контейнерів, місткістю кластера та власним моніторингом |

> **Ключовий висновок:** BYO AKS передає **операційну відповідальність** вам. Якщо у вашій команді ніхто не хоче оновлювати образи
> вузлів і змінювати розмір пулів вузлів, залишайтеся на керованому Foundry розміщенні.

---

## 2. Як це працює

Foundry залишається **точкою входу до служби**. Агент працює як робоче навантаження Kubernetes у
виділеному ізольованому пулі вузлів у вашому кластері. Установлені Foundry компоненти — (розширення AKS —)
перетворюють розгортання агентів на ресурси Kubernetes і спрямовують до них запити.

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

П’ять ідентичностей розділяють обов’язки. Розуміння того, яка з них за що відповідає, заощаджує години
налагодження:

| Ідентичність | Призначення |
|---|---|
| **Ви (оператор)** | Створює конфігурацію розміщення та розгортає агентів. Не використовується запущеним агентом. |
| **Керована ідентичність розміщення** | Foundry використовує її для встановлення компонентів Foundry у вашому кластері та керування ними. |
| **Керована ідентичність робочого навантаження** | Використовується робочими навантаженнями агентів для доступу до сховища знімків сеансів. |
| **Ідентичність kubelet AKS** | Автентифікує вузол, коли той отримує образ агента з Azure Container Registry. Контейнер агента не завантажує власний образ. |
| **Ідентичність екземпляра агента** | Ідентичність самого розгорнутого агента. Їй потрібен доступ до вашої **моделі**. |

Сеанси агентів призупиняються та відновлюються шляхом архівування домашнього каталогу кожного сеансу в
обліковий запис сховища, **яким володієте ви**. Microsoft керує його вмістом, який може змінити або видалити
без попередження. Вважайте його станом платформи, а не місцем для власних даних.

Прочитайте повну [статтю про архітектуру](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
щоб дізнатися про мережеві потоки, внутрішній TLS та керування сертифікатами.

---

## 3. Перевірте обмеження, перш ніж почати

Багато функцій розміщених агентів працюють однаково в обох варіантах розміщення, але не всі. Плануйте,
враховуючи ці відмінності (станом на попередню версію за грудень 2026 року; завжди перевіряйте актуальну інформацію у
[статті про доступність функцій](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)).

**Не підтримується в попередній версії:**

- **Розгортання з вихідного коду.** Урок 4 використовує `azure.yaml` для цього `codeConfiguration`. В AKS потрібно
  самостійно надати **образ контейнера** — саме тому в цьому уроці є власний приклад.
  [`Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile).
- Безпосередня публікація в Microsoft 365 Copilot і Teams.
- Команди обчислень сеансу та відкриті порти сеансу.
- Керування Azure Policy для вихідного трафіку, знімків пам’яті під час запуску та приватного каталогу навичок.
- Середовище виконання **Microsoft Copilot**. призначене для агентів із промптами (див.
  [Урок 5](../lesson-5-hosted-agents-production/README.md#2-hosted-agent-prompt-agent-or-copilot-harness)),
  тому тут воно не застосовується.

**Доступно, але з відмінностями:**

- Кількість одночасних сеансів залежить від **місткості вашого пулу вузлів,**, а не від фіксованого обмеження платформи.
- Політика вихідного мережевого трафіку доступна, за винятком заголовків із секретами.
- Terraform працює як **автономний** Terraform, але не через `azd`.
- Сторонні реєстри (JFrog, Harbor) працюють через постачальник облікових даних Kubernetes, який ви
  встановлюєте на вузлах.

**Відома проблема:** у регіонах Japan West, Poland Central, Switzerland West, UK West і West Central US
трафік від Foundry до вашого кластера проходить через **публічну** мережу, навіть якщо використовується власна віртуальна
мережа.

---

## 4. Крок 1. Перевірте кластер

Кластер, який майже відповідає вимогам, спричинить проблеми на пізньому етапі, усунення яких триватиме довго. Для попередньої версії потрібні певні параметри, тому
спершу перевірте їх. У цьому уроці є [`aks_preflight.py`](../../../lesson-8-hosted-agents-on-aks/aks_preflight.py)невеликий інструмент, який
зчитує результати виконання `az aks show` і повідомляє про кожну задокументовану вимогу як **PASS**, **FAIL**
або **WARN**.

| Область | Вимога |
|---|---|
| Кластер | AKS **Standard** (а не Automatic), Kubernetes **версії 1.31 або новішої**, керована ідентичність (а не принципал-служба) |
| Мережа | **Azure CNI Overlay** або **Azure CNI Pod Subnet**, із **увімкненою мережевою політикою** увімкненою (kubenet і Azure CNI Node Subnet не підтримуються) |
| Ідентичність | **видавець OIDC** і **Workload Identity** увімкнені |
| Пул агентів | Виділений пул **User** на **Azure Linux** щонайменше з **`KataVmIsolation`**, одним вузлом, образом вузла версії `AKSAzureLinux-V3katagen2-202608.14.0` або новішої та міткою `agents.ai.azure.com/sandbox-node=true` |
| Стан | Кластер **і** пул агентів обидва мають повідомляти `Succeeded` |
| Регіон | Кластер розташований у **тому самому регіоні,** що й обліковий запис Foundry, у тій самій підписці |

Запустіть інструмент для перевірки кластера (у режимі лише для читання: він тільки викликає `az aks show`):

```bash
python lesson-8-hosted-agents-on-aks/aks_preflight.py \
  --resource-group <aks-resource-group> --name <aks-name> --foundry-location <region>
```

Або запустіть його на збережених результатах, зовсім без доступу до Azure:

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

Код завершення дорівнює `0` якщо помилок немає, `1` якщо вимога не виконана, а `2` якщо кластер
неможливо прочитати, тому інструмент можна використовувати в конвеєрі. Він ніколи не виводить ідентифікатори підписки чи ресурсів.

> **Успішний результат необхідний, але недостатній.** Інструмент не перевіряє мережеві та
> брандмауерні правила, дозволи, квоту чи доступність попередньої версії.

Немає сумісного кластера? В офіційному репозиторії прикладів
[`Azure-Samples/foundry-hosted-agents-on-your-aks`](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks),
є `provision_aks` скрипт для його створення (Azure CNI Overlay, OIDC, Workload Identity
і пул із пісочницею Kata). Спершу запустіть його без `-Apply` щоб спершу переглянути план, а потім виконайте
попередню перевірку для отриманого кластера.

---

## 5. Крок 2. Сплануйте мережу та дозволи

Foundry має мати доступ до вашого кластера, а агенти — до своїх залежностей. Опрацюйте
[правила мережі та брандмауера](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
**перш ніж** готувати ресурси. Найчастіше важливі такі моменти:

- **Вхідний трафік.** Foundry підключається до `foundry-router` служби в кластері. Для приватної
  мережі дозвольте TCP 443 із делегованої підмережі Foundry (розміром `/27` не менше
  делегованої `Microsoft.App/environments`) внутрішньому балансувальнику навантаження. Якщо ваш
  обліковий запис Foundry не використовує вставлення у приватну віртуальну мережу (або розташований у зазначених нижче регіонах із відомою проблемою,),
  Foundry використовує **публічний** балансувальник навантаження: дозвольте TCP 443 до його IP-адреси з
  `AzureMachineLearning` тегом служби (`AzureCloud` у регіонах East US 2 і Sweden Central), а також не
  розміщуйте попереду проксі-сервер або брандмауер вебзастосунків, який завершує TLS.
- **Вихідний трафік.** Дозвольте трафік для розширення AKS, Microsoft Container Registry, Microsoft Entra ID,
  вашого реєстру, сховища знімків сеансів, телеметрії та кінцевих точок Foundry. Не застосовуйте
  перевірку TLS до площини керування AKS, Microsoft Container Registry чи входу в Entra.
- **Блокування цих кінцевих точок може спричинити тайм-аут під час підготовки ресурсів або оновлення розширення,**, тому
  завислий `azd provision` процес часто вказує на проблему з брандмауером.

---

## 6. Крок 3. Ознайомтеся з агентом і маніфестом

Приклад навмисно зроблено невеликим, щоб **розміщення** було темою уроку, а не агент.

**[`agent/main.py`](../../../lesson-8-hosted-agents-on-aks/agent/main.py)** — це звичайний агент Microsoft Agent Framework, який обслуговується через
`ResponsesHostServer`, точно так само, як в Уроці 4. Єдина додаткова частина — інструмент
`describe_runtime`, який повідомляє факти про процес, що відповідає на запит: (ім’я хоста, версію Python
і наявність змінних середовища служби Kubernetes). Інструкції вказують моделі повідомити
лише те, що повертає інструмент, тож агент ніколи не *стверджує* що працює в AKS без доказів.

**[`agent/Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile)** збирає образ. Образ агента, розміщеного в хмарі, має прослуховувати
порт **8088** і відповідати `/readiness`, як це робить образ з уроку 4.

**[`azure.yaml`](../../../lesson-8-hosted-agents-on-aks/azure.yaml)** — це місце, де з’являється BYO AKS. Важливі три частини:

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

- `agentHosting.clusterResourceId` указує `azd` до якого кластера під’єднати проєкт Foundry.
  Без нього `azd` не створює це підключення. (Якщо ви створюєте ресурс Foundry на
  порталі Azure і вибираєте **Connected AKS cluster**, портал встановлює підключення, і ви
  видаляєте цей блок.)
- `docker` за допомогою `remoteBuild: true` розгортає **контейнер**. Немає `codeConfiguration`,
  оскільки розгортання з вихідного коду в AKS не підтримується.
- Розгортання моделі — це `gpt-5.1`, стандартний підхід у курсі. В офіційному прикладі Microsoft використовується
  `gpt-oss-120b` і перемикаються клієнтські бібліотеки; у цьому прикладі залишається те саме
  `FoundryChatClient` що й у решті курсу.

> **Примітка.** Обліковий запис Foundry та кластер AKS мають бути в **одному регіоні** і в одній
> підписці. Установіть `AZURE_LOCATION` на регіон кластера.

---

## 7. Крок 4: підготовка та розгортання

Виконайте ці команди з `lesson-8-hosted-agents-on-aks`. Вони створюють платні ресурси. Замініть
заповнювачі власними значеннями й **ніколи не додавайте їх до комітів**; `azd` зберігає значення середовища в
ігнорованій Git `.azure/` папці.

**1. Увімкніть попередню версію в оболонці, у якій виконується `azd provision`:**

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_BYO_AKS = "true"
```

```bash
export AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true
```

**2. Створіть середовище й укажіть у ньому свій кластер:**

```bash
azd env new <environment-name> --subscription "<subscription-id>" --location "<aks-region>"
azd env set AKS_RESOURCE_ID "<aks-resource-id>"
azd env set AZURE_RESOURCE_GROUP "<foundry-resource-group-name>"
```

**3. Підготуйте Foundry (обліковий запис, проєкт, модель і підключення до AKS), а потім розгорніть агента:**

```bash
azd provision
azd deploy
azd ai agent show --output json
```

Продовжуйте, коли JSON міститиме `instance_identity.principal_id`. Це **екземпляр агента
ідентичність** із кроку 2.

**4. Надайте агенту доступ до моделі.** Розширення не призначає цю роль за вас. Скористайтеся
ідентичністю **екземпляра агента** як суб’єктом, а не ідентичністю хостингу чи робочого навантаження, і призначте їй область дії
облікового запису Foundry, у якому розміщено розгортання моделі:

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
розмову. `azd ai agent doctor` не перевіряє виклики моделі, тож виклик і є справжньою перевіркою.
Призначення ролей може поширюватися кілька хвилин; якщо перший виклик завершується
помилкою авторизації, зачекайте й повторіть спробу.

---

## 8. Крок 5: перевірка та експлуатація

Використовуйте **команди лише для читання** щоб побачити, як Foundry розмістила агента. Цими ресурсами керує Foundry,
тож переглядайте їх, але не змінюйте.

Усі три інструменти Kubernetes (`az aks get-credentials`, `kubelogin` і `kubectl`) мають використовувати
той **самий файл kubeconfig**. У цьому уроці використовується окремий файл, щоб команди не могли змінити контексти
інших кластерів, а також задається `KUBECONFIG` щоб усі інструменти могли його знайти. Змінна середовища
діє лише в поточній оболонці, тому виконайте всі ці команди в одному сеансі.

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
`foundry-router` має мати IP-адресу балансувальника навантаження (а не `<pending>`) а її модуль має бути
у стані `Ready`. Папка `.azure/` ігнорується Git, тож kubeconfig ніколи не потрапить до коміту.

Перегляньте власні журнали агента через Foundry, використовуючи надрукований ідентифікатор сеансу `invoke`:

```bash
azd ai agent monitor --session-id "<session-id>" --type system --tail 100
azd ai agent monitor --session-id "<session-id>" --type console --tail 100
```

В AKS спостережуваність має два рівні. Foundry записує **трасування викликів на боці служби** до ресурсу
Application Insights, підключеного до вашого проєкту. **Ви** відповідаєте за стан вузлів,
Kubernetes, мережі, реєстру та сховища, а також за будь-який колектор OpenTelemetry, який використовуєте.

**Усунення несправностей**

| Ознака | Що перевірити |
|---|---|
| `azd provision` або час очікування встановлення розширення вичерпано | Правила вихідного трафіку для розширення AKS і кінцевих точок Microsoft Container Registry |
| `azd provision` завершується помилкою дозволу | Потрібна роль Owner або Contributor разом із Role Based Access Control Administrator. Інакше попросіть адміністратора [підготувати ресурси вручну](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) |
| Виклик завершується помилкою авторизації моделі | Роль призначено **суб’єкту** екземпляра агента й обмежено областю дії **облікового запису, де розміщено модель**; Зачекайте, поки зміни поширяться |
| Ще немає `instance_identity.principal_id` ? | Розгортання не завершено. Зачекайте, а потім повторно виконайте `azd ai agent show --output json` і `azd ai agent doctor` |
| Foundry не може підключитися до кластера | `foundry-router` має IP-адресу балансувальника навантаження, вхідне правило відповідає їй, а регіону немає в списку відомих проблем |
| Параметр AKS не розпізнається `azd` | Установіть `AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true` в **цій** оболонці, а ваше `microsoft.foundry` розширення підтримує BYO AKS (в офіційному прикладі зазначено, що стандартний пакет може ще не містити можливості попередньої версії) |
| `kubectl` показує не той кластер або просить увійти | `KUBECONFIG` вказує на файл уроку **у цій оболонці**. Виконайте `kubectl config current-context`, а потім знову виконайте `kubelogin convert-kubeconfig -l azurecli` ще раз |

Докладніші діагностичні відомості див. в офіційному
[посібнику з усунення несправностей](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
.

Відомості про критерії оцінювання запитів на злиття, димові тести й поетапне просування версій агентів див. в
[уроці 13: CI/CD для агентів](../lesson-13-agent-cicd/README.md).

Відомості про критерії оцінювання запитів на злиття, димові тести й поетапне просування версій агентів див. в
[уроці 13: CI/CD для агентів](../lesson-13-agent-cicd/README.md).

---

## 9. Очищення

Вузли AKS, реєстр, сховище та розгортання моделі продовжують коштувати грошей, доки ви їх не видалите
. Завершивши роботу, дотримуйтеся затвердженого у вашій організації процесу, наприклад видаліть
групу ресурсів, у якій містяться ресурси Foundry:

```bash
az group delete --name <foundry-resource-group-name> --yes --no-wait
```

Якщо ви створили кластер AKS для цього уроку, видаліть його окремо й видаліть локальний
kubeconfig, щоб не залишати облікові дані кластера. Не видаляйте ресурси, які вам не належать.

```powershell
Remove-Item .azure/lesson-kubeconfig -ErrorAction SilentlyContinue
Remove-Item Env:KUBECONFIG -ErrorAction SilentlyContinue
```

```bash
rm -f .azure/lesson-kubeconfig
unset KUBECONFIG
```

---

## Перевірка частин, що працюють офлайн

З кореневого каталогу репозиторію:

```bash
python -m unittest -v tests.test_aks_hosting
```

Тести перевіряють усі вимоги попередньої перевірки (та можливість отримати помилку для кожної з них), правильність назв властивостей Azure CLI та
ARM REST, відсутність ідентифікаторів ресурсів у звіті, інваріанти маніфесту
(підключення до AKS, розгортання контейнера, відсутність `codeConfiguration`), а також запуск агента й отримання відповіді
`/readiness` у тому самому процесі. CI також запускає `azd ai agent doctor --local-only` для маніфесту.

---

## Практичні завдання

1. **Знайдіть помилку.** Збережіть вивід `az aks show` для тестового кластера й виконайте попередню перевірку.
   Виправте кожну невдалу перевірку або поясніть, чому її не можна змінити в наявному кластері.
2. **Виберіть хостинг.** Для (а) демонстрації на хакатоні, (б) банку, політика якого вимагає, щоб усі обчислення виконувалися в
   власному кластері Kubernetes у його підписці, та (в) команди без фахівців із Kubernetes вирішіть, що обрати: хостинг під керуванням Foundry чи власний кластер AKS, і обґрунтуйте свій вибір.
   власний кластер AKS, і обґрунтуйте свій вибір.
3. **Прочитайте маніфест.** У `azure.yaml`знайдіть рядок, який визначає, де запускається агент. Що
   станеться з тим самим `azure.yaml` якщо видалити його?
4. **Визначте ідентичності.** Для кожного кроку (отримання образу, знімок сеансу, виклик моделі, встановлення розширення
   Foundry)назвіть ідентичність, яка його виконує.
5. **Перетворіть агента з уроку 4.** Що потрібно змінити в `azure.yaml` уроці 4, щоб розгорнути
   його агента в AKS, і які можливості уроку 4 буде втрачено?

---

## Ресурси

- [Агент, розміщений у власному кластері AKS (попередня версія)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
- [Короткий посібник: розгортання агента в AKS (попередня версія)](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [Попередні вимоги та вимоги до AKS (попередня версія)](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [Архітектура та ресурси (попередня версія)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
- [Доступність функцій та обмеження (попередня версія)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [Налаштування мережі та правил брандмауера для BYO-AKS (попередня версія)](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
- [Підготовка ресурсів вручну для агентів, розміщених у власному кластері AKS](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources)
- [Усунення несправностей агентів, розміщених у власному кластері AKS](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
- [Офіційний приклад: foundry-hosted-agents-on-your-aks](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks)
- [Агенти, розміщені в Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Документація Azure Kubernetes Service](https://learn.microsoft.com/azure/aks/)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Відмова від відповідальності**:
Цей документ було перекладено за допомогою сервісу штучного інтелекту для перекладу [Co-op Translator](https://github.com/Azure/co-op-translator). Хоча ми прагнемо до точності, будь ласка, майте на увазі, що автоматичні переклади можуть містити помилки або неточності. Оригінальний документ рідною мовою слід вважати авторитетним джерелом. Для критично важливої інформації рекомендується професійний людський переклад. Ми не несемо відповідальності за будь-які непорозуміння або неправильні тлумачення, що виникли внаслідок використання цього перекладу.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->