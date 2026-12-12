# Lekcja 8: Hostowani agenci we własnym klastrze AKS (Wersja zapoznawcza)

W [Lekcji 4](../lesson-4-agentdeployment/README.md) wdrożono hostowanego agenta, a Microsoft
Foundry uruchomiło go za Ciebie. W [Lekcji 5](../lesson-5-hosted-agents-production/README.md) dowiedziałeś się
jak nim zarządzać. Dla wielu zespołów to właściwy moment, by zakończyć.

Niektóre organizacje mają jeszcze jedno wymaganie: **obciążenia agentów muszą działać w ramach
granic Kubernetes, którymi już zarządzają**, z własną siecią, zasadami, monitorowaniem i
planowaniem pojemności. Funkcja Foundry **hostowany agent we własnym klastrze AKS** nazywana też
**bring your own AKS (BYO AKS)**, jest przeznaczona właśnie dla takich przypadków. Agent działa w należącym do Ciebie klastrze
Azure Kubernetes Service (AKS) , a **Foundry Agent Service pozostaje miejscem, w którym
wdrażasz agenta, zarządzasz jego wersjami i wywołujesz go**.

> **Wersja zapoznawcza.** Funkcja hostowania agenta we własnym klastrze AKS jest dostępna w **publicznej wersji zapoznawczej**. Obowiązują
> [dodatkowe warunki użytkowania wersji zapoznawczych Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> , zestaw funkcji może ulec zmianie, a własny przykład Microsoftu jest opisany jako *nie* szablon
> gotowy do użycia w środowisku produkcyjnym. Wymaga też subskrypcji i regionu z włączoną
> wersją zapoznawczą. Węzły AKS, wdrożenie modelu, rejestr kontenerów, magazyn i telemetria
> **generują opłaty za korzystanie z platformy Azure**.

> **Co zostało zweryfikowane w tym repozytorium.** Narzędzie do wstępnej kontroli, przykładowy agent,
> manifest i testy z tej lekcji są objęte kontrolami CI działającymi offline, bez konta Azure.
> Obraz kontenera został zbudowany lokalnie: `/readiness` zwrócił HTTP 200, a kontrola stanu Dockera
> zakończyła się powodzeniem. Przepływ pracy hostowany w GitHubie nie został jeszcze uruchomiony. Kroki
> konfigurowania, wdrażania i weryfikacji klastra są zgodne z Microsoft Learn i
> oficjalnym przykładem, ale w ramach tego kursu **nie uruchomiono ich od początku do końca**: wymagają subskrypcji z włączoną wersją zapoznawczą
> i płatnych węzłów AKS. W szczególności `gpt-5.1` wdrożenie z użyciem
> `FoundryChatClient` to wybór przyjęty w tym kursie; oficjalny przykład używa `gpt-oss-120b`. Przed zaplanowaniem pracy z tą funkcją sprawdź
> [artykuł o dostępności funkcji](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
> , aby poznać jej aktualny stan.

## Cele nauki

Po ukończeniu tej lekcji będziesz umieć:

- Zdecydować, kiedy hostować agenta we **własnym klastrze AKS** zamiast korzystać z hostingu zarządzanego przez Foundry.
- Wyjaśnić, **kto czym zarządza** (Foundry, Ty i platforma Azure) oraz jakie **tożsamości** biorą w tym udział.
- Wymienić ograniczenia **wersji zapoznawczej** mające wpływ na projekt przed rozpoczęciem budowy.
- **Sprawdzić klaster AKS** pod kątem udokumentowanych wymagań za pomocą uruchamialnego narzędzia do wstępnej kontroli.
- Przeczytać `azure.yaml` łączący projekt Foundry z klastrem i wdrażający **kontener**
  hostowanego agenta.
- Wdrożyć agenta, wywołać go i monitorować oraz wiedzieć, które elementy musisz monitorować samodzielnie.

---

## Wymagania wstępne

1. Ukończono [Lekcję 4](../lesson-4-agentdeployment/README.md) (wiesz już, czym jest hostowany agent)
   i przeczytałeś [Lekcję 5](../lesson-5-hosted-agents-production/README.md).
2. Subskrypcja i region platformy Azure **z włączoną wersją zapoznawczą BYO AKS**. Aby umożliwić Foundry utworzenie
   wspierających tożsamości i przypisań ról, Twoje konto musi mieć rolę **Owner**, lub
   **Contributor** oraz rolę **Role Based Access Control Administrator**, w subskrypcji.
   Administrator może wcześniej skonfigurować te elementy; zobacz
   [ręczne przygotowanie zasobów](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources).
3. Limit przydziału dla wdrożenia `gpt-5.1` Global Standard oraz puli węzłów agentów AKS.
4. Narzędzia lokalne: Azure CLI, **Azure Developer CLI (`azd`) w wersji 1.27.1 lub nowszej**, Python 3.13,
   `kubectl` i Azure `kubelogin`.
5. Rozszerzenia używane przez wersję zapoznawczą:

   ```bash
   az extension add --name aks-preview --upgrade
   az extension add --name application-insights --upgrade
   azd extension install microsoft.foundry --source azd
   ```

Do części tej lekcji wykonywanych offline (narzędzia do wstępnej kontroli i testów) wystarczą Ci tylko
zależności kursu z katalogu głównego repozytorium (`python -m pip install -r requirements.txt`).

---

## 1. Dlaczego hostować agentów we własnym klastrze AKS?

Potraktuj to jako wybór **miejsca, w którym działa moc obliczeniowa**. Kod agenta, protokół Responses i
sposób wywoływania agenta pozostają takie same. Zmienia się tylko właściciel maszyn, na których wszystko działa.

| Wybierz... | Kiedy |
|---|---|
| **hosting zarządzany przez Foundry** (Lekcje 4 i 5) | Chcesz ograniczyć nakład pracy operacyjnej do minimum. Microsoft obsługuje infrastrukturę hostingu. To opcja domyślna i oferująca najwięcej funkcji. |
| **Własny klaster AKS** (ta lekcja) | Zasady wymagają, aby obciążenia działały w ramach Twojego środowiska Kubernetes; masz już wdrożone zasady zarządzania AKS, sieć, monitorowanie i praktyki dotyczące pojemności; albo potrzebujesz sieci, tożsamości, magazynu i rejestru zarządzanych przez klienta dla mocy obliczeniowej agenta. |

Odpowiedzialność jest **współdzielona**:

| Microsoft zarządza | Ty zarządzasz |
|---|---|
| Foundry Agent Service i jego interfejsami API | Klastrem AKS, pulami węzłów, wersjami Kubernetes i obrazami węzłów |
| Wdrażaniem i aktualizowaniem komponentów Foundry zainstalowanych w klastrze | Sieciami wirtualnymi, DNS, trasami, zaporami i prywatnymi punktami końcowymi |
| Orkiestracją agentów i trasowaniem uwierzytelnionych wywołań | Tożsamościami zarządzanymi, przypisaniami ról, magazynem i usługą Azure Container Registry |
| Stanem usługi Foundry | Kodami agentów, obrazami kontenerów, pojemnością klastra i własnym monitorowaniem |

> **Najważniejsze:** BYO AKS przenosi **obowiązki operacyjne** na Ciebie. Jeśli nikt w zespole nie chce aktualizować
> obrazów węzłów i zmieniać rozmiaru pul węzłów, pozostań przy hostingu zarządzanym przez Foundry.

---

## 2. Jak to działa

Foundry pozostaje **punktem wejścia do usługi**. Agent działa jako obciążenie Kubernetes w
dedykowanej, izolowanej puli węzłów w klastrze. Zainstalowane przez Foundry komponenty (rozszerzenie AKS)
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

Pięć tożsamości rozdziela zakresy odpowiedzialności. Wiedza o tym, która jest która, pozwala zaoszczędzić wiele godzin
debugowania:

| Tożsamość | Przeznaczenie |
|---|---|
| **Ty (operator)** | Tworzysz konfigurację hostingu i wdrażasz agentów. Ta tożsamość nie jest używana przez działającego agenta. |
| **Tożsamość zarządzana hostingu** | Foundry używa jej do instalowania komponentów Foundry w klastrze i zarządzania nimi. |
| **Tożsamość zarządzana obciążenia** | Używana przez obciążenia agentów do uzyskiwania dostępu do magazynu migawek sesji. |
| **Tożsamość kubelet AKS** | Uwierzytelnia węzeł podczas pobierania obrazu agenta z usługi Azure Container Registry. Kontener agenta nie pobiera własnego obrazu. |
| **Tożsamość instancji agenta** | Tożsamość wdrożonego agenta. Musi mieć dostęp do Twojego **modelu**. |

Sesje agentów są zawieszane i wznawiane przez archiwizowanie katalogu domowego każdej sesji na
koncie magazynu **należącym do Ciebie**. Microsoft zarządza jego zawartością, która może ulec zmianie lub zostać usunięta
bez powiadomienia. Traktuj ją jako stan platformy, a nie miejsce na własne dane.

Przeczytaj pełny artykuł [o architekturze](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
z informacjami o przepływach sieciowych, wewnętrznym TLS i obsłudze certyfikatów.

---

## 3. Sprawdź ograniczenia przed rozpoczęciem budowy

Wiele funkcji hostowanych agentów działa tak samo w obu wariantach hostingu, ale nie wszystkie. Zaplanuj
uwzględniając te różnice (stan na wersję zapoznawczą z grudnia 2026 r.; zawsze ponownie sprawdzaj
[artykuł o dostępności funkcji](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)).

**Funkcje nieobsługiwane w wersji zapoznawczej:**

- **Wdrażanie z kodu źródłowego.** Lekcja 4 używa `azure.yaml` i korzysta z `codeConfiguration`. W AKS
  musisz zamiast tego dostarczyć **obraz kontenera** , dlatego ta lekcja ma własny
  [`Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile).
- Bezpośrednie publikowanie w Microsoft 365 Copilot i Teams.
- Polecenia obliczeniowe sesji i udostępnione porty sesji.
- Zarządzanie Azure Policy dla ruchu wychodzącego, migawki pamięci przy uruchamianiu i prywatny katalog umiejętności.
- Środowisko uruchomieniowe **Microsoft Copilot**. dla agentów opartych na promptach (zobacz
  [Lekcję 5](../lesson-5-hosted-agents-production/README.md#2-hosted-agent-prompt-agent-or-copilot-harness)),
  , więc nie ma tu zastosowania.

**Dostępne, ale z różnicami:**

- Liczba równoczesnych sesji zależy od **pojemności puli węzłów**, , a nie od stałego limitu platformy.
- Zasady ruchu wychodzącego są dostępne, z wyjątkiem nagłówków opartych na wpisach tajnych.
- Terraform działa jako **samodzielny** Terraform, ale nie za pośrednictwem `azd`.
- Rejestry innych firm (JFrog, Harbor) działają za pośrednictwem dostawcy poświadczeń Kubernetes, którego
  instalujesz na węzłach.

**Znany problem:** w regionach Japan West, Poland Central, Switzerland West, UK West i West Central US
ruch z Foundry do klastra korzysta z **sieci** publicznej, nawet w przypadku niestandardowej sieci
wirtualnej.

---

## 4. Krok 1: Sprawdź klaster

Klaster, który jest niemal odpowiedni, powoduje późne i długotrwałe awarie. Wersja zapoznawcza wymaga określonych ustawień, więc
sprawdź je najpierw. Ta lekcja zawiera [`aks_preflight.py`](../../../lesson-8-hosted-agents-on-aks/aks_preflight.py), niewielkie narzędzie, które
odczytuje dane wyjściowe polecenia `az aks show` i zgłasza stan każdego udokumentowanego wymagania jako **PASS**, **FAIL**
lub **WARN**.

| Obszar | Wymaganie |
|---|---|
| Klaster | AKS **Standard** (a nie Automatic), Kubernetes **w wersji 1.31 lub nowszej**, tożsamość zarządzana (a nie jednostka usługi) |
| Sieć | **Azure CNI Overlay** lub **Azure CNI Pod Subnet**, z włączoną **zasadą sieciową** sieci (kubenet i Azure CNI Node Subnet nie spełniają wymagań) |
| Tożsamość | **wystawca OIDC** i **Workload Identity** muszą być włączone |
| Pula agentów | dedykowana pula **User** w systemie **Azure Linux** z **`KataVmIsolation`**, co najmniej jednym węzłem, obrazem węzła `AKSAzureLinux-V3katagen2-202608.14.0` lub nowszym oraz etykietą `agents.ai.azure.com/sandbox-node=true` |
| Stan | Klaster **i** pula agentów zgłaszają `Succeeded` |
| Region | Klaster znajduje się w **tym samym regionie** co konto Foundry, w tej samej subskrypcji |

Uruchom narzędzie dla swojego klastra (w trybie tylko do odczytu; wykonuje ono wyłącznie wywołania `az aks show`):

```bash
python lesson-8-hosted-agents-on-aks/aks_preflight.py \
  --resource-group <aks-resource-group> --name <aks-name> --foundry-location <region>
```

Możesz też uruchomić je na zapisanych danych wyjściowych, całkowicie bez dostępu do platformy Azure:

```bash
az aks show --resource-group <aks-resource-group> --name <aks-name> --output json > cluster.json
python lesson-8-hosted-agents-on-aks/aks_preflight.py --cluster-json cluster.json
```

Tak wygląda klaster z kilkoma błędami (to syntetyczny przykład):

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
, więc możesz użyć narzędzia w potoku. Nigdy nie wyświetla ono identyfikatorów subskrypcji ani zasobów.

> **Wynik pozytywny jest konieczny, ale niewystarczający.** Narzędzie nie sprawdza sieci ani
> reguł zapory, uprawnień, limitu przydziału ani dostępności wersji zapoznawczej.

Nie masz zgodnego klastra? Oficjalne repozytorium z przykładem
[`Azure-Samples/foundry-hosted-agents-on-your-aks`](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks),
zawiera `provision_aks` skrypt, który go tworzy (Azure CNI Overlay, OIDC, Workload Identity
i pulę piaskownicy Kata). Uruchom go raz bez `-Apply` , aby najpierw przejrzeć plan, a następnie uruchom
narzędzie do wstępnej kontroli dla uzyskanych zasobów.

---

## 5. Krok 2: Zaplanuj sieć i uprawnienia

Foundry musi mieć dostęp do klastra, a agenci muszą mieć dostęp do swoich zależności. Sprawdź
[reguły sieci i zapory](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
**przed** utworzeniem zasobów. Najczęściej istotne są następujące kwestie:

- **Ruch przychodzący.** Foundry łączy się z `foundry-router` usługą w klastrze. W przypadku sieci prywatnej zezwól na TCP 443 z delegowanej podsieci Foundry
  o (wielkości co najmniej `/27` lub większej,
  delegowanej `Microsoft.App/environments`) do jej wewnętrznego modułu równoważenia obciążenia. Jeśli Twoje konto Foundry
  nie korzysta z wstrzykiwania do prywatnej sieci wirtualnej (lub znajduje się w jednym z regionów wymienionych w znanym problemie poniżej,),
  Foundry używa **publicznego** modułu równoważenia obciążenia: zezwól na TCP 443 do jego adresu IP z
  `AzureMachineLearning` znacznika usługi (`AzureCloud` w regionach East US 2 i Sweden Central)i nie
  umieszczaj przed nim serwera proxy ani zapory aplikacji internetowych kończącej połączenia TLS.
- **Ruch wychodzący.** Zezwól na dostęp rozszerzeniu AKS, Microsoft Container Registry, Microsoft Entra ID,
  Twojemu rejestrowi, magazynowi migawek sesji, telemetrii i punktom końcowym Foundry. Nie stosuj
  inspekcji TLS do płaszczyzny sterowania AKS, Microsoft Container Registry ani logowania Entra.
- **Blokowanie tych punktów końcowych może powodować przekroczenie limitu czasu podczas konfigurowania lub aktualizowania rozszerzenia,**, dlatego
  zawieszone `azd provision` działanie często wskazuje na problem z zaporą.

---

## 6. Krok 3: Przeczytaj kod agenta i manifest

Przykład jest celowo niewielki, aby **hosting** był tematem lekcji, a nie agent.

**[`agent/main.py`](../../../lesson-8-hosted-agents-on-aks/agent/main.py)** to zwykły agent Microsoft Agent Framework obsługiwany przez
`ResponsesHostServer`, dokładnie tak jak w Lekcji 4. Jedynym dodatkiem jest jedno narzędzie,
`describe_runtime`, które zgłasza informacje o procesie obsługującym (nazwę hosta, wersję Pythona
i informację, czy są obecne zmienne usługi Kubernetes). Instrukcje każą modelowi podać te informacje
tylko to, co zwraca narzędzie, więc agent nigdy *nie twierdzi* że działa w AKS bez dowodów.

**[`agent/Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile)** kompiluje obraz. Obraz agenta hostowanego musi nasłuchiwać
na porcie **8088** i odpowiadać `/readiness`, tak jak w Lekcji 4.

**[`azure.yaml`](../../../lesson-8-hosted-agents-on-aks/azure.yaml)** W tym miejscu pojawia się BYO AKS. Liczą się trzy elementy:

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
  portalu Azure i wybierzesz **Połączony klaster AKS**, portal utworzy połączenie, a ty
  usuń ten blok.)
- `docker` z `remoteBuild: true` wdraża **kontener**. Nie ma tu `codeConfiguration`,
  ponieważ wdrażanie kodu źródłowego nie jest obsługiwane w AKS.
- Wdrożenie modelu to `gpt-5.1`, standard kursu. W oficjalnym przykładzie Microsoft użyto
  `gpt-oss-120b` i zmieniono biblioteki klienta; w tym przykładzie zachowano to samo
  `FoundryChatClient` co w pozostałej części kursu.

> **Uwaga.** Konto Foundry i klaster AKS muszą znajdować się w tym samym **regionie** i tej samej
> subskrypcji. Ustaw `AZURE_LOCATION` na region klastra.

---

## 7. Krok 4: aprowizacja i wdrożenie

Uruchom te polecenia z `lesson-8-hosted-agents-on-aks`. Powodują utworzenie zasobów generujących koszty. Zastąp
wartości zastępcze własnymi wartościami i **nigdy ich nie zatwierdzaj**; `azd` przechowuje wartości środowiskowe w
ignorowanym przez git `.azure/` folderze.

**1. Włącz funkcję w wersji zapoznawczej w powłoce, w której uruchamiasz `azd provision`:**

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

**3. Aprowizuj Foundry (konto, projekt, model i połączenie AKS), a następnie wdróż agenta:**

```bash
azd provision
azd deploy
azd ai agent show --output json
```

Kontynuuj, gdy JSON będzie zawierał `instance_identity.principal_id`. To jest **tożsamość
instancji agenta** z kroku 2.

**4. Przyznaj agentowi dostęp do modelu.** Rozszerzenie nie przypisuje tej roli automatycznie. Użyj
podmiotu **instancji agenta** , a nie tożsamości hostującej ani tożsamości obciążenia, i określ zakres jako
konto Foundry hostujące wdrożenie modelu:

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
błędem autoryzacji, poczekaj i ponów próbę.

---

## 8. Krok 5: weryfikacja i obsługa

Użyj poleceń **tylko do odczytu** aby sprawdzić, jak Foundry skonfigurował agenta. Foundry zarządza tymi
zasobami, więc możesz je przeglądać, ale ich nie zmieniaj.

Trzy narzędzia Kubernetes (`az aks get-credentials`, `kubelogin` oraz `kubectl`) muszą korzystać z
tego samego **pliku kubeconfig**. W tej lekcji używany jest osobny plik, aby polecenia nie zmieniały kontekstów
innych klastrów, a ustawienie `KUBECONFIG` sprawia, że każde narzędzie może go znaleźć. Zmienna środowiskowa
obowiązuje tylko w bieżącej powłoce, dlatego uruchom wszystkie te polecenia w jednej sesji.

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

Na liście przestrzeni nazw poszukaj `foundry-system` i przestrzeni nazw swojego projektu. Usługa
`foundry-router` powinna mieć adres IP modułu równoważenia obciążenia, (a nie `<pending>`) a jej pod powinien
mieć stan `Ready`. Folder `.azure/` jest ignorowany przez git, więc plik kubeconfig nie trafi do zatwierdzenia.

Odczytaj dzienniki samego agenta za pośrednictwem Foundry, używając identyfikatora sesji wyświetlonego przez `invoke`:

```bash
azd ai agent monitor --session-id "<session-id>" --type system --tail 100
azd ai agent monitor --session-id "<session-id>" --type console --tail 100
```

W AKS obserwowalność obejmuje dwie warstwy. Foundry rejestruje **ślady wywołań po stronie usługi** w zasobie
Application Insights połączonym z projektem. **Za** kondycję węzłów,
Kubernetes, sieci, rejestru i magazynu, a także każdego używanego kolektora OpenTelemetry, odpowiadasz samodzielnie.

**Rozwiązywanie problemów**

| Objaw | Co sprawdzić |
|---|---|
| `azd provision` lub instalacja rozszerzenia przekracza limit czasu | Reguły ruchu wychodzącego dla rozszerzenia AKS i punktów końcowych Microsoft Container Registry |
| `azd provision` kończy się błędem uprawnień | Potrzebujesz roli Owner albo Contributor oraz roli Role Based Access Control Administrator. W przeciwnym razie poproś administratora, aby [ręcznie przygotował zasoby](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) |
| Wywołanie kończy się błędem autoryzacji modelu | Rola jest przypisana do **podmiotu** instancji agenta i ma zakres ograniczony do **konta hostującego model**; poczekaj na propagację |
| Brak `instance_identity.principal_id` jeszcze | Wdrożenie nie zostało zakończone. Poczekaj, a następnie ponownie uruchom `azd ai agent show --output json` i `azd ai agent doctor` |
| Foundry nie może połączyć się z klastrem | `foundry-router` ma adres IP modułu równoważenia obciążenia, reguła przychodząca pasuje do tego adresu, a region nie znajduje się na liście znanych problemów |
| Ustawienie AKS nie jest rozpoznawane przez `azd` | Ustawiono `AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true` w **tej** powłoce, a używane `microsoft.foundry` rozszerzenie obsługuje BYO AKS (w oficjalnym przykładzie zaznaczono, że standardowy pakiet może jeszcze nie zawierać funkcji w wersji zapoznawczej) |
| `kubectl` pokazuje niewłaściwy klaster lub prosi o zalogowanie | `KUBECONFIG` wskazuje plik używany w tej lekcji **w tej powłoce**. Uruchom `kubectl config current-context`, a następnie ponownie uruchom `kubelogin convert-kubeconfig -l azurecli` jeszcze raz |

Zobacz oficjalny
[przewodnik rozwiązywania problemów](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
zawierający dokładniejsze wskazówki diagnostyczne.

Informacje o bramkach oceny żądań ściągnięcia, testach dymnych i etapowym wdrażaniu wersji agentów znajdziesz w
[Lekcji 13: CI/CD dla agentów](../lesson-13-agent-cicd/README.md).

Informacje o bramkach oceny żądań ściągnięcia, testach dymnych i etapowym wdrażaniu wersji agentów znajdziesz w
[Lekcji 13: CI/CD dla agentów](../lesson-13-agent-cicd/README.md).

---

## 9. Czyszczenie zasobów

Węzły AKS, rejestr, magazyn i wdrożenie modelu nadal generują koszty, dopóki ich nie usuniesz
ich. Po zakończeniu postępuj zgodnie z zatwierdzoną procedurą obowiązującą w twojej organizacji, na przykład usuń
grupę zasobów zawierającą zasoby Foundry:

```bash
az group delete --name <foundry-resource-group-name> --yes --no-wait
```

Jeśli klaster AKS został utworzony na potrzeby tej lekcji, usuń go osobno i usuń lokalny
plik kubeconfig, aby nie pozostawić żadnych poświadczeń klastra. Nie usuwaj zasobów, które nie należą do ciebie.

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

W katalogu głównym repozytorium:

```bash
python -m unittest -v tests.test_aks_hosting
```

Testy sprawdzają wszystkie wymagania wstępne (i możliwość niepowodzenia każdego z nich), zarówno zapisy właściwości w Azure CLI, jak i w
ARM REST, a także to, że raport nigdy nie wyświetla identyfikatorów zasobów, oraz niezmienniki manifestu
(łączy się z AKS, wdraża kontener, nie zawiera `codeConfiguration`), a agent uruchamia się i odpowiada
`/readiness` w procesie. CI uruchamia też `azd ai agent doctor --local-only` na manifeście.

---

## Ćwiczenia praktyczne

1. **Znajdź błąd.** Zapisz wynik polecenia `az aks show` dla klastra testowego i uruchom kontrolę wstępną.
   Popraw każdy niezaliczony test albo wyjaśnij, dlaczego nie możesz zmienić danego ustawienia w istniejącym klastrze.
2. **Wybierz środowisko hostingu.** Dla (a) demonstracji podczas hackathonu, (b) banku, którego zasady wymagają, aby wszystkie zasoby obliczeniowe działały w
   Kubernetes należącym do jego własnej subskrypcji, oraz (c) zespołu bez wiedzy specjalistycznej o Kubernetes, zdecyduj między
   hostingiem zarządzanym przez Foundry a własnym klastrem AKS i uzasadnij wybór.
3. **Przeanalizuj manifest.** W pliku `azure.yaml`znajdź wiersz określający, gdzie działa agent. Co
   stanie się z tym samym `azure.yaml` po jego usunięciu?
4. **Przyporządkuj tożsamości.** Dla każdego kroku (pobierania obrazu, migawki sesji, wywołania modelu, instalowania rozszerzenia
   Foundry)wskaż tożsamość, która go wykonuje.
5. **Przekształć agenta z Lekcji 4.** Co trzeba zmienić w pliku `azure.yaml` z Lekcji 4, aby wdrożyć
   agenta w AKS, i z których funkcji Lekcji 4 trzeba będzie zrezygnować?

---

## Zasoby

- [Agent hostowany we własnym klastrze AKS (wersja zapoznawcza)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
- [Szybki start: wdrażanie agenta hostowanego w AKS (wersja zapoznawcza)](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [Wymagania wstępne i wymagania dotyczące AKS (wersja zapoznawcza)](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [Architektura i zasoby (wersja zapoznawcza)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
- [Dostępność funkcji i ograniczenia (wersja zapoznawcza)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [Konfigurowanie reguł sieciowych i zapory dla BYO-AKS (wersja zapoznawcza)](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
- [Ręczne przygotowywanie zasobów dla agentów hostowanych we własnym klastrze AKS](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources)
- [Rozwiązywanie problemów z agentami hostowanymi we własnym klastrze AKS](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
- [Oficjalny przykład: foundry-hosted-agents-on-your-aks](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks)
- [Agenci hostowani w Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Dokumentacja usługi Azure Kubernetes Service](https://learn.microsoft.com/azure/aks/)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Zastrzeżenie**:
Niniejszy dokument został przetłumaczony za pomocą usługi tłumaczenia AI [Co-op Translator](https://github.com/Azure/co-op-translator). Choć dążymy do dokładności, prosimy pamiętać, że automatyczne tłumaczenia mogą zawierać błędy lub niedokładności. Oryginalny dokument w jego języku źródłowym należy uznawać za autorytatywne źródło. W przypadku informacji krytycznych zalecane jest skorzystanie z profesjonalnego tłumaczenia wykonanego przez człowieka. Nie ponosimy odpowiedzialności za jakiekolwiek nieporozumienia lub błędne interpretacje wynikające z użycia tego tłumaczenia.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->