# Lekcja 8: Agenci hostowani we własnym klastrze AKS (Wersja zapoznawcza)

W [Lekcji 4](../lesson-4-agentdeployment/README.md) wdrożono agenta hostowanego, a Microsoft
Foundry uruchamiało go za Ciebie. W [Lekcji 5](../lesson-5-hosted-agents-production/README.md) nauczysz się, jak nim zarządzać. Dla wielu zespołów to właściwy moment, by zakończyć.
Niektóre organizacje mają jeszcze jedno wymaganie:

obciążenia agentów muszą działać w obrębie **granicy Kubernetes, którą już obsługują
z własną siecią, zasadami, monitorowaniem i**, planowaniem pojemności. Funkcja Foundry
hostowany agent we własnym klastrze AKS **znana również jako** bring your own AKS
**BYO AKS (jest przeznaczona właśnie do tego przypadku. Agent działa w klastrze Azure)**, Kubernetes Service
AKS (, który jest Twoją własnością, a) Foundry Agent Service pozostaje miejscem, w którym **wdrażasz agenta, zarządzasz jego wersjami i wywołujesz go
.**.

> **Wersja zapoznawcza.** Funkcja hostowanego agenta we własnym klastrze AKS jest dostępna w **publicznej wersji zapoznawczej**. . Obowiązują
> [Dodatkowe warunki użytkowania wersji zapoznawczych Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> , zestaw funkcji może ulec zmianie, a własny przykład Microsoftu jest opisany jako *nie* szablon
> gotowy do użytku produkcyjnego. Potrzebna jest też subskrypcja i region z włączoną
> wersją zapoznawczą. Węzły AKS, wdrożenie modelu, rejestr kontenerów, magazyn i telemetria wiążą się z
> **opłatami za korzystanie z platformy Azure**.

> **Co zostało zweryfikowane w tym repozytorium.** Narzędzie kontroli wstępnej, przykładowy agent,
> manifest i testy w tej lekcji są objęte kontrolami CI offline, które nie wymagają konta platformy Azure.
> Obraz kontenera został zbudowany lokalnie: `/readiness` zwrócił HTTP 200, a test poprawności działania Docker
> zakończył się pomyślnie. Przepływ pracy hostowany w GitHubie nie został jeszcze uruchomiony. Kroki
> inicjowania zasobów, wdrażania i weryfikacji klastra opierają się na Microsoft Learn i
> oficjalnym przykładzie, ale w tym kursie nie **uruchomiono ich kompleksowo**: wymagają one subskrypcji z włączoną wersją zapoznawczą
> i płatnych węzłów AKS. W szczególności `gpt-5.1` wdrożenie z użyciem
> `FoundryChatClient` to wybór przyjęty w tym kursie; oficjalny przykład korzysta z `gpt-oss-120b`. Przed planowaniem użycia tej funkcji sprawdź
> [artykuł o dostępności funkcji](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
> , aby poznać jej aktualny stan.

## Cele nauczania

Po ukończeniu tej lekcji będziesz umieć:

- Decydować, kiedy hostować agenta we **własnym klastrze AKS** zamiast korzystać z hostingu zarządzanego przez Foundry.
- Wyjaśniać, **kto czym zarządza** (— Foundry, Ty i Azure —) oraz jakie **tożsamości** są zaangażowane.
- Wymieniać ograniczenia **wersji zapoznawczej** wpływające na projekt, zanim rozpoczniesz budowę.
- **Sprawdzać, czy klaster AKS** spełnia udokumentowane wymagania, za pomocą uruchamialnego narzędzia kontroli wstępnej.
- Czytać `azure.yaml` łączący projekt Foundry z klastrem i wdrażający **kontener**
  z hostowanym agentem.
- Wdrażać agenta, wywoływać go i monitorować oraz wiedzieć, które elementy trzeba monitorować samodzielnie.

---

## Wymagania wstępne

1. Ukończono [Lekcję 4](../lesson-4-agentdeployment/README.md) (— wiesz, czym jest hostowany agent —)
   i przeczytano [Lekcję 5](../lesson-5-hosted-agents-production/README.md).
2. Subskrypcja platformy Azure i region **z włączoną wersją zapoznawczą BYO AKS**. Aby umożliwić Foundry tworzenie
   tożsamości pomocniczych i przypisań ról, Twoje konto musi mieć rolę **Właściciel**, lub
   **Współautor** oraz rolę **Administrator kontroli dostępu opartej na rolach**, w ramach subskrypcji.
   Administrator może wstępnie utworzyć te zasoby; zobacz
   [ręczne przygotowanie zasobów](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources).
3. Limit przydziału dla wdrożenia `gpt-5.1` Global Standard oraz puli węzłów agenta AKS.
4. Narzędzia lokalne: Azure CLI, **Azure Developer CLI (`azd`) w wersji 1.27.1 lub nowszej**, Python 3.13,
   `kubectl` i Azure `kubelogin`.
5. Rozszerzenia używane przez wersję zapoznawczą:

   ```bash
   az extension add --name aks-preview --upgrade
   az extension add --name application-insights --upgrade
   azd extension install microsoft.foundry --source azd
   ```

W przypadku części tej lekcji wykonywanych offline (narzędzia kontroli wstępnej i testów) potrzebujesz tylko
zależności kursu z katalogu głównego repozytorium (`python -m pip install -r requirements.txt`).

---

## 1. Dlaczego hostować agentów we własnym klastrze AKS?

Można to traktować jako wybór **miejsca, w którym działa moc obliczeniowa**. Kod agenta, protokół Responses i
sposób wywoływania agenta pozostają bez zmian. Zmienia się tylko właściciel maszyn, na których wszystko działa.

| Wybierz... | Kiedy |
|---|---|
| **hosting zarządzany przez Foundry** (Lekcje 4 i 5) | Zależy Ci na ograniczeniu pracy operacyjnej do minimum. Microsoft obsługuje infrastrukturę hostingu. To ustawienie domyślne, oferujące najwięcej funkcji. |
| **Twój własny klaster AKS** (ta lekcja) | Zasady wymagają uruchamiania obciążeń w obrębie Twojej granicy Kubernetes; masz już praktyki dotyczące zarządzania AKS, sieci, monitorowania i pojemności; lub potrzebujesz sieci, tożsamości, magazynu i rejestru zarządzanych przez klienta na potrzeby mocy obliczeniowej agenta. |

Odpowiedzialność jest **współdzielona**:

| Microsoft zarządza | Ty zarządzasz |
|---|---|
| Foundry Agent Service i jego interfejsami API | Klastrem AKS, pulami węzłów, wersjami Kubernetes i obrazami węzłów |
| Wdrażaniem i aktualizowaniem komponentów Foundry instalowanych w klastrze | Sieciami wirtualnymi, DNS, trasami, zaporami i prywatnymi punktami końcowymi |
| Orkiestracją agentów i trasowaniem uwierzytelnionych wywołań | Tożsamościami zarządzanymi, przypisaniami ról, magazynem i usługą Azure Container Registry |
| Kondycją usługi Foundry | Kodami agentów, obrazami kontenerów, pojemnością klastra i własnym monitorowaniem |

> **Najważniejsze:** BYO AKS przenosi **obowiązki operacyjne** na Ciebie. Jeśli nikt w Twoim zespole nie chce instalować poprawek w obrazach
> węzłów ani zmieniać rozmiaru pul węzłów, pozostań przy hostingu zarządzanym przez Foundry.

---

## 2. Jak to działa

Foundry pozostaje **punktem dostępu do usługi**. Agent działa jako obciążenie Kubernetes w
dedykowanej, odizolowanej puli węzłów w klastrze. Zainstalowane przez Foundry komponenty (rozszerzenie AKS)
przekształcają wdrożenia agentów w zasoby Kubernetes i kierują do nich żądania.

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

Pięć tożsamości rozdziela obowiązki. Wiedza o tym, która jest która, pozwala zaoszczędzić wiele godzin
debugowania:

| Tożsamość | Cel |
|---|---|
| **Ty (operator)** | Tworzysz konfigurację hostingu i wdrażasz agentów. Nie jest używana przez działającego agenta. |
| **Tożsamość zarządzana hostingu** | Foundry używa jej do instalowania komponentów Foundry w klastrze i zarządzania nimi. |
| **Tożsamość zarządzana obciążenia** | Jest używana przez obciążenia agentów do uzyskiwania dostępu do magazynu migawek sesji. |
| **Tożsamość kubelet AKS** | Uwierzytelnia węzeł podczas pobierania obrazu agenta z Azure Container Registry. Kontener agenta nie pobiera własnego obrazu. |
| **Tożsamość instancji agenta** | Tożsamość samego wdrożonego agenta. Potrzebuje dostępu do Twojego **modelu**. |

Sesje agentów są zawieszane i wznawiane przez archiwizowanie katalogu domowego każdej sesji na
koncie magazynu **należącym do Ciebie**. Microsoft zarządza jego zawartością, która może ulec zmianie lub zostać usunięta
bez powiadomienia. Traktuj ją jako stan platformy, a nie miejsce na własne dane.

Przeczytaj pełny [artykuł o architekturze](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
— znajdziesz w nim informacje o przepływach sieciowych, wewnętrznym TLS i obsłudze certyfikatów.

---

## 3. Sprawdź ograniczenia przed rozpoczęciem budowy

Wiele funkcji hostowanych agentów działa tak samo w obu opcjach hostingu, ale nie wszystkie. Planuj
z uwzględnieniem tych różnic (— stan na grudzień 2026 r., w okresie wersji zapoznawczej; zawsze ponownie sprawdzaj
[artykuł o dostępności funkcji](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)).

**Nieobsługiwane w wersji zapoznawczej:**

- **Wdrażanie z kodu źródłowego.** W Lekcji 4 `azure.yaml` używa `codeConfiguration`. W AKS
  musisz dostarczyć **obraz kontenera** zamiast tego, dlatego ta lekcja ma własny
  [`Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile).
- Bezpośrednie publikowanie w Microsoft 365 Copilot i Teams.
- Polecenia obliczeniowe sesji i udostępnione porty sesji.
- Zarządzanie Azure Policy w zakresie ruchu wychodzącego, migawek pamięci przy uruchamianiu i prywatnego katalogu umiejętności.
- Środowisko uruchomieniowe **Microsoft Copilot**. Jest przeznaczone dla agentów promptów (zobacz
  [Lekcję 5](../lesson-5-hosted-agents-production/README.md#2-hosted-agent-prompt-agent-or-copilot-harness)),
  , więc nie ma tu zastosowania.

**Dostępne, z różnicami:**

- Liczba równoczesnych sesji zależy od **pojemności puli węzłów**, , a nie od stałego limitu platformy.
- Zasady ruchu wychodzącego w sieci są dostępne, z wyjątkiem nagłówków opartych na wpisach tajnych.
- Terraform działa jako **samodzielny** Terraform, ale nie za pośrednictwem `azd`.
- Rejestry innych firm (JFrog, Harbor) działają za pośrednictwem dostawcy poświadczeń Kubernetes, którego
  instalujesz w węzłach.

**Znany problem:** — w regionach Japan West, Poland Central, Switzerland West, UK West i West Central US
ruch z Foundry do klastra korzysta z **sieci** publicznej, nawet w przypadku niestandardowej sieci
wirtualnej.

---

## 4. Krok 1. Sprawdź klaster

Klaster, który jest niemal zgodny z wymaganiami, może zawieść na późnym etapie, powodując opóźnienia. Wersja zapoznawcza wymaga konkretnych ustawień, więc
najpierw je sprawdź. Ta lekcja zawiera [`aks_preflight.py`](../../../lesson-8-hosted-agents-on-aks/aks_preflight.py), niewielkie narzędzie, które
odczytuje dane wyjściowe polecenia `az aks show` i zgłasza stan każdego udokumentowanego wymagania jako **PASS**, **FAIL**
lub **WARN**.

| Obszar | Wymaganie |
|---|---|
| Klaster | AKS **Standard** (, a nie Automatic), Kubernetes **1.31 lub nowszy**, tożsamość zarządzana (, a nie jednostka usługi) |
| Sieć | **Azure CNI Overlay** lub **Azure CNI Pod Subnet**, z włączoną **zasadą sieciową** — (kubenet i Azure CNI Node Subnet nie spełniają wymagań) |
| Tożsamość | **wystawca OIDC** i **Workload Identity** włączone |
| Pula agentów | Dedykowana **pula** użytkownika w systemie **Azure Linux** z **`KataVmIsolation`**, co najmniej jednym węzłem, obrazem węzła w wersji `AKSAzureLinux-V3katagen2-202608.14.0` lub nowszej oraz etykietą `agents.ai.azure.com/sandbox-node=true` |
| Stan | Klaster **i** pula agentów zgłaszają `Succeeded` |
| Region | Klaster znajduje się w **tym samym regionie** co konto Foundry i w tej samej subskrypcji |

Uruchom narzędzie dla swojego klastra (— tryb tylko do odczytu, narzędzie wywołuje wyłącznie `az aks show`):

```bash
python lesson-8-hosted-agents-on-aks/aks_preflight.py \
  --resource-group <aks-resource-group> --name <aks-name> --foundry-location <region>
```

Możesz też uruchomić je na zapisanych danych wyjściowych, bez dostępu do platformy Azure:

```bash
az aks show --resource-group <aks-resource-group> --name <aks-name> --output json > cluster.json
python lesson-8-hosted-agents-on-aks/aks_preflight.py --cluster-json cluster.json
```

Tak wygląda klaster z kilkoma błędami (— to syntetyczny przykład):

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

Kod zakończenia to `0` gdy nie ma błędów, `1` gdy wymaganie nie jest spełnione, a `2` gdy nie można odczytać klastra
, dzięki czemu narzędzie można wykorzystać w potoku. Nigdy nie wyświetla identyfikatorów subskrypcji ani zasobów.

> **Pozytywny wynik jest konieczny, ale niewystarczający.** Narzędzie nie sprawdza sieci ani
> reguł zapory, uprawnień, limitu przydziału ani włączenia wersji zapoznawczej.

Nie masz zgodnego klastra? Oficjalne repozytorium z przykładami
[`Azure-Samples/foundry-hosted-agents-on-your-aks`](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks),
zawiera `provision_aks` skrypt, który tworzy taki klaster (— Azure CNI Overlay, OIDC, Workload Identity
i pulę piaskownicy Kata). Uruchom go raz bez `-Apply` , aby najpierw przejrzeć plan, a następnie uruchom
narzędzie kontroli wstępnej dla utworzonego klastra.

---

## 5. Krok 2. Zaplanuj sieć i uprawnienia

Foundry musi mieć dostęp do klastra, a agenci muszą mieć dostęp do swoich zależności. Przejrzyj
[reguły sieciowe i zapory](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
**przed** utworzeniem zasobów. Najczęściej istotne są następujące kwestie:

- **Ruch przychodzący.** Foundry łączy się z `foundry-router` usługą w klastrze. W przypadku sieci
  prywatnej zezwól na ruch TCP 443 z delegowanej podsieci Foundry (o `/27` rozmiarze podsieci
  delegowanej na potrzeby `Microsoft.App/environments`) wewnętrznego modułu równoważenia obciążenia. Jeśli konto Foundry
  nie korzysta z wstrzykiwania do prywatnej sieci wirtualnej (lub znajduje się w jednym z wymienionych niżej regionów z znanym problemem,),
  Foundry używa zamiast tego **publicznego** modułu równoważenia obciążenia: zezwól na ruch TCP 443 do jego adresu IP z
  `AzureMachineLearning` tagu usługi (`AzureCloud` w regionach East US 2 i Sweden Central), a także nie
  umieszczaj przed nim serwera proxy ani zapory aplikacji internetowej, która kończy połączenie TLS.
- **Ruch wychodzący.** Zezwól na dostęp rozszerzenia AKS, Microsoft Container Registry, Microsoft Entra ID,
  swojego rejestru, magazynu migawek sesji, telemetrii i punktów końcowych Foundry. Nie stosuj
  inspekcji TLS w przypadku płaszczyzny sterowania AKS, Microsoft Container Registry ani logowania Entra.
- **Zablokowanie tych punktów końcowych może spowodować przekroczenie limitu czasu podczas inicjowania zasobów lub aktualizacji rozszerzenia**, dlatego
  zawieszone `azd provision` działanie często wskazuje na problem z zaporą.

---

## 6. Krok 3. Zapoznaj się z agentem i manifestem

Przykład jest celowo niewielki, aby **hosting** był tematem lekcji, a nie agent.

**[`agent/main.py`](../../../lesson-8-hosted-agents-on-aks/agent/main.py)** to zwykły agent Microsoft Agent Framework udostępniany przez
`ResponsesHostServer`, dokładnie tak jak w Lekcji 4. Jedynym dodatkiem jest jedno narzędzie:
`describe_runtime`, które podaje informacje o procesie obsługującym (nazwę hosta, wersję Pythona
i informację, czy dostępne są zmienne usługi Kubernetes). Instrukcje polecają modelowi podać te informacje
wyłącznie tego, co zwraca narzędzie, więc agent nigdy nie *twierdzi* że działa w AKS bez dowodów.

**[`agent/Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile)** buduje obraz. Obraz hostowanego agenta musi nasłuchiwać
na porcie **8088** i odpowiadać `/readiness`, tak jak w Lekcji 4.

**[`azure.yaml`](../../../lesson-8-hosted-agents-on-aks/azure.yaml)** to miejsce, w którym pojawia się BYO AKS. Istotne są trzy elementy:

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

- `agentHosting.clusterResourceId` wskazuje `azd` z którym klastrem połączyć projekt Foundry.
  Bez tego `azd` nie tworzy tego połączenia. (Jeśli utworzysz zasób Foundry w
  portalu Azure i wybierzesz **Połączony klaster AKS**, portal nawiąże połączenie, a ty
  usuniesz ten blok.)
- `docker` z `remoteBuild: true` wdraża **kontener**. Nie ma `codeConfiguration`,
  ponieważ wdrażanie ze źródeł nie jest obsługiwane w AKS.
- Wdrożenie modelu odbywa się `gpt-5.1`, zgodnie ze standardem kursu. Oficjalny przykład Microsoft używa
  `gpt-oss-120b` i przełącza biblioteki klienta; ten przykład zachowuje tę samą
  `FoundryChatClient` co reszta kursu.

> **Uwaga.** Konto Foundry i klaster AKS muszą znajdować się w **tym samym regionie** i tej samej
> subskrypcji. Ustaw `AZURE_LOCATION` na region klastra.

---

## 7. Krok 4: aprowizacja i wdrożenie

Uruchom te polecenia z `lesson-8-hosted-agents-on-aks`. Tworzą płatne zasoby. Zastąp
wartości zastępcze własnymi wartościami i **nigdy ich nie zatwierdzaj w repozytorium**; `azd` przechowuje wartości środowiskowe w
ignorowanym przez git `.azure/` folderze.

**1. Włącz wersję zapoznawczą w powłoce, w której uruchamiasz `azd provision`:**

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_BYO_AKS = "true"
```

```bash
export AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true
```

**2. Utwórz środowisko i wskaż swój klaster:**

```bash
azd env new <environment-name> --subscription "<subscription-id>" --location "<aks-region>"
azd env set AKS_RESOURCE_ID "<aks-resource-id>"
azd env set AZURE_RESOURCE_GROUP "<foundry-resource-group-name>"
```

**3. Aprowizuj Foundry (konto, projekt, model i połączenie z AKS), a następnie wdróż agenta:**

```bash
azd provision
azd deploy
azd ai agent show --output json
```

Kontynuuj, gdy JSON będzie zawierać `instance_identity.principal_id`. To jest **instancja agenta
tożsamość** z Kroku 2.

**4. Przyznaj agentowi dostęp do modelu.** Rozszerzenie nie przypisuje tej roli za ciebie. Użyj
podmiotu **instancji agenta** , a nie tożsamości hostingu ani obciążenia, i ustaw zakres na
konto Foundry, na którym znajduje się wdrożenie modelu:

```bash
az role assignment create \
  --assignee-object-id "<agent-instance-principal-id>" \
  --assignee-principal-type ServicePrincipal \
  --role "Cognitive Services OpenAI User" \
  --scope "<model-hosting-foundry-account-resource-id>"
```

**5. Sprawdź gotowość i porozmawiaj z agentem:**

```bash
azd ai agent doctor
azd ai agent invoke --new-session "Remember the test word ORCHID. Reply with a brief acknowledgment."
azd ai agent invoke "What test word did I ask you to remember?"
azd ai agent invoke "Where are you running?"
```

Druga odpowiedź powinna zawierać `ORCHID`, co pokazuje, że sesja Foundry zachowała
rozmowę. `azd ai agent doctor` nie testuje wywołań modelu, więc wywołanie jest właściwym testem.
Propagacja przypisań ról może potrwać kilka minut; jeśli pierwsze wywołanie zakończy się
błędem autoryzacji, odczekaj i ponów próbę.

---

## 8. Krok 5: weryfikacja i obsługa

Użyj **poleceń tylko do odczytu** aby sprawdzić, jak Foundry umieściło agenta. Foundry zarządza tymi
zasobami, więc je przeglądaj, ale ich nie zmieniaj.

Trzy narzędzia Kubernetes (`az aks get-credentials`, `kubelogin` oraz `kubectl`) muszą korzystać z
tego **samego pliku kubeconfig**. . Ta lekcja używa osobnego pliku, aby polecenia nie mogły zmienić kontekstów
innych klastrów, i ustawia `KUBECONFIG` , aby każde narzędzie mogło go znaleźć. Zmienna środowiskowa
obowiązuje tylko w bieżącej powłoce, więc uruchom wszystkie te polecenia w jednej sesji.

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

Na liście przestrzeni nazw znajdź `foundry-system` oraz przestrzeń nazw swojego projektu. Usługa
`foundry-router` powinna mieć adres IP modułu równoważenia obciążenia (a nie `<pending>`) a jej pod powinien
mieć status `Ready`. Folder `.azure/` jest ignorowany przez git, więc plik kubeconfig nigdy nie trafi do zatwierdzenia.

Odczytaj logi samego agenta za pośrednictwem Foundry, używając identyfikatora sesji wyświetlonego przez `invoke`:

```bash
azd ai agent monitor --session-id "<session-id>" --type system --tail 100
azd ai agent monitor --session-id "<session-id>" --type console --tail 100
```

W AKS obserwowalność obejmuje dwie warstwy. Foundry rejestruje **ślady wywołań po stronie usługi** w
zasobie Application Insights połączonym z projektem. **Ty** odpowiadasz za stan węzłów,
Kubernetes, sieci, rejestru i magazynu, a także za każdy uruchomiony przez ciebie kolektor OpenTelemetry.

**Rozwiązywanie problemów**

| Objaw | Sprawdzenie |
|---|---|
| `azd provision` lub instalacja rozszerzenia kończy się przekroczeniem limitu czasu | Reguły ruchu wychodzącego dla rozszerzenia AKS i punktów końcowych Microsoft Container Registry |
| `azd provision` kończy się błędem uprawnień | Potrzebujesz roli Właściciel albo Współautor oraz Administrator kontroli dostępu opartej na rolach. W przeciwnym razie poproś administratora o [ręczne przygotowanie zasobów](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) |
| Wywołanie kończy się błędem autoryzacji modelu | Rola jest przypisana do **podmiotu** instancji agenta i ma zakres obejmujący **konto hostujące model**; poczekaj na propagację |
| Nie ma `instance_identity.principal_id` jeszcze | Wdrażanie nie zostało zakończone. Poczekaj, a następnie uruchom ponownie `azd ai agent show --output json` oraz `azd ai agent doctor` |
| Foundry nie może połączyć się z klastrem | `foundry-router` ma adres IP modułu równoważenia obciążenia, reguła ruchu przychodzącego go obejmuje, a region nie znajduje się na liście znanych problemów |
| Ustawienie AKS nie jest rozpoznawane przez `azd` | Ustawiasz `AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true` w **tej** powłoce, a twoje `microsoft.foundry` rozszerzenie obsługuje BYO AKS (oficjalny przykład informuje, że standardowy pakiet może jeszcze nie zawierać funkcji w wersji zapoznawczej) |
| `kubectl` wyświetla niewłaściwy klaster lub prosi o zalogowanie | `KUBECONFIG` wskazuje plik używany w tej lekcji **w tej powłoce**. Uruchom `kubectl config current-context`, a następnie uruchom `kubelogin convert-kubeconfig -l azurecli` ponownie |

Więcej informacji znajdziesz w oficjalnym
[przewodniku rozwiązywania problemów](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
zawierającym szczegółową diagnostykę.

Informacje o bramkach oceny żądań pull, testach dymnych i etapowym wdrażaniu kolejnych wersji agentów znajdziesz w
[Lekcji 13: CI/CD dla agentów](../lesson-13-agent-cicd/README.md).

Informacje o bramkach oceny żądań pull, testach dymnych i etapowym wdrażaniu kolejnych wersji agentów znajdziesz w
[Lekcji 13: CI/CD dla agentów](../lesson-13-agent-cicd/README.md).

---

## 9. Czyszczenie zasobów

Węzły AKS, rejestr, magazyn i wdrożenie modelu nadal generują koszty, dopóki ich nie usuniesz
. Po zakończeniu postępuj zgodnie z zatwierdzoną procedurą obowiązującą w twojej organizacji, na przykład usuwając
grupę zasobów zawierającą zasoby Foundry:

```bash
az group delete --name <foundry-resource-group-name> --yes --no-wait
```

Jeśli klaster AKS został utworzony na potrzeby tej lekcji, usuń go osobno i usuń lokalny
plik kubeconfig, aby nie pozostały żadne dane logowania do klastra. Nie usuwaj zasobów, których nie jesteś właścicielem.

```powershell
Remove-Item .azure/lesson-kubeconfig -ErrorAction SilentlyContinue
Remove-Item Env:KUBECONFIG -ErrorAction SilentlyContinue
```

```bash
rm -f .azure/lesson-kubeconfig
unset KUBECONFIG
```

---

## Testowanie części działających offline

Z katalogu głównego repozytorium:

```bash
python -m unittest -v tests.test_aks_hosting
```

Testy sprawdzają każde wymaganie wstępne (oraz to, czy każde z nich może zakończyć się niepowodzeniem), zarówno polecenia Azure CLI, jak i
nazwy właściwości ARM REST, to, że raport nigdy nie wyświetla identyfikatorów zasobów, niezmienniki manifestu
(łączy z AKS, wdraża kontener, nie `codeConfiguration`), a także to, czy agent uruchamia się i odpowiada
`/readiness` w procesie. CI uruchamia również `azd ai agent doctor --local-only` na manifeście.

---

## Ćwiczenia praktyczne

1. **Znajdź błąd.** Zapisz wynik działania `az aks show` dla klastra testowego i uruchom kontrolę wstępną.
   Napraw każdy niezaliczony test albo wyjaśnij, dlaczego nie możesz zmienić tego ustawienia w istniejącym klastrze.
2. **Wybierz środowisko hostingu.** W przypadku (a)) demonstracji podczas hackathonu, (b)) banku, którego zasady wymagają, by wszystkie zasoby obliczeniowe działały w
   Kubernetes w jego własnej subskrypcji, oraz (c)) zespołu bez doświadczenia w Kubernetes, zdecyduj, czy wybrać hosting zarządzany przez Foundry, czy własny klaster AKS, i uzasadnij wybór.
   zespołu bez doświadczenia w Kubernetes, zdecyduj, czy wybrać hosting zarządzany przez Foundry, czy własny klaster AKS, i uzasadnij wybór.
3. **Przeczytaj manifest.** W pliku `azure.yaml`znajdź wiersz określający, gdzie działa agent. Co
   stanie się z tą samą `azure.yaml` po jego usunięciu?
4. **Prześledź tożsamości.** Dla każdego kroku (pobierania obrazu, zapisywania migawki sesji, wywołania modelu i instalowania rozszerzenia
   Foundry)wskaż tożsamość, która go wykonuje.
5. **Przekształć agenta z Lekcji 4.** Co trzeba zmienić w `azure.yaml` z Lekcji 4, aby wdrożyć
   agenta na AKS, i z których funkcji Lekcji 4 trzeba będzie zrezygnować?

---

## Zasoby

- [Hostowany agent we własnym klastrze AKS (wersja zapoznawcza)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
- [Szybki start: wdrażanie hostowanego agenta w AKS (wersja zapoznawcza)](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [Wymagania wstępne i wymagania dotyczące AKS (wersja zapoznawcza)](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [Architektura i zasoby (wersja zapoznawcza)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
- [Dostępność funkcji i ograniczenia (wersja zapoznawcza)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [Konfigurowanie sieci i reguł zapory dla BYO-AKS (wersja zapoznawcza)](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
- [Ręczne przygotowywanie zasobów dla hostowanych agentów we własnym klastrze AKS](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources)
- [Rozwiązywanie problemów z hostowanymi agentami we własnym klastrze AKS](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
- [Oficjalny przykład: foundry-hosted-agents-on-your-aks](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks)
- [Hostowani agenci w Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Dokumentacja usługi Azure Kubernetes Service](https://learn.microsoft.com/azure/aks/)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Zastrzeżenie**:
Niniejszy dokument został przetłumaczony za pomocą usługi tłumaczenia AI [Co-op Translator](https://github.com/Azure/co-op-translator). Choć dążymy do dokładności, prosimy pamiętać, że automatyczne tłumaczenia mogą zawierać błędy lub niedokładności. Oryginalny dokument w jego języku źródłowym należy uznawać za autorytatywne źródło. W przypadku informacji krytycznych zalecane jest skorzystanie z profesjonalnego tłumaczenia wykonanego przez człowieka. Nie ponosimy odpowiedzialności za jakiekolwiek nieporozumienia lub błędne interpretacje wynikające z użycia tego tłumaczenia.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->