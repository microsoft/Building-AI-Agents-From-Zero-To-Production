# Lekcja 6&#58; Microsoft Toolbox — zarządzane narzędzia dla agentów

Autor&#58; [Lekcja 5](../lesson-5-hosted-agents-production/README.md) działa
w środowisku produkcyjnym z konfiguracją przechowywania danych i zarządzania, której potrzebuje Twoja organizacja&#46; Spójrz jednak na
agenta z Lekcji 4&#58; każde narzędzie było **zakodowane na stałe** w `main.py` — adres URL MCP Microsoft Learn, magazyn wektorowy wyszukiwania plików itd&#46; To działa w przypadku jednego agenta&#46; Nie
skaluje się **do** organizacji z dziesiątkami agentów i zespołów&#46;
Ta lekcja przedstawia

Microsoft Toolbox **sposób, w jaki Foundry umożliwia zdefiniowanie wyselekcjonowanego zestawu**: narzędzi
raz **zarządzanie nimi**, centralnie **i udostępnianie ich dowolnemu agentowi za pośrednictwem**, pojedynczego, **zarządzanego punktu końcowego
Usługa**. Toolbox jest ogólnie dostępna [poszczególne narzędzia i integracje klienckie mogą mieć inny status wydania&#46;](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-july-august-2026/);
Cele nauki

## Po ukończeniu tej lekcji będziesz umieć&#58;

Wyjaśnić problem nadmiaru narzędzi, który rozwiązuje Toolbox&#46;

- Opisać, jak tworzyć, wyszukiwać, używać i zarządzać narzędziami Toolbox&#46;
- Utworzyć
- **wersję toolboxa za pomocą Foundry SDK&#46;** Użyć
- **toolboxa z lokalnego agenta Microsoft Agent Framework za pośrednictwem jednego punktu końcowego MCP&#46;** Wykorzystać
- wersjonowanie **do wdrażania zmian w narzędziach bez zmian w kodzie agenta i ponownego wdrażania go&#46;** Stosować
- zasady zarządzania **RBAC, wstrzykiwanie poświadczeń i zasady**: RAI (&#46;) Wymagania wstępne

---

## Ukończona

1. Lekcja 4 [i, najlepiej,](../lesson-4-agentdeployment/README.md) Lekcja 5
   [Projekt](../lesson-5-hosted-agents-production/README.md).
2. Microsoft Foundry **z uprawnieniami do tworzenia zasobów toolboxa i zarządzania nimi&#46;** Uwierzytelniony interfejs wiersza polecenia platformy Azure&#58;
3. **&#46; Przykład żąda tokenów za pomocą** Twojej tożsamości deweloperskiej&#46; `az login`Python 3&#46;12
   `https://ai.azure.com/.default` z zainstalowanymi zależnościami kursu
4. **z poziomu głównego katalogu repozytorium+** Wdrożenie modelu (`python -m pip install -r requirements.txt`
   na przykład).
5. &#46; W katalogu głównym (, ustaw `gpt-5.1`)na punkt końcowy projektu, a `.env`na nazwę `FOUNDRY_PROJECT_ENDPOINT`
   wdrożenia `FOUNDRY_MODEL` 1&#46; Problem&#58; nadmiar narzędzi **Pojedynczy agent może korzystać z wielu narzędzi — interfejsów API REST, serwerów MCP, łączników i przepływów — z których każde**.

---

## ma własny model uwierzytelniania i zespół odpowiedzialny za jego obsługę&#46; W miarę skalowania w organizacji&#58;

Zespoły
niezależnie wdrażają ponownie te same narzędzia&#46;

- Poświadczenia są powielane **między agentami i repozytoriami&#46;** Zarządzanie jest niespójne
- **— każdy agent samodzielnie egzekwuje** albo pomija
- **zasady&#46;** Jest (niewielka widoczność) tego, jakie narzędzia istnieją i kto z nich korzysta&#46;
- Programiści napotykają przeszkody — nie dlatego, że modele nie są wystarczająco zaawansowane, lecz dlatego, że **integracja narzędzi staje się** wąskim gardłem

Przedsiębiorstwa mają już odpowiednią infrastrukturę — bramy, magazyny poświadczeń, zasady i obserwowalność&#46; **Brakowało środowiska dla programistów, które łączyłoby ją w coś
wielokrotnego użytku,**.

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

łatwego do wyszukania i domyślnie zarządzanego
Tym właśnie jest Toolbox&#46; **2&#46; Czym jest Toolbox
Zasób**. Toolbox

---

## to

zarządzany zasób Foundry **Narzędzia definiujesz raz jako wyselekcjonowany zestaw, zarządzasz** nimi centralnie w Foundry i udostępniasz je za pośrednictwem **jednego punktu końcowego zgodnego z MCP**. z którego może korzystać każdy
agent&#46; W czasie wykonywania platforma obsługuje **wstrzykiwanie poświadczeń, odświeżanie tokenów i** egzekwowanie zasad obowiązujących w przedsiębiorstwie
Ponieważ toolbox jest zarządzanym zasobem, możesz dodawać, usuwać i ponownie konfigurować narzędzia **bez
zmieniania kodu agenta**.

— agent zawsze łączy się z tym samym punktem końcowym&#46; **Omówienie
Toolbox** opisuje cztery sposoby pracy z narzędziami&#58;

Filary [Możliwości](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/toolbox-overview)
Tworzenie

| Wybierz narzędzia, skonfiguruj ich połączenia i opublikuj wersję&#46; | Wyszukiwanie |
|--------|-----------------|
| **Używaj wyszukiwania narzędzi, aby znajdować odpowiednie narzędzia bez wymieniania każdej definicji w każdym żądaniu do modelu&#46;** | Używanie |
| **Połącz agenta z jednym punktem końcowym zgodnym z MCP, aby wyszukiwać narzędzia i wywoływać je&#46;** | Zarządzanie |
| **Zarządzaj dostępem, zasadami i promowaniem wersji centralnie&#46;** | Interfejs do korzystania z narzędzi jest |
| **otwarty** | każde środowisko wykonawcze lub klient zgodny z MCP może korzystać z toolboxa — |

Microsoft Agent Framework, LangGraph, GitHub Copilot, Claude Code, Microsoft Copilot Studio lub **własny kod&#46;**: Toolboxy są współdzielone przez różne typy agentów i nie są zarezerwowane dla agentów hostowanych&#46;
Agent promptowy korzystający z mechanizmu Microsoft Copilot
w wersji zapoznawczej

może wywoływać toolbox, ale jego własna
tożsamość instancji wymaga roli **(Foundry User)** w projekcie, niezależnie od roli przypisanej Twojemu użytkownikowi&#46;
Przypisz tę rolę dopiero po utworzeniu agenta; zobacz **wymagania wstępne dotyczące tożsamości mechanizmu** Typy narzędzi, które może zawierać toolbox
Wyszukiwanie w sieci · MCP · Azure AI Search · Code Interpreter · File Search · OpenAPI ·
[Agent&#45;to&#45;Agent](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness#prerequisites).

### A2A

· Fabric IQ · Tool Search · Work IQ · Browser Automation · odwołania do umiejętności **wersja zapoznawcza
(, a także)** zasady (RAI)Guardrail
**stosowane na poziomie toolboxa&#46; (Wskazówka) Używaj odrębnych nazw i jasnych opisów, aby model mógł rozróżniać podobne narzędzia&#46;** Sprawdź

> **przewodnik po toolboxie:** aby dowiedzieć się, które narzędzia są obsługiwane w poszczególnych regionach, modelach i klientach&#46;
> 3&#46; Tworzenie toolboxa [Używając](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/toolbox)
> pakietu kursu, skorzystaj z

---

## i klasy narzędzia przeznaczonej dla toolboxa&#46; Poniższy przykład publikuje wersję zawierającą tylko do odczytu

wyszukiwanie dokumentacji Microsoft Learn&#46; `azure-ai-projects` Uruchomienie przykładu zapisuje dane w projekcie Foundry `project.toolboxes.create_version` Jeśli masz już
toolbox, pomiń ten krok i użyj punktu końcowego dla użytkowników&#46;
Publiczny serwer MCP Learn nie wymaga poświadczeń do usługi podrzędnej&#46; W przypadku serwera chronionego **skonfiguruj połączenie Foundry**. i odwołaj się do jego
; nie umieszczaj klucza interfejsu API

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

w agencie&#46; Toolboxami możesz też zarządzać za pomocą interfejsu API REST,
, lub Foundry Toolkit&#46; **Publiczny serwer MCP Learn nie wymaga poświadczeń do usługi podrzędnej&#46; W przypadku serwera chronionego** skonfiguruj połączenie Foundry `project_connection_id`i odwołaj się do jego
; nie umieszczaj klucza interfejsu API `azd`w agencie&#46; Toolboxami możesz też zarządzać za pomocą interfejsu API REST,

---

## , lub Foundry Toolkit&#46;

4&#46; Korzystanie z toolboxa w agencie **Toolbox udostępnia**. punkt końcowy MCP

| Dostępne są dwa wzorce&#58; | Rola | Punkt końcowy |
|------|----------|-------------|
| **Zastosowanie** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | Użytkownik toolboxa **Łączenie agentów&#46; Zawsze udostępnia**. |
| **wersję domyślną** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | Deweloper toolboxa |

> **Testowanie konkretnej wersji przed jej promowaniem&#46; *Połącz agentów z* punktem końcowym dla użytkowników.** Ponieważ zawsze udostępnia wersję domyślną, możesz
> promować nowe wersje **bez zmieniania kodu agenta i ponownego wdrażania go**.

### Podłącz lokalnego agenta

[`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py) używa `FoundryToolbox`, udostępnianego przez
pakiet prerelease&#46; W przeciwieństwie do hostowanego narzędzia MCP wywoływanego przez usługę modelu `agent-framework-foundry-hosting` ten adapter działa w procesie agenta&#46; Uwierzytelnia
zarówno **wyszukiwanie narzędzi, jak i ich wywołania** oraz mapuje ustawienia zatwierdzania poszczególnych narzędzi toolboxa na żądania zatwierdzenia w Agent Framework&#46;
Ustaw te zmienne w katalogu głównym

```python
from agent_framework.foundry import FoundryChatClient, FoundryToolbox

# In the sample, `credential` is your AzureCliCredential and `endpoint` is TOOLBOX_ENDPOINT.
toolbox = FoundryToolbox(credential, url=endpoint)
agent = FoundryChatClient(credential=credential).as_agent(name="ToolboxAgent", tools=[toolbox])
```

&#46; Użyj zaufanego punktu końcowego HTTPS własnego toolboxa&#58; `.env`adapter wysyła pod ten adres token okaziciela Foundry&#46;
Najpierw zweryfikuj

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
FOUNDRY_MODEL=gpt-5.1
```

> **Użyj uwierzytelnionego klienta MCP z.** punktem końcowym konkretnej wersji **i** aby sprawdzić nazwy narzędzi&#46; Lista potwierdza ich wykrycie, ale nie dostęp do usług podrzędnych&#58; przed promowaniem wersji przetestuj
> `tools/list` wywołanie narzędzia tylko do odczytu&#46;
> Uruchom przykład użycia

### W głównym katalogu repozytorium&#58;

Otwórz lokalny adres URL DevUI wyświetlony dla portu

```bash
python lesson-6-toolbox/toolbox_agent.py
```

Jeśli pojawi się monit, użyj tokenu DevUI wyświetlonego w **8096**. terminalu; służy on tylko do tej lokalnej sesji&#46; W powyższym przykładzie poproś&#58; „Wyszukaj w Microsoft
Learn wymagania wstępne dotyczące toolboxa Foundry”&#46; Przed zatwierdzeniem wyszukiwania sprawdź nazwę i argumenty narzędzia&#46; Jeśli wykrywanie lub wywołanie zwróci
albo
, sprawdź, która tożsamość `401` uzyskuje dostęp do toolboxa, a osobno — które połączenie uzyskuje dostęp do jego usługi podrzędnej&#46; `403`Aby sprawdzić konfigurację przykładu
bez platformy Azure

uruchom **Korzysta on z lokalnego serwera MCP i syntetycznego tokenu, a nie z projektu Foundry&#46;**, 5&#46; Wersjonowanie&#58; bezpieczne wdrażanie zmian w narzędziach `python -m unittest discover -s tests -p test_toolbox_a2a.py`.
Wersjonowanie toolboxa zapewnia jawne sterowanie momentem wejścia zmian w życie&#58;

---

## Utwórz

nową wersję toolboxa ze zaktualizowanym zestawem narzędzi&#46;

1. **Przetestuj** ją za pomocą punktu końcowego
2. **deweloperskiego** przypisanego do konkretnej wersji&#46; (Promuj) ją do
3. **gdy będzie gotowa&#46;** Każdy agent połączony z `default_version` punktem końcowym dla użytkowników

automatycznie zacznie korzystać z promowanej wersji — **bez** zmian w kodzie i ponownego wdrażania **Pierwsza utworzona wersja jest automatycznie promowana do wersji domyślnej&#46;
To odpowiednik wdrożenia blue**. (green w zarządzaniu narzędziami&#58; sprawdzasz zmianę w izolacji,)

a następnie jednocześnie zmieniasz wersję domyślną dla wszystkich użytkowników&#46;/6&#46; Zarządzanie&#58; jak Toolbox zwiększa kontrolę
Toolbox jest

---

## domyślnie zarządzany

Oto najważniejsze mechanizmy zarządzania&#58; **RBAC**. Przypisz rolę

- **Foundry User.** w projekcie toolboxa **deweloperowi** który **zarządza wersjami, a w przypadku przepływów OAuth — każdemu** użytkownikowi końcowemu
  którego tożsamość jest przekazywana&#46; **Agenci promptowi wymagają też przypisania tej roli do własnej tożsamości instancji&#46; W przypadku agentów hostowanych** sprawdź wymagania dotyczące uwierzytelniania tożsamości wywołującej i połączenia, zamiast zakładać, że uprawnienia deweloperskie zostaną przeniesione do środowiska wykonawczego&#46;
  Poświadczenia zarządzane centralnie
  Poświadczenia narzędzi są przechowywane w
  połączeniach
- **Foundry, a nie w kodzie agenta.** ani w **plikach&#46; Platforma wstrzykuje je i odświeża tokeny w czasie wykonywania&#46;**, Zabezpieczenia
  Zasady `.env` RAI
- **Dołącz nazwaną zasadę odpowiedzialnej AI do wersji toolboxa za pośrednictwem (&#46; Działa ona na).** poziomie toolboxa
  `policies.rai_config.rai_policy_name`niezależnie od dowolnego **filtru treści na poziomie modelu, sprawdzając dane wejściowe i wyjściowe narzędzi&#46;**, Zatwierdzanie MCP
  udostępnia informacje o zasadach dla poszczególnych narzędzi&#46; Punkt końcowy toolboxa
- **nie.** `tools/list` blokuje wywołań **w przypadku**
  &#58; `tools/call` środowisko wykonawcze agenta `require_approval="always"`musi wstrzymać działanie i zaczekać **na decyzję użytkownika przed każdym wywołaniem&#46; Nie zastępuj zasad metadanych adaptera ogólnym ustawieniem „nigdy nie wymagaj”&#46; Zobacz** Wymuszanie zatwierdzania narzędzi
  Prywatna sieć
  Toolbox obsługuje konfiguracje sieci wirtualnych dla przedsiębiorstw, które [chcą utrzymywać ruch w swojej sieci&#46;](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/use-toolbox-hosted-agent#enforce-tool-approval).
- **Widoczność.** Dzięki centralnemu katalogowi narzędzi wreszcie możesz sprawdzić, co
  istnieje i kto z tego korzysta&#46;
- **Ćwiczenia praktyczne.** Refaktoryzacja Lekcji 4
  Agent z Lekcji 4 ma na stałe zakodowane narzędzie MCP Microsoft Learn&#46; Naszkicuj, jak

---

## przenieść to narzędzie do

1. **toolboxa i przekierować.** do punktu końcowego dla użytkowników toolboxa&#46; Co zmieni się w
   ? Co przestanie się w nim znajdować? `agent-tools` Zaplanowanie podniesienia wersji `main.py` Musisz dodać narzędzie Web Search do aktywnego toolboxa używanego przez pięć
   agentów&#46; Opisz sekwencję tworzenia → testowania → promowania i wyjaśnij, dlaczego nie trzeba ponownie wdrażać żadnego z tych pięciu agentów&#46; `main.py`Wybór tożsamości uwierzytelniających
2. **W przypadku agenta hostowanego, który wywołuje narzędzie MCP oparte na OAuth za pośrednictwem.** toolboxa, wymień tożsamości, którym należy przypisać rolę
   Foundry User
   i wyjaśnij dlaczego&#46;
3. **Umiejscowienie zabezpieczeń.** Wyjaśnij różnicę między filtrem treści na poziomie modelu a
   zabezpieczeniem toolboxa i podaj przykład sytuacji, w której potrzebujesz właśnie zabezpieczenia toolboxa&#46; **Powiązane zagadnienie&#58; umiejętności** Toolbox udostępnia
4. **narzędzia.** czyli rzeczy, które agent może wywoływać
   &#46;

---

## Umiejętność

udostępnia **instrukcje** (czyli wersjonowany pakiet wiedzy, z którego korzysta agent)Lekcja 14 **wersja zapoznawcza** porównuje te dwa rozwiązania oraz pokazuje, jak tworzyć umiejętność i zarządzać jej wersjami&#46; **Zasoby** (Tworzenie, testowanie i wdrażanie toolboxa w Foundry). [Katalog narzędzi — Foundry Agent Service](../lesson-14-memory-and-skills/README.md) (Microsoft Agent Framework — dostawca Microsoft Foundry) narzędzia

---

## Omówienie zabezpieczeń

- [Rozpoczęcie pracy z Foundry w VS Code](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [Foundry Toolkit](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Model Context Protocol (Omówienie Foundry Agent Service)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [Agenci promptowi w Foundry Agent Service](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [Korzystanie z mechanizmu Microsoft Copilot w agentach promptowych (wersja zapoznawcza)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [Informacja o mechanizmie Microsoft Copilot i odporności agentów hostowanych](https://modelcontextprotocol.io/)
- [Agenci w Copilot Studio korzystający z mechanizmu Microsoft Copilot](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Lekcja 6&#58; Microsoft Toolbox — zarządzane narzędzia dla agentów](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Autor&#58; (Lekcja 5)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [działa](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [w środowisku produkcyjnym z konfiguracją przechowywania danych i zarządzania, której potrzebuje Twoja organizacja&#46; Spójrz jednak na](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Porównaj agentów deklaratywnych i agentów z niestandardowym silnikiem dla Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integracja Microsoft Agent Framework z Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)

---

**Poprzednia:** [Lekcja 5 — Agenci hostowani w środowisku produkcyjnym](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **Następna:** [Lekcja 7 — Wielu agentów i A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Zastrzeżenie**:
Niniejszy dokument został przetłumaczony za pomocą usługi tłumaczenia AI [Co-op Translator](https://github.com/Azure/co-op-translator). Choć dążymy do dokładności, prosimy pamiętać, że automatyczne tłumaczenia mogą zawierać błędy lub niedokładności. Oryginalny dokument w jego języku źródłowym należy uznawać za autorytatywne źródło. W przypadku informacji krytycznych zalecane jest skorzystanie z profesjonalnego tłumaczenia wykonanego przez człowieka. Nie ponosimy odpowiedzialności za jakiekolwiek nieporozumienia lub błędne interpretacje wynikające z użycia tego tłumaczenia.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->