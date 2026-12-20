# Лекција 8: Хостовани агенти у сопственом AKS кластеру (Преглед)

У [Лекцији 4](../lesson-4-agentdeployment/README.md) сте применили хостованог агента, а Microsoft
Foundry га је покренуо уместо вас. У [Лекцији 5](../lesson-5-hosted-agents-production/README.md) сте
научили како да управљате њиме. За многе тимове то је право место да се стане.

Неке организације имају још један захтев: **оптерећења агената морају да се покрећу унутар
Kubernetes окружења којим већ управљају**, користећи сопствено умрежавање, смернице, надзор и
планирање капацитета. Foundry-јева функција **хостовани агент у сопственом AKS кластеру** позната и као
**коришћење сопственог AKS-а (BYO AKS)**, намењена је том случају. Ваш агент се покреће у Azure
Kubernetes Service (AKS) кластеру чији сте власник, а **Foundry Agent Service остаје место на ком
га примењујете, управљате верзијама и позивате**.

> **Преглед.** Хостовани агент у сопственом AKS кластеру је у **јавном прегледу**. Примењују се
> [допунски услови коришћења за прегледе Microsoft Azure-а](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> ; скуп функција може да се промени, а Microsoft-ов сопствени пример описан је као *не* предложак
> спреман за продукциону употребу. Потребни су и претплата и регион омогућени за
> преглед. AKS чворови, примена модела, регистар контејнера, складиште и телеметрија сви
> **стварају трошкове за Azure**.

> **Шта је проверено у овом спремишту.** Алат за претходну проверу, пример агента,
> манифест и тестови у овој лекцији покривени су офлајн CI проверама без Azure налога.
> Слика контејнера је направљена локално: `/readiness` вратио је HTTP 200, а Docker провера исправности
> је прошла. GitHub-hosted ток рада још није покренут. Кораци за
> обезбеђивање ресурса, примену и проверу кластера прате Microsoft Learn и
> званични пример, али их овај курс **није извео од почетка до краја**: потребна им је претплата са омогућеним прегледом
> и AKS чворови који се наплаћују. Конкретно, `gpt-5.1` примена помоћу
> `FoundryChatClient` избор је овог курса; званични пример користи `gpt-oss-120b`. Проверите
> [чланак о доступности функције](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
> да бисте сазнали тренутно стање пре него што планирате коришћење функције.

## Циљеви учења

На крају ове лекције моћи ћете да:

- Одлучите када да хостујете агента у **сопственом AKS кластеру** уместо на хостингу којим управља Foundry.
- Објасните **ко чиме управља** (Foundry, ви и Azure) и који су **идентитети** укључени.
- Наведете ограничења **прегледа** која утичу на ваш дизајн пре него што почнете да правите решење.
- **Проверите** AKS кластер у односу на документоване захтеве помоћу извршивог алата за претходну проверу.
- Прочитајте `azure.yaml` који повезује Foundry пројекат са кластером и примењује **контејнер**
  хостованог агента.
- Примените, позовите и надгледајте агента и знајте које делове морате сами да надгледате.

---

## Предуслови

1. Завршили сте [Лекцију 4](../lesson-4-agentdeployment/README.md) (и знате шта је хостовани агент)
   и прочитали сте [Лекцију 5](../lesson-5-hosted-agents-production/README.md).
2. Azure претплата и регион **омогућени за BYO AKS преглед**. Да би Foundry могао да креира
   пратеће идентитете и доделе улога, вашем налогу су потребне дозволе **Owner**, или
   **Contributor** и **Role Based Access Control Administrator**, за претплату.
   Администратор може унапред да обезбеди ове ресурсе; погледајте
   [ручно припремање ресурса](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources).
3. Квота за `gpt-5.1` Global Standard примену и за AKS базен чворова агента.
4. Локални алати: Azure CLI, **Azure Developer CLI (`azd`) 1.27.1 или новији**, Python 3.13,
   `kubectl` и Azure `kubelogin`.
5. Проширења која користи преглед:

   ```bash
   az extension add --name aks-preview --upgrade
   az extension add --name application-insights --upgrade
   azd extension install microsoft.foundry --source azd
   ```

За офлајн делове ове лекције (алат за претходну проверу и тестове) потребне су вам само курсне
зависности из корена спремишта (`python -m pip install -r requirements.txt`).

---

## 1. Зашто хостовати агенте у сопственом AKS кластеру?

Посматрајте то као избор **места на ком се налази рачунарска снага**. Код агента, протокол Responses и
начин на који позивате агента остају исти. Мења се само власник основних машина.

| Изаберите... | Када |
|---|---|
| **хостингом управља Foundry** (лекције 4 и 5) | желите што мање оперативног посла. Microsoft управља инфраструктуром за хостинг. Ово је подразумевана опција и има највише функција. |
| **сопствени AKS кластер** (ова лекција) | смернице захтевају да се оптерећења покрећу унутар вашег Kubernetes окружења; већ имате праксе управљања, умрежавања, надзора и капацитета за AKS; или вам је за рачунарску инфраструктуру агента потребно умрежавање, идентитети, складиште и регистар којима управљате сами. |

Одговорност је **подељена**:

| Microsoft управља | Ви управљате |
|---|---|
| Foundry Agent Service-ом и његовим API-јима | AKS кластером, базенима чворова, Kubernetes верзијама и сликама чворова |
| применом и ажурирањем Foundry компоненти инсталираних у вашем кластеру | виртуелним мрежама, DNS-ом, рутирањем, заштитним зидовима и приватним крајњим тачкама |
| оркестрацијом агента и рутирањем позива уз потврду идентитета | управљаним идентитетима, доделама улога, складиштем и Azure Container Registry-јем |
| исправношћу Foundry услуге | кодом агента, сликама контејнера, капацитетом кластера и сопственим надзором |

> **Кључна напомена:** BYO AKS пребацује **оперативне обавезе** на вас. Ако нико у вашем тиму не жели да ажурира слике
> чворова и одређује величину базена чворова, користите хостингом којим управља Foundry.

---

## 2. Како функционише

Foundry остаје **улазна тачка услуге**. Агент се покреће као Kubernetes оптерећење у
наменском изолованом базену чворова у вашем кластеру. Компоненте које инсталира Foundry (AKS проширење)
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

Пет идентитета раздваја одговорности. Знање о томе који је који штеди сате
отклањања грешака:

| Идентитет | Намена |
|---|---|
| **Ви (оператор)** | Креирате конфигурацију хостинга и примењујете агенте. Не користи се за покретање агента. |
| **Управљани идентитет хостинга** | Foundry га користи за инсталирање и управљање Foundry компонентама у вашем кластеру. |
| **Управљани идентитет оптерећења** | Оптерећења агената га користе за приступ складишту снимака сесија. |
| **AKS kubelet идентитет** | Потврђује идентитет чвора приликом преузимања слике агента из Azure Container Registry-ја. Контејнер агента не преузима сопствену слику. |
| **Идентитет инстанце агента** | Идентитет самог примењеног агента. Потребан му је приступ вашем **моделу**. |

Сесије агента се обустављају и настављају архивирањем почетног директоријума сваке сесије у
налог за складиштење **чији сте власник**. Microsoft управља његовим садржајем, који може да се промени или избрише
без обавештења. Третирајте га као стање платформе, а не као место за сопствене податке.

Прочитајте цео чланак о [архитектури](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
за информације о мрежним токовима, интерном TLS-у и руковању сертификатима.

---

## 3. Проверите ограничења пре него што почнете

Многе функције хостованих агената раде исто у обе опције хостинга, али не све. Планирајте
имајући у виду ове разлике (стање у прегледу из децембра 2026; увек поново проверите
[чланак о доступности функције](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)).

**Није подржано у прегледу:**

- **Примена из изворног кода.** функција из лекције 4 `azure.yaml` користи `codeConfiguration`. На AKS-у
  морате да доставите **слику контејнера** уместо тога, због чега ова лекција има сопствени
  [`Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile).
- Директно објављивање у Microsoft 365 Copilot и Teams.
- Команде за рачунарске ресурсе сесије и изложени портови сесије.
- Управљање помоћу Azure Policy-ја, снимци меморије при покретању и приватни каталог вештина.
- Окружење за извршавање **Microsoft Copilot**. Представља окружење за извршавање агената са упутствима (погледајте
  [Лекцију 5](../lesson-5-hosted-agents-production/README.md#2-hosted-agent-prompt-agent-or-copilot-harness)),
  па се овде не примењује.

**Доступно, уз разлике:**

- Број истовремених сесија зависи од **капацитета вашег базена чворова**, а не од фиксног ограничења платформе.
- Смернице за излазни мрежни саобраћај су доступне, осим заглавља заснованих на тајнама.
- Terraform је доступан као **самостални** Terraform, али не преко `azd`.
- Регистри независних произвођача (JFrog, Harbor) раде преко добављача Kubernetes акредитива којег
  инсталирате на чворовима.

**Познати проблем:** у регионима Japan West, Poland Central, Switzerland West, UK West и West Central US,
саобраћај од Foundry-ја до вашег кластера користи **јавну** мрежу, чак и када је прилагођена виртуелна
мрежа.

---

## 4. Корак 1: Проверите кластер

Кластер који је скоро исправан отказаће касно и полако. Преглед захтева посебна подешавања, зато их
прво проверите. Ова лекција садржи [`aks_preflight.py`](../../../lesson-8-hosted-agents-on-aks/aks_preflight.py), мали алат који
чита излаз команде `az aks show` и извештава о сваком документованом захтеву као **ПРОЛАЗ**, **ПАД**
или **УПОЗОРЕЊЕ**.

| Област | Захтев |
|---|---|
| Кластер | AKS **Standard** (не Automatic), Kubernetes **1.31 или новија верзија**, управљани идентитет (а не принципал услуге) |
| Умрежавање | **Azure CNI Overlay** или **Azure CNI Pod Subnet**, са **смерницама мреже** омогућеним (kubenet и Azure CNI Node Subnet нису подржани) |
| Идентитет | **OIDC издавалац** и **Workload Identity** омогућени |
| Базен агената | Наменски **User** базен на **Azure Linux-у** са **`KataVmIsolation`**, најмање једним чвором, сликом чвора `AKSAzureLinux-V3katagen2-202608.14.0` или новијом верзијом и ознаком `agents.ai.azure.com/sandbox-node=true` |
| Стање | Кластер и **базен агената оба пријављују** Регион `Succeeded` |
| Регион | Кластер се налази у **истом региону** као Foundry налог, у истој претплати |

Покрените га над својим кластером (само за читање; позива искључиво `az aks show`):

```bash
python lesson-8-hosted-agents-on-aks/aks_preflight.py \
  --resource-group <aks-resource-group> --name <aks-name> --foundry-location <region>
```

Или га покрените над сачуваним излазом, без икаквог приступа Azure-у:

```bash
az aks show --resource-group <aks-resource-group> --name <aks-name> --output json > cluster.json
python lesson-8-hosted-agents-on-aks/aks_preflight.py --cluster-json cluster.json
```

Ево примера кластера са неколико грешака (ово је синтетички пример):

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

Излазни код је `0` када нема грешака, `1` када захтев није испуњен, а `2` када кластер
не може да се прочита, па га можете користити у процесном току. Никада не приказује ИД-ове претплате или ресурса.

> **Успешан резултат је неопходан, али није довољан.** Алат не проверава мрежне и
> заштитне зидове, дозволе, квоту нити омогућеност прегледа.

Немате компатибилан кластер? Званично узорно спремиште
[`Azure-Samples/foundry-hosted-agents-on-your-aks`](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks),
садржи `provision_aks` скрипту која га креира (Azure CNI Overlay, OIDC, Workload Identity
и Kata базен изолованих чворова). Покрените је једном без `-Apply` да бисте прво прегледали план, а затим покрените
алат за претходну проверу над резултатом.

---

## 5. Корак 2: Испланирајте умрежавање и дозволе

Foundry мора да има приступ вашем кластеру, а ваши агенти морају да имају приступ својим зависностима. Размотрите
[мрежна правила и правила заштитног зида](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
**пре** него што обезбедите ресурсе. Најчешће су важне следеће ставке:

- **Долазни саобраћај.** Foundry приступа `foundry-router` услузи у кластеру. Код приватног
  умрежавања дозволите TCP 443 са делегиране подмреже Foundry-ја (која је `/27` величине /27 или већа
  делегирана за `Microsoft.App/environments`) интерни балансер оптерећења. Ако ваш Foundry
  налог не користи убацивање у приватну виртуелну мрежу (и у доленаведеним регионима са познатим проблемом,),
  Foundry користи **јавни** балансер оптерећења: дозволите TCP 443 до његове IP адресе из
  `AzureMachineLearning` ознаке услуге (`AzureCloud` у регионима East US 2 и Sweden Central), и немојте
  постављати прокси или веб-заштитни зид апликација који прекида TLS испред њега.
- **Одлазни саобраћај.** Дозволите AKS проширење, Microsoft Container Registry, Microsoft Entra ID,
  свој регистар, складиште снимака сесија, телеметрију и Foundry крајње тачке. Немојте примењивати
  TLS инспекцију на AKS контролер равни, Microsoft Container Registry или Entra пријављивање.
- **Блокирање ових крајњих тачака може да доведе до истека времена за обезбеђивање ресурса или ажурирања проширења**, зато је
  застој `azd provision` често проблем са заштитним зидом.

---

## 6. Корак 3: Прочитајте агента и манифест

Пример је намерно мали, тако да је **хостинг** главна тема лекције, а не агент.

**[`agent/main.py`](../../../lesson-8-hosted-agents-on-aks/agent/main.py)** је уобичајени агент Microsoft Agent Framework-а, који опслужује
`ResponsesHostServer`, баш као у лекцији 4. Једини додатак је један алат,
`describe_runtime`, који приказује податке о процесу који одговара на захтеве (назив хоста, верзију Python-а
и да ли су присутне Kubernetes променљиве услуге). Упутства налажу моделу да пријави
само оно што алат врати, тако да агент никада не *тврди* да ради на AKS-у без доказа.

**[`agent/Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile)** прави слику. Слика агента на хостованом окружењу мора да ослушкује
на порту **8088** 8088 `/readiness`и да одговара на

**[`azure.yaml`](../../../lesson-8-hosted-agents-on-aks/azure.yaml)** овде се појављује BYO AKS. Важна су три дела:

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
  Без њега, `azd` не успоставља ту везу. (Ако направите Foundry ресурс на
  порталу Azure и изаберете **Повезани AKS кластер**, портал успоставља везу, а ви
  уклањате овај блок.)
- `docker` са `remoteBuild: true` поставља **контејнер**. Нема `codeConfiguration`,
  зато што постављање из изворног кода није подржано на AKS-у.
- Постављање модела је `gpt-5.1`— стандард курса. Званични пример компаније Microsoft користи
  `gpt-oss-120b` и за њега пребацује библиотеке клијента; овај пример користи исти
  `FoundryChatClient` као и остатак курса.

> **Напомена.** Foundry налог и AKS кластер морају да буду у **истом региону** и истој
> претплати. Подесите `AZURE_LOCATION` на регион кластера.

---

## 7. 4. корак: Обезбеђивање ресурса и постављање

Покрените ове команде из `lesson-8-hosted-agents-on-aks`. Оне креирају ресурсе који се наплаћују. Замените
резервисана места сопственим вредностима и **никада их не урезујте у репозиторијум**; `azd` чува вредности окружења у
директоријуму који је `.azure/` изузет из Git праћења.

**1. Омогућите прегледну функцију у љусци у којој се извршава `azd provision`:**

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_BYO_AKS = "true"
```

```bash
export AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true
```

**2. Направите окружење и усмерите га на кластер:**

```bash
azd env new <environment-name> --subscription "<subscription-id>" --location "<aks-region>"
azd env set AKS_RESOURCE_ID "<aks-resource-id>"
azd env set AZURE_RESOURCE_GROUP "<foundry-resource-group-name>"
```

**3. Обезбедите Foundry (налог, пројекат, модел и везу са AKS-ом), а затим поставите агента:**

```bash
azd provision
azd deploy
azd ai agent show --output json
```

Наставите када JSON садржи `instance_identity.principal_id`. То је **идентитет
инстанце агента** из 2. корака.

**4. Доделите агенту приступ моделу.** Ово проширење вам не додељује ову улогу. Користите
идентитет **инстанце агента** као главни налог, а не идентитет за хостовање или радно оптерећење, и поставите му опсег на
Foundry налог у коме је модел постављен:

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
разговор. `azd ai agent doctor` не тестира позиве модела, па је позив стварни тест.
Може проћи неколико минута док доделе улога не ступе на снагу; ако први позив не успе због
грешке у ауторизацији, сачекајте и покушајте поново.

---

## 8. 5. корак: Провера и рад

Користите **команде само за читање** да бисте видели како је Foundry поставио агента. Foundry управља овим
ресурсима, зато их прегледајте, али их немојте мењати.

Три Kubernetes алатке (`az aks get-credentials`, `kubelogin` и `kubectl`) морају све да користе
исту **датотеку kubeconfig**. Ова лекција користи наменску датотеку како команде не би могле да мењају контексте других кластера, а поставља
тако да је све алатке могу пронаћи. Променљива окружења `KUBECONFIG` важи само за тренутну љуску, зато све ове команде покрените у истој сесији.
У листи простора имена потражите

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

и простор имена свог пројекта. Услуга `foundry-system` треба да има IP адресу балансера оптерећења
`foundry-router` а не (и њен под треба да буде `<pending>`) у стању
. Директоријум `Ready`је изузет из Git праћења, тако да kubeconfig никада неће завршити у урезивању. `.azure/` Прочитајте сопствене евиденције агента преко Foundry-а, користећи ID сесије који је приказао

На AKS-у, уочљивост има два слоја. Foundry бележи `invoke`:

```bash
azd ai agent monitor --session-id "<session-id>" --type system --tail 100
azd ai agent monitor --session-id "<session-id>" --type console --tail 100
```

траговања позива на страни услуге **у ресурс** Application Insights који је повезан са вашим пројектом.
Ви **сте одговорни за исправност чворова,** Kubernetes-а, мреже, регистра и складишта, као и за сваки OpenTelemetry сакупљач који покрећете.
Решавање проблема

**Симптом**

| Провера | или инсталација проширења истекне |
|---|---|
| `azd provision` Правила за одлазни саобраћај за проширење AKS-а и крајње тачке Microsoft Container Registry | не успе због грешке у дозволама |
| `azd provision` Потребна вам је улога Owner или комбинација улога Contributor и Role Based Access Control Administrator. У супротном, замолите администратора да | ручно припреми ресурсе [Позив не успева због грешке у ауторизацији модела](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) |
| Улога је додељена | идентитету **инстанце агента** и ограничена на налог **у коме је модел хостован**; сачекајте да се промене примене |
| Још нема `instance_identity.principal_id` резултата | Постављање није завршено. Сачекајте, па поново покрените `azd ai agent show --output json` и `azd ai agent doctor` |
| Foundry не може да досегне кластер | `foundry-router` има IP адресу балансера оптерећења, долазно правило одговара тој адреси и регион није на листи познатих проблема |
| Поставка AKS-а није препозната у `azd` | Поставили сте `AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true` у **тој** љусци, а ваше `microsoft.foundry` проширење подржава BYO AKS (званични пример напомиње да стандардни пакет можда још не садржи могућност у прегледу) |
| `kubectl` приказује погрешан кластер или тражи да се пријавите | `KUBECONFIG` упућује на датотеку лекције **у овој љусци**. Покрените `kubectl config current-context`, а затим поново покрените `kubelogin convert-kubeconfig -l azurecli` поново |

Погледајте званични
[водич за решавање проблема](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
за детаљнију дијагностику.

За капије за процену захтева за повлачење, тестове исправности и постепено унапређивање верзија агента погледајте
[Лекцију 13: CI/и CD за агенте](../lesson-13-agent-cicd/README.md).

За капије за процену захтева за повлачење, тестове исправности и постепено унапређивање верзија агента погледајте
[Лекцију 13: CI/и CD за агенте](../lesson-13-agent-cicd/README.md).

---

## 9. Чишћење

AKS чворови, регистар, складиште и постављени модел настављају да стварају трошкове све док их не избришете
Када завршите, пратите одобрени поступак своје организације, на пример тако што ћете избрисати
групу ресурса која садржи Foundry ресурсе:

```bash
az group delete --name <foundry-resource-group-name> --yes --no-wait
```

Посебно избришите AKS кластер ако сте га направили за ову лекцију и уклоните локалну
датотеку kubeconfig да не би остали акредитиви за кластер. Немојте брисати ресурсе који нису ваши.

```powershell
Remove-Item .azure/lesson-kubeconfig -ErrorAction SilentlyContinue
Remove-Item Env:KUBECONFIG -ErrorAction SilentlyContinue
```

```bash
rm -f .azure/lesson-kubeconfig
unset KUBECONFIG
```

---

## Тестирање делова ван мреже

Из коренског директоријума репозиторијума:

```bash
python -m unittest -v tests.test_aks_hosting
```

Тестови проверавају сваки захтев предлетне провере (и да свака провера може да падне)као и називе својстава у Azure CLI-ју и ARM REST API-ју, да извештај никада не приказује ID-ове ресурса, као и инваријанте манифеста
повезује AKS, поставља контејнер и не користи
(, као и да се агент покреће и одговара `codeConfiguration`)у истом процесу. CI такође покреће
`/readiness` над манифестом. `azd ai agent doctor --local-only` Практичне вежбе

---

## Уочите грешку

1. **Сачувајте излаз команде.** за тестни кластер и покрените предлетну проверу. `az aks show` Исправите сваку неуспешну проверу или објасните зашто не можете да промените постојећи кластер.
   Изаберите хост
2. **За.** а (демонстрацију на хакатону,) б (банку чија политика захтева да сва рачунарска обрада буде унутар) Kubernetes окружења сопствене претплате, и
   в (тим без стручног знања о Kubernetes-у, одлучите се између хостовања којим управља Foundry и сопственог AKS кластера и образложите избор.) Прочитајте манифест
   У
3. **пронађите ред који одређује где се агент извршава. Шта.** се дешава са истом `azure.yaml`ако је избришете?
   Мапирајте идентитете `azure.yaml` За сваки корак
4. **преузимање слике, снимак сесије, позив модела, инсталирање проширења.** Foundry (наведите идентитет који га извршава.
   Претворите агента из лекције 4)Шта морате да промените у датотеци
5. **из лекције 4 да бисте поставили.** њеног агента на AKS и које бисте функције лекције 4 изгубили? `azure.yaml` Ресурси
   Хостовани агент на сопственом AKS кластеру

---

## преглед

- [Брзи почетак: Постављање хостованог агента на AKS (преглед)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
- [Предуслови и захтеви за AKS (преглед)](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [Архитектура и ресурси (преглед)](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [Доступност функција и ограничења (преглед)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
- [Конфигурисање мрежних правила и правила заштитног зида за BYO-AKS (преглед)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [Ручна припрема ресурса за хостоване агенте на сопственом AKS кластеру (Решавање проблема са хостованим агентима на сопственом AKS кластеру)](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
- [Званични пример: foundry-hosted-agents-on-your-aks](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources)
- [Хостовани агенти у Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
- [Документација Azure Kubernetes Service](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks)
- [Документација Azure Kubernetes Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Документација Azure Kubernetes Service](https://learn.microsoft.com/azure/aks/)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Изјава о одрицању одговорности**:
Овај документ је преведен коришћењем услуге за аутоматски превод [Co-op Translator](https://github.com/Azure/co-op-translator). Иако тежимо тачности, имајте у виду да аутоматски преводи могу садржати грешке или нетачности. Оригинални документ на његовом изворном језику треба сматрати ауторитативним извором. За критичне информације препоручује се професионални људски превод. Нисмо одговорни за било каква неспоразума или погрешна тумачења која произилазе из коришћења овог превода.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->