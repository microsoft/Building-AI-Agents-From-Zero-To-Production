# Лекција 8: Хостовани агенти на сопственом AKS кластеру (Преглед)

У [Лекцији 4](../lesson-4-agentdeployment/README.md) сте применили хостованог агента, а Microsoft
Foundry га је покренуо уместо вас. У [Лекцији 5](../lesson-5-hosted-agents-production/README.md) сте
научили како да њиме управљате. За многе тимове то је право место за заустављање.

Неке организације имају још један захтев: **оптерећења агената морају да раде унутар
Kubernetes окружења којим већ управљају**, са сопственим умрежавањем, смерницама, надгледањем и
планирањем капацитета. Foundry функција **хостовани агент на сопственом AKS кластеру** која се назива и
**донесите сопствени AKS (BYO AKS)**, намењена је том случају. Ваш агент ради на Azure
Kubernetes Service (AKS) кластеру који поседујете, а **Foundry Agent Service остаје место где
га примењујете, верзионишете и позивате**.

> **Преглед.** Хостовани агент на сопственом AKS кластеру је у фази **јавног прегледа**. Примењују се
> [Допунски услови коришћења за Microsoft Azure прегледе](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> ; скуп функција може да се мења, а сопствени пример Microsoft-а окарактерисан је као *не* продукцијски
> спреман шаблон. Такође су потребни претплата и регион омогућени за
> преглед. AKS чворови, примена модела, регистар контејнера, складиште и телеметрија подразумевају
> **трошкове Azure-а**.

> **Шта је проверено у овом спремишту.** Алатка за претходну проверу, пример агента,
> манифест и тестови у овој лекцији покривени су офлајн CI проверама које не захтевају Azure налог.
> Слика контејнера је изграђена локално: `/readiness` вратио је HTTP 200, а Docker провера исправности
> је прошла. Ток рада хостован на GitHub-у још није покренут. Кораци за
> обезбеђивање ресурса, примену и проверу кластера прате Microsoft Learn и
> званични пример, али их овај курс **није спровео од почетка до краја**: захтевају претплату омогућену за преглед
> и AKS чворове који се наплаћују. Конкретно, примена са `gpt-5.1` помоћу
> `FoundryChatClient` је избор овог курса; званични пример користи `gpt-oss-120b`уместо тога. Проверите
> [чланак о доступности функције](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
> за најновији статус пре него што планирате ослањајући се на неку функцију.

## Циљеви учења

До краја ове лекције моћи ћете да:

- Одлучите када да хостујете агента на **сопственом AKS кластеру** уместо на хостингу којим управља Foundry.
- Објасните **ко чиме управља** (Foundry, ви и Azure) и који су **идентитети** укључени.
- Наведете ограничења прегледа **која** утичу на дизајн пре него што почнете са изградњом.
- **Проверите AKS кластер** у односу на документоване захтеве помоћу извршиве алатке за претходну проверу.
- Прочитајте `azure.yaml` манифест који повезује Foundry пројекат са кластером и примењује **контејнер**
  хостованог агента.
- Примените, позовите и надгледајте агента и знајте које делове морате сами да надгледате.

---

## Предуслови

1. Завршили сте [Лекцију 4](../lesson-4-agentdeployment/README.md) (па знате шта је хостовани агент)
   и прочитали сте [Лекцију 5](../lesson-5-hosted-agents-production/README.md).
2. Azure претплата и регион **омогућени за BYO AKS преглед**. Да бисте дозволили Foundry-ју да креира
   пратеће идентитете и доделе улога, вашем налогу су потребне дозволе **Owner**, или
   **Contributor** плус **Role Based Access Control Administrator**, на претплати.
   Администратор може унапред да обезбеди ове ресурсе; погледајте
   [ручно припремање ресурса](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources).
3. Квота за примену `gpt-5.1` Global Standard и за AKS базен чворова агента.
4. Локалне алатке: Azure CLI, **Azure Developer CLI (`azd`) верзије 1.27.1 или новије**, Python 3.13,
   `kubectl` и Azure CLI. `kubelogin`.
5. Екстензије које користи преглед:

   ```bash
   az extension add --name aks-preview --upgrade
   az extension add --name application-insights --upgrade
   azd extension install microsoft.foundry --source azd
   ```

За офлајн делове ове лекције (алатку за претходну проверу и тестове) потребне су вам само
зависности курса из основног директоријума спремишта (`python -m pip install -r requirements.txt`).

---

## 1. Зашто хостовати агенте на сопственом AKS кластеру?

Замислите то као избор **места на ком се налази рачунарска инфраструктура**. Код агента, протокол Responses и
начин на који позивате агента остају исти. Мења се само ко поседује машине испод.

| Изаберите... | Када |
|---|---|
| **хостингом управља Foundry** (Лекције 4 и 5) | Желите што мање оперативног посла. Microsoft покреће инфраструктуру за хостинг. Ово је подразумевана опција и има највише функција. |
| **Ваш сопствени AKS кластер** (ова лекција) | Смернице захтевају да оптерећења раде унутар вашег Kubernetes окружења; већ имате праксе управљања AKS-ом, умрежавања, надгледања и планирања капацитета; или су вам за рачунарске ресурсе агента потребни умрежавање, идентитети, складиште и регистар којима управља корисник. |

Одговорност је **подељена**:

| Microsoft управља | Ви управљате |
|---|---|
| услугом Foundry Agent Service и њеним API-јима | AKS кластером, базенима чворова, верзијама Kubernetes-а и сликама чворова |
| применом и ажурирањем компоненти Foundry-ја инсталираних у вашем кластеру | виртуелним мрежама, DNS-ом, путањама, заштитним зидовима и приватним крајњим тачкама |
| оркестрацијом агената и рутирањем позива са аутентификацијом | управљаним идентитетима, доделама улога, складиштем и Azure Container Registry-јем |
| стањем услуге Foundry | кодом агента, сликама контејнера, капацитетом кластера и сопственим надгледањем |

> **Кључна напомена:** BYO AKS преноси **оперативне обавезе** на вас. Ако нико у вашем тиму не жели да ажурира слике чворова
> и одређује величину базена чворова, останите на хостингу којим управља Foundry.

---

## 2. Како функционише

Foundry остаје **улазна тачка услуге**. Агент ради као Kubernetes оптерећење у
наменском, изолованом базену чворова у вашем кластеру. Компоненте које инсталира Foundry, (AKS екстензија,)
претварају примене агената у Kubernetes ресурсе и усмеравају захтеве ка њима.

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

Пет идентитета раздваја одговорности. Ако знате који је који, уштедећете сате
на отклањању грешака:

| Идентитет | Намена |
|---|---|
| **Ви (оператор)** | Креирате конфигурацију хостинга и примењујете агенте. Покренути агент га не користи. |
| **Управљани идентитет хостинга** | Foundry га користи за инсталирање и управљање компонентама Foundry-ја у вашем кластеру. |
| **Управљани идентитет оптерећења** | Користе га оптерећења агената за приступ складишту снимака сесија. |
| **AKS kubelet идентитет** | Аутентификује чвор приликом преузимања слике агента из Azure Container Registry-ја. Контејнер агента не преузима сам своју слику. |
| **Идентитет инстанце агента** | Идентитет самог примењеног агента. Потребан му је приступ вашем **моделу**. |

Сесије агента се суспендују и настављају архивирањем почетног директоријума сваке сесије у
налог за складиште **који је у вашем власништву**. Microsoft управља његовим садржајем, који може да се измени или избрише
без обавештења. Третирајте га као стање платформе, а не као место за сопствене податке.

Прочитајте цео [чланак о архитектури](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
за токове мрежног саобраћаја, интерни TLS и руковање сертификатима.

---

## 3. Проверите ограничења пре него што почнете са изградњом

Многе функције хостованих агената раде исто на обе опције хостинга, али не све. Планирајте
имајући у виду ове разлике (статус на дан прегледа из децембра 2026; увек поново проверите
[чланак о доступности функције](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)).

**Није подржано у прегледу:**

- **Примена из изворног кода.** функција из Лекције 4 `azure.yaml` користи изворни код `codeConfiguration`На AKS-у,
  уместо тога **морате да наведете слику контејнера** због чега ова лекција има сопствену.
  [`Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile).
- Директно објављивање у Microsoft 365 Copilot и Teams.
- Команде за рачунарске ресурсе сесије и изложени портови сесије.
- Управљање Azure Policy-јем за излазни саобраћај, снимци меморије при покретању и приватни каталог вештина.
- Извршно окружење **Microsoft Copilot**. је извршно окружење за агенте са упутствима (погледајте
  [Лекцију 5](../lesson-5-hosted-agents-production/README.md#2-hosted-agent-prompt-agent-or-copilot-harness)),
  па се овде не примењује.

**Доступно, уз разлике:**

- Број истовремених сесија зависи од **капацитета вашег базена чворова,**, а не од фиксног ограничења платформе.
- Смернице за излазни мрежни саобраћај су доступне, осим заглавља заснованих на тајнама.
- Terraform функционише као **самостални** Terraform, али не преко услуге `azd`.
- Регистри трећих страна (JFrog, Harbor) функционишу преко добављача Kubernetes акредитива ког
  инсталирате на чворовима.

**Познати проблем::** у регионима Japan West, Poland Central, Switzerland West, UK West и West Central US,
саобраћај од Foundry-ја ка вашем кластеру користи **јавну** мрежу, чак и са прилагођеном виртуелном
мрежом.

---

## 4. Корак 1: Проверите кластер

Кластер који је скоро одговарајући отказује касно и споро. Преглед захтева одређена подешавања, зато
их прво проверите. Ова лекција укључује [`aks_preflight.py`](../../../lesson-8-hosted-agents-on-aks/aks_preflight.py)алатку за претходну проверу, малу алатку која
чита излаз команде `az aks show` и приказује статус сваког документованог захтева као **ПРОЛАЗ**, **НЕПРОЛАЗ**
или **УПОЗОРЕЊЕ**.

| Област | Захтев |
|---|---|
| Кластер | AKS **Standard** (а не Automatic)Kubernetes **верзија 1.31 или новија**, управљани идентитет (а не услужни принципал) |
| Умрежавање | **Azure CNI Overlay** или **Azure CNI Pod Subnet**, са **омогућеним мрежним смерницама** мрежним смерницама (kubenet и Azure CNI Node Subnet нису подржани) |
| Идентитет | **OIDC издавач** и **Workload Identity** омогућени |
| Базен агента | Наменски **User** базен заснован на систему **Azure Linux** са **`KataVmIsolation`**, најмање једним чвором, сликом чвора `AKSAzureLinux-V3katagen2-202608.14.0` верзије или новије и ознаком `agents.ai.azure.com/sandbox-node=true` |
| Стање | Кластер **и** базен агента оба пријављују да су исправни `Succeeded` |
| Регион | Кластер се налази у **истом региону** као налог Foundry, у истој претплати |

Покрените је на свом кластеру (у режиму само за читање; позива само `az aks show`):

```bash
python lesson-8-hosted-agents-on-aks/aks_preflight.py \
  --resource-group <aks-resource-group> --name <aks-name> --foundry-location <region>
```

Или је покрените над сачуваним излазом, без икаквог приступа Azure-у:

```bash
az aks show --resource-group <aks-resource-group> --name <aks-name> --output json > cluster.json
python lesson-8-hosted-agents-on-aks/aks_preflight.py --cluster-json cluster.json
```

Ево како изгледа кластер са неколико грешака (ово је синтетички пример):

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

Излазни код је `0` ако нема грешака, `1` ако неки захтев није испуњен и `2` ако кластер
не може да се прочита, па алатку можете да користите у цевоводу. Она никада не приказује ИД-ове претплата или ресурса.

> **Успешан резултат је неопходан, али није довољан.** Алатка не проверава мрежне поставке и
> правила заштитног зида, дозволе, квоту нити омогућеност прегледа.

Немате компатибилан кластер? Званично узорно спремиште
[`Azure-Samples/foundry-hosted-agents-on-your-aks`](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks),
садржи `provision_aks` скрипту која га креира (Azure CNI Overlay, OIDC, Workload Identity
и Kata изоловани базен)Покрените је једном без примене `-Apply` да бисте прво прегледали план, а затим покрените
алатку за претходну проверу над резултатом.

---

## 5. Корак 2: Планирајте умрежавање и дозволе

Foundry мора да приступи вашем кластеру, а ваши агенти морају да приступају својим зависностима. Размотрите
[правила мреже и заштитног зида](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
**пре него што** обезбедите ресурсе. Најчешће су важне следеће ставке:

- **Улазни саобраћај.** Foundry приступа `foundry-router` услузи у кластеру. Код приватног
  умрежавања, дозволите TCP 443 са делегиране подмреже Foundry-ја, (подмреже `/27` или веће подмреже
  делегиране за `Microsoft.App/environments`) његов интерни балансер оптерећења. Ако ваш Foundry
  налог не користи уметање у приватну виртуелну мрежу (или се налази у неком од региона са познатим проблемом наведених испод,),
  Foundry уместо тога користи **јавни** балансер оптерећења: дозволите TCP 443 до његове IP адресе из
  `AzureMachineLearning` ознаке услуге (`AzureCloud` у регионима East US 2 и Sweden Central)и немојте
  постављати прокси или веб-заштитни зид апликација који прекида TLS испред њега.
- **Одлазни саобраћај.** Дозволите саобраћај ка AKS екстензији, Microsoft Container Registry-ју, Microsoft Entra ID-ју,
  вашем регистру, складишту снимака сесија, телеметрији и крајњим тачкама Foundry-ја. Не примењујте
  TLS инспекцију на контролној равни AKS-а, Microsoft Container Registry-ју или пријављивању у Entra.
- **Блокирање ових крајњих тачака може довести до истека времена приликом обезбеђивања ресурса или ажурирања екстензије,**, па је
  застој `azd provision` често последица проблема са заштитним зидом.

---

## 6. Корак 3: Прочитајте агента и манифест

Пример је намерно мали како би **хостинг** био тема лекције, а не агент.

**[`agent/main.py`](../../../lesson-8-hosted-agents-on-aks/agent/main.py)** је уобичајени агент Microsoft Agent Framework-а који се испоручује преко
`ResponsesHostServer`услуге, баш као у Лекцији 4. Једини додатак је један алат,
`describe_runtime`који извештава чињенице о процесу који одговара на захтеве: (име хоста, верзију Python-а
и да ли су присутне Kubernetes променљиве услуге)Упутства налажу моделу да извести
само оно што алат врати, тако да агент никада не *тврди* да ради на AKS-у без доказа.

**[`agent/Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile)** прави слику. Слика агента са хостингом мора да ослушкује
на порту **8088** и одговара `/readiness`, као што то ради у Лекцији 4.

**[`azure.yaml`](../../../lesson-8-hosted-agents-on-aks/azure.yaml)** се појављује опција BYO AKS. Важна су три дела:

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

- `agentHosting.clusterResourceId` одређује `azd` са којим кластером треба повезати Foundry пројекат.
  Без тога, `azd` не успоставља ту везу. (Ако направите Foundry ресурс на
  порталу Azure и изаберете **Connected AKS cluster**, портал успоставља везу, а ви
  уклањате овај блок.)
- `docker` помоћу `remoteBuild: true` поставља **контејнер**. Не постоји `codeConfiguration`,
  јер постављање изворног кода није подржано на AKS-у.
- Постављање модела је `gpt-5.1`, што је стандард курса. Званични пример компаније Microsoft користи
  `gpt-oss-120b` и за њега прелази на друге клијентске библиотеке; овај пример користи исте
  `FoundryChatClient` као и остатак курса.

> **Напомена.** Foundry налог и AKS кластер морају бити у **истом региону** и истој
> претплати. Подесите `AZURE_LOCATION` на регион кластера.

---

## 7. 4. корак: Обезбеђивање ресурса и постављање

Покрените ове команде из `lesson-8-hosted-agents-on-aks`. Оне стварају ресурсе који се наплаћују. Замените
резервисана места својим вредностима и **никада их немојте комитовати**; `azd` чува вредности окружења у
директоријуму који Git игнорише `.azure/` .

**1. Омогућите функцију у верзији за преглед у љусци у којој се покреће `azd provision`:**

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_BYO_AKS = "true"
```

```bash
export AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true
```

**2. Направите окружење и усмерите га на свој кластер:**

```bash
azd env new <environment-name> --subscription "<subscription-id>" --location "<aks-region>"
azd env set AKS_RESOURCE_ID "<aks-resource-id>"
azd env set AZURE_RESOURCE_GROUP "<foundry-resource-group-name>"
```

**3. Обезбедите Foundry (налог, пројекат, модел и AKS везу), а затим поставите агента:**

```bash
azd provision
azd deploy
azd ai agent show --output json
```

Наставите када JSON садржи `instance_identity.principal_id`. То је **инстанца агента
идентитет** из 2. корака.

**4. Доделите агенту приступ моделу.** Проширење вам не додељује ову улогу. Користите
главни субјект **инстанце агента** а не идентитет хостинга или радног оптерећења, и ограничите опсег на
Foundry налог на ком се налази постављени модел:

```bash
az role assignment create \
  --assignee-object-id "<agent-instance-principal-id>" \
  --assignee-principal-type ServicePrincipal \
  --role "Cognitive Services OpenAI User" \
  --scope "<model-hosting-foundry-account-resource-id>"
```

**5. Проверите спремност и разговарајте са агентом:**

```bash
azd ai agent doctor
azd ai agent invoke --new-session "Remember the test word ORCHID. Reply with a brief acknowledgment."
azd ai agent invoke "What test word did I ask you to remember?"
azd ai agent invoke "Where are you running?"
```

Други одговор треба да садржи `ORCHID`, што показује да је Foundry сесија сачувала
разговор. `azd ai agent doctor` не тестира позиве модела, па је позив прави тест.
Ширење додела улога може да потраје неколико минута; ако први позив не успе због
грешке при ауторизацији, сачекајте и покушајте поново.

---

## 8. 5. корак: Провера и управљање

Користите **команде само за читање** да бисте видели како је Foundry поставио агента. Foundry управља овим
ресурсима, зато их прегледајте, али немојте их мењати.

Три Kubernetes алатке (`az aks get-credentials`, `kubelogin` и `kubectl`) морају да користе
исту **kubeconfig датотеку**. Ова лекција користи засебну датотеку како команде не би могле да мењају контексте
других кластера и подешава `KUBECONFIG` тако да је све алатке пронађу. Променљива окружења
важи само за тренутну љуску, зато све ове команде покрените у истој сесији.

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

На списку именских простора потражите `foundry-system` и именски простор пројекта. Услуга
`foundry-router` треба да има IP адресу балансера оптерећења (а не `<pending>`) а њен под треба да буде
у стању `Ready`. Директоријум `.azure/` игнорише Git, тако да kubeconfig никада неће завршити у комиту.

Прегледајте сопствене евиденције агента преко Foundry-ја, користећи ID сесије који је приказао `invoke`:

```bash
azd ai agent monitor --session-id "<session-id>" --type system --tail 100
azd ai agent monitor --session-id "<session-id>" --type console --tail 100
```

На AKS-у видљивост има два слоја. Foundry бележи **трасe позива на страни услуге** у ресурс
Application Insights повезан са вашим пројектом. **Ви** сте одговорни за исправност чворова,
Kubernetes-а, мреже, регистра и складишта, као и за сваки OpenTelemetry сакупљач који покрећете.

**Решавање проблема**

| Симптом | Провера |
|---|---|
| `azd provision` истиче време инсталирања проширења | Правила за одлазни саобраћај за проширење AKS и крајње тачке Microsoft Container Registry |
| `azd provision` не успева уз грешку у дозволама | Потребна вам је улога Owner или улоге Contributor и Role Based Access Control Administrator. У супротном, замолите администратора да [ручно припреми ресурсе](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) |
| Позив не успева због грешке у ауторизацији модела | Улога је додељена **главном субјекту** инстанце агента и ограничена је на **налог који хостује модел**; сачекајте да се промене примене |
| Још нема `instance_identity.principal_id` IP адресе | Постављање није завршено. Сачекајте, па поново покрените `azd ai agent show --output json` и `azd ai agent doctor` |
| Foundry не може да досегне кластер | `foundry-router` има IP адресу балансера оптерећења, улазно правило је усклађено са њом и регион није на списку познатих проблема |
| Поставка AKS није препозната у `azd` | Подесили сте `AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true` у **тој** љусци, а ваше `microsoft.foundry` проширење подржава BYO AKS (званични пример напомиње да стандардни пакет можда још не садржи могућност у верзији за преглед) |
| `kubectl` приказује погрешан кластер или тражи да се пријавите | `KUBECONFIG` показује на датотеку лекције **у овој љусци**. Покрените `kubectl config current-context`, а затим поново покрените `kubelogin convert-kubeconfig -l azurecli` команду |

Погледајте званични
[водич за решавање проблема](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
за детаљнију дијагностику.

За пролазне провере приликом евалуације захтева за повлачење, тестове исправности и фазно унапређивање верзија агента, погледајте
[Лекцију 13: CI/CD за агенте](../lesson-13-agent-cicd/README.md).

За пролазне провере приликом евалуације захтева за повлачење, тестове исправности и фазно унапређивање верзија агента, погледајте
[Лекцију 13: CI/CD за агенте](../lesson-13-agent-cicd/README.md).

---

## 9. Чишћење

Чворови AKS-а, регистар, складиште и постављени модел настављају да стварају трошкове док их не избришете
их. Када завршите, следите одобрени поступак своје организације, на пример, избришите
групу ресурса у којој се налазе ресурси Foundry-ја:

```bash
az group delete --name <foundry-resource-group-name> --yes --no-wait
```

Засебно избришите AKS кластер ако сте га направили за ову лекцију и уклоните локални
kubeconfig да не би остали акредитиви за кластер. Немојте брисати ресурсе који нису ваши.

```powershell
Remove-Item .azure/lesson-kubeconfig -ErrorAction SilentlyContinue
Remove-Item Env:KUBECONFIG -ErrorAction SilentlyContinue
```

```bash
rm -f .azure/lesson-kubeconfig
unset KUBECONFIG
```

---

## Тестирање делова без везе

Из основног директоријума спремишта:

```bash
python -m unittest -v tests.test_aks_hosting
```

Тестови проверавају сваки предуслов (и да сваки од њих може да не прође), правопис својстава у Azure CLI-ју и ARM REST-у, да извештај никада не приказује ID-ове ресурса, непроменљиве услове манифеста
повезује AKS, поставља контејнер, нема
(, као и то да се агент покреће и одговара `codeConfiguration`)у процесу. CI такође покреће
`/readiness` над манифестом. `azd ai agent doctor --local-only` Практичне вежбе

---

## Уочите грешку

1. **Сачувајте излаз команде.** за тестни кластер и покрените претходну проверу. `az aks show` Отклоните сваки неуспешан тест или објасните зашто не можете да промените поставку постојећег кластера.
   Изаберите хост
2. **За.** а (демонстрацију на хакатону,) б (банку чија правила захтевају да се сва рачунарска обрада обавља у) Kubernetes-у њене претплате и
   в (тим без стручног знања о Kubernetes-у, одлучите између) хостинга којим управља Foundry и сопственог AKS кластера и образложите избор.
   Прочитајте манифест
3. **У.** пронађите ред који одређује где се агент покреће. Шта `azure.yaml`се дешава са истим
   ако га избришете? `azure.yaml` Мапирајте идентитете
4. **За сваки корак.** преузимање слике, снимак сесије, позив модела, инсталирање (проширења Foundry
   , наведите идентитет који га обавља.)Претворите агента из Лекције 4
5. **Шта треба да промените у датотеци.** из Лекције 4 да бисте поставили `azure.yaml` њеног агента на AKS-у и које функције из Лекције 4 бисте изгубили?
   Ресурси

---

## Агент са хостингом у сопственом AKS кластеру

- [верзија за преглед (Брзи почетак: Постављање агента са хостингом на AKS)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
- [верзија за преглед (Предуслови и захтеви за AKS)](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [верзија за преглед (Архитектура и ресурси)](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [верзија за преглед (Доступност функција и ограничења)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
- [верзија за преглед (Конфигурисање мрежних правила и правила заштитног зида за BYO-AKS)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [верзија за преглед (Ручна припрема ресурса за агенте са хостингом у сопственом AKS кластеру)](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
- [Решавање проблема са агентима са хостингом у сопственом AKS кластеру](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources)
- [Званични пример: foundry-hosted-agents-on-your-aks](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
- [Агенти са хостингом у Foundry Agent Service](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks)
- [Документација за Azure Kubernetes Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Документација за Azure Kubernetes Service](https://learn.microsoft.com/azure/aks/)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Изјава о одрицању одговорности**:
Овај документ је преведен коришћењем услуге за аутоматски превод [Co-op Translator](https://github.com/Azure/co-op-translator). Иако тежимо тачности, имајте у виду да аутоматски преводи могу садржати грешке или нетачности. Оригинални документ на његовом изворном језику треба сматрати ауторитативним извором. За критичне информације препоручује се професионални људски превод. Нисмо одговорни за било каква неспоразума или погрешна тумачења која произилазе из коришћења овог превода.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->