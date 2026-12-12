# Lekcja 6&#58; Microsoft Toolbox — zarządzane narzędzia dla agentów

Autor&#58; [Lekcja 5](../lesson-5-hosted-agents-production/README.md) działa w
środowisku produkcyjnym z konfiguracją magazynu danych i ładem zarządzania wymaganymi przez Twoją organizację&#46; Spójrz jednak na
agenta z Lekcji 4&#58; każde narzędzie było **zakodowane na stałe** w `main.py` — adres URL MCP Microsoft Learn, magazyn wektorowy wyszukiwania plików i tak dalej&#46; To działa w przypadku jednego agenta&#46; Nie
jest **skalowalne w** organizacji, która ma dziesiątki agentów i zespołów&#46;
W tej lekcji poznasz

Microsoft Toolbox — **sposób, w jaki Foundry umożliwia zdefiniowanie wyselekcjonowanego zestawu**: narzędzi
raz **i zarządzanie nimi**, centralnie **oraz udostępnianie ich dowolnemu agentowi za pośrednictwem**, jednego, **zarządzanego punktu końcowego
Usługa**. Toolbox jest ogólnie dostępna [poszczególne narzędzia i integracje klienckie mogą mieć inny status wydania&#46;](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-july-august-2026/);
Cele nauki

## Po ukończeniu tej lekcji będziesz umieć&#58;

Wyjaśnić problem nadmiaru narzędzi, który rozwiązuje Toolbox&#46;

- Opisać, jak tworzyć, wyszukiwać, wykorzystywać i zarządzać narzędziami toolbox&#46;
- Utworzyć
- **wersję toolbox za pomocą zestawu SDK Foundry&#46;** Wykorzystać
- **toolbox z lokalnego agenta Microsoft Agent Framework za pośrednictwem jednego punktu końcowego MCP&#46;** Stosować
- wersjonowanie **do wdrażania zmian w narzędziach bez zmian w kodzie agentów ani ponownego wdrażania&#46;** Stosować
- zasady zarządzania **RBAC, wstrzykiwanie poświadczeń i zasady**: RAI&#46; (Wymagania wstępne) Ukończona

---

## Lekcja 4

1. i najlepiej także [Lekcja 5](../lesson-4-agentdeployment/README.md) Projekt
   [Microsoft Foundry](../lesson-5-hosted-agents-production/README.md).
2. z uprawnieniami do tworzenia zasobów toolbox i zarządzania nimi&#46; **Uwierzytelniony interfejs wiersza polecenia platformy Azure&#58;** &#46; Przykład pobiera tokeny dla
3. **przy użyciu tożsamości dewelopera&#46;** Python 3&#46;12 `az login`z zainstalowanymi zależnościami kursu
   `https://ai.azure.com/.default` z katalogu głównego repozytorium
4. **Wdrożenie modelu+** na przykład (`python -m pip install -r requirements.txt`
   &#46; W katalogu głównym ustaw).
5. na punkt końcowy projektu, a (na nazwę `gpt-5.1`)wdrożenia `.env`1&#46; Problem&#58; nadmiar narzędzi `FOUNDRY_PROJECT_ENDPOINT`
   Pojedynczy agent może zależeć od wielu narzędzi — interfejsów API REST, serwerów MCP, łączników i przepływów — z których każde `FOUNDRY_MODEL` ma własny model uwierzytelniania i zespół odpowiedzialny za jego utrzymanie&#46; W miarę skalowania w organizacji&#58; **Zespoły**.

---

## niezależnie tworzą ponownie te same narzędzia

&#46;
Poświadczenia są powielane

- między agentami i repozytoriami&#46; **Zarządzanie jest niespójne** — każdy agent samodzielnie egzekwuje
- **lub pomija** zasady&#46;
- **Brakuje** przejrzystości (co do istniejących narzędzi i tego, kto z nich korzysta&#46;) Praca programistów staje w miejscu — nie dlatego, że modele nie są wystarczająco wydajne, ale dlatego, że
- integracja narzędzi staje się **wąskim gardłem** Przedsiębiorstwa mają już potrzebną infrastrukturę — bramy, sejfy poświadczeń, zasady i obserwowalność&#46;

Brakowało wygodnego środowiska dla programistów, które łączyłoby to wszystko w coś **wielokrotnego użytku,
łatwego do odnalezienia i domyślnie podlegającego zasadom zarządzania**.

```mermaid
flowchart LR
    subgraph BEFORE["❌ Without Toolbox"]
        A1[Agent A] --> W1[Web API + creds]
        A1 --> M1[MCP server + creds]
        A2[Agent B] --> W2[Web API + creds again]
        A2 --> S1[AI Search + creds]
        A3[Agent C] --> M2[MCP server + creds again]
    end

    subgraph AFTER["✅ With Toolbox"]
        B1[Agent A] --> TB
        B2[Agent B] --> TB
        B3[Agent C] --> TB
        TB["Toolbox<br/>(single MCP endpoint)"] --> T1[Web Search]
        TB --> T2[MCP server]
        TB --> T3[Azure AI Search]
        TB -.governed by default.-> G[(Credentials · Policy · Observability)]
    end
```

Tę lukę wypełnia Toolbox&#46;
2&#46; Czym jest Toolbox **Toolbox
to**. zarządzany zasób Foundry

---

## Definiujesz wyselekcjonowany zestaw narzędzi raz, zarządzasz

nimi centralnie w Foundry i udostępniasz je za pośrednictwem **jednego punktu końcowego zgodnego z MCP** który może wykorzystywać każdy **agent&#46; W czasie wykonywania platforma obsługuje**. wstrzykiwanie poświadczeń, odświeżanie tokenów i
egzekwowanie zasad obowiązujących w przedsiębiorstwie **Ponieważ toolbox jest zarządzanym zasobem, możesz dodawać, usuwać i ponownie konfigurować narzędzia** bez
zmieniania kodu agenta **— agent zawsze łączy się z tym samym punktem końcowym&#46;
Przegląd**.

Toolbox **przedstawia cztery sposoby pracy z narzędziami&#58;
Obszar** Możliwości

Tworzenie [Wybieranie narzędzi, konfigurowanie ich połączeń i publikowanie wersji&#46;](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/toolbox-overview)
Wyszukiwanie

| Wyszukiwanie narzędzi w celu znajdowania odpowiednich pozycji bez umieszczania każdej definicji w każdym żądaniu do modelu&#46; | Wykorzystanie |
|--------|-----------------|
| **Łączenie agenta z jednym punktem końcowym zgodnym z MCP w celu wyszukiwania i wywoływania narzędzi&#46;** | Zarządzanie |
| **Centralne zarządzanie dostępem, zasadami i promocją wersji&#46;** | Interfejs wykorzystania jest |
| **otwarty** | z toolbox może korzystać dowolne środowisko uruchomieniowe lub klient zgodny z MCP — |
| **Microsoft Agent Framework, LangGraph, GitHub Copilot, Claude Code, Microsoft Copilot Studio lub** | niestandardowy kod&#46; |

Toolboxy są współdzielone między typami agentów, a nie zarezerwowane dla agentów hostowanych&#46; **Agent promptowy korzystający z uprzęży Microsoft Copilot**: w wersji zapoznawczej
może wywoływać toolbox, ale jego własna
tożsamość wystąpienia wymaga roli

Foundry User
w projekcie, niezależnie od roli użytkownika&#46; **(Przypisz tę rolę dopiero po utworzeniu agenta; zobacz)** wymagania wstępne dotyczące tożsamości uprzęży
Typy narzędzi, które może zawierać toolbox **Wyszukiwanie w sieci · MCP · Azure AI Search · Interpreter kodu · Wyszukiwanie plików · OpenAPI ·** Agent&#45;to&#45;Agent
A2A
[· Fabric IQ · Wyszukiwanie narzędzi · Work IQ · Automatyzacja przeglądarki · Odwołania do umiejętności](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness#prerequisites).

### w wersji zapoznawczej

, a także **zasada
(RAI)** Guardrail (stosowana na poziomie toolbox&#46;)Wskazówka
**Stosuj różne nazwy i jasne opisy, aby model potrafił odróżnić podobne narzędzia&#46; (Informacje o obsługiwanych narzędziach, regionach, modelach i klientach znajdziesz w) przewodniku po toolbox** 3&#46; Tworzenie toolbox

> **Korzystając z pakietu:** używanego w kursie, wykorzystaj
> oraz klasę narzędzia przeznaczoną dla toolbox&#46; Poniższy przykład publikuje wersję zawierającą tylko do odczytu [wyszukiwanie dokumentacji Microsoft Learn&#46;](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/toolbox)
> Uruchomienie zapisuje dane w projekcie Foundry

---

## Jeśli masz już

toolbox, pomiń ten krok i użyj jego punktu końcowego dla klientów&#46; `azure-ai-projects` Publiczny serwer MCP Learn nie wymaga poświadczeń usługi podrzędnej&#46; W przypadku serwera chronionego `project.toolboxes.create_version` skonfiguruj połączenie Foundry
i odwołaj się do niego za pomocą
; nie umieszczaj klucza API **w agencie&#46; Możesz też zarządzać toolboxami za pomocą interfejsu API REST,**. lub zestawu Foundry Toolkit&#46;
4&#46; Korzystanie z toolbox w agencie

```python
import os

from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import MCPToolboxTool
from azure.identity import AzureCliCredential
from dotenv import load_dotenv

load_dotenv()
with AzureCliCredential() as credential, AIProjectClient(
    endpoint=os.environ["FOUNDRY_PROJECT_ENDPOINT"], credential=credential
) as project:
    version = project.toolboxes.create_version(
        name="agent-tools",
        tools=[
            MCPToolboxTool(
                server_label="learn",
                server_url="https://learn.microsoft.com/api/mcp",
                allowed_tools=["microsoft_docs_search"],
                require_approval="always",
            )
        ],
    )
    print(version.name, version.version)
```

Toolbox udostępnia
punkt końcowy MCP **Dostępne są dwa wzorce&#58;** Rola `project_connection_id`Punkt końcowy
Zastosowanie `azd`Klient toolbox

---

## Łączy agentów&#46; Zawsze udostępnia

wersję domyślną **Deweloper toolbox**. Testuje konkretną wersję przed jej promocją&#46;

| Połącz agentów z | punktem końcowym | dla klientów |
|------|----------|-------------|
| **Ponieważ zawsze udostępnia wersję domyślną, możesz** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | promować nowe wersje **bez zmiany kodu agenta ani ponownego wdrażania**. |
| **Połącz lokalnego agenta** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | korzysta z |

> **, udostępnianego przez pakiet *w wersji przedpremierowej* &#46; W przeciwieństwie do hostowanego narzędzia MCP wywoływanego przez usługę modelu,.** ten adapter działa w procesie agenta&#46; Uwierzytelnia
> zarówno **odnajdywanie narzędzi, jak i ich wywołania**.

### oraz mapuje ustawienia zatwierdzania poszczególnych narzędzi w toolbox na żądania zatwierdzenia w Agent Framework&#46;

[`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py) Ustaw te zmienne w katalogu głównym `FoundryToolbox`&#46; Użyj zaufanego punktu końcowego HTTPS własnego toolbox&#58;
adapter wysyła pod ten adres URL token okaziciela Foundry&#46; `agent-framework-foundry-hosting` Najpierw zweryfikuj
Użyj uwierzytelnionego klienta MCP z punktem końcowym **dla konkretnej wersji** i
aby sprawdzić nazwy narzędzi&#46; Wyświetlenie listy potwierdza ich odnajdywanie, a nie dostęp do usług podrzędnych&#58; przed promocją wersji przetestuj wywołanie narzędzia tylko do odczytu&#46;

```python
from agent_framework.foundry import FoundryChatClient, FoundryToolbox

# In the sample, `credential` is your AzureCliCredential and `endpoint` is TOOLBOX_ENDPOINT.
toolbox = FoundryToolbox(credential, url=endpoint)
agent = FoundryChatClient(credential=credential).as_agent(name="ToolboxAgent", tools=[toolbox])
```

Uruchom przykład wykorzystania `.env`W katalogu głównym repozytorium&#58;
Otwórz lokalny adres URL DevUI wyświetlony dla portu

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
FOUNDRY_MODEL=gpt-5.1
```

> **Jeśli pojawi się monit, użyj tokenu DevUI wyświetlonego w.** terminalu; jest przeznaczony tylko do tej lokalnej sesji&#46; W powyższym przykładzie poproś&#58; „Wyszukaj w Microsoft **Learn wymagania wstępne dotyczące toolbox Foundry”&#46; Przed** zatwierdzeniem wyszukiwania sprawdź nazwę narzędzia i argumenty&#46; Jeśli wyszukiwanie lub wywołanie zwróci
> `tools/list` lub
> , sprawdź, która tożsamość

### uzyskuje dostęp do toolbox, a osobno — które połączenie uzyskuje dostęp do usługi podrzędnej&#46;

Aby sprawdzić konfigurację przykładu

```bash
python lesson-6-toolbox/toolbox_agent.py
```

bez platformy Azure **8096**. uruchom
Używa lokalnego serwera MCP i syntetycznego tokenu, a nie projektu Foundry&#46;
5&#46; Wersjonowanie&#58; bezpieczne wdrażanie zmian w narzędziach
Wersjonowanie toolbox zapewnia jawne kontrolowanie momentu, w którym zmiany zaczynają obowiązywać&#58; `401` Utwórz `403`nową wersję toolbox ze zaktualizowanym zestawem narzędzi&#46;
Przetestuj

ją za pomocą punktu końcowego **dla deweloperów**, przypisanego do konkretnej wersji&#46; `python -m unittest discover -s tests -p test_toolbox_a2a.py`.
Promuj

---

## ją do

gdy będzie gotowa&#46;

1. **Każdy agent korzystający z punktu końcowego** dla klientów
2. **automatycznie zaczyna używać promowanej wersji —** bez (zmian w kodzie i ponownego wdrażania) Pierwsza utworzona wersja jest automatycznie promowana do domyślnej&#46;
3. **To odpowiednik wdrożenia blue** green dla zarządzania narzędziami&#58; weryfikujesz zmianę w izolacji, `default_version` a następnie jednocześnie ustawiasz ją jako domyślną dla wszystkich klientów&#46;

6&#46; Zarządzanie&#58; jak Toolbox zwiększa kontrolę **Toolbox jest** domyślnie objęty zasadami zarządzania **Oto mechanizmy zarządzania, które warto znać&#58;
RBAC**. (Przypisz rolę)

Foundry User/w projekcie toolbox
deweloperowi,

---

## który

zarządza wersjami, a w przypadku przepływów OAuth — każdemu **użytkownikowi końcowemu,**. którego tożsamość jest używana jako pośrednik&#46;

- **Agenci promptowi również wymagają przypisania roli do własnej tożsamości wystąpienia&#46; W przypadku agentów hostowanych.** sprawdź tożsamość wywołującą oraz wymagania dotyczące uwierzytelniania połączenia, zamiast zakładać, **że uprawnienia dewelopera zostaną przeniesione na środowisko uruchomieniowe&#46;** Centralne zarządzanie poświadczeniami **Poświadczenia narzędzi są przechowywane w** połączeniach
  Foundry, **a nie w kodzie agenta** ani
  plikach&#46; Platforma wstrzykuje je i odświeża tokeny w czasie wykonywania&#46;
  Ograniczenia
  zasada RAI
- **Przypisz nazwaną zasadę odpowiedzialnej sztucznej inteligencji do wersji toolbox za pomocą.** &#46; Działa ona na poziomie **toolbox,**, niezależnie od dowolnego
  filtru treści na poziomie modelu, sprawdzając dane wejściowe i wyjściowe narzędzi&#46; `.env` Zatwierdzanie MCP
- **zwraca zasady dotyczące poszczególnych narzędzi&#46; Punkt końcowy toolbox (nie).** blokuje
  `policies.rai_config.rai_policy_name`wywołań **&#58;**, środowisko uruchomieniowe agenta
  musi wstrzymać działanie i zaczekać
- **na decyzję użytkownika przed każdym wywołaniem&#46; Nie zastępuj zasad metadanych adaptera ogólnym ustawieniem „nigdy nie wymagaj”&#46; Zobacz.** `tools/list` Wymuszanie zatwierdzania narzędzi **Sieć prywatna**
  Toolbox obsługuje konfiguracje sieci wirtualnych dla przedsiębiorstw, które `tools/call` chcą utrzymywać ruch wewnątrz swojej sieci&#46; `require_approval="always"`Widoczność **Ponieważ narzędzia są centralnie katalogowane, wreszcie zyskujesz wykaz tego, co** istnieje i kto z tego korzysta&#46;
  Ćwiczenia praktyczne
  Przebuduj agenta z Lekcji 4 [Agent z Lekcji 4 ma zakodowane na stałe narzędzie MCP Microsoft Learn&#46; Naszkicuj, jak](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/use-toolbox-hosted-agent#enforce-tool-approval).
- **przeniesiesz to narzędzie do.** toolbox i przekierujesz
  na punkt końcowy toolbox dla klientów
- **&#46; Co zmieni się w.** ? Co przestanie się tam znajdować?
  Zaplanuj podbicie wersji

---

## Musisz dodać narzędzie wyszukiwania w sieci do aktywnego toolbox używanego przez pięć

1. **agentów&#46; Opisz sekwencję tworzenia → testowania → promowania i wyjaśnij, dlaczego żaden z pięciu agentów.** nie wymaga ponownego wdrożenia&#46;
   Wybierz tożsamości uwierzytelniające `agent-tools` W przypadku hostowanego agenta, który wywołuje narzędzie MCP oparte na OAuth za pośrednictwem `main.py` toolbox, wymień tożsamości, które wymagają roli
   Foundry User, `main.py`i wyjaśnij dlaczego&#46;
2. **Umiejscowienie ograniczeń.** Wyjaśnij różnicę między filtrem treści na poziomie modelu a
   ograniczeniem toolbox i podaj przykład sytuacji, w której ograniczenie toolbox jest niezbędne&#46;
   Powiązane zagadnienie&#58; umiejętności
3. **Toolbox udostępnia.** narzędzia
   — funkcje, które agent może wywoływać **&#46;** Umiejętność
4. **udostępnia.** instrukcje
   — wersjonowany pakiet wiedzy, zgodnie z którym działa agent

---

## &#46;

Lekcja 14 **w wersji zapoznawczej** (porównuje oba rozwiązania oraz pokazuje, jak tworzyć i wersjonować umiejętności&#46;)Materiały **Tworzenie, testowanie i wdrażanie toolbox w Foundry** Katalog narzędzi — Foundry Agent Service **Microsoft Agent Framework — dostawca Microsoft Foundry** (narzędzia). [Omówienie ograniczeń](../lesson-14-memory-and-skills/README.md) (Rozpoczęcie pracy z Foundry w VS Code) Foundry Toolkit

---

## Model Context Protocol

- [Omówienie Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [Agenci promptowi w Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Korzystanie z uprzęży Microsoft Copilot z agentami promptowymi (w wersji zapoznawczej)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [Ogłoszenie dotyczące uprzęży Microsoft Copilot i odporności agentów hostowanych](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [Agenci obsługiwani przez uprząż Microsoft Copilot w Copilot Studio (Tworzenie nowego agenta promptowego)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [Korzystanie z narzędzi agentowych](https://modelcontextprotocol.io/)
- [Konfiguracja środowiska](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Wdrożenie agenta](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Obsługa narzędzi (Zarządzanie dostępem)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Testowanie integracji](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Dokumentacja](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Porównanie agentów deklaratywnych i agentów z własnym silnikiem dla Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integracja Microsoft Agent Framework z Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)

---

**Poprzednia:** [Lekcja 5 — Agenci hostowani w środowisku produkcyjnym](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **Następna:** [Lekcja 7 — Wielu agentów i A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Zastrzeżenie**:
Niniejszy dokument został przetłumaczony za pomocą usługi tłumaczenia AI [Co-op Translator](https://github.com/Azure/co-op-translator). Choć dążymy do dokładności, prosimy pamiętać, że automatyczne tłumaczenia mogą zawierać błędy lub niedokładności. Oryginalny dokument w jego języku źródłowym należy uznawać za autorytatywne źródło. W przypadku informacji krytycznych zalecane jest skorzystanie z profesjonalnego tłumaczenia wykonanego przez człowieka. Nie ponosimy odpowiedzialności za jakiekolwiek nieporozumienia lub błędne interpretacje wynikające z użycia tego tłumaczenia.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->